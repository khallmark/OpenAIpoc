#include "game/ui/tileview/live3d/battletiles.h"
#include <algorithm>
#include <boost/property_tree/json_parser.hpp>
#include <cstring>
#include <fstream>
#include <iostream>
#include <set>
#include <sstream>
#include <stdexcept>
#include <unordered_map>
#include <unordered_set>

namespace OpenApoc
{
namespace
{
constexpr int CONCRETE_SLAB = 36; // vertices of the first shape in every pack

std::vector<int> numbers(const boost::property_tree::ptree &row)
{
	std::vector<int> values;
	for (const auto &field : row)
		values.push_back(field.second.get_value<int>());
	return values;
}

// The factory lays out the same parts as finished flyers and in separate work bays.
std::unordered_set<int> looseFlyers(const std::vector<uint32_t> &records, Vec3<int> size)
{
	std::unordered_set<int> found;
	std::vector<int> tails;
	for (auto record : records)
	{
		const int n = int(record & 1023) - 768, i = record >> 10;
		if (n >= 189 && n <= 220)
			found.insert(i);
		if (n == 220)
			tails.push_back(i);
	}
	for (int i : tails)
	{
		if (i % size.x + 4 > size.x || i / size.x % size.y + 8 > size.y)
			continue;
		std::array<int, 32> body;
		for (int n = 0; n < 32; n++)
			body[n] = i + n % 4 + n / 4 * size.x;
		if (std::all_of(body.begin(), body.end(), [&](int n) { return found.count(n); }))
			for (int n : body)
				found.erase(n);
	}
	return found;
}

// Which wall and cap slots of a lift shaft carry its field, and the cell each one draws. -1
// hides a slot: another one draws the same surface.
std::unordered_map<int, int> liftSections(const std::unordered_set<int> &fields,
                                          const std::set<int> &fans,
                                          const std::vector<uint8_t> &occupied, Vec3<int> size)
{
	std::unordered_map<int, int> sections;
	const int width = size.x, height = size.y, stride = width * height;
	for (int fan : fans)
	{
		if (fan % width + 1 >= width || fan / width % height + 1 >= height)
			continue;
		bool gap = false;
		for (int i = fan; i < int(occupied.size()); i += stride)
		{
			if (i != fan && fans.count(i))
				break;
			const std::array<int, 4> cells{i, i + 1, i + width, i + width + 1};
			std::vector<int> slots;
			for (int n : {0, 1})
				for (int side : {0, 2})
				{
					if (i % width + side < width)
						slots.push_back(4 * (i + n * width + side) + 1);
					if (i / width % height + side < height)
						slots.push_back(4 * (i + side * width + n) + 2);
				}
			slots.erase(
			    std::remove_if(slots.begin(), slots.end(), [&](int k) { return !fields.count(k); }),
			    slots.end());
			// The pad supplies the cone. Above it one slot draws the cylinder, and a spare one
			// any gap that was bridged.
			if (i != fan)
			{
				std::vector<int> caps;
				for (int n : cells)
					if (fields.count(4 * n + 3))
						caps.push_back(4 * n + 3);
				if (caps.size() < 3 && slots.size() != 8)
				{
					if (gap ||
					    std::any_of(cells.begin(), cells.end(), [&](int n) { return occupied[n]; }))
						break;
					gap = true;
					continue;
				}
				slots.insert(slots.begin(), caps.begin(), caps.end());
				sections[slots.front()] = i;
				slots.erase(slots.begin());
				if (gap && !slots.empty())
				{
					sections[slots.front()] = i - stride;
					slots.erase(slots.begin());
				}
			}
			for (int k : slots)
				sections[k] = -1;
			for (int k : {4 * cells[1] + 1, 4 * cells[3] + 1, 4 * cells[2] + 2, 4 * cells[3] + 2})
				if (fields.count(k))
					sections[k] = -1;
			gap = false;
		}
	}
	return sections;
}

// The blocks of a craft's hull: 1 to 20 in the sets of the recovery sites.
bool hullBlock(const std::string &tag)
{
	return tag.size() > 3 && tag[0] == '5' && tag[1] >= '1' && tag[1] <= '8' && tag[2] == 'F' &&
	       std::stoi(tag.substr(3)) >= 1 && std::stoi(tag.substr(3)) <= 20;
}

// Mirror model.js underStep(): whether a roof one storey up starts beside this full hull
// block, over a part that is not hull.
bool underStep(const std::unordered_set<int> &hulls, int index, Vec3<int> size)
{
	const int x = index % size.x, y = index / size.x % size.y, up = size.x * size.y;
	auto open = [&](int side)
	{ return !hulls.count(index + side) && hulls.count(index + side + up); };
	return (x > 0 && open(-1)) || (x < size.x - 1 && open(1)) || (y > 0 && open(-size.x)) ||
	       (y < size.y - 1 && open(size.x));
}

// Which way a corner rock face climbs in a straight run: an index into the faces, or -1.
int rockRun(const std::unordered_map<int, int> &rocks, int index, Vec3<int> size)
{
	const int x = index % size.x, y = index / size.x % size.y;
	auto at = [&](bool inside, int i)
	{
		auto found = inside ? rocks.find(i) : rocks.end();
		return found == rocks.end() ? 0 : found->second;
	};
	const int west = at(x > 0, index - 1), east = at(x < size.x - 1, index + 1);
	const int north = at(y > 0, index - size.x), south = at(y < size.y - 1, index + size.x);
	if (rocks.at(index) == 108)
		return south != 107 && (south == 102 || west == 108 || east == 108) ? 1 : -1;
	if (east == 105)
		return north == 102 ? 2 : -1;
	return east == 102 || north == 106 || south == 106 ? 0 : -1;
}

std::vector<const boost::property_tree::ptree *> fields(const boost::property_tree::ptree &row)
{
	std::vector<const boost::property_tree::ptree *> found;
	for (const auto &field : row)
		found.push_back(&field.second);
	return found;
}
} // namespace

BattleTiles::BattleTiles(const std::string &pack, const std::string &pictures)
{
	std::ifstream file(pack, std::ios::binary);
	std::array<uint32_t, 5> header{};
	file.read(reinterpret_cast<char *>(header.data()), sizeof(header));
	const auto [magic, floats, width, height, text] = header;
	if (!file || magic != 0x324c4e47 || !floats || floats % 24 || width != 2048 || !height ||
	    height > 8192 || floats > 1u << 28 || text > 1u << 24)
		throw std::runtime_error("Unusable battle tileset " + pack);
	map.vertices.resize(floats);
	map.atlasSize = {int(width), int(height)};
	map.atlas.resize(size_t(width) * height);
	map.coat.resize(floats / 4);
	std::string json(text, '\0');
	file.read(reinterpret_cast<char *>(map.vertices.data()), floats * sizeof(float));
	file.read(reinterpret_cast<char *>(map.coat.data()), map.coat.size() * sizeof(uint16_t));
	file.read(reinterpret_cast<char *>(map.atlas.data()), map.atlas.size() * sizeof(Colour));
	file.read(json.data(), text);
	if (!file)
		throw std::runtime_error("Incomplete battle tileset " + pack);
	std::istringstream stream(json);
	boost::property_tree::ptree data;
	boost::property_tree::read_json(stream, data);
	map.tileset = data.get<std::string>("set");
	// Packs of an older baker end here, and the colours say what their surfaces are made of.
	if (auto surfaces = data.get_child_optional("surfaces");
	    surfaces && file.peek() != std::ifstream::traits_type::eof())
	{
		map.materials.resize(map.atlas.size());
		file.read(reinterpret_cast<char *>(map.materials.data()), map.materials.size());
		map.speckled = numbers(surfaces->get_child("speckled"));
		for (const auto &row : surfaces->get_child("panes"))
		{
			const auto at = numbers(row.second);
			if (at.size() != 4 || std::min({at[0], at[1], at[2], at[3]}) < 0 ||
			    at[0] + at[2] > int(width) || at[1] + at[3] > int(height))
				throw std::runtime_error("Invalid pane in " + pack);
			auto &pane = map.panes.emplace_back(GroundMesh::Pane{at[0], at[1], at[2], at[3], {}});
			pane.paint.resize(size_t(pane.width) * pane.height);
			file.read(reinterpret_cast<char *>(pane.paint.data()),
			          pane.paint.size() * sizeof(Colour));
		}
		if (!file)
			throw std::runtime_error("Incomplete battle tileset " + pack);
	}
	stamp = data.get<std::string>("stamp", "");
	office = map.tileset == "06OFFICE";
	map.finishes = numbers(data.get_child("finishes"));
	map.tops = numbers(data.get_child("tops"));
	if (auto rotor = data.get_child_optional("rotor"); rotor && !rotor->empty())
	{
		map.rotorStart = rotor->get<int>("start");
		map.rotorCount = rotor->get<int>("count");
	}
	const int vertexCount = floats / 8;
	for (const auto &row : data.get_child("meshes"))
	{
		const auto f = fields(row.second);
		auto n = [&](size_t i) { return std::stoi(f.at(i)->data()); };
		// See ground/live.mjs: 1 is the field of a lift, 3 one with a rim, 2 a shape cut out.
		const int kind = n(3);
		shapes.push_back({n(0), n(1), n(2) != 0, kind == 1 || kind == 3, kind == 2, kind == 3, n(4),
		                  n(5), n(6), n(7), n(8), f.size() > 10 ? n(10) : -1,
		                  f.size() > 11 ? n(11) : -1, f.at(9)->data()});
		auto &shape = shapes.back();
		if (shape.start < 0 || shape.count < 0 || shape.start + shape.count > vertexCount)
			throw std::runtime_error("Invalid shape in " + pack);
		// A railing's model is the shape of its wall, and has the simpler levels of a prop. A pack
		// from before lists none, and that railing keeps its full shape.
		if (f.size() <= 12 || f.at(12)->empty())
			continue;
		shape.levels.push_back({shape.start, shape.count});
		for (const auto &level : fields(*f.at(12)))
		{
			const auto g = fields(*level);
			const GroundMesh::Level made{std::stoi(g.at(0)->data()), std::stoi(g.at(1)->data())};
			if (made.start < 0 || made.count < 0 || made.start + made.count > vertexCount)
				throw std::runtime_error("Invalid shape in " + pack);
			shape.levels.push_back(made);
			shape.errors.push_back(g.at(2)->get_value<float>());
		}
	}
	auto known = [&](int shape)
	{
		if (shape < -1 || shape >= int(shapes.size()))
			throw std::runtime_error("Invalid part in " + pack);
		return shape;
	};
	for (const auto &row : data.get_child("parts"))
	{
		std::vector<std::string> f;
		for (const auto &field : row.second)
			f.push_back(field.second.data());
		parts.at(std::stoi(f.at(0))) = {std::stoi(f.at(1)), known(std::stoi(f.at(2))),
		                                f.at(3) == "1", f.at(5)};
	}
	for (const auto &shape : shapes)
		for (int other :
		     {shape.group, shape.loose, shape.underColumn, shape.onPad, shape.square, shape.collar})
			known(other);
	tube = known(data.get<int>("tube"));
	mouth = known(data.get<int>("mouth", tube));
	joined = known(data.get<int>("joined"));
	const auto ways = numbers(data.get_child("faces"));
	for (size_t i = 0; i < faces.size(); i++)
		faces[i] = known(ways.at(i));
	loadProps(data.get_child("props"), pictures);
	// Each shape with levels changes level on its own, as the tiles of one prop do.
	int shared = int(pieces.size());
	for (auto &shape : shapes)
		if (!shape.levels.empty())
			shape.shared = shared++;
}

int BattleTiles::piece(const boost::property_tree::ptree &levels,
                       const boost::property_tree::ptree &moving, int shared)
{
	const int known = int(map.vertices.size() / 8);
	const auto shape =
	    [&](const boost::property_tree::ptree &start, const boost::property_tree::ptree &count)
	{
		const GroundMesh::Level made{start.get_value<int>(), count.get_value<int>()};
		if (made.start < 0 || made.count < 0 || made.start + made.count > known)
			throw std::runtime_error("Invalid prop in " + map.tileset);
		return made;
	};
	Piece made{{}, {}, {}, shared};
	for (const auto &row : levels)
	{
		const auto f = fields(row.second);
		if (!made.levels.empty())
			made.errors.push_back(f.at(2)->get_value<float>());
		made.levels.push_back(shape(*f.at(0), *f.at(1)));
	}
	if (made.levels.empty())
		throw std::runtime_error("A prop without a shape in " + map.tileset);
	for (const auto &row : moving)
	{
		const auto f = fields(row.second);
		const auto &kind = f.at(0)->data();
		if (kind != "screen" && kind != "lamp" && kind != "clear" && kind != "spin")
			throw std::runtime_error("Unknown prop motion " + kind + " in " + map.tileset);
		made.moving.push_back({kind == "screen" ? GroundMesh::Screen
		                       : kind == "lamp" ? GroundMesh::Lamp
		                       : kind == "spin" ? GroundMesh::Spin
		                                        : GroundMesh::Clear,
		                       f.at(3)->get_value<float>(), shape(*f.at(1), *f.at(2))});
		if (kind == "spin")
		{
			// Seven more numbers: see ground/live.mjs.
			auto &turn = made.moving.back().turn;
			for (int i = 0; i < 3; i++)
			{
				turn.pivot[i] = f.at(4 + i)->get_value<float>();
				turn.axis[i] = f.at(7 + i)->get_value<float>();
			}
			turn.rate = f.at(10)->get_value<float>();
		}
	}
	pieces.push_back(std::move(made));
	return int(pieces.size()) - 1;
}

void BattleTiles::loadProps(const boost::property_tree::ptree &props, const std::string &pictures)
{
	using Tree = boost::property_tree::ptree;
	int shared = 0;
	for (const auto &row : props.get_child("whole"))
	{
		Whole whole;
		for (const auto &tile : row.second)
		{
			const auto f = fields(tile.second);
			Whole::Tile made{
			    {f.at(0)->get_value<int>(), f.at(1)->get_value<int>(), f.at(2)->get_value<int>()},
			    f.at(3)->get_value<int>() != 0,
			    {},
			    piece(*f.at(5), *f.at(6), shared)};
			for (const auto &tag : *f.at(4))
				made.tags.insert(tag.second.data());
			whole.tiles.push_back(std::move(made));
		}
		while (whole.anchor < whole.tiles.size() && whole.tiles[whole.anchor].optional)
			whole.anchor++;
		if (whole.anchor == whole.tiles.size())
			throw std::runtime_error("A prop without a fixed tile in " + map.tileset);
		wholes.push_back(std::move(whole));
		shared++;
	}
	const Tree none; // older packs have no stand-ins
	for (auto [name, to] :
	     {std::pair{"single", &singles}, {"fixtures", &fixtures}, {"standIns", &standIns}})
		for (const auto &row : props.get_child(name, none))
		{
			const auto f = fields(row.second);
			(*to)[f.at(0)->data()] = piece(*f.at(1), *f.at(2), shared++);
		}
	if (const auto &old = props.get_child("old"); !old.empty())
	{
		std::cerr << "Live 3D battle: no library model in " << map.tileset << " for";
		for (const auto &tag : old)
			std::cerr << ' ' << tag.second.data();
		std::cerr << '\n';
	}

	std::ifstream file(pictures, std::ios::binary);
	uint32_t text = 0;
	file.read(reinterpret_cast<char *>(&text), sizeof(text));
	if (!file || text > 1u << 24)
		throw std::runtime_error("Unusable prop pictures " + pictures);
	std::string json(text, '\0');
	file.read(json.data(), text);
	std::istringstream stream(json);
	Tree places;
	boost::property_tree::read_json(stream, places);
	map.pictureLayers = props.get<int>("layers");
	map.pictureSide = 512; // half of what arrange() in ground/library.js fills
	for (const auto &row : props.get_child("pictures"))
	{
		const auto f = fields(row.second);
		const auto model = f.at(0)->data();
		// Not a path: some names hold a point.
		const auto found = places.find(model);
		if (found == places.not_found())
			throw std::runtime_error("No picture of prop " + model);
		const auto place = numbers(found->second);
		GroundMesh::Picture picture{f.at(1)->get_value<int>(),
		                            f.at(2)->get_value<int>() / 2,
		                            f.at(3)->get_value<int>() / 2,
		                            place.at(1),
		                            {},
		                            {}};
		if (picture.side * 2 != f.at(4)->get_value<int>() || picture.layer < 0 ||
		    picture.layer >= map.pictureLayers || picture.x < 0 || picture.y < 0 ||
		    picture.x + picture.side > map.pictureSide ||
		    picture.y + picture.side > map.pictureSide)
			throw std::runtime_error("The picture of prop " + model + " does not fit");
		const size_t size = size_t(picture.side) * picture.side * 4;
		file.seekg(std::streamoff(sizeof(text)) + text + place.at(0));
		for (auto *to : {&picture.color, &picture.form})
		{
			to->resize(size);
			file.read(reinterpret_cast<char *>(to->data()), size);
		}
		if (!file)
			throw std::runtime_error("Incomplete prop pictures " + pictures);
		map.pictures.push_back(std::move(picture));
	}
}

// Where two props could claim a tile, the one listed first gets it. What is left of a prop that
// is damaged or only partly discovered comes last, and the place where most of it stands wins.
std::unordered_map<int, int> BattleTiles::props(const std::vector<uint32_t> &records,
                                                Vec3<int> size) const
{
	std::unordered_map<int, int> found;
	std::unordered_map<int, const std::string *> at;
	std::unordered_map<std::string, std::vector<int>> cells;
	for (auto record : records)
	{
		const int i = record >> 10, id = record & 1023;
		if (id >> 8 != OA_FEATURE)
			continue;
		const auto &tag = parts[id].tag;
		at[i] = &tag;
		cells[tag].push_back(i);
		if (auto single = singles.find(tag); single != singles.end())
			found[i] = single->second;
	}
	std::unordered_set<int> taken;
	using Members = std::vector<std::pair<int, int>>;
	// The tiles that stand where this prop has them when its tile "from" is at "start".
	const auto standing =
	    [&](const Whole &whole, const Whole::Tile &from, int start, bool &complete)
	{
		Members members;
		complete = true;
		for (const auto &tile : whole.tiles)
		{
			const auto p =
			    Vec3<int>{start % size.x, start / size.x % size.y, start / (size.x * size.y)} +
			    tile.origin - from.origin;
			const int i = (p.z * size.y + p.y) * size.x + p.x;
			const bool inside =
			    p.x >= 0 && p.y >= 0 && p.z >= 0 && p.x < size.x && p.y < size.y && p.z < size.z;
			const auto there = inside ? at.find(i) : at.end();
			if (there != at.end() && tile.tags.count(*there->second) && !taken.count(i))
				members.push_back({i, tile.piece});
			else if (!tile.optional)
				complete = false;
		}
		return members;
	};
	const auto claim = [&](const Members &members)
	{
		for (auto [i, piece] : members)
		{
			taken.insert(i);
			found[i] = piece;
		}
	};
	bool complete;
	for (const auto &whole : wholes)
	{
		const auto &anchor = whole.tiles[whole.anchor];
		for (const auto &tag : anchor.tags)
			if (const auto starts = cells.find(tag); starts != cells.end())
				for (int start : starts->second)
					if (const auto members = standing(whole, anchor, start, complete); complete)
						claim(members);
	}

	struct Rest
	{
		const Whole *whole;
		const Whole::Tile *from;
		int start;
		size_t count;
	};
	std::vector<Rest> rests;
	for (const auto &whole : wholes)
		for (const auto &tile : whole.tiles)
			for (const auto &tag : tile.tags)
				if (const auto starts = cells.find(tag); starts != cells.end())
					for (int start : starts->second)
						if (!found.count(start))
							rests.push_back({&whole, &tile, start,
							                 standing(whole, tile, start, complete).size()});
	std::stable_sort(rests.begin(), rests.end(),
	                 [](const Rest &a, const Rest &b) { return a.count > b.count; });
	for (const auto &rest : rests)
		if (!found.count(rest.start))
			claim(standing(*rest.whole, *rest.from, rest.start, complete));
	return found;
}

BattleTiles::Made BattleTiles::made(int kind, int number) const
{
	constexpr int WIDTH = 64, HEIGHT = 80, BLOCK = 8;
	const auto &part = parts.at(kind * 256 + number);
	const Vec2<int> corner{part.sprite % 32 * WIDTH, part.sprite / 32 * HEIGHT};
	Made found;
	if (part.shape < 0 || corner.y + HEIGHT > map.atlasSize.y)
		return found;
	std::array<int, 256> count{};
	// The picture is 48 by 64. Swatches for other surfaces share its cell.
	for (int top = 16; top < HEIGHT; top += BLOCK)
		for (int left = 8; left < WIDTH - 8; left += BLOCK)
		{
			Vec3<float> sum{0, 0, 0};
			int painted = 0;
			for (int n = 0; n < BLOCK * BLOCK; n++)
			{
				const size_t i = size_t(corner.y + top + n / BLOCK) * map.atlasSize.x + corner.x +
				                 left + n % BLOCK;
				// The clear texels of a pane are marked as glass too.
				if (i < map.materials.size())
					count[map.materials[i]]++;
				if (const auto &texel = map.atlas[i]; texel.a > 128)
				{
					sum += Vec3<float>{texel.r, texel.g, texel.b} / 255.f;
					painted++;
				}
			}
			if (painted > BLOCK * BLOCK / 4)
				found.paints.push_back(sum / float(painted));
		}
	const auto most = std::max_element(count.begin() + 1, count.end());
	found.material = *most ? int(most - count.begin()) : 0;
	return found;
}

bool BattleTiles::plain(int sprite) const
{
	return office && (sprite == 15 || sprite == 35 || sprite == 36 || sprite == 47 || sprite == 48);
}

void BattleTiles::place(const OABattleFrame &frame)
{
	const Vec3<int> size{frame.size[0], frame.size[1], frame.size[2]};
	const int plane = size.x * size.y;
	std::vector<uint32_t> records;
	records.reserve(frame.partCount);
	std::set<int> fans, rims;
	std::unordered_set<int> columns, fields;
	walls.clear();
	std::unordered_map<int, int> pads, rocks;
	std::unordered_set<int> hulls;
	std::vector<uint8_t> occupied(size_t(plane) * size.z);
	for (int n = 0; n < frame.partCount; n++)
	{
		const auto &p = frame.parts[n];
		const int id = p.kind * 256 + p.number;
		const auto &part = parts.at(id);
		if (part.shape < 0 || p.x >= size.x || p.y >= size.y || p.z >= size.z)
			continue;
		const int i = (p.z * size.y + p.y) * size.x + p.x;
		const auto &shape = shapes[part.shape];
		const auto &tag = part.tag;
		occupied[i] = 1;
		if (p.kind == OA_LEFT_WALL || p.kind == OA_RIGHT_WALL)
			walls.insert(i * 4 + p.kind);
		if (tag == "06F31" || tag == "06F32")
			columns.insert(i);
		if (tag[2] == 'G' && shape.onPad >= 0)
			pads[i] = shape.onPad;
		if (shape.effect == "lift")
			fans.insert(i);
		if (hullBlock(tag))
			hulls.insert(i);
		if (faces[0] >= 0 && (tag == "51F102" || tag == "51F105" || tag == "51F106" ||
		                      tag == "51F108" || tag == "52F107"))
			rocks[i] = std::stoi(tag.substr(3));
		if (shape.rim)
			rims.insert(i);
		if (shape.field)
			fields.insert(i * 4 + p.kind);
		records.push_back(uint32_t(i) * 1024 + id);
	}
	std::sort(records.begin(), records.end());
	const bool factory = parts[768 + 220].tag == "25F220";
	const auto loose = factory ? looseFlyers(records, size) : std::unordered_set<int>{};
	const auto sections =
	    tube >= 0 ? liftSections(fields, fans, occupied, size) : std::unordered_map<int, int>{};

	const auto drawnProps = props(records, size);

	// Runs of one shape, in the order a floor first meets their group.
	struct Run
	{
		int shape;
		bool slab;
		int piece, fixture;
		std::vector<std::array<uint16_t, 4>> cells;
	};
	std::vector<std::vector<std::vector<Run>>> floors(size.z);
	std::vector<std::unordered_map<int, size_t>> groups(size.z);
	for (auto record : records)
	{
		const int i = record >> 10, id = record & 1023, kind = id >> 8;
		const auto &part = parts[id];
		std::array<int, 4> cell{i % size.x, i / size.x % size.y, i / plane,
		                        part.sprite * 8 + part.cutout * 4 + kind};
		int shape = part.shape;
		if (shapes[shape].loose >= 0 && loose.count(i))
			shape = shapes[shape].loose;
		if (part.tag == "01G128" && columns.count(i) && shapes[part.shape].underColumn >= 0)
			shape = shapes[part.shape].underColumn;
		if (kind == OA_FEATURE && !columns.count(i))
			if (auto pad = pads.find(i); pad != pads.end())
				shape = pad->second;
		if (kind == OA_FEATURE)
			if (auto rock = rocks.find(i);
			    rock != rocks.end() && (rock->second == 106 || rock->second == 108))
				if (int way = rockRun(rocks, i, size); way >= 0 && faces[way] >= 0)
					shape = faces[way];
		if (kind == OA_FEATURE && shapes[part.shape].square >= 0 && underStep(hulls, i, size))
			shape = shapes[part.shape].square;
		if (auto section = sections.find(i * 4 + kind); section != sections.end())
		{
			const int at = section->second;
			const bool rim =
			    at >= 0 && (rims.count(at) || rims.count(at + 1) || rims.count(at + size.x));
			shape = at < 0 ? joined : rim ? mouth : tube;
			if (section->second >= 0)
				cell = {section->second % size.x, section->second / size.x % size.y,
				        section->second / plane, cell[3]};
		}
		const auto &drawn = shapes[shape];
		if (drawn.field || drawn.cut)
			cell[3] |= 4;
		if (drawn.texture >= 0)
			cell[3] = drawn.texture * 8 + kind;
		const bool slab = plain(cell[3] >> 3);
		const auto prop = kind == OA_FEATURE ? drawnProps.find(i) : drawnProps.end();
		const auto standIn = standIns.find(part.tag);
		const int piece = standIn != standIns.end()  ? standIn->second
		                  : prop != drawnProps.end() ? prop->second
		                                             : -1;
		const auto hung = kind == OA_LEFT_WALL || kind == OA_RIGHT_WALL ? fixtures.find(part.tag)
		                                                                : fixtures.end();
		const int fixture = hung == fixtures.end() ? -1 : hung->second;
		auto &floor = floors[cell[2]];
		auto [group, fresh] =
		    groups[cell[2]].emplace(drawn.group >= 0 ? drawn.group : shape, floor.size());
		if (fresh)
			floor.emplace_back();
		auto &runs = floor[group->second];
		if (runs.empty() || runs.back().shape != shape || runs.back().slab != slab ||
		    runs.back().piece != piece || runs.back().fixture != fixture)
			runs.push_back({shape, slab, piece, fixture, {}});
		runs.back().cells.push_back(
		    {uint16_t(cell[0]), uint16_t(cell[1]), uint16_t(cell[2]), uint16_t(cell[3])});
	}
	map.size = size;
	map.instances.clear();
	map.batches.clear();
	map.moving.clear();
	for (int z = 0; z < size.z; z++)
		for (const auto &runs : floors[z])
			for (const auto &run : runs)
			{
				const auto &shape = shapes[run.shape];
				map.batches.push_back(
				    {run.slab ? 0 : shape.start, run.slab ? CONCRETE_SLAB : shape.count,
				     int(run.cells.size()), z, map.instances.size() * sizeof(map.instances[0]),
				     shape.glass, shape.effect});
				const auto fit = [&](const auto &piece)
				{
					auto &batch = map.batches.back();
					batch.start = piece.levels[0].start;
					batch.count = piece.levels[0].count;
					if (!piece.errors.empty())
					{
						batch.levels = piece.levels;
						batch.errors = piece.errors;
					}
					batch.shared = piece.shared;
				};
				// A railing stands at one of its model's levels, like a prop. Falling, it keeps
				// the full shape.
				if (!run.slab && !shape.levels.empty())
					fit(shape);
				if (run.piece >= 0)
				{
					const auto &piece = pieces[run.piece];
					fit(piece);
					auto &batch = map.batches.back();
					for (const auto &[motion, alpha, part, turn] : piece.moving)
						map.moving.push_back({motion,
						                      alpha,
						                      {part.start, part.count, batch.copies, z,
						                       batch.offset, false, batch.effect},
						                      turn});
					// The prop has nothing in this tile. A count of 0 would draw its sprite.
					if (!batch.count)
						batch.copies = 0;
				}
				if (run.fixture >= 0)
				{
					map.batches.push_back({0, 0, int(run.cells.size()), z,
					                       map.instances.size() * sizeof(map.instances[0])});
					fit(pieces[run.fixture]);
				}
				// The rim of a lift is solid. The light in it is drawn later, with the glass.
				if (shape.collar >= 0)
				{
					const auto &collar = shapes[shape.collar];
					map.batches.push_back({collar.start, collar.count, int(run.cells.size()), z,
					                       map.instances.size() * sizeof(map.instances[0]), false,
					                       collar.effect});
				}
				map.instances.insert(map.instances.end(), run.cells.begin(), run.cells.end());
			}
	map.revision = frame.revision;
}

void BattleTiles::move(const OABattleFrame &frame)
{
	map.loose.clear();
	for (int i = 0; i < frame.movingCount; i++)
	{
		const auto &moving = frame.moving[i];
		if (moving.kind < 0 || moving.kind > 3 || moving.number < 0 || moving.number > 255)
			continue;
		const auto &part = parts[moving.kind * 256 + moving.number];
		if (part.shape < 0 || !shapes[part.shape].count)
			continue;
		const auto &shape = shapes[part.shape];
		std::array<float, 4> cell{moving.position[0] / 24, moving.position[1] / 24,
		                          moving.position[2] / 20,
		                          float((shape.texture >= 0 ? shape.texture : part.sprite) * 8 +
		                                part.cutout * 4 + moving.kind)};
		// A door slides behind the wall beside it. A sliver stays in sight, as in the original's
		// last frame. Without a wall on either side it would stand in the open, so it goes away.
		if (moving.open > 0 && moving.kind != OA_GROUND)
		{
			const int axis = moving.kind == OA_LEFT_WALL ? 1 : 0;
			const auto wall = [&](int step)
			{
				Vec3<int> at{int(cell[0]), int(cell[1]), int(cell[2])};
				at[axis] += step;
				return at[axis] >= 0 && at[axis] < map.size[axis] &&
				       walls.count(((at.z * map.size.y + at.y) * map.size.x + at.x) * 4 +
				                   moving.kind);
			};
			if (const int way = wall(-1) ? -1 : wall(1) ? 1 : 0)
				cell[axis] += .92f * moving.open * way;
			else if (moving.open > .5f)
				continue;
		}
		const auto standIn = standIns.find(part.tag);
		const auto drawn = standIn == standIns.end() ? GroundMesh::Level{shape.start, shape.count}
		                                             : pieces[standIn->second].levels[0];
		map.loose.push_back({cell, drawn.start, drawn.count});
		if (moving.kind == OA_LEFT_WALL || moving.kind == OA_RIGHT_WALL)
		{
			const auto hung = fixtures.find(part.tag);
			if (hung != fixtures.end())
			{
				const auto &fixture = pieces[hung->second].levels.front();
				map.loose.push_back({cell, fixture.start, fixture.count});
			}
		}
		if (shape.collar >= 0)
			map.loose.push_back({cell, shapes[shape.collar].start, shapes[shape.collar].count});
	}
}
} // namespace OpenApoc
