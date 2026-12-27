#include "game/ui/tileview/live3d/debris.h"
#include "game/ui/tileview/explorergl.h"
#include "game/ui/tileview/groundfx.h"
#include "game/ui/tileview/live3d/battletiles.h"
#include "unitshaders.h"
#include <algorithm>
#include <boost/property_tree/json_parser.hpp>
#include <cmath>
#include <fstream>
#include <glm/gtc/type_ptr.hpp>
#include <iostream>
#include <sstream>

namespace OpenApoc
{
namespace
{
constexpr float RISE = 1.633f, GRAVITY = 420, PI = 3.14159265f;
constexpr size_t MOST = 2000;
constexpr int STUFF = 11; // the texture unit that people use too, and bind before each draw
constexpr int VERTEX = 9, INSTANCE = 19;

// What the materials of ../materials/index.js break into.
enum Material
{
	Chrome = 3,
	Steel = 4,
	Wood = 5,
	Fabric = 6,
	Leather = 7,
	Glaze = 9,
	Glass = 10,
	Stone = 11,
	Gold = 13,
	Leaf = 14,
	Marble = 15,
	Foliage = 16,
	Crystal = 20,
	Flesh = 21,
	Fungus = 22,
	Crosswood = 23,
	Tissue = 24,
	Chitin = 25,
	Bone = 26
};
enum class Way
{
	Rubble,
	Boards,
	Sheets,
	Shards,
	Cloth,
	Leaves,
	Torn,
	Shell,
	Fittings
};

Way way(int material, int kind, bool alien)
{
	switch (material)
	{
		case Wood:
		case Crosswood:
			return Way::Boards;
		case Chrome:
		case Steel:
		case Gold:
			return Way::Sheets;
		case Glass:
			return Way::Shards;
		case Fabric:
		case Leather:
			return Way::Cloth;
		case Leaf:
		case Foliage:
			return kind == OA_GROUND ? Way::Rubble : Way::Leaves;
		case Tissue:
		case Flesh:
		case Fungus:
			return Way::Torn;
		case Chitin:
		case Bone:
		case Crystal:
			return Way::Shell;
		case Stone:
		case Marble:
		case Glaze:
			return Way::Rubble;
	}
	return kind != OA_FEATURE ? Way::Rubble : alien ? Way::Torn : Way::Fittings;
}

// The pieces of ground/debris.js: stretched models whose faces keep the paint of what broke.
const std::string vertexShader = std::string("#version 300 es\n") + sceneProject + R"glsl(
layout(location=0) in vec3 corner;
layout(location=1) in vec3 side;
layout(location=2) in vec3 skin;
layout(location=3) in vec3 middle;
layout(location=4) in vec3 ax;
layout(location=5) in vec3 ay;
layout(location=6) in vec3 az;
layout(location=7) in vec4 paint;
layout(location=8) in vec3 finish;
out vec3 n, color, world;
out vec2 uv;
out float bare, glow, dim, height;
flat out float shine;
void main() {
	vec3 p=ax*corner.x+ay*corner.y+az*corner.z;
	p=middle+p/vec3(1.,1.,1.633);
	n=normalize(ax*side.x/dot(ax,ax)+ay*side.y/dot(ay,ay)+az*side.z/dot(az,az));
	color=paint.rgb;
	glow=paint.a;
	uv=skin.xy;
	bare=finish.y>0. ? 0. : skin.z;
	dim=finish.x;
	shine=finish.z;
	world=p;
	height=(p.z-floor(middle.z/20.)*20.-2.)*1.633;
	gl_Position=project(p);
})glsl";
const std::string fragmentShader =
    std::string("#version 300 es\nprecision highp float;\n") + sceneNearby + R"glsl(
in vec3 n, color, world;
in vec2 uv;
in float bare, glow, dim, height;
flat in float shine;
uniform vec4 angle;
uniform vec3 center, room, key, fog;
uniform float haze, front;
uniform sampler2D stuff;
out vec4 result;
void main() {
	vec4 grain=texture(stuff,uv);
	vec3 rgb=mix(color*(.84+.32*grain.a),grain.rgb*dim,bare), paint=rgb;
	vec3 face=normalize(n), sun=normalize(vec3(-.72,.46,1.633));
	rgb*=room+key*max(0.,dot(face,sun))+.08*face.z;
	if (shine>0.) {
		vec3 eye=vec3(angle.xy*angle.w,angle.z), ray=reflect(-eye,face);
		rgb=rgb*.9+shine*(.35*pow(max(0.,dot(face,normalize(sun+eye))),24.)+.16*smoothstep(.2,.95,ray.z))*(1.-.6*bare);
	}
	rgb*=mix(.55,1.,smoothstep(-.5,4.,height));
	rgb+=nearbyLight(world,face)*(.16+.84*paint);
	rgb=mix(rgb,vec3(1.,.6,.25)+color*.5,glow);
	float far=max(0.,front-1.41421356*dot(world.xy-center.xy,angle.xy));
	result=vec4(mix(rgb,fog,min(.75,1.-exp(-far*haze))),1.);
})glsl";
} // namespace

Debris::Debris(const std::string &pack)
{
	std::ifstream file(pack, std::ios::binary);
	uint32_t length = 0;
	file.read(reinterpret_cast<char *>(&length), 4);
	if (!file || length > 1u << 20)
	{
		std::cerr << "Live 3D battle: no broken pieces in " << pack << '\n';
		return;
	}
	std::string text(length, '\0');
	file.read(text.data(), length);
	std::istringstream stream(text);
	boost::property_tree::ptree data;
	boost::property_tree::read_json(stream, data);
	const int count = data.get<int>("vertices");
	side = data.get<int>("size");
	if (count <= 0 || count > 1 << 20 || side <= 0 || side > 4096)
		throw std::runtime_error("Unusable broken pieces " + pack);
	vertices.resize(size_t(count) * VERTEX);
	picture.resize(size_t(side) * side * 4);
	file.read(reinterpret_cast<char *>(vertices.data()), vertices.size() * sizeof(float));
	file.read(reinterpret_cast<char *>(picture.data()), picture.size());
	if (!file)
		throw std::runtime_error("Incomplete broken pieces " + pack);
	for (const auto &[name, place] : data.get_child("shapes"))
	{
		const Shape shape{place.front().second.get_value<int>(),
		                  place.back().second.get_value<int>()};
		if (shape.first < 0 || shape.count <= 0 || shape.first + shape.count > count)
			throw std::runtime_error("Invalid piece in " + pack);
		shapes[name] = shape;
	}
}

float Debris::random(float from, float to)
{
	return from + (to - from) * float(rng() % 65536) / 65536;
}

int Debris::tile(const glm::vec3 &at) const
{
	const int x = int(std::floor(at.x / 24)), y = int(std::floor(at.y / 24)),
	          z = int(std::floor(at.z / 20));
	return (std::clamp(z, 0, size.z - 1) * size.y + std::clamp(y, 0, size.y - 1)) * size.x +
	       std::clamp(x, 0, size.x - 1);
}

// Where the floors and walls are now. Whatever lost its floor falls on.
void Debris::look(const OABattleFrame &frame)
{
	revision = frame.revision;
	floors.clear();
	walls.clear();
	for (int i = 0; i < frame.partCount; i++)
	{
		const auto &p = frame.parts[i];
		const int at = (p.z * size.y + p.y) * size.x + p.x;
		if (p.kind == OA_GROUND)
			floors.insert(at);
		else if (p.kind != OA_FEATURE)
			walls.insert(at * 4 + p.kind);
	}
	for (auto &piece : pieces)
		if (piece.landed && piece.floor >= 0 && !floors.count(piece.floor))
		{
			piece.landed = false;
			piece.push = {random(-10, 10), random(-10, 10), 0};
		}
}

void Debris::shatter(const OABreak &broken, const BattleTiles &tiles, int alien, float share)
{
	auto [look, fresh] = looks.try_emplace(broken.kind * 256 + broken.number);
	if (fresh)
	{
		auto made = tiles.made(broken.kind, broken.number);
		look->second = {made.material, std::move(made.paints)};
	}
	const auto &paints = look->second.paints;
	const Way how = way(look->second.material, broken.kind, alien);
	const glm::vec3 whole = broken.kind == OA_GROUND       ? glm::vec3{24, 24, 2}
	                        : broken.kind == OA_LEFT_WALL  ? glm::vec3{3, 24, 20}
	                        : broken.kind == OA_RIGHT_WALL ? glm::vec3{24, 3, 20}
	                                                       : glm::vec3{24, 24, 16};
	const glm::vec3 corner = glm::make_vec3(broken.position), middle = corner + whole / 2.f;
	const bool living =
	    how == Way::Leaves || how == Way::Torn || how == Way::Shell || how == Way::Cloth;
	const float thrown = how == Way::Rubble                         ? .2f
	                     : how == Way::Shards || how == Way::Leaves ? .6f
	                                                                : .4f;

	auto add = [&](const char *kind, int versions, glm::vec3 size, bool handful = false)
	{
		const auto shape =
		    shapes.find(std::string(kind) + "_" + std::to_string(int(random(0, versions - .01f))));
		if (shape == shapes.end())
			return;
		Piece p{};
		p.shape = &shape->second;
		p.half = size / 2.f;
		p.handful = handful;
		p.through = living;
		p.spread = handful ? .3f : 1;
		for (int i = 0; i < 3; i++)
			p.at[i] = corner[i] + whole[i] * random(.12f, .88f);
		glm::vec3 paint(.36f, .34f, .31f);
		const glm::vec3 dust(.47f, .44f, .40f), pane(.72f, .86f, .88f);
		if (!paints.empty())
		{
			const auto &from = paints[rng() % paints.size()];
			paint = {from.x, from.y, from.z};
		}
		if (how == Way::Shards)
			paint = glm::mix(paint, pane, .5f);
		if (handful && !living)
			paint = dust;
		p.paint =
		    glm::mix(paint, dust, random(.08f, .3f) * (living ? .15f : 1)) * random(.72f, 1.02f);
		p.shade = .75f + .15f * (random() + random());
		p.shine = how == Way::Shards ? 1 : how == Way::Torn ? .5f : how == Way::Sheets ? .4f : 0;
		// Only light pieces fly far. A slab gives way where it is.
		const bool clear = p.half.x * p.half.y * p.half.z < 45 && random() < thrown;
		if (broken.blasted)
		{
			auto away = p.at - glm::make_vec3(broken.blast);
			away.z *= RISE;
			away /= std::max(1.f, glm::length(away));
			const float speed = clear                      ? random(40, 135)
			                    : broken.kind == OA_GROUND ? random(4, 18)
			                                               : random(18, 48);
			const float stray = clear ? 45 : 14;
			p.push = {away.x * speed + stray * random(-.5f, .5f),
			          away.y * speed + stray * random(-.5f, .5f), clear ? random(30, 95) : 0};
			p.hot = .7f;
		}
		else
		{
			const auto away = (p.at - middle) * random(.8f, 2.8f);
			p.push = {away.x + random(-15, 15), away.y + random(-15, 15), random(8, 46)};
		}
		p.turn = glm::angleAxis(random(0, 2 * PI), glm::vec3(0, 0, 1));
		// It comes to lie on its broadest side. Chunks rest on whatever corner finds a gap.
		const int thin = p.half.z <= std::min(p.half.x, p.half.y) ? 2 : p.half.y < p.half.x ? 1 : 0;
		const float tilt = !handful && (how == Way::Rubble || how == Way::Shell) ? .5f : .12f;
		p.rest = glm::angleAxis(random(0, 2 * PI), glm::vec3(0, 0, 1)) *
		         glm::angleAxis(random(-tilt, tilt), glm::vec3(1, 0, 0)) *
		         glm::angleAxis(random(-tilt, tilt), glm::vec3(0, 1, 0));
		if (thin == 1)
			p.rest = p.rest * glm::angleAxis(PI / 2, glm::vec3(1, 0, 0));
		else if (thin == 0)
			p.rest = p.rest * glm::angleAxis(PI / 2, glm::vec3(0, 1, 0));
		const float speed = handful ? 0 : broken.blasted ? 9 : 4;
		p.spin = {random(-speed, speed), random(-speed, speed), random(-speed, speed)};
		pieces.push_back(p);
	};
	auto chunk = [&](const char *kind, float most)
	{
		// Most of the mass ends up as small stones. Few large ones survive.
		const float s = 2.8f + (most - 2.8f) * std::pow(random(), 1.6f);
		add(kind, 4, {s, s * random(.6f, 1), s * random(.5f, .9f)});
	};
	auto handful = [&](const char *kind, float radius)
	{
		const float r = 2 * radius * random(.7f, 1.3f);
		add(kind, 2, {r, r * random(.6f, 1), random(2.2f, 4.2f)}, true);
	};

	const bool floor = broken.kind == OA_GROUND;
	const float want = 6 * share;
	const int count = int(want) + (random() < want - std::floor(want));
	for (int i = 0; i < count; i++)
	{
		const bool last = i == count - 1 && count > 1;
		switch (how)
		{
			case Way::Rubble:
				if (last)
					handful(floor ? "grit" : "crumb", 7);
				else
					chunk(floor ? "block" : "plaster", 9);
				break;
			case Way::Boards:
				if (last)
					handful("sliver", 6);
				else
					add("board", 4,
					    broken.kind == OA_FEATURE
					        ? glm::vec3{random(6, 17), random(1.8f, 4.4f), .9f}
					        : glm::vec3{random(7, 19), random(4, 7.6f), .9f});
				break;
			case Way::Sheets:
				if (broken.kind == OA_FEATURE && i % 3 == 1)
					add("tube", 3, {random(6, 14), 1.8f, 1.8f});
				else if (random() < (floor ? .3f : .5f))
					add("strip", 2, {random(7, 19), .9f, .9f});
				else
					add("strip", 2,
					    floor ? glm::vec3{random(8, 16), random(5, 10), .5f}
					          : glm::vec3{random(5, 12), random(3, 7), .5f});
				break;
			case Way::Shards:
				add("shard", 2, {random(4, 12), random(3, 9), .3f});
				break;
			case Way::Cloth:
				add("cloth", 2, {random(5, 12), random(4, 9), 1.4f});
				break;
			case Way::Leaves:
				if (i % 2)
					handful("sliver", 6);
				else
					add("cloth", 2, {random(2.5f, 6), random(2, 4.5f), 1});
				break;
			case Way::Torn:
				add("cloth", 2, {random(6, 13), random(5, 10), random(2.6f, 4.2f)});
				break;
			case Way::Shell:
				if (last)
					handful("crumb", 6);
				else
					chunk("plaster", 9);
				break;
			case Way::Fittings:
				add("strip", 2, {random(3, 11), random(2, 5.5f), random(.5f, 1.3f)});
				break;
		}
	}
}

void Debris::step(Piece &p, float time)
{
	p.hot = std::max(0.f, p.hot - time);
	if (p.landed)
	{
		p.settled = std::min(1.f, p.settled + time * 8);
		p.spread = std::min(1.f, p.spread + time * 2.5f);
		return;
	}
	p.push.z -= GRAVITY * time;
	auto to = p.at + p.push * time;
	// A wall that still stands stops it. Its plane is the low edge of its tile.
	for (int axis : {0, 1})
	{
		const int from = int(std::floor(p.at[axis] / 24)), next = int(std::floor(to[axis] / 24));
		const int kind = axis ? OA_RIGHT_WALL : OA_LEFT_WALL;
		auto edge = p.at;
		edge[axis] = std::max(from, next) * 24 + 1.f;
		const float end = (axis ? size.y : size.x) * 24.f;
		if (to[axis] < 1 || to[axis] > end - 1 ||
		    (from != next && walls.count(tile(edge) * 4 + kind)))
		{
			to[axis] = p.at[axis];
			p.push[axis] *= -.2f;
		}
	}
	p.turn =
	    glm::normalize(p.turn + glm::quat(0, p.spin.x, p.spin.y, p.spin.z) * p.turn * (.5f * time));
	const float thin = std::min({p.half.x, p.half.y, p.half.z});
	const float lift = (p.handful ? .1f : thin * .85f) / RISE;
	// The highest floor between the two places. The bottom of the map always holds.
	int under = -1;
	float top = 0;
	for (int z = std::min(size.z - 1, int(p.at.z / 20)); z >= 0 && z * 20 + 20 > to.z; z--)
	{
		const int at = tile({to.x, to.y, z * 20.f});
		if (floors.count(at) && z * 20 + 2 <= p.at.z + 1)
		{
			under = at;
			top = z * 20.f + 2;
			break;
		}
	}
	p.at = to;
	if (p.push.z > 0 || to.z > top + lift)
		return;
	p.at.z = top + lift;
	if (!p.bounced && !p.handful && p.push.z < -90)
	{
		p.bounced = true;
		p.push *= glm::vec3(.45f, .45f, -.2f);
		p.spin *= .5f;
		return;
	}
	p.landed = true;
	p.floor = under;
	p.settled = 0;
}

void Debris::update(const OABattleFrame &frame, const BattleTiles &tiles)
{
	if (shapes.empty())
		return;
	const Vec3<int> now{frame.size[0], frame.size[1], frame.size[2]};
	if (frame.seconds < seconds || now != size)
	{
		// Another battle, or an older save.
		pieces.clear();
		seen = 0;
		seconds = frame.seconds;
		size = now;
		revision = frame.revision + 1;
	}
	if (revision != frame.revision)
		look(frame);
	int fresh = 0;
	for (int i = 0; i < frame.breakCount; i++)
		fresh += frame.breaks[i].id > seen;
	// A large collapse breaks into fewer pieces a part, or none would last.
	const auto flying =
	    std::count_if(pieces.begin(), pieces.end(), [](const Piece &p) { return !p.landed; });
	const float share = std::clamp((float(MOST) * .7f - flying) / (6.f * std::max(1, fresh)),
	                               1 / 6.f, flying > 600 ? .5f : 1.f);
	const int number = std::atoi(frame.tileset);
	for (int i = 0; i < frame.breakCount; i++)
		if (const auto &broken = frame.breaks[i]; broken.id > seen)
		{
			seen = broken.id;
			if (broken.kind >= 0 && broken.kind < 4 && broken.number >= 0 && broken.number < 256)
				shatter(broken, tiles, number >= 39 && number < 49, share);
		}
	if (pieces.size() > MOST)
		pieces.erase(pieces.begin(), pieces.end() - MOST);
	// In fast forward the rest of a long gap is lost, and they land a little later.
	float left = float(std::min(2., frame.seconds - seconds));
	seconds = frame.seconds;
	for (; left > 0; left -= 1 / 60.f)
		for (auto &piece : pieces)
			step(piece, std::min(left, 1 / 60.f));
}

GLint Debris::at(const char *name)
{
	auto [place, fresh] = places.try_emplace(name, -1);
	if (fresh)
		place->second = glGetUniformLocation(program, name);
	return place->second;
}

bool Debris::prepare()
{
	if (program)
		return true;
	program = ExplorerGL::link(vertexShader.c_str(), fragmentShader.c_str());
	if (!program)
	{
		shapes.clear();
		return false;
	}
	GLuint buffers[2];
	glGenVertexArrays(1, &mesh);
	glGenBuffers(2, buffers);
	instances = buffers[1];
	glBindVertexArray(mesh);
	glBindBuffer(GL_ARRAY_BUFFER, buffers[0]);
	glBufferData(GL_ARRAY_BUFFER, vertices.size() * sizeof(float), vertices.data(), GL_STATIC_DRAW);
	for (int i = 0; i < 3; i++)
	{
		glEnableVertexAttribArray(i);
		glVertexAttribPointer(i, 3, GL_FLOAT, false, VERTEX * sizeof(float),
		                      reinterpret_cast<void *>(i * 3 * sizeof(float)));
	}
	for (int i = 3; i < 9; i++)
	{
		glEnableVertexAttribArray(i);
		glVertexAttribDivisor(i, 1);
	}
	glGenTextures(1, &texture);
	glActiveTexture(GL_TEXTURE0 + STUFF);
	glBindTexture(GL_TEXTURE_2D, texture);
	glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, side, side, 0, GL_RGBA, GL_UNSIGNED_BYTE,
	             picture.data());
	glGenerateMipmap(GL_TEXTURE_2D);
	glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR);
	vertices = {};
	picture = {};
	return true;
}

void Debris::draw(const OABattleFrame &frame, const GroundCamera &camera, Vec2<int> view,
                  const GroundStage &stage, const GroundFx &fx)
{
	std::map<const Shape *, std::vector<float>> shown;
	for (const auto &p : pieces)
	{
		if (p.at.z >= camera.level * 20 || (camera.solo && p.at.z < (camera.level - 1) * 20))
			continue;
		auto &to = shown[p.shape];
		const auto turn = p.landed ? glm::slerp(p.turn, p.rest, p.settled) : p.turn;
		to.insert(to.end(), glm::value_ptr(p.at), glm::value_ptr(p.at) + 3);
		for (int i = 0; i < 3; i++)
		{
			glm::vec3 axis(0);
			axis[i] = p.half[i] * p.spread;
			axis = turn * axis;
			to.insert(to.end(), glm::value_ptr(axis), glm::value_ptr(axis) + 3);
		}
		to.insert(to.end(), {p.paint.x, p.paint.y, p.paint.z, p.hot * .43f, p.shade,
		                     float(p.through), p.shine});
	}
	if (shown.empty() || !prepare())
		return;
	glUseProgram(program);
	const float a = std::cos(camera.yaw), b = std::sin(camera.yaw), t = std::sin(camera.pitch),
	            c = std::cos(camera.pitch);
	glUniform4f(at("angle"), a, b, t, c);
	glUniform2f(at("scale"), 2 * camera.zoom / view.x, 2 * camera.zoom / view.y);
	glUniform2f(at("pan"), 2 * camera.pan.x / view.x, -2 * camera.pan.y / view.y);
	glUniform3f(at("center"), size.x * 12.f, size.y * 12.f, size.z * 10.f);
	glUniform3fv(at("room"), 1, stage.room);
	glUniform3fv(at("key"), 1, stage.key);
	glUniform3fv(at("fog"), 1, stage.fog);
	glUniform1f(at("haze"), stage.haze);
	glUniform1f(at("front"), 12 * std::sqrt(2.f) * (size.x * std::fabs(a) + size.y * std::fabs(b)));
	const int lights = std::min<int>(8, fx.lights.size() / 4);
	glUniform1i(at("nearbyCount"), lights);
	glUniform1f(at("nearbyRise"), RISE);
	if (lights)
	{
		glUniform4fv(at("nearbySource"), lights, fx.lights.data());
		glUniform4fv(at("nearbyColor"), lights, fx.tints.data());
		glUniform3fv(at("nearbyTail"), lights, fx.tails.data());
	}
	glActiveTexture(GL_TEXTURE0 + STUFF);
	glBindTexture(GL_TEXTURE_2D, texture);
	glUniform1i(at("stuff"), STUFF);
	glEnable(GL_DEPTH_TEST);
	glDepthMask(GL_TRUE);
	glDisable(GL_BLEND);
	glDisable(GL_CULL_FACE);
	glBindVertexArray(mesh);
	glBindBuffer(GL_ARRAY_BUFFER, instances);
	for (const auto &[shape, rows] : shown)
	{
		glBufferData(GL_ARRAY_BUFFER, rows.size() * sizeof(float), rows.data(), GL_STREAM_DRAW);
		int from = 0;
		for (int i = 3; i < 9; i++)
		{
			const int wide = i == 7 ? 4 : 3;
			glVertexAttribPointer(i, wide, GL_FLOAT, false, INSTANCE * sizeof(float),
			                      reinterpret_cast<void *>(from * sizeof(float)));
			from += wide;
		}
		glDrawArraysInstanced(GL_TRIANGLES, shape->first, shape->count,
		                      GLsizei(rows.size() / INSTANCE));
	}
}
} // namespace OpenApoc
