#include "game/ui/tileview/live3d/battletiles.h"
#include <algorithm>
#include <boost/property_tree/json_parser.hpp>
#include <cstring>
#include <fstream>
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
} // namespace

BattleTiles::BattleTiles(const std::string &pack)
{
	std::ifstream file(pack, std::ios::binary);
	std::array<uint32_t, 5> header{};
	file.read(reinterpret_cast<char *>(header.data()), sizeof(header));
	const auto [magic, floats, width, height, text] = header;
	if (!file || magic != 0x4c444e47 || !floats || floats % 24 || width != 2048 || !height ||
	    height > 8192 || floats > 1u << 28 || text > 1u << 24)
		throw std::runtime_error("Unusable battle tileset " + pack);
	map.vertices.resize(floats);
	map.atlasSize = {int(width), int(height)};
	map.atlas.resize(size_t(width) * height);
	std::string json(text, '\0');
	file.read(reinterpret_cast<char *>(map.vertices.data()), floats * sizeof(float));
	file.read(reinterpret_cast<char *>(map.atlas.data()), map.atlas.size() * sizeof(Colour));
	file.read(json.data(), text);
	if (!file)
		throw std::runtime_error("Incomplete battle tileset " + pack);
	std::istringstream stream(json);
	boost::property_tree::ptree data;
	boost::property_tree::read_json(stream, data);
	map.tileset = data.get<std::string>("set");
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
		std::vector<std::string> f;
		for (const auto &field : row.second)
			f.push_back(field.second.data());
		auto n = [&](int i) { return std::stoi(f.at(i)); };
		shapes.push_back({n(0), n(1), n(2) != 0, n(3) != 0, n(4), n(5), n(6), n(7), n(8), f.at(9)});
		const auto &shape = shapes.back();
		if (shape.start < 0 || shape.count < 0 || shape.start + shape.count > vertexCount)
			throw std::runtime_error("Invalid shape in " + pack);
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
		for (int other : {shape.group, shape.loose, shape.underColumn, shape.onPad})
			known(other);
	tube = known(data.get<int>("tube"));
	joined = known(data.get<int>("joined"));
	const auto ways = numbers(data.get_child("faces"));
	for (size_t i = 0; i < faces.size(); i++)
		faces[i] = known(ways.at(i));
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
	std::set<int> fans;
	std::unordered_set<int> columns, fields;
	walls.clear();
	std::unordered_map<int, int> pads, rocks;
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
		if (tag == "01G131")
			fans.insert(i);
		if (faces[0] >= 0 && (tag == "51F102" || tag == "51F105" || tag == "51F106" ||
		                      tag == "51F108" || tag == "52F107"))
			rocks[i] = std::stoi(tag.substr(3));
		if (shape.field || tag == "15F60" || tag == "15F61" || tag == "15F62" || tag == "15F64")
			fields.insert(i * 4 + p.kind);
		records.push_back(uint32_t(i) * 1024 + id);
	}
	std::sort(records.begin(), records.end());
	const bool factory = parts[768 + 220].tag == "25F220";
	const auto loose = factory ? looseFlyers(records, size) : std::unordered_set<int>{};
	const auto sections =
	    tube >= 0 ? liftSections(fields, fans, occupied, size) : std::unordered_map<int, int>{};

	// Runs of one shape, in the order a floor first meets their group.
	struct Run
	{
		int shape;
		bool slab;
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
		if (auto section = sections.find(i * 4 + kind); section != sections.end())
		{
			shape = section->second < 0 ? joined : tube;
			if (section->second >= 0)
				cell = {section->second % size.x, section->second / size.x % size.y,
				        section->second / plane, cell[3]};
		}
		const auto &drawn = shapes[shape];
		if (drawn.field)
			cell[3] |= 4;
		if (drawn.texture >= 0)
			cell[3] = drawn.texture * 8 + kind;
		const bool slab = plain(cell[3] >> 3);
		auto &floor = floors[cell[2]];
		auto [group, fresh] =
		    groups[cell[2]].emplace(drawn.group >= 0 ? drawn.group : shape, floor.size());
		if (fresh)
			floor.emplace_back();
		auto &runs = floor[group->second];
		if (runs.empty() || runs.back().shape != shape || runs.back().slab != slab)
			runs.push_back({shape, slab, {}});
		runs.back().cells.push_back(
		    {uint16_t(cell[0]), uint16_t(cell[1]), uint16_t(cell[2]), uint16_t(cell[3])});
	}
	map.size = size;
	map.instances.clear();
	map.batches.clear();
	for (int z = 0; z < size.z; z++)
		for (const auto &runs : floors[z])
			for (const auto &run : runs)
			{
				const auto &shape = shapes[run.shape];
				map.batches.push_back(
				    {run.slab ? 0 : shape.start, run.slab ? CONCRETE_SLAB : shape.count,
				     int(run.cells.size()), z, map.instances.size() * sizeof(map.instances[0]),
				     shape.glass, shape.effect});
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
		map.loose.push_back({cell, shape.start, shape.count});
	}
}
} // namespace OpenApoc
