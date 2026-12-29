#pragma once

#include "game/ui/tileview/tilerenderer.h"
#include "library/vec.h"
#include <vector>

namespace OpenApoc
{
class GameState;
class CityMesh;
class City;
struct CityInput
{
	const City *source = nullptr;
	uint64_t sceneryRevision = 0;
	std::vector<OACityTile> tiles;
	std::vector<int32_t> lots, layout;
	// The layout before any damage.
	std::vector<int32_t> untouched;
	// 100 x 100. The building that each tile belongs to, from 1, or zero. What stood there
	// still counts after it falls. Towers of one lot that nothing joins are separate. A stretch
	// of the city wall counts as a building.
	std::vector<int> mass;
	std::vector<bool> walls; // the catalogue's pieces of city wall
	// The catalogue's parts that nobody can walk on: neither ground, trees nor open roads.
	std::vector<bool> closed;
	// The tiles of 100 x 100 with a road on pillars, or a ramp up to one.
	std::vector<int> bridges;
	// A part of the city is in the air. The layout leaves it out.
	bool falling = false;
	bool update(const GameState &state);
	void findMasses();
	// The height of the road or ground beside this point, in voxels. The game drives at
	// the base of a road tile, a little below its visible surface. Negative if none.
	float surface(Vec3<float> point) const;
};
void loadCityTiles(CityMesh &mesh, const OACityTile *tiles, const int32_t *lots, int lotCount);
} // namespace OpenApoc
