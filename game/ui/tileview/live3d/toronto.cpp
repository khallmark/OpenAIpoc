#include "game/ui/tileview/live3d/toronto.h"
#include "dependencies/miniz/miniz.h"
#include <algorithm>
#include <cmath>
#include <cstring>
#include <fstream>
#include <iterator>
#include <memory>
#include <stdexcept>

namespace OpenApoc
{
namespace
{
constexpr int CITY = 100, TILE = 32;
// Outside and inside walls, a broken top, a roof and rubble. The file has the other kinds.
enum Kind : uint8_t
{
	Wall,
	Torn,
	Broken,
	Roof,
	Rubble
};

int floorDiv(int a, int b) { return (a >= 0 ? a : a - b + 1) / b; }

// The same number for the same place in every game.
float chance(int a, int b, int c = 0)
{
	uint32_t n = uint32_t(a) * 1597334673u ^ uint32_t(b) * 3812015801u ^ uint32_t(c) * 2798796415u;
	n = (n ^ n >> 15) * 2246822519u;
	n = (n ^ n >> 13) * 3266489917u;
	return float((n ^ n >> 16) & 0xffffff) / 0xffffff;
}

float drift(float px, float py)
{
	const int x = int(std::floor(px)), y = int(std::floor(py));
	float u = px - x, v = py - y;
	u *= u * (3 - 2 * u);
	v *= v * (3 - 2 * v);
	return (chance(x, y) * (1 - u) + chance(x + 1, y) * u) * (1 - v) +
	       (chance(x, y + 1) * (1 - u) + chance(x + 1, y + 1) * u) * v;
}

int16_t quarter(float v) { return int16_t(std::lround(std::clamp(v * 4, -32767.f, 32767.f))); }

// How far a place is from the nearest tile that Mega-Primus has built on.
class Room
{
	const std::vector<uint8_t> &open;

  public:
	static constexpr int REACH = 12;
	explicit Room(const std::vector<uint8_t> &open) : open(open) {}
	float operator()(float x, float y) const
	{
		const int tx = int(std::floor(x / TILE)), ty = int(std::floor(y / TILE));
		float best = REACH * TILE;
		for (int j = std::max(0, ty - REACH); j <= std::min(CITY - 1, ty + REACH); j++)
			for (int i = std::max(0, tx - REACH); i <= std::min(CITY - 1, tx + REACH); i++)
				if (!open[j * CITY + i])
					best = std::min(best,
					                std::hypot(std::max({i * TILE - x, x - (i + 1) * TILE, 0.f}),
					                           std::max({j * TILE - y, y - (j + 1) * TILE, 0.f})));
		return best;
	}
};
} // namespace

std::vector<uint8_t> Toronto::openLand(const std::vector<int> &layout)
{
	// Parts 175 to 177 are the slum's shafts and the ground under its catwalks. They are city and
	// carry no ruins, but some bare land can only be reached across them.
	const auto passable = [&](int i) { return layout[i] >= 169 && layout[i] <= 177; };
	std::vector<uint8_t> open(CITY * CITY);
	std::vector<int> next;
	const auto visit = [&](int x, int y)
	{
		const int i = y * CITY + x;
		if (x < 0 || y < 0 || x >= CITY || y >= CITY || open[i] || !passable(i))
			return;
		open[i] = 1;
		next.push_back(i);
	};
	for (int i = 0; i < CITY; i++)
		for (int end : {0, CITY - 1})
		{
			visit(i, end);
			visit(end, i);
		}
	while (!next.empty())
	{
		const int i = next.back(), x = i % CITY, y = i / CITY;
		next.pop_back();
		visit(x - 1, y);
		visit(x + 1, y);
		visit(x, y - 1);
		visit(x, y + 1);
	}
	for (size_t i = 0; i < open.size(); i++)
		if (layout[i] > 174)
			open[i] = 0;
	return open;
}

Toronto::Chunk *Toronto::Level::at(int x, int y)
{
	x -= first;
	y -= first;
	return x < 0 || y < 0 || x >= count || y >= count ? nullptr : &chunks[y * count + x];
}

// Leave out what Mega-Primus was built over. What stands next to it stays low, so that it never
// hides the city: from the classic angle a ruin covers 1.41 times its height behind it.
void Toronto::cut(const std::vector<uint8_t> &open)
{
	const Room room{open};
	for (auto &level : levels)
		for (int i = 0; i < int(level.chunks.size()); i++)
		{
			auto &chunk = level.chunks[i];
			const int left = (level.first + i % level.count) * CHUNK * level.cell,
			          top = (level.first + i / level.count) * CHUNK * level.cell,
			          size = CHUNK * level.cell, reach = Room::REACH * TILE;
			if (chunk.rubble.empty() || left > CITY * TILE + reach || left + size < -reach ||
			    top > CITY * TILE + reach || top + size < -reach)
				continue;
			for (int y = 0; y < CHUNK; y++)
				for (int x = 0; x < CHUNK; x++)
				{
					const float px = left + (x + .5f) * level.cell,
					            py = top + (y + .5f) * level.cell, far = room(px, py);
					if (far >= reach)
						continue;
					const int column = y * CHUNK + x;
					const float most =
					    far < 10 ? 0
					             : 5 + (far - 10) / 1.45f * (.55f + .45f * drift(px / 34, py / 34));
					for (int z = std::max(0, int(std::ceil(most / level.cell))); z < chunk.height;
					     z++)
					{
						auto &state = chunk.state[z * CHUNK * CHUNK + column];
						state = std::min<uint8_t>(state, 1);
					}
					chunk.rubble[column] = std::min(chunk.rubble[column],
					                                uint8_t(std::min(255.f, far < 10 ? 0 : far)));
				}
		}
}

// The surfaces of a group of chunks.
void Toronto::build(const Level &level, int left, int top, Block &block) const
{
	auto &out = block.vertices;
	std::array<std::vector<Vertex>, 4> walls;
	constexpr int N = CHUNK * GROUP, W = N + 3; // one more cell before and two after
	int height = 0;
	std::array<const Chunk *, (GROUP + 2) * (GROUP + 2)> near{};
	for (int j = 0; j < GROUP + 2; j++)
		for (int i = 0; i < GROUP + 2; i++)
			if (const auto *chunk = near[j * (GROUP + 2) + i] = level.at(left + i - 1, top + j - 1))
				if (i <= GROUP && j <= GROUP)
					height = std::max(height, chunk->height);
	const auto chunkAt = [&](int x, int y)
	{ return near[(floorDiv(y, CHUNK) + 1) * (GROUP + 2) + floorDiv(x, CHUNK) + 1]; };
	const auto columnAt = [](int x, int y)
	{ return (y & (CHUNK - 1)) * CHUNK + (x & (CHUNK - 1)); };
	const int x0 = left * CHUNK, y0 = top * CHUNK;
	const float size = float(level.cell);

	// One layer of air below and above.
	std::vector<uint8_t> cells(size_t(W) * W * (height + 2));
	const auto cell = [&](int x, int y, int z) -> uint8_t &
	{ return cells[(size_t(z + 1) * W + y + 1) * W + x + 1]; };
	for (int y = -1; y < N + 2; y++)
		for (int x = -1; x < N + 2; x++)
			if (const auto *chunk = chunkAt(x, y))
				for (int z = 0; z < std::min(height, chunk->height); z++)
					cell(x, y, z) = chunk->state[z * CHUNK * CHUNK + columnAt(x, y)];

	const auto corner = [&](int x, int y, int z)
	{
		std::array<float, 3> p{float(x), float(y), float(z)};
		int full = 0, stands = 0;
		for (int i = 0; i < 8; i++)
			if (const int state = cell(x - (i & 1), y - (i >> 1 & 1), z - (i >> 2)))
			{
				full++;
				stands += state == 2;
			}
		const auto *chunk = chunkAt(x, y);
		if (chunk && z <= chunk->height && !chunk->corners.empty())
			if (int code = chunk->corners[z * CHUNK * CHUNK + columnAt(x, y)])
			{
				code--;
				for (float &v : p)
				{
					v += (code % 6 - 2.5f) * .3f;
					code /= 6;
				}
			}
		// What broke has no straight edges.
		if (stands < full)
		{
			const float rough = full < 8 ? .24f : .84f;
			p[0] += (chance(x + x0, y + y0, z) - .5f) * rough;
			p[1] += (chance(y + y0, z, x + x0 + 7) - .5f) * rough;
			p[2] += (chance(z, x + x0, y + y0 + 13) - .5f) * 1.1f;
		}
		return std::array<int16_t, 3>{quarter((p[0] + x0) * size - MIDDLE),
		                              quarter((p[1] + y0) * size - MIDDLE),
		                              quarter(std::max(0.f, p[2]) * size)};
	};

	constexpr int ways[5][3] = {{1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}};
	constexpr int ends[4][2] = {{0, 0}, {1, 0}, {1, 1}, {0, 1}};
	for (int z = 0; z < height; z++)
		for (int y = 0; y < N; y++)
			for (int x = 0; x < N; x++)
			{
				if (cell(x, y, z) != 2)
					continue;
				for (int side = 0; side < 5; side++)
				{
					const auto &way = ways[side];
					auto &to = side < 4 ? walls[side] : out;
					const int X = x + way[0], Y = y + way[1], Z = z + way[2];
					const int beyond = cell(X, Y, Z);
					if (beyond == 2)
						continue;
					const bool up = way[2];
					const int axis = up       ? 2
					                 : way[0] ? 0
					                          : 1,
					          u = (axis + 1) % 3, v = (axis + 2) % 3;
					for (const auto &end : ends)
					{
						int c[3] = {x, y, z}, e[3]{}, f[3]{};
						c[axis] += way[axis] > 0;
						c[u] += end[0];
						c[v] += end[1];
						e[u] = end[0] * 2 - 1;
						f[v] = end[1] * 2 - 1;
						const auto solid = [&](int i, int j, int k)
						{ return k >= 0 && k < height && cell(i, j, k) == 2; };
						const int a = solid(X + e[0], Y + e[1], Z + e[2]),
						          b = solid(X + f[0], Y + f[1], Z + f[2]),
						          d = solid(X + e[0] + f[0], Y + e[1] + f[1], Z + e[2] + f[2]);
						const auto p = corner(c[0], c[1], c[2]);
						to.push_back({p[0], p[1], p[2],
						              uint8_t(a && b ? 0 : 255 - (a + b + d) * 85),
						              beyond ? (up ? Broken : Torn) : (up ? Roof : Wall), 0, 0});
					}
				}
			}

	const auto rubble = [&](int x, int y)
	{
		const auto *chunk = chunkAt(x, y);
		return chunk && !chunk->rubble.empty()
		           ? chunk->rubble[columnAt(x, y)] / 8.f * (.62f + .76f * chance(x + x0, y + y0, 3))
		           : 0.f;
	};
	std::vector<float> heaps((N + 1) * (N + 1));
	for (int y = 0; y <= N; y++)
		for (int x = 0; x <= N; x++)
			heaps[y * (N + 1) + x] = rubble(x, y);
	for (int y = 0; y < N; y++)
		for (int x = 0; x < N; x++)
		{
			std::array<Vertex, 4> corners;
			float most = 0;
			for (int i = 0; i < 4; i++)
			{
				const int X = x + ends[i][0], Y = y + ends[i][1];
				const float h = heaps[Y * (N + 1) + X];
				most = std::max(most, h);
				const float loose = h > .3f ? .6f * size : 0;
				corners[i] = {
				    quarter((X + x0) * size + loose * (chance(X + x0, Y + y0, 5) - .5f) - MIDDLE),
				    quarter((Y + y0) * size + loose * (chance(X + x0, Y + y0, 6) - .5f) - MIDDLE),
				    quarter(h),
				    255,
				    Rubble,
				    0,
				    0};
			}
			if (most > size * .06f)
				out.insert(out.end(), corners.begin(), corners.end());
		}
	for (int i = 0; i < 4; i++)
	{
		block.walls[i] = int(out.size());
		out.insert(out.end(), walls[i].begin(), walls[i].end());
	}
	block.walls[4] = int(out.size());
}

Toronto::Toronto(const std::string &file, const std::vector<uint8_t> &open)
{
	std::ifstream input(file, std::ios::binary);
	const std::string packed{std::istreambuf_iterator<char>(input), {}};
	size_t size = 0, at = 0;
	std::unique_ptr<void, decltype(&mz_free)> data{
	    tinfl_decompress_mem_to_heap(packed.data(), packed.size(), &size,
	                                 TINFL_FLAG_PARSE_ZLIB_HEADER),
	    &mz_free};
	const auto check = [&](bool good)
	{
		if (!good)
			throw std::runtime_error("Cannot read " + file);
	};
	const auto read = [&](void *to, size_t bytes)
	{
		check(data && bytes <= size - at);
		std::memcpy(to, static_cast<const char *>(data.get()) + at, bytes);
		at += bytes;
	};
	char magic[4];
	read(magic, 4);
	read(&side, 4);
	read(&half, 4);
	check(!std::memcmp(magic, "TOR2", 4) && side > 0 && side <= 8192 && half > 0 && half <= 8192);
	std::vector<Chunk *> order;
	for (auto &level : levels)
	{
		int32_t count;
		read(&level.cell, 4);
		read(&count, 4);
		check(level.cell > 0 && level.cell <= 64);
		level.first = floorDiv(floorDiv(MIDDLE - half, level.cell * CHUNK), GROUP) * GROUP;
		level.count = (floorDiv(floorDiv(MIDDLE + half, level.cell * CHUNK), GROUP) + 1) * GROUP -
		              level.first;
		level.chunks.resize(size_t(level.count) * level.count);
		for (int i = 0; i < count; i++)
		{
			int16_t x, y;
			uint16_t height;
			read(&x, 2);
			read(&y, 2);
			read(&height, 2);
			auto *chunk = level.at(x, y);
			check(chunk && height < 400);
			chunk->height = height;
			order.push_back(chunk);
		}
	}
	const size_t texels = size_t(side) * side;
	std::vector<uint8_t> plane(texels);
	map.resize(texels * 3);
	for (int k = 0; k < 3; k++)
	{
		read(plane.data(), texels);
		for (size_t i = 0; i < texels; i++)
			map[3 * i + k] = plane[i];
	}
	constexpr size_t layer = CHUNK * CHUNK;
	const auto fill = [&](auto member, int more)
	{
		for (auto *chunk : order)
		{
			auto &to = chunk->*member;
			to.resize(more < 0 ? layer : layer * (chunk->height + more));
			read(to.data(), to.size());
		}
	};
	fill(&Chunk::state, 0);
	fill(&Chunk::corners, 1);
	fill(&Chunk::rubble, -1);
	cut(open);

	// Tracks, roads and trains go with the ruins around them.
	std::vector<std::vector<Vertex>> lines(2 * 4096);
	const auto place = [&](int level, int x, int y) -> std::vector<Vertex> &
	{
		const auto &l = levels[level];
		const auto index = [&](int v)
		{
			return std::clamp(floorDiv(v, l.cell * CHUNK * GROUP) - l.first / GROUP, 0,
			                  l.count / GROUP - 1);
		};
		return lines[level * 4096 + index(y) * (l.count / GROUP) + index(x)];
	};
	for (const auto &level : levels)
		check(level.count / GROUP <= 64);
	const Room room{open};
	int32_t count;
	read(&count, 4);
	for (int i = 0; i < count; i++)
	{
		int16_t values[21];
		read(values, sizeof(values));
		float x = MIDDLE, y = MIDDLE;
		for (int k = 0; k < 4; k++)
		{
			x += values[1 + 3 * k] / 16.f;
			y += values[2 + 3 * k] / 16.f;
		}
		if (room(x, y) < 10)
			continue;
		// The fine cells reach 3072 units from the middle.
		auto &to = place(std::max(std::abs(x - MIDDLE), std::abs(y - MIDDLE)) < 3072 ? 0 : 1,
		                 int(x), int(y));
		for (int k = 0; k < 4; k++)
			to.push_back({values[1 + 3 * k], values[2 + 3 * k], values[3 + 3 * k], 255,
			              uint8_t(values[0]), values[13 + 2 * k], values[14 + 2 * k]});
	}

	for (int l = 0; l < 2; l++)
	{
		const auto &level = levels[l];
		for (int j = 0; j < level.count / GROUP; j++)
			for (int i = 0; i < level.count / GROUP; i++)
			{
				Block block{};
				block.vertices = std::move(lines[l * 4096 + j * (level.count / GROUP) + i]);
				build(level, level.first + i * GROUP, level.first + j * GROUP, block);
				if (block.vertices.empty())
					continue;
				float low[2] = {INFINITY, INFINITY}, high[3] = {-INFINITY, -INFINITY, 0};
				for (const auto &v : block.vertices)
				{
					low[0] = std::min<float>(low[0], v.x);
					low[1] = std::min<float>(low[1], v.y);
					high[0] = std::max<float>(high[0], v.x);
					high[1] = std::max<float>(high[1], v.y);
					high[2] = std::max<float>(high[2], v.z);
				}
				block.x = MIDDLE + (low[0] + high[0]) / 8;
				block.y = MIDDLE + (low[1] + high[1]) / 8;
				block.radius = std::hypot(high[0] - low[0], high[1] - low[1]) / 8;
				block.height = high[2] / 4;
				blocks.push_back(std::move(block));
			}
	}
}
} // namespace OpenApoc
