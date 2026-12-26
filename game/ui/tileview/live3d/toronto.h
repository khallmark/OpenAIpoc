#pragma once

#include <array>
#include <cstdint>
#include <string>
#include <vector>

namespace OpenApoc
{
// What a century has left of Toronto around Mega-Primus. The file is that of
// tools/bake_toronto.py, and the coordinates are those of CityCamera.
class Toronto
{
  public:
	static constexpr int MIDDLE = 1600; // of the city, where the land's own coordinates start
	struct Vertex
	{
		int16_t x, y, z;       // quarter units from the middle and the ground
		uint8_t light;         // that reaches this corner from the sky
		uint8_t kind;          // see ruin() in wasteland.js
		int16_t along, across; // on a road or track, in sixteenths of a unit
	};
	// Ruins that stand together, for leaving out what is not in the picture. Four vertices make
	// a surface.
	struct Block
	{
		double x, y, radius, height;
		std::vector<Vertex> vertices;
		// Where the walls that face east, west, south and north start and end. What comes before
		// shows from every side.
		std::array<int, 5> walls;
	};
	int side = 0, half = 0;
	std::vector<uint8_t> map; // shore, streets and foundations for each texel
	std::vector<Block> blocks;

	// `open` has 1 for each of the city's 100x100 tiles that lies bare. Ruins stand only there.
	Toronto(const std::string &file, const std::vector<uint8_t> &open);

	// The bare tiles of a city that join the land around it.
	static std::vector<uint8_t> openLand(const std::vector<int> &layout);

  private:
	// Cells of one size. Near the city they are 5 units wide, and 10 further out.
	static constexpr int CHUNK = 32, GROUP = 4;
	struct Chunk
	{
		int height = 0;
		// For each cell 0 for air, 1 for what fell and 2 for what stands, then where the corner
		// before each cell really is, and the height of the rubble in each column.
		std::vector<uint8_t> state, corners, rubble;
	};
	struct Level
	{
		int cell, first, count; // chunks along a side
		std::vector<Chunk> chunks;
		Chunk *at(int x, int y);
		const Chunk *at(int x, int y) const { return const_cast<Level *>(this)->at(x, y); }
	};
	std::array<Level, 2> levels;

	void cut(const std::vector<uint8_t> &open);
	void build(const Level &level, int x, int y, Block &block) const;
};
} // namespace OpenApoc
