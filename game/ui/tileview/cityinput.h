#pragma once

#include "game/ui/tileview/tilerenderer.h"
#include "library/vec.h"
#include <vector>

namespace OpenApoc
{
class GameState;
class CityMesh;
struct CityInput
{
	std::vector<OACityTile> tiles;
	std::vector<int32_t> lots, layout;
	// A part of the city is in the air. The layout leaves it out.
	bool falling = false;
	bool update(const GameState &state);
	// The height of the road or ground beside this point, in voxels. The game drives at
	// the base of a road tile, a little below its visible surface. Negative if none.
	float surface(Vec3<float> point) const;
};
void loadCityTiles(CityMesh &mesh, const OACityTile *tiles, const int32_t *lots, int lotCount);
} // namespace OpenApoc
