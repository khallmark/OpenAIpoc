#include "game/ui/tileview/live3d/people.h"
#include "game/ui/tileview/explorergl.h"
#include "game/ui/tileview/live3d/levels.h"
#include "unitshaders.h"
#include <algorithm>
#include <boost/property_tree/json_parser.hpp>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <glm/gtc/matrix_transform.hpp>
#include <glm/gtc/type_ptr.hpp>
#include <iostream>
#include <limits>
#include <optional>
#include <sstream>
#include <stdexcept>

namespace OpenApoc
{
namespace
{
// Texture units the ground scene leaves free. It keeps its sun map on 1, the sky's on 6 and
// the walls on 10.
constexpr int BASE = 11, SURFACE = 12, BUMPS = 15;
// The tactical map draws a unit of height 1.633 times as long as one along the ground.
constexpr float RISE = 1.633f;
constexpr const char *ARMOUR[] = {"body", "helmet", "left_arm", "right_arm", "legs"};
constexpr float CONTACT_SHADOW = 6; // a sprite shape of ground/effects.js
constexpr float VEILED = .22f;
// Skin may press this far into the floor, as DEEP in models/stage.js.
constexpr float DEEP = .2f;
// The game stands units 1.5 texels above a tile's base; the drawn floors are 2 thick.
constexpr float FLOOR = .5f;
const char *const dance = std::getenv("LIVE3D_DANCE");
const bool groupFinale = dance && !std::strcmp(dance, "finale");
const bool danceBattle = dance && !std::strcmp(dance, "battle");

bool atRest(const OABattleUnit &u)
{
	return u.body == OA_STANDING && u.nextBody == OA_STANDING && u.gait == OA_STILL &&
	       u.hand == OA_AT_EASE && u.nextHand == OA_AT_EASE;
}

// The square around a lying body whose heights are known, in texels.
constexpr int SPAN = 64;
// A body this far above a unit's feet lies on another floor, not in its way.
constexpr float STAIR = 8;

using Tree = boost::property_tree::ptree;
template <typename T> std::vector<T> row(const Tree &tree)
{
	std::vector<T> values;
	for (const auto &field : tree)
		values.push_back(field.second.get_value<T>());
	return values;
}

glm::mat4 matrix(glm::vec3 at, glm::quat turn, glm::vec3 size)
{
	auto m = glm::mat4_cast(turn);
	for (int i = 0; i < 3; i++)
		m[i] *= size[i];
	m[3] = glm::vec4(at, 1);
	return m;
}

// Library units have Y up and face along Z. The map is left-handed and flatter.
glm::mat4 stand(const float *at, float yaw)
{
	const float c = std::cos(yaw), s = std::sin(yaw);
	return {{s, -c, 0, 0}, {0, 0, 1 / RISE, 0}, {c, s, 0, 0}, {at[0], at[1], at[2], 1}};
}

// How much a state applies to a unit that may be changing from one to another.
float share(const OABattleUnit &u, bool (*state)(int))
{
	const bool before = state(u.body), after = state(u.nextBody);
	return before == after ? float(after) : after ? u.bodyDone : 1 - u.bodyDone;
}

bool down(int body) { return body == OA_DOWNED || body == OA_DEAD; }
// Whether the feet are off the floor.
bool aloft(int body) { return body == OA_FLYING || down(body); }
bool low(int body) { return body == OA_KNEELING || body == OA_PRONE || down(body); }

// The shortest turn between two unit vectors that are not opposite.
glm::quat swing(glm::vec3 from, glm::vec3 to)
{
	return glm::normalize(glm::quat(1 + glm::dot(from, to), glm::cross(from, to)));
}
} // namespace

People::People(const std::string &pack) : People(pack, 0) {}

People::People(const std::string &pack, std::streamoff offset) : file(pack, std::ios::binary)
{
	file.seekg(offset);
	uint32_t length = 0;
	file.read(reinterpret_cast<char *>(&length), 4);
	if (!file || length > 1u << 26)
		return;
	std::string text(length, '\0');
	file.read(text.data(), length);
	if (!file)
		return;
	base = offset + 4 + int64_t(length);
	std::istringstream stream(text);
	Tree data;
	boost::property_tree::read_json(stream, data);
	if (data.get<int>("format") != 2)
		return;
	stamp = data.get<std::string>("stamp", "");
	names = row<std::string>(data.get_child("names"));
	auto readClips = [&](const Tree &from, std::map<std::string, Clip> &to)
	{
		for (const auto &[name, entry] : from)
		{
			auto &clip = to[name];
			clip.duration = entry.front().second.get_value<float>();
			for (const auto &track : entry.back().second)
			{
				const auto v = row<int64_t>(track.second);
				clip.tracks.push_back(
				    {int(v.at(0)), int(v.at(1)), int(v.at(2)), v.at(3), v.at(4), v.at(5) != 0});
			}
		}
	};
	readClips(data.get_child("clips"), shared);
	for (const auto &[id, entry] : data.get_child("models"))
	{
		auto &model = models[id];
		model.id = id;
		model.kind = entry.get<std::string>("kind");
		model.art = entry.get<std::string>("art");
		model.humanoid = entry.get<std::string>("rig") == "humanoid";
		model.alienFinale = entry.get<bool>("alienFinale", false);
		model.hands = entry.get<int>("hands");
		for (const auto &node : entry.get_child("nodes"))
		{
			const auto v = row<float>(node.second);
			model.nodes.push_back({int(v.at(0)),
			                       int(v.at(1)),
			                       {v.at(2), v.at(3), v.at(4)},
			                       {v.at(9), v.at(10), v.at(11)},
			                       glm::quat(v.at(8), v.at(5), v.at(6), v.at(7))});
		}
		for (const auto &skin : entry.get_child("skins"))
			model.skins.push_back({row<int>(skin.second.front().second),
			                       skin.second.back().second.get_value<int64_t>()});
		for (const auto &part : entry.get_child("parts"))
		{
			const auto v = row<std::string>(part.second);
			auto n = [&](int i) { return std::stof(v.at(i)); };
			model.parts.push_back({v.at(0),
			                       std::stoi(v.at(1)),
			                       std::stoi(v.at(2)),
			                       std::stoi(v.at(3)),
			                       std::stoi(v.at(4)),
			                       std::stoi(v.at(5)),
			                       n(6) != 0,
			                       {n(7), n(8), n(9)},
			                       {n(10), n(11)},
			                       {n(12), n(13), n(14)},
			                       n(15)});
		}
		model.errors = row<float>(entry.get_child("errors"));
		// What is seen through goes last.
		std::stable_partition(model.parts.begin(), model.parts.end(),
		                      [](const Part &p) { return p.opacity >= 1; });
		readClips(entry.get_child("clips"), model.clips);
		const auto vertices = row<int64_t>(entry.get_child("vertices"));
		const auto indices = row<int64_t>(entry.get_child("indices"));
		const auto pictures = row<int64_t>(entry.get_child("pictures"));
		model.vertices = vertices.at(0);
		model.vertexCount = int(vertices.at(1));
		model.indices = indices.at(0);
		model.indexCount = int(indices.at(1));
		model.pictures = pictures.at(0);
		model.size = int(pictures.at(1));
		for (const auto &type : row<std::string>(entry.get_child("covers")))
			covers[type].push_back(&model);
	}
	// A model's own clip holds only the turns that differ from the shared one, as load() in
	// models/stage.js. With a weapon in hand cloth moves as without one.
	for (auto &[id, model] : models)
	{
		if (!model.humanoid || model.clips.empty())
			continue;
		auto merged = shared;
		for (auto &[name, clip] : merged)
		{
			auto own = model.clips.find(name);
			for (const std::string held : {"_one_handed", "_two_handed"})
				if (own == model.clips.end() && name.size() > held.size() &&
				    name.compare(name.size() - held.size(), held.size(), held) == 0)
					own = model.clips.find(name.substr(0, name.size() - held.size()));
			if (own == model.clips.end())
				continue;
			const auto &turns = own->second.tracks;
			model.turns[name].tracks = turns;
			auto &all = clip.tracks;
			all.erase(std::remove_if(all.begin(), all.end(),
			                         [&](const Track &t)
			                         {
				                         return std::any_of(
				                             turns.begin(), turns.end(), [&](const Track &o)
				                             { return o.name == t.name && o.path == t.path; });
			                         }),
			          all.end());
			all.insert(all.end(), turns.begin(), turns.end());
		}
		model.clips = std::move(merged);
	}
	// Poses look numbers up on every frame, so keep the clips in memory. They are small.
	auto keep = [&](std::map<std::string, Clip> &clips)
	{
		for (auto &[name, clip] : clips)
			for (auto &track : clip.tracks)
			{
				track.times = numbers(track.times, track.count);
				track.values = numbers(track.values, track.count * (track.path == 1 ? 4 : 3));
			}
	};
	keep(shared);
	for (auto &[id, model] : models)
	{
		keep(model.clips);
		keep(model.turns);
		for (auto &skin : model.skins)
			skin.inverse = numbers(skin.inverse, skin.joints.size() * 16);
	}
}

size_t People::numbers(int64_t offset, size_t count)
{
	auto [found, fresh] = loaded.emplace(offset, floats.size());
	if (fresh)
	{
		floats.resize(floats.size() + count);
		file.seekg(base + offset);
		file.read(reinterpret_cast<char *>(floats.data() + found->second), count * sizeof(float));
		if (!file)
			throw std::runtime_error("Incomplete battle models");
	}
	return found->second;
}

GLint People::at(const char *name)
{
	auto [found, fresh] = places.emplace(name, -1);
	if (fresh)
		found->second = glGetUniformLocation(program, name);
	return found->second;
}

People::Model *People::find(const char *type, const char *look)
{
	auto found = type ? covers.find(type) : covers.end();
	if (found == covers.end())
		return nullptr;
	if (look && found->second.size() > 1)
	{
		// Variants of one type differ in their picture set. The longest name that fits wins:
		// `gang2` also contains `gang`.
		Model *best = nullptr;
		for (auto *model : found->second)
			if (!model->art.empty() && std::strstr(look, model->art.c_str()) &&
			    (!best || model->art.size() > best->art.size()))
				best = model;
		return best;
	}
	return found->second.front();
}

const People::Clip *People::clip(const Model &model, const std::string &name) const
{
	if (auto own = model.clips.find(name); own != model.clips.end())
		return &own->second;
	auto common = model.humanoid ? shared.find(name) : shared.end();
	return common == shared.end() ? nullptr : &common->second;
}

static bool validIndices(const std::vector<uint32_t> &indices, int vertexCount)
{
	return std::all_of(indices.begin(), indices.end(),
	                   [vertexCount](uint32_t i) { return i < uint32_t(vertexCount); });
}

bool People::readModel(Model &model)
{
	if (model.mesh || model.broken || !model.pending.vertices.empty())
		return !model.broken;
	auto &[vertices, indices, pictures] = model.pending;
	if (shape(model, vertices, indices))
	{
		pictures.resize(size_t(model.size) * model.size * 3 * 3 / 2);
		file.seekg(base + model.pictures);
		if (file.read(reinterpret_cast<char *>(pictures.data()), pictures.size()))
			return true;
	}
	std::cerr << "Live 3D: unusable battle model " << model.id << '\n';
	model.pending = {};
	model.broken = true;
	return false;
}

bool People::load(Model &model)
{
	if (model.mesh)
		return true;
	if (!readModel(model))
		return false;
	auto [vertices, indices, pictures] = std::move(model.pending);
	GLuint buffers[2];
	glGenVertexArrays(1, &model.mesh);
	glBindVertexArray(model.mesh);
	glGenBuffers(2, buffers);
	glBindBuffer(GL_ARRAY_BUFFER, buffers[0]);
	glBufferData(GL_ARRAY_BUFFER, vertices.size() * 4, vertices.data(), GL_STATIC_DRAW);
	glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, buffers[1]);
	glBufferData(GL_ELEMENT_ARRAY_BUFFER, indices.size() * 4, indices.data(), GL_STATIC_DRAW);
	int offset = 0, slot = 0;
	for (int width : {3, 3, 2, 4, 4})
	{
		glEnableVertexAttribArray(slot);
		glVertexAttribPointer(slot++, width, GL_FLOAT, false, 64,
		                      reinterpret_cast<void *>(size_t(offset) * 4));
		offset += width;
	}
	glBindVertexArray(0);
	if (model.size)
	{
		glGenTextures(3, model.textures.data());
		glActiveTexture(GL_TEXTURE0 + BASE);
		size_t start = 0;
		for (int i = 0; i < 3; i++)
		{
			const int side = i ? model.size / 2 : model.size;
			glBindTexture(GL_TEXTURE_2D, model.textures[i]);
			// GLES averages linear colours into mip levels only for pictures with alpha.
			std::vector<uint8_t> full(size_t(side) * side * 4, 255);
			for (size_t p = 0; p < size_t(side) * side; p++)
				std::copy_n(&pictures[start + p * 3], 3, &full[p * 4]);
			glTexImage2D(GL_TEXTURE_2D, 0, i ? GL_RGBA8 : GL_SRGB8_ALPHA8, side, side, 0, GL_RGBA,
			             GL_UNSIGNED_BYTE, full.data());
			glGenerateMipmap(GL_TEXTURE_2D);
			glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR);
			start += size_t(side) * side * 3;
		}
	}
	return true;
}

bool People::prepare()
{
	if (program)
		return true;
	program = ExplorerGL::link(unitVertex, unitFragment);
	if (!program)
		return false;
	glUseProgram(program);
	for (auto [name, unit] : {std::pair{"base", BASE},
	                          {"surface", SURFACE},
	                          {"bumps", BUMPS},
	                          {"sunDepth", 1},
	                          {"skyDepth", 6},
	                          {"nearbyWalls", 10}})
		glUniform1i(at(name), unit);
	return true;
}

People::Pose People::pose(const Model &model, const std::vector<Step> &steps, float lean,
                          const glm::vec3 *support, const Under &under, float stiff,
                          const Model *sleeve, const std::vector<Edge> *edges) const
{
	struct Mix
	{
		glm::vec3 at{0}, size{0};
		glm::quat turn{0, 0, 0, 0};
		std::array<float, 3> weight{};
	};
	std::unordered_map<int, Mix> mixes;
	glm::quat tubeTurn{1, 0, 0, 0};
	bool swinging = false;
	for (const auto &step : steps)
	{
		auto *source = clip(model, step.clip);
		if (!source || step.weight <= 0)
			continue;
		// The egg's held pose turns only the root of the tube. Keep the breathing
		// or recoil underneath it, removing the bind rotation from the held pose below.
		// The Queenspawn has no tube: her swings are whole loops and play like any clip.
		if (step.clip.compare(0, 6, "swing_") == 0)
		{
			auto tube =
			    std::find_if(source->tracks.begin(), source->tracks.end(), [&](const Track &track)
			                 { return track.path == 1 && names.at(track.name) == "tube_1"; });
			if (tube != source->tracks.end())
			{
				const auto *q = &floats[tube->values];
				tubeTurn = glm::quat(q[3], q[0], q[1], q[2]);
				swinging = true;
				continue;
			}
		}
		const float end = std::max(source->duration, 1e-4f);
		const float time = step.clip == "down" && step.share ? end
		                   : step.share                      ? step.time * end * .9999f
		                                                     : std::fmod(step.time, end);
		// Armour on the left arm may bring turns of that arm for this clip, which go before
		// those of the body. The Disruptor's keep its fin out of the floor.
		static const std::vector<Track> none;
		const auto *own = &none;
		if (sleeve)
			if (auto found = sleeve->turns.find(step.clip); found != sleeve->turns.end())
				own = &found->second.tracks;
		auto ofArm = [&](const Track &track)
		{
			const auto &bone = names.at(track.name);
			return bone == "upperarm_l" || bone == "forearm_l" || bone == "hand_l";
		};
		auto replaced = [&](const Track &track)
		{
			return std::any_of(
			    own->begin(), own->end(), [&](const Track &o)
			    { return ofArm(o) && o.name == track.name && o.path == track.path; });
		};
		for (int from = 0; from < 2; from++)
			for (const auto &track : from ? *own : source->tracks)
			{
				if (from ? !ofArm(track) : replaced(track))
					continue;
				const float *times = &floats[track.times], *values = &floats[track.values];
				int i = int(std::upper_bound(times, times + track.count, time) - times) - 1;
				i = std::max(0, i);
				const int j = std::min(i + 1, track.count - 1);
				const float span = times[j] - times[i];
				const float k =
				    track.step || span <= 0 ? 0 : std::clamp((time - times[i]) / span, 0.f, 1.f);
				auto &mix = mixes[track.name];
				mix.weight[track.path] += step.weight;
				if (track.path == 1)
				{
					auto read = [&](int n)
					{
						return glm::quat(values[n * 4 + 3], values[n * 4], values[n * 4 + 1],
						                 values[n * 4 + 2]);
					};
					auto turn = glm::slerp(read(i), read(j), k);
					if (glm::dot(turn, mix.turn) < 0)
						turn = -turn;
					mix.turn = mix.turn + turn * step.weight;
				}
				else
				{
					auto read = [&](int n) { return glm::make_vec3(values + n * 3); };
					(track.path ? mix.size : mix.at) += glm::mix(read(i), read(j), k) * step.weight;
				}
			}
	}
	Pose world(model.nodes.size());
	std::vector<glm::mat4> local(model.nodes.size());
	auto settle = [&](size_t from)
	{
		for (size_t i = from; i < model.nodes.size(); i++)
		{
			const int parent = model.nodes[i].parent;
			world[i] = parent < 0 ? local[i] : world[parent] * local[i];
		}
	};
	std::unordered_map<std::string, int> bones;
	for (size_t i = 0; i < model.nodes.size(); i++)
	{
		const auto &node = model.nodes[i];
		bones.emplace(names.at(node.name), int(i));
		auto at = node.at, size = node.size;
		auto turn = node.turn;
		if (auto found = mixes.find(node.name); found != mixes.end())
		{
			const auto &mix = found->second;
			if (mix.weight[0] > 0)
				at = mix.at / mix.weight[0];
			if (mix.weight[1] > 0)
				turn = glm::normalize(mix.turn);
			if (mix.weight[2] > 0)
				size = mix.size / mix.weight[2];
		}
		if (swinging && names.at(node.name) == "tube_1")
			turn = tubeTurn * glm::inverse(node.turn) * turn;
		local[i] = matrix(at, turn, size);
	}
	settle(0);
	// Turn one bone about a point of its own by a rotation given in the model's space.
	auto twist = [&](int bone, glm::quat by)
	{
		const int parent = model.nodes[bone].parent;
		const auto outer = parent < 0 ? glm::mat4(1) : world[parent];
		const glm::vec3 at(world[bone][3]);
		auto turned = glm::mat4_cast(by) * world[bone];
		turned[3] = glm::vec4(at, 1);
		local[bone] = glm::inverse(outer) * turned;
		settle(bone);
	};
	auto has = [&](const char *name)
	{
		auto found = bones.find(name);
		return found == bones.end() ? -1 : found->second;
	};
	if (const int spine = has("spine"); lean != 0 && spine >= 0)
		twist(spine, glm::angleAxis(-lean, glm::vec3(1, 0, 0)));
	auto spot = [&](int i) { return glm::vec3(world[i][3]); };
	// Bend a limb so that its end reaches the goal and keeps its own direction.
	auto bend =
	    [&](int upper, int fore, int hand, glm::vec3 goal, const std::vector<Edge> *edges = nullptr)
	{
		const auto facing = glm::quat_cast(glm::mat3(world[hand]));
		const auto s = spot(upper), e = spot(fore), h = spot(hand);
		const float a = glm::distance(s, e), b = glm::distance(e, h);
		const auto reach = goal - s;
		const float far = glm::length(reach);
		if (far <= 1e-3f)
			return;
		const auto dir = reach / far;
		const float d = std::min(far, (a + b) * .999f), along = (a * a - b * b + d * d) / (2 * d);
		auto out = e - s;
		out -= dir * glm::dot(out, dir);
		if (glm::length(out) <= 1e-3f)
			return;
		const auto elbow =
		    s + dir * along + glm::normalize(out) * std::sqrt(std::max(0.f, a * a - along * along));
		twist(upper, swing(glm::normalize(e - s), glm::normalize(elbow - s)));
		twist(fore, swing(glm::normalize(spot(hand) - spot(fore)),
		                  glm::normalize(s + dir * d - spot(fore))));
		// Turn the arm about the line from shoulder to hand, no further than it takes to bring
		// its hard edges out of the floor, as steady() in models/stage.js. Each is out within
		// `rest` of the angle `top`, where it is highest.
		struct Limit
		{
			double top, rest;
		};
		std::vector<Limit> limits;
		const double floor = -DEEP - s.y;
		for (const auto &edge : edges ? *edges : std::vector<Edge>())
		{
			const auto from =
			    glm::vec3(world[edge.joint ? fore : upper] * glm::vec4(edge.at, 1)) - s;
			const auto side = from - dir * glm::dot(from, dir);
			const double turned = glm::cross(dir, side).y, reach = std::hypot(side.y, turned);
			if (reach > 1e-6)
				limits.push_back(
				    {std::atan2(turned, double(side.y)),
				     std::acos(std::clamp((floor - from.y + side.y) / reach, -1., 1.))});
		}
		auto clear = [&](double turn)
		{
			return std::all_of(limits.begin(), limits.end(), [&](const Limit &l)
			                   { return std::cos(turn - l.top) > std::cos(l.rest) - 1e-6; });
		};
		if (!clear(0))
		{
			// Outwards if that is under 50 degrees: the shortest way can change sides within a
			// clip, and the elbow would jump.
			std::vector<double> turns;
			for (const auto &l : limits)
				for (double a : {l.top - l.rest, l.top + l.rest})
					if (a = std::atan2(std::sin(a), std::cos(a)); clear(a))
						turns.push_back(a);
			std::stable_sort(turns.begin(), turns.end(),
			                 [](double a, double b) { return std::fabs(a) < std::fabs(b); });
			double turn = turns.empty() ? 0 : turns[0];
			for (double a : turns)
				if (a > 0 && a < glm::radians(50.))
				{
					turn = a;
					break;
				}
			twist(upper, glm::angleAxis(float(turn), dir));
		}
		twist(hand, facing * glm::inverse(glm::quat_cast(glm::mat3(world[hand]))));
	};
	const int upper = has("upperarm_l"), fore = has("forearm_l"), hand = has("hand_l"),
	          grip = has("grip_l"), right = has("grip_r");
	if (support && upper >= 0 && fore >= 0 && hand >= 0 && grip >= 0 && right >= 0)
		// Bring the left hand to the weapon, as steady() in models/stage.js.
		bend(upper, fore, hand,
		     glm::vec3(world[right] * glm::vec4(*support, 1)) - spot(grip) + spot(hand), edges);
	if (!under)
		return world;
	// Every foot rests on what lies below it and the hips follow the lower one. A unit that
	// kneels or crawls rises as a whole, and so does one without a person's legs.
	const int hips = has("hips"), chest = has("chest");
	const std::array legs{std::array{has("thigh_l"), has("shin_l"), has("foot_l")},
	                      std::array{has("thigh_r"), has("shin_r"), has("foot_r")}};
	float lift = under(hips < 0 ? glm::vec3(0) : spot(hips));
	if (model.humanoid && legs[0][2] >= 0 && legs[1][2] >= 0)
	{
		// The sole's middle is ahead of the ankle.
		auto sole = [&](int side) { return under(spot(legs[side][2]) + glm::vec3(0, 0, 1.2f)); };
		const std::array rise{sole(0), sole(1)};
		const float step = std::min(rise[0], rise[1]);
		lift = std::max({lift, rise[0], rise[1], chest < 0 ? 0 : under(spot(chest))});
		lift = glm::mix(step, lift, stiff);
		for (int side = 0; side < 2; side++)
			if (const float more = (rise[side] - step) * (1 - stiff); more > 0)
				bend(legs[side][0], legs[side][1], legs[side][2],
				     spot(legs[side][2]) + glm::vec3(0, more, 0));
	}
	for (auto &bone : world)
		bone[3].y += lift;
	return world;
}

// The clips for what the game says this unit is doing. The first that the model has counts.
std::vector<People::Step> People::steps(const OABattleUnit &u, const Model &model, int hands,
                                        double seconds) const
{
	const std::string held = hands == 2 ? "_two_handed" : hands == 1 ? "_one_handed" : "";
	const std::string free = hands == 1 ? "_one_handed" : "";
	const float idle = float(std::fmod(seconds + u.phase, 600.));
	auto first = [&](std::initializer_list<std::string> choice, float time, bool share = false)
	{
		for (const auto &name : choice)
			if (clip(model, name))
				return std::vector<Step>{{name, time, 1, share}};
		return std::vector<Step>{{"idle", idle, 1, false}};
	};
	const float done = u.bodyDone;
	if (u.body != u.nextBody)
	{
		if (u.nextBody == OA_DOWNED || u.nextBody == OA_DEAD)
		{
			// The plain fall starts on its feet, so the fall from the unit's own stance goes
			// before it. Only a death of its own goes before that.
			const std::string fall = u.body == OA_KNEELING ? "fall_kneel"
			                         : u.body == OA_PRONE  ? "fall_prone"
			                         : u.body == OA_FLYING ? "fall_fly"
			                                               : "fall";
			return first({u.nextBody == OA_DEAD ? "die" : fall, fall, "fall", "dead"}, done, true);
		}
		if (u.body == OA_DOWNED)
			return first({"get_up", "rise", "idle"}, done, true);
		if (u.nextBody == OA_THROWING)
			return first({"throw"}, done * .5f, true);
		if (u.body == OA_THROWING && u.nextBody == OA_STANDING && clip(model, "hatch"))
			return first({"hatch"}, done, true);
		if (u.body == OA_THROWING)
			return first({"throw"}, .5f + done * .5f, true);
		auto word = [](int body)
		{
			return body == OA_KNEELING ? "kneel" : body == OA_PRONE ? "prone" : "stand";
		};
		const std::string from = word(u.body), to = word(u.nextBody);
		if (from == "kneel" && to == "prone" && clip(model, "stretch"))
			return first({"stretch"}, done, true);
		if (from == "prone" && to == "kneel" && clip(model, "gather"))
			return first({"gather"}, done, true);
		const auto change = from + "_to_" + to;
		if (clip(model, change))
			return first({change + held, change}, done, true);
		// Straight between standing and prone passes through kneeling.
		if (from != to && from != "kneel" && to != "kneel")
			return done < .5f
			           ? first({from + "_to_kneel" + held, from + "_to_kneel"}, done * 2, true)
			           : first({"kneel_to_" + to + held, "kneel_to_" + to}, done * 2 - 1, true);
	}
	switch (u.nextBody)
	{
		case OA_DEAD:
			return first({"dead", "downed"}, 0);
		case OA_DOWNED:
			if (!clip(model, "downed") && clip(model, "down"))
				return first({"down"}, 1, true);
			return first({"downed", "dead"}, idle);
		case OA_THROWING:
			if (clip(model, "hatch"))
				return first({"hatch"}, 0, true);
			return first({"throw"}, .5f, true);
		case OA_JUMPING:
			if (u.gait == OA_BRAINSUCK && clip(model, "suck"))
				return first({"suck"}, idle);
			return first({"jump_air", "jump", "leap"}, idle);
	}
	const std::string way = u.nextBody == OA_KNEELING ? "_kneel"
	                        : u.nextBody == OA_PRONE  ? "_prone"
	                        : u.nextBody == OA_FLYING ? "_fly"
	                                                  : "";
	std::vector<Step> rest;
	if (u.gait != OA_STILL && u.nextBody != OA_KNEELING)
	{
		if (u.gait == OA_BRAINSUCK)
			rest = first({"suck", "idle"}, idle);
		else if (u.nextBody == OA_PRONE)
			rest = first({"crawl" + held, "crawl", "walk"}, u.stride, true);
		else if (u.nextBody == OA_FLYING)
			rest = first({u.gait == OA_BACKWARD       ? "fly_back"
			              : u.gait == OA_STRAFE       ? "fly_left"
			              : u.gait == OA_STRAFE_RIGHT ? "fly_right"
			                                          : "fly_forward",
			              "fly_forward", "walk", "fly"},
			             idle);
		else if (u.gait == OA_RUN)
			rest = first({"run" + held, "run", "walk" + held, "walk"}, u.stride, true);
		else if (u.gait == OA_STRAFE || u.gait == OA_STRAFE_RIGHT)
		{
			const std::string strafe = u.gait == OA_STRAFE ? "strafe_left" : "strafe_right";
			rest = first({strafe + held, strafe, "walk" + held, "walk"}, u.stride, true);
		}
		else if (u.gait == OA_BACKWARD)
			rest = first({"walk_back" + held, "walk_back", "walk"}, u.stride, true);
		else
			rest = first({"walk" + held, "walk"}, u.stride, true);
	}
	else
		rest = u.nextBody == OA_KNEELING ? first({"kneel" + held, "kneel"}, idle)
		       : u.nextBody == OA_PRONE  ? first({"prone" + held, "prone"}, idle)
		       : u.nextBody == OA_FLYING ? first({"fly" + held, "fly", "idle"}, idle)
		                                 : first({"idle" + held, "idle"}, idle);
	// Classic has five pictures to aim up and down: level within 10 degrees of it, one step to
	// 20 degrees and two beyond, measured in tiles. A model with clips for the steps takes
	// them. Every other one leans from its spine, in pose(). Straight up is a quarter turn,
	// which as a float is a little more than one: its cosine must not turn negative.
	const double rise = std::sin(double(u.aim)) / OA_AIM_RISE;
	const int step =
	    std::clamp(int(std::atan2(rise, std::max(std::cos(double(u.aim)), 0.)) * 18 / M_PI), -2, 2);
	const std::string tilt = step > 0   ? "_up" + std::to_string(step)
	                         : step < 0 ? "_down" + std::to_string(-step)
	                                    : "";
	// Aiming takes the legs along as well, so keep walking units on their feet.
	const bool moving = u.gait != OA_STILL;
	auto armed = [&](const std::string &verb, float time, bool share)
	{
		if (!tilt.empty() && clip(model, verb + tilt))
			return first({verb + tilt}, time, share);
		if (moving && way.empty())
			return first({verb + "_moving" + free, verb + "_moving", verb + free, verb}, time,
			             share);
		return first({verb + way + free, verb + way, verb + free, verb}, time, share);
	};
	if (clip(model, "swing_0"))
	{
		const int direction = (int(std::round(u.facing * 4 / M_PI)) + 8) % 8;
		// The Queenspawn's swings keep the order of her sprites, which starts at south-east.
		// She has the five facings that the game allows her, from east through south to west.
		if (!clip(model, "swing_4"))
			return first({"swing_" + std::to_string((direction + 5) % 8)}, idle);
		auto motion = u.nextHand == OA_FIRING ? first({"fire"}, u.handDone, true) : rest;
		motion.push_back({"swing_" + std::to_string(direction), 0, 1});
		return motion;
	}
	if (u.nextHand == OA_FIRING && clip(model, "bite"))
		return first({"bite"}, u.handDone, true);
	if (u.nextHand == OA_FIRING && u.nextBody == OA_PRONE && clip(model, "spit"))
		return first({"spit"}, u.handDone, true);
	if (u.nextHand == OA_FIRING)
		return clip(model, "fire") ? armed("fire", u.handDone, true) : rest;
	if (!clip(model, "aim"))
		return rest;
	const float raised = u.hand == u.nextHand       ? float(u.hand != OA_AT_EASE)
	                     : u.nextHand == OA_AT_EASE ? 1 - u.handDone
	                                                : u.handDone;
	if (raised <= 0)
		return rest;
	auto up = armed("aim", idle, false);
	for (auto &step : rest)
		step.weight = 1 - raised;
	up[0].weight = raised;
	rest.push_back(up[0]);
	return rest;
}

float People::Model::yaw(float facing) const
{
	if (!clips.count("swing_0"))
		return facing - float(M_PI_2);
	// The egg's swing zero points halfway between +X and -Z. Align it with map north. The
	// Queenspawn's body always lies towards the south.
	return float(clips.count("swing_4") ? M_PI / 4 : M_PI_2);
}

People::Outfit People::outfit(const OABattleUnit &u)
{
	Outfit made{find(u.type, u.look), {}};
	auto &worn = made.worn;
	for (int i = 0; i < 5; i++)
		worn[i] = find(u.armour[i]);
	// A full suit hides whoever is in it, so any person can wear it.
	if (!made.body && std::all_of(worn.begin(), worn.end(), [](auto *m) { return m; }))
		made.body = worn[0];
	return made;
}

// Where a node goes. The bones of a suit are those of whoever wears it, by name.
glm::mat4 People::placed(const Model &model, int node, const Pose &pose, const Model *wearer) const
{
	if (!wearer)
		return pose[node];
	// Cloth hangs from the nearest bone that both have.
	auto rest = glm::mat4(1);
	for (int n = node; n >= 0; n = model.nodes[n].parent)
	{
		for (size_t i = 0; i < wearer->nodes.size(); i++)
			if (wearer->nodes[i].name == model.nodes[n].name)
				return pose[i] * rest;
		rest = matrix(model.nodes[n].at, model.nodes[n].turn, model.nodes[n].size) * rest;
	}
	return rest;
}

bool People::shape(const Model &model, std::vector<float> &vertices, std::vector<uint32_t> &indices)
{
	vertices.resize(size_t(model.vertexCount) * 16);
	indices.resize(model.indexCount);
	file.clear();
	file.seekg(base + model.vertices);
	file.read(reinterpret_cast<char *>(vertices.data()), vertices.size() * 4);
	file.seekg(base + model.indices);
	file.read(reinterpret_cast<char *>(indices.data()), indices.size() * 4);
	// A damaged model has no corners. load() refuses it, and its unit stays a sprite.
	return file && validIndices(indices, model.vertexCount);
}

// As edges() in models/stage.js: the Disruptor's fin and the rim of Marsec's upper arm.
const std::vector<People::Edge> &People::edges(const Model &arm)
{
	auto [found, fresh] = hard.emplace(arm.id, std::vector<Edge>());
	auto &made = found->second;
	if (!fresh)
		return made;
	auto bone = [&](const char *name)
	{
		for (size_t i = 0; i < arm.nodes.size(); i++)
			if (names.at(arm.nodes[i].name) == name)
				return int(i);
		return -1;
	};
	const int upper = bone("upperarm_l"), fore = bone("forearm_l"), hand = bone("hand_l");
	std::vector<float> vertices;
	std::vector<uint32_t> indices;
	if (upper < 0 || fore < 0 || hand < 0 || !shape(arm, vertices, indices))
		return made;
	// Past the elbow is beyond the end of the upper arm, or behind the start of the forearm.
	const auto toElbow = arm.nodes[fore].at, toHand = arm.nodes[hand].at;
	const glm::vec3 along[]{glm::normalize(toElbow), -glm::normalize(toHand)};
	const float end[]{glm::length(toElbow), 0};
	std::vector<bool> seen(arm.vertexCount);
	for (const auto &part : arm.parts)
	{
		if (part.level || part.skin < 0 || part.name != ARMOUR[2])
			continue;
		const auto &skin = arm.skins.at(part.skin);
		for (int i = part.first; i < part.first + part.count; i++)
		{
			const auto index = indices.at(i);
			const float *v = &vertices.at(size_t(index) * 16);
			if (seen[index] || v[12] < .99f || v[8] < 0 || size_t(v[8]) >= skin.joints.size())
				continue;
			seen[index] = true;
			const int joint = skin.joints[size_t(v[8])] == upper  ? 0
			                  : skin.joints[size_t(v[8])] == fore ? 1
			                                                      : -1;
			if (joint < 0)
				continue;
			const glm::vec3 p(glm::make_mat4(&floats[skin.inverse + size_t(v[8]) * 16]) *
			                  glm::vec4(v[0], v[1], v[2], 1));
			if (glm::dot(p, along[joint]) - end[joint] > .6f)
				made.push_back({joint, p});
		}
	}
	return made;
}

void People::corners(const Model &model, const Pose &pose, const char *only, const Model *wearer,
                     const std::function<void(const glm::vec3 &)> &visit, int level)
{
	std::vector<float> vertices;
	std::vector<uint32_t> indices;
	if (!shape(model, vertices, indices))
		return;
	for (const auto &part : model.parts)
	{
		if (part.level != level || (only && part.name != only))
			continue;
		std::vector<glm::mat4> bones;
		if (part.skin < 0)
			bones.push_back(placed(model, part.node, pose, wearer));
		else
		{
			const auto &skin = model.skins.at(part.skin);
			for (size_t i = 0; i < skin.joints.size(); i++)
				bones.push_back(placed(model, skin.joints[i], pose, wearer) *
				                glm::make_mat4(&floats[skin.inverse + i * 16]));
		}
		for (int i = part.first; i < part.first + part.count; i++)
		{
			// Position, normal, texture coordinates, four joints and their weights.
			const float *v = &vertices[size_t(indices.at(i)) * 16];
			const glm::vec4 at(v[0], v[1], v[2], 1);
			glm::vec4 p(0);
			if (part.skin < 0)
				p = bones[0] * at;
			else
				for (int k = 0; k < 4; k++)
					if (v[12 + k] > 0)
						p += bones.at(size_t(v[8 + k])) * at * v[12 + k];
			visit(glm::vec3(p));
		}
	}
}

const People::Box &People::box(const Model &model, const Pose &pose, const char *only, int level)
{
	auto [found, fresh] =
	    boxes.emplace(model.id + ' ' + std::to_string(level) + ' ' + (only ? only : ""), Box());
	auto &[low, high] = found->second;
	if (fresh)
	{
		bool any = false;
		corners(
		    model, pose, only, nullptr,
		    [&](const glm::vec3 &p)
		    {
			    low = any ? glm::min(low, p) : p;
			    high = any ? glm::max(high, p) : p;
			    any = true;
		    },
		    level);
	}
	return found->second;
}

const People::Relief &People::relief(const OABattleUnit &u, const Outfit &outfit)
{
	// It may be getting up.
	const int state = down(u.nextBody) ? u.nextBody : u.body;
	auto key = outfit.body->id + (state == OA_DEAD ? " dead" : " downed");
	for (auto *suit : outfit.worn)
		key += ' ' + (suit ? suit->id : "");
	auto [found, fresh] = reliefs.emplace(key, Relief());
	auto &top = found->second;
	if (!fresh)
		return top;
	auto rest = u;
	rest.body = rest.nextBody = state;
	rest.phase = 0;
	const auto pose = this->pose(*outfit.body, steps(rest, *outfit.body, 0, 0), 0, nullptr);
	Relief peaks(SPAN * SPAN, 0);
	auto add = [&](const Model &model, const char *only, const Model *wearer)
	{
		corners(model, pose, only, wearer,
		        [&](const glm::vec3 &p)
		        {
			        const int x = int(std::floor(p.x)) + SPAN / 2,
			                  z = int(std::floor(p.z)) + SPAN / 2;
			        if (x >= 0 && z >= 0 && x < SPAN && z < SPAN)
				        peaks[z * SPAN + x] = std::max(peaks[z * SPAN + x], p.y);
		        });
	};
	if (outfit.body->humanoid)
		for (int i = 0; i < 5; i++)
			add(outfit.worn[i] ? *outfit.worn[i] : *outfit.body, ARMOUR[i],
			    outfit.worn[i] && outfit.worn[i] != outfit.body ? outfit.body : nullptr);
	else
		add(*outfit.body, nullptr, nullptr);
	// A sole is wider than a texel, so it rests on the highest point near its middle. The
	// average after that turns the body's edge into a slope to step up.
	auto around = [](const Relief &from, auto join)
	{
		constexpr int REACH = 2;
		Relief to(from.size(), 0);
		for (int z = REACH; z < SPAN - REACH; z++)
			for (int x = REACH; x < SPAN - REACH; x++)
			{
				float sum = 0;
				int count = 0;
				for (int j = -REACH; j <= REACH; j++)
					for (int i = -REACH; i <= REACH; i++)
						if (i * i + j * j <= REACH * REACH)
							sum = join(sum, from[(z + j) * SPAN + x + i], ++count);
				to[z * SPAN + x] = sum;
			}
		return to;
	};
	top = around(around(peaks, [](float a, float b, int) { return std::max(a, b); }),
	             [](float a, float b, int n) { return a + (b - a) / n; });
	return top;
}

People::Figure People::preview(const OAPreview &view, glm::vec3 &middle, float &span)
{
	OABattleUnit unit{};
	unit.type = view.type;
	unit.look = view.look;
	std::copy_n(view.armour, 5, unit.armour);
	const auto clothes = outfit(unit);
	auto *body = clothes.body;
	auto ready = [&](Model *model)
	{
		if (!model || !model->size || !load(*model))
			return false;
		model->level = 0;
		return true;
	};
	if (!ready(body))
		return {};
	for (int i = 0; i < 5; i++)
		if (view.armour[i] && (!ready(clothes.worn[i]) || !clothes.worn[i]->humanoid))
			return {};
	struct Held
	{
		Model *model;
		Pose rest;
		int grip;
		const char *part;
	};
	std::vector<Held> held;
	std::optional<glm::vec3> support;
	for (int side = 0; side < 2; side++)
	{
		if (!view.hands[side])
			continue;
		auto *item = find(view.hands[side]);
		if (!ready(item))
			return {};
		auto grip = std::find_if(body->nodes.begin(), body->nodes.end(), [&](const Node &n)
		                         { return names.at(n.name) == (side ? "grip_l" : "grip_r"); });
		if (grip == body->nodes.end())
			return {};
		auto rest = pose(*item, {}, 0, nullptr);
		if (side == 0 && !view.hands[1] && item->hands == 2)
			for (size_t i = 0; i < rest.size(); i++)
				if (names.at(item->nodes[i].name) == "support")
					support = glm::vec3(rest[i][3]);
		const int piece = view.piece[side];
		held.push_back({item, std::move(rest), int(grip - body->nodes.begin()),
		                piece > 0 && piece <= 5 ? ARMOUR[piece - 1] : nullptr});
	}
	const int hands = support ? 2 : view.hands[0] ? 1 : 0;
	auto posed = pose(*body, steps(unit, *body, hands, 0), 0, support ? &*support : nullptr);
	const auto &[low, high] = box(*body, posed, nullptr);
	const auto extent = high - low;
	// The diagonal keeps oblong items inside the frame even when turned end-on.
	span = body->humanoid ? extent.y : glm::length(extent);
	if (!(span > 0))
		return {};
	// Match stand() facing -Y, using the city camera's vertical scale. The agent's
	// right hand is on the viewer's left, like the equipment slots.
	const glm::mat4 place(-1, 0, 0, 0, 0, 0, std::sqrt(1.5f), 0, 0, -1, 0, 0, 0, 0, 0, 1);
	middle = glm::vec3(place * glm::vec4((low + high) * .5f, 1));
	return [this, clothes, body, place, posed = std::move(posed),
	        held = std::move(held)](GLuint shader, const glm::vec4 &)
	{
		if (body->humanoid)
			for (int i = 0; i < 5; i++)
			{
				auto *part = clothes.worn[i] ? clothes.worn[i] : body;
				render(*part, posed, place, 1, ARMOUR[i], part == body ? nullptr : body, shader);
			}
		else
			render(*body, posed, place, 1, nullptr, nullptr, shader);
		for (auto &item : held)
		{
			auto grip = place * posed[item.grip];
			if (item.part)
			{
				const auto &bounds = box(*item.model, item.rest, item.part);
				grip = glm::translate(grip, -.5f * (bounds[0] + bounds[1]));
			}
			render(*item.model, item.rest, grip, 1, item.part, nullptr, shader);
		}
	};
}

People::Figure People::figure(const char *type, const char *action, float time, bool fraction,
                              double scale, const glm::mat4 &place)
{
	auto *model = find(type);
	if (!model || !clip(*model, action) || !load(*model))
		return {};
	model->level = chooseLevel(model->errors, scale, model->level);
	auto posed = pose(*model, {{action, time, 1, fraction}}, 0, nullptr);
	return [this, model, place, posed = std::move(posed)](GLuint city, const glm::vec4 &tint)
	{
		render(*model, posed, place, tint.a, nullptr, nullptr, city, glm::vec3(tint));
		// Rigid craft and their shadows share these programs.
		glUniform1i(glGetUniformLocation(city, "skinned"), 0);
		glUniformMatrix4fv(glGetUniformLocation(city, "local"), 1, false,
		                   glm::value_ptr(glm::mat4(1)));
	};
}

void People::render(Model &model, const Pose &pose, const glm::mat4 &place, float opacity,
                    const char *only, const Model *wearer, GLuint city, glm::vec3 tint)
{
	if (!load(model))
		return;
	const auto uniform = [&](const char *name)
	{ return city ? glGetUniformLocation(city, name) : at(name); };
	const float rise = city ? std::sqrt(2.f / 3) : RISE;
	glUniformMatrix4fv(uniform("place"), 1, false, glm::value_ptr(place));
	const auto upright = glm::mat3(glm::scale(glm::mat4(1), glm::vec3(1, 1, rise)) * place);
	glUniformMatrix3fv(uniform("upright"), 1, false, glm::value_ptr(upright));
	glUniform1i(uniform("textured"), model.size > 0);
	glUniform1i(uniform("bumpy"), model.size > 0);
	for (int i = 0; i < 3; i++)
	{
		glActiveTexture(GL_TEXTURE0 + std::array{BASE, SURFACE, BUMPS}[i]);
		glBindTexture(GL_TEXTURE_2D, model.textures[i]);
	}
	glBindVertexArray(model.mesh);
	int bound = -2;
	for (const auto &part : model.parts)
	{
		if (part.level != model.level || (only && part.name != only))
			continue;
		if (part.skin != bound && part.skin >= 0)
		{
			const auto &skin = model.skins.at(part.skin);
			std::array<float, unitBones * 12> rows{};
			for (size_t i = 0; i < skin.joints.size() && i < size_t(unitBones); i++)
			{
				const auto bone = placed(model, skin.joints[i], pose, wearer) *
				                  glm::make_mat4(&floats[skin.inverse + i * 16]);
				for (int r = 0; r < 3; r++)
					for (int c = 0; c < 4; c++)
						rows[i * 12 + r * 4 + c] = bone[c][r];
			}
			glUniform4fv(uniform("bones"), unitBones * 3, rows.data());
			bound = part.skin;
		}
		glUniform1i(uniform("skinned"), part.skin >= 0);
		const auto local = part.skin >= 0 ? glm::mat4(1) : placed(model, part.node, pose, wearer);
		glUniformMatrix4fv(uniform("local"), 1, false, glm::value_ptr(local));
		const float see = part.opacity * opacity;
		if (solid && see < 1)
			continue;
		glUniform4f(uniform("color"), part.color[0] * tint.r, part.color[1] * tint.g,
		            part.color[2] * tint.b, see);
		if (model.kind == "prop")
			glUniform3fv(uniform("glow"), 1, glm::value_ptr(tint));
		else
			glUniform3fv(uniform("glow"), 1, part.glow);
		glUniform2fv(uniform("metalRough"), 1, part.metalRough);
		glUniform1i(uniform("textured"), part.textured);
		glUniform1i(uniform("bumpy"), part.textured);
		if (!city && see < 1)
		{
			glEnable(GL_BLEND);
			glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ONE,
			                    GL_ONE_MINUS_SRC_ALPHA);
		}
		glDrawElements(GL_TRIANGLES, part.count, GL_UNSIGNED_INT,
		               reinterpret_cast<void *>(size_t(part.first) * 4));
		if (!city)
			glDisable(GL_BLEND);
	}
	glBindVertexArray(0);
}

bool People::item(const char *type, int piece, const glm::mat4 &place, float opacity, bool lying,
                  OABattleUnit *holder, bool show)
{
	auto *model = find(type);
	if (!model || !load(*model))
		return false;
	Pose rest(model->nodes.size());
	for (size_t i = 0; i < rest.size(); i++)
	{
		const auto &node = model->nodes[i];
		const auto local = matrix(node.at, node.turn, node.size);
		rest[i] = node.parent < 0 ? local : rest[node.parent] * local;
		if (holder && holder->nextHand == OA_FIRING && names.at(node.name) == "rotor")
		{
			// The eight barrels advance one step during recovery. The muzzle is on the body.
			const float step =
			    glm::smoothstep(.3f, .95f, holder->handDone) * glm::quarter_pi<float>();
			rest[i] = glm::rotate(rest[i], step, glm::vec3(0, 0, 1));
		}
		if (holder && names.at(node.name) == "muzzle")
		{
			// The same grip, pose and GLB hierarchy that draw the barrel below.
			const auto tip = place * rest[i][3];
			std::copy_n(glm::value_ptr(tip), 3, holder->muzzle);
			holder->hasMuzzle = 1;
		}
	}
	if (!show)
		return true;
	// A piece of a suit of armour is one part of the model of the whole suit.
	const char *only = piece >= 1 && piece <= 5 ? ARMOUR[piece - 1] : nullptr;
	if (only && std::none_of(model->parts.begin(), model->parts.end(),
	                         [&](const Part &p) { return p.name == only; }))
		only = nullptr;
	auto to = place;
	// Things lie on their side: the model's right is up, and its up points to its left.
	if (lying)
		to = glm::rotate(to, float(M_PI_2), glm::vec3(0, 0, 1));
	if (only || lying)
	{
		// A weapon's model starts at its grip and a suit's at its feet, so what lies or is one
		// piece goes by its own shape: its middle is in the hand, or over its place with its
		// lowest point there. That holds in the air too, so a thrown thing lands without a jump.
		const auto &[low, high] = box(*model, rest, only);
		auto middle = (low + high) * .5f;
		if (lying)
			middle.x = low.x;
		to = glm::translate(to, -middle);
	}
	render(*model, rest, to, opacity, only);
	return true;
}

// Match ground/units.js: mirrored salutes, two hops and a four-beat freeze.
std::vector<People::Step> People::finale(double seconds, bool left)
{
	const float t = std::fmod(seconds, 6.);
	if (t < 2)
	{
		const float blend = std::max(0.f, (t - 1.75f) * 4);
		return {{"salute", left ? 2 - t : t, 1 - blend}, {"victory", 0, blend}};
	}
	if (t < 5.5f)
		return {{"victory", std::min(t - 2, 1.5f), 1}};
	const float blend = std::max(0.f, (t - 5.75f) * 4);
	return {{"victory", t - 4, 1 - blend}, {"salute", 0, blend}};
}

bool People::person(OABattleUnit &u, const GroundCamera &camera, double seconds, GroundFx &fx,
                    bool leftWing, bool show)
{
	u.hasMuzzle = 0;
	const auto [body, worn] = outfit(u);
	if (!body || !load(*body))
		return false;
	auto *weapon = find(u.item);
	// Whatever has no model fails the whole unit, so that the game shows it the classic way.
	// The built-in weapons of aliens are part of their bodies.
	if (body->humanoid)
	{
		if (u.item && (!weapon || !load(*weapon)))
			return false;
		for (int i = 0; i < 5; i++)
			if (u.armour[i] && (!worn[i] || !worn[i]->humanoid || !load(*worn[i])))
				return false;
	}
	const int hands = !u.item ? 0 : weapon ? weapon->hands : 1;
	const float opacity = u.cloaked ? VEILED : 1;
	const float yaw = body->yaw(u.facing);
	const float feet[3]{u.position[0], u.position[1], u.position[2] + FLOOR};
	const auto place = stand(feet, yaw);
	const bool raised = u.hand != OA_AT_EASE && u.nextHand != OA_AT_EASE;
	glm::vec3 support;
	const glm::vec3 *left = nullptr;
	if (hands == 2 && weapon && body->humanoid && u.nextBody <= OA_JUMPING && u.body <= OA_JUMPING)
	{
		glm::mat4 rest(1);
		for (const auto &node : weapon->nodes)
			if (names.at(node.name) == "support")
			{
				for (int n = int(&node - weapon->nodes.data()); n >= 0; n = weapon->nodes[n].parent)
				{
					const auto &link = weapon->nodes[n];
					rest = matrix(link.at, link.turn, link.size) * rest;
				}
				support = glm::vec3(rest[3]);
				left = &support;
			}
	}
	Under under;
	if (const float afoot = 1 - share(u, aloft);
	    !lying.empty() && afoot > 0 && u.gait != OA_BRAINSUCK)
		under = [&, afoot](const glm::vec3 &spot)
		{
			const auto at = place * glm::vec4(spot.x, 0, spot.z, 1);
			float top = 0;
			for (const auto &other : lying)
			{
				const float above = other.base - feet[2];
				if (other.unit == &u || above > STAIR)
					continue;
				const auto p = other.inverse * at;
				const float x = p.x + SPAN / 2 - .5f, z = p.z + SPAN / 2 - .5f;
				const int i = int(std::floor(x)), j = int(std::floor(z));
				if (i < 0 || j < 0 || i >= SPAN - 1 || j >= SPAN - 1)
					continue;
				const float *cell = &(*other.relief)[j * SPAN + i];
				const float high =
				    other.share * glm::mix(glm::mix(cell[0], cell[1], x - i),
				                           glm::mix(cell[SPAN], cell[SPAN + 1], x - i), z - j);
				top = std::max(top, high + std::min(1.f, high) * above * RISE);
			}
			return top * afoot;
		};
	// Preview only at rest. The weapon follows the grip, but the off hand dances freely.
	auto motion = steps(u, *body, hands, seconds);
	if (dance && atRest(u))
	{
		if (groupFinale && body->alienFinale && clip(*body, "salute") && clip(*body, "victory"))
		{
			motion = finale(seconds, leftWing);
			left = nullptr;
		}
		else if (danceBattle && clip(*body, "salute") && clip(*body, "victory") &&
		         clip(*body, body->alienFinale ? "power" : "breakbeat"))
		{
			// Match the Battlescape viewer's two six-second turns and joint finish.
			const float t = std::fmod(seconds, 16.);
			const bool together = t >= 12;
			const float local = std::fmod(t, 6.f);
			const float duration = together ? 4.f : 6.f;
			const float weight = together || body->alienFinale == (t >= 6)
			                         ? std::min({1.f, 4 * local, 4 * (duration - local)})
			                         : 0.f;
			motion = {{"salute", 1.5f - .1f * std::sin(12.566371f * t), 1 - weight},
			          {together            ? "victory"
			           : body->alienFinale ? "power"
			                               : "breakbeat",
			           together ? std::min(local, 1.5f) : local, weight}};
			left = nullptr;
		}
		else if (const auto *loop = clip(*body, dance);
		         loop && (!std::strcmp(dance, "swing") || !std::strcmp(dance, "shuffle") ||
		                  !std::strcmp(dance, "robot") || !std::strcmp(dance, "victory") ||
		                  !std::strcmp(dance, "salute") || !std::strcmp(dance, "breakbeat") ||
		                  !std::strcmp(dance, "power")))
		{
			motion = {{dance, float(std::fmod(seconds, loop->duration)), 1, false}};
			left = nullptr;
		}
	}
	const auto pose = this->pose(*body, motion, raised ? std::clamp(u.aim, -.6f, .6f) : 0, left,
	                             under, share(u, low), worn[2] != body ? worn[2] : nullptr,
	                             left ? &edges(worn[2] ? *worn[2] : *body) : nullptr);
	// The chest follows the walking cycle, crouch and the adjustment for uneven footing.
	for (size_t i = 0; i < body->nodes.size(); i++)
		if (names.at(body->nodes[i].name) == "chest")
		{
			const auto at = place * pose[i][3];
			std::copy_n(glm::value_ptr(at), 3, u.drawCenter);
			break;
		}
	const auto hold = [&]
	{
		if (weapon && body->humanoid)
			for (size_t i = 0; i < body->nodes.size(); i++)
				if (names.at(body->nodes[i].name) == "grip_r")
					item(u.item, u.itemPiece, place * pose[i], opacity, false, &u, show);
		if (body->humanoid || !u.item)
			return;
		// A creature shoots from its own body
		const std::string side = u.leftHand ? "muzzle_l" : "muzzle_r";
		for (size_t i = 0; i < body->nodes.size(); i++)
			if (const auto &name = names.at(body->nodes[i].name); name == "muzzle" || name == side)
			{
				const auto tip = place * pose[i][3];
				std::copy_n(glm::value_ptr(tip), 3, u.muzzle);
				u.hasMuzzle = 1;
			}
	};
	const auto paint = [&]
	{
		if (body->humanoid)
			for (int i = 0; i < 5; i++)
			{
				auto *suit = worn[i] ? worn[i] : body;
				render(*suit, pose, place, opacity, ARMOUR[i], suit == body ? nullptr : body);
			}
		else
			render(*body, pose, place, opacity);
		hold();
	};
	if (!show)
		hold();
	else if (opacity < 1)
	{
		// A cloaked unit shows what is behind it, but not its own insides: first where its
		// outside is, then its colour there alone. As the cloaked craft in fleet.cpp.
		glColorMask(GL_FALSE, GL_FALSE, GL_FALSE, GL_FALSE);
		paint();
		glColorMask(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE);
		glDepthFunc(GL_LEQUAL);
		paint();
		glDepthFunc(GL_LESS);
	}
	else
		paint();
	const float radius = u.large ? 20 : u.nextBody >= OA_PRONE && u.nextBody != OA_JUMPING ? 11 : 8;
	if (u.ground >= 0)
		addSprite(fx.sprites, camera,
		          {u.position[0], u.position[1], u.ground + FLOOR + .2f, radius, 0, 0, 0,
		           .6f * opacity, CONTACT_SHADOW, 0, 0});
	return true;
}

bool People::twice(const OABattleFrame &frame)
{
	return std::any_of(frame.units, frame.units + frame.unitCount,
	                   [](const OABattleUnit &u) { return u.lift || u.cloaked; });
}

bool People::impact(const OACloud &hit, const GroundCamera &camera, bool draw)
{
	const auto *part = impactShape(hit.kind);
	if (!part || hit.radius <= 0)
		return false;
	auto found = models.find(hit.kind == OA_DEVASTATOR ? "effects" : "battle-hits");
	if (found == models.end() || found->second.broken)
		return false;
	auto &model = found->second;
	const float radius = impactScale(hit);
	const int level = chooseLevel(model.errors, radius * camera.zoom * std::sqrt(2.));
	if (std::none_of(model.parts.begin(), model.parts.end(), [&](const Part &p)
	                 { return p.level == level && p.name == part && p.count > 0; }))
		return false;
	if (!draw)
		return readModel(model);
	model.level = level;
	const auto place =
	    glm::rotate(stand(hit.position, camera.yaw), -float(camera.pitch), glm::vec3(1, 0, 0));
	auto tint = glm::make_vec3(hit.color);
	float opacity = hit.alpha;
	if (hit.kind == OA_STUN || hit.kind == OA_ENZYME)
	{
		// The palette is in display space. The model shader adds emission in linear
		// space, then encodes it again. Keep the core saturated against a lit floor.
		tint = glm::pow(tint, glm::vec3(2.2f));
		opacity = std::sqrt(opacity);
	}
	render(model, pose(model, {}, 0, nullptr), glm::scale(place, glm::vec3(radius)),
	       opacity * std::min(1.f, (1 - hit.age) * 8), part, nullptr, 0, tint);
	return true;
}

bool People::draw(OABattleFrame &frame, const GroundCamera &camera, Vec2<int> size,
                  const GroundStage &stage, GroundFx &fx, bool later)
{
	if (!prepare())
		return false;
	glUseProgram(program);
	const float a = std::cos(camera.yaw), b = std::sin(camera.yaw), t = std::sin(camera.pitch),
	            c = std::cos(camera.pitch);
	glUniform4f(at("angle"), a, b, t, c);
	glUniform2f(at("scale"), 2 * camera.zoom / size.x, 2 * camera.zoom / size.y);
	glUniform2f(at("pan"), 2 * camera.pan.x / size.x, -2 * camera.pan.y / size.y);
	glUniform3f(at("center"), frame.size[0] * 12.f, frame.size[1] * 12.f, frame.size[2] * 10.f);
	glUniform3f(at("eye"), a * c, b * c, t);
	glUniform3f(at("squash"), 1, 1, RISE);
	// The frame of groundLight() in scene-light.js.
	const auto toSun = glm::normalize(glm::vec3(-.72f, .46f, RISE));
	std::array<float, 3> sky, ground, sun;
	for (int i = 0; i < 3; i++)
	{
		sky[i] = std::pow(stage.room[i] + .05f, 2.2f);
		ground[i] = std::pow(std::max(0.f, stage.room[i] - .05f), 2.2f);
		sun[i] = std::pow(stage.room[i] + stage.key[i] + .05f, 2.2f) - sky[i];
		// Brighter than the room around them, like the drawn sprites, to stand out from the floor.
		sky[i] *= 1.4f;
		sun[i] *= 1.6f;
	}
	glUniform3fv(at("sun"), 1, glm::value_ptr(toSun));
	glUniform3fv(at("sunColor"), 1, sun.data());
	glUniform3fv(at("sky"), 1, sky.data());
	glUniform3fv(at("ground"), 1, ground.data());
	glUniform3fv(at("room"), 1, stage.room);
	glUniform3fv(at("open"), 1, stage.sky);
	glUniform3fv(at("key"), 1, stage.key);
	glUniform3fv(at("fog"), 1, stage.fog);
	glUniform1f(at("haze"), stage.haze);
	glUniform1f(at("front"), 12 * std::sqrt(2.f) *
	                             (frame.size[0] * std::fabs(a) + frame.size[1] * std::fabs(b)));
	glUniform1i(at("ortho"), 1);
	glUniform1i(at("staged"), 1);
	glUniform1i(at("added"), 0);
	glUniform1i(at("lampCount"), 0);
	glUniform1f(at("wet"), 0);
	const int lights = std::min<int>(8, fx.lights.size() / 4);
	glUniform1i(at("nearbyCount"), lights);
	if (lights)
	{
		glUniform1f(at("nearbyRise"), RISE);
		glUniform4fv(at("nearbySource"), lights, fx.lights.data());
		glUniform4fv(at("nearbyColor"), lights, fx.tints.data());
		glUniform3fv(at("nearbyTail"), lights, fx.tails.data());
	}
	// A unit of the library is as long as a texel of the map, which the ground's projection
	// draws sqrt(2) times the zoom long. The props of the map count the same way.
	for (auto &[id, model] : models)
		model.level = chooseLevel(model.errors, camera.zoom * std::sqrt(2.), model.level);
	// Split the cast along the projected screen axis, independent of unit order.
	auto side = [&](const OABattleUnit &u) { return b * u.position[0] - a * u.position[1]; };
	float first = std::numeric_limits<float>::max(), last = -first;
	lying.clear();
	for (int i = 0; i < frame.unitCount; i++)
	{
		const auto &u = frame.units[i];
		const auto wears = outfit(u);
		if (groupFinale && wears.body && wears.body->alienFinale && atRest(u))
		{
			first = std::min(first, side(u));
			last = std::max(last, side(u));
		}
		if (share(u, down) <= 0 || !wears.body)
			continue;
		const float base = u.position[2] + FLOOR, feet[3]{u.position[0], u.position[1], base};
		lying.push_back({&u, &relief(u, wears),
		                 glm::inverse(stand(feet, wears.body->yaw(u.facing))), base,
		                 share(u, down)});
	}
	auto drawUnit = [&](OABattleUnit &u, GroundFx &effects, bool show = true)
	{
		return person(u, camera, frame.seconds, effects,
		              groupFinale && side(u) < (first + last) / 2, show);
	};
	// A cloaked unit hides nothing, so it follows everything solid and what glows or is clear
	// without a depth of its own: the beams of lifts, the halos of lamps, clear panes. Those
	// would else be cut out behind it. The farthest goes first, on a lift or not.
	std::vector<OABattleUnit *> cloaked;
	for (int i = 0; i < frame.unitCount; i++)
		if (frame.units[i].cloaked)
			cloaked.push_back(&frame.units[i]);
	// As project() in the unit's shader.
	auto near = [&](const OABattleUnit *u)
	{ return (a * u->position[0] + b * u->position[1]) * c + u->position[2] * RISE * t; };
	std::stable_sort(cloaked.begin(), cloaked.end(),
	                 [&](auto *one, auto *other) { return near(one) < near(other); });
	glEnable(GL_DEPTH_TEST);
	glDepthMask(GL_TRUE);
	glDisable(GL_BLEND);
	if (later)
	{
		// What is solid goes exactly where its first drawing is, which the depth buffer holds.
		// Drawing a part that is seen through twice would make it denser, so the first call
		// left those out and they are drawn only now.
		GroundFx shadows;
		glDepthFunc(GL_LEQUAL);
		for (int i = 0; i < frame.unitCount; i++)
			if (frame.units[i].lift && !frame.units[i].cloaked)
				drawUnit(frame.units[i], shadows);
		glDepthFunc(GL_LESS);
		// Mark only samples where the cloak passes the solid scene's depth test.
		if (fx.cloakOpacity)
		{
			glClear(GL_STENCIL_BUFFER_BIT);
			glEnable(GL_STENCIL_TEST);
			glStencilFunc(GL_ALWAYS, 1, 1);
			glStencilOp(GL_KEEP, GL_KEEP, GL_REPLACE);
		}
		for (auto *u : cloaked)
			drawUnit(*u, shadows);
		if (fx.cloakOpacity)
		{
			glStencilOp(GL_KEEP, GL_KEEP, GL_KEEP);
			glDisable(GL_STENCIL_TEST);
		}
		return glGetError() == GL_NO_ERROR;
	}
	for (int i = 0; i < frame.unitCount; i++)
		if (auto &u = frame.units[i]; !u.cloaked)
		{
			// What is seen through of a rider, or of what it holds, waits for the second call:
			// the beam would cover it here.
			solid = u.lift;
			u.drawn = drawUnit(u, fx) ? OA_DRAWN_MODEL : OA_NOT_DRAWN;
			solid = false;
		}
	if (!cloaked.empty() && frame.shotCount > 0)
		fx.cloakOpacity = VEILED;
	// A cloaked unit waits for the second call. Here it only leaves its shadow and says whether
	// it has a model.
	for (auto *u : cloaked)
		u->drawn = drawUnit(*u, fx, false) ? OA_DRAWN_MODEL : OA_NOT_DRAWN;
	for (int i = 0; i < frame.itemCount; i++)
	{
		auto &item = frame.items[i];
		// A pod clears its owner in one tile. Only resting items need the floor offset.
		auto at = glm::make_vec3(item.position);
		if (item.release.firer || item.release.tipKnown)
			at = releasedPosition(frame, item.release, at, 24);
		else
			at.z += FLOOR;
		item.drawn =
		    this->item(item.type, item.piece, stand(glm::value_ptr(at), item.facing), 1, true)
		        ? OA_DRAWN_MODEL
		        : OA_NOT_DRAWN;
	}
	// The launcher models have their noses along library Y. Pitch after correcting
	// for the map's shorter vertical axis, including when firing straight up.
	battleShots(frame, camera, fx,
	            [&](const char *type, glm::vec3 head, glm::vec3 way) -> Missile
	            {
		            auto *model = find(type);
		            if (!model || !load(*model))
			            return {};
		            way.z *= RISE;
		            const auto base = stand(glm::value_ptr(head), std::atan2(way.y, way.x));
		            const auto pitch = std::atan2(std::hypot(way.x, way.y), way.z);
		            const auto place = glm::rotate(base, pitch, glm::vec3(1, 0, 0));
		            auto rest = pose(*model, {}, 0, nullptr);
		            return {place, box(*model, rest, nullptr, model->level),
		                    [this, model, place, rest = std::move(rest)]
		                    { render(*model, rest, place, 1); }};
	            });
	// Face the arc and spray towards the viewer. Neither knows where the shot came from.
	glDepthMask(GL_FALSE);
	for (int i = 0; i < frame.cloudCount; i++)
		impact(frame.clouds[i], camera, true);
	glDepthMask(GL_TRUE);
	return glGetError() == GL_NO_ERROR;
}
} // namespace OpenApoc
