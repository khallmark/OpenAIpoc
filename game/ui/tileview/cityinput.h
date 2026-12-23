#pragma once

#include "game/ui/tileview/tilerenderer.h"
#include "library/vec.h"
#include <vector>

namespace OpenApoc
{
class GameState;
struct CityInput
{
	std::vector<OACityTile> tiles;
	std::vector<int32_t> lots, layout;
	bool update(const GameState &state);
	// The height of the road or ground beside this point, in voxels. The game drives at
	// the base of a road tile, a little below its visible surface. Negative if none.
	float surface(Vec3<float> point) const;
};
} // namespace OpenApoc
