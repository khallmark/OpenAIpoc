#include "framework/configfile.h"
#include "framework/logger.h"
#include "game/state/city/building.h"
#include "library/rect.h"
#include "library/vec.h"
#include <vector>

using namespace OpenApoc;

// Regression lock for Building::rankNearbyIntact(), the destination-candidate
// selection used by Building::alienMovement() and post-battle housing.
//
// UFO2P FUN_0006f5e4 (file 0xD1C88) collects, in building order, the first 15
// intact buildings whose centre lies strictly inside a +-15 box around the
// source centre (|dx| < 15 and |dy| < 15). It does not rank by distance.

static bool expectRanked(const std::vector<Rect<int>> &bounds, const std::vector<bool> &intact,
                         Vec2<int> origin, int maxDistance, int maxCount,
                         const std::vector<int> &expected, const char *caseName)
{
	auto actual = Building::rankNearbyIntact(bounds, intact, origin, maxDistance, maxCount);
	if (actual != expected)
	{
		LogError("test_alien_building: case \"{0}\" failed", caseName);
		return false;
	}
	return true;
}

int main(int argc, char **argv)
{
	if (config().parseOptions(argc, argv))
	{
		return EXIT_FAILURE;
	}

	bool ok = true;

	// Case 1: a closer building that is NOT intact must be excluded even though
	// a farther intact building within range is kept. (Guards the missing
	// intactness check.)
	{
		std::vector<Rect<int>> bounds = {
		    Rect<int>{0, 0, 2, 2},  // index 0: origin building itself (distance 0)
		    Rect<int>{2, 0, 4, 2},  // index 1: distance 2, but NOT intact (rubble)
		    Rect<int>{10, 0, 12, 2} // index 2: distance 10, intact
		};
		std::vector<bool> intact = {true, false, true};
		Vec2<int> origin = Building::boundsCenter(bounds[0]);
		ok &= expectRanked(bounds, intact, origin, 15, 15, {2}, "excludes non-intact neighbour");
	}

	// Case 2: candidates keep building order and are truncated to maxCount,
	// even when a later building is nearer.
	{
		std::vector<Rect<int>> bounds = {
		    Rect<int>{0, 0, 2, 2},   // index 0: origin (excluded)
		    Rect<int>{20, 0, 22, 2}, // index 1: dx 20 (farthest, intact)
		    Rect<int>{4, 0, 6, 2},   // index 2: dx 4 (nearest, intact)
		    Rect<int>{12, 0, 14, 2}, // index 3: dx 12 (middle, intact)
		};
		std::vector<bool> intact = {true, true, true, true};
		Vec2<int> origin = Building::boundsCenter(bounds[0]);
		ok &= expectRanked(bounds, intact, origin, 25, 2, {1, 2},
		                   "keeps building order and truncates to maxCount");
	}

	// Case 3: the range is a square box, |dx| and |dy| < maxDistance. A
	// diagonal neighbour 14 tiles away on both axes is kept; 15 on one axis is
	// dropped.
	{
		std::vector<Rect<int>> bounds = {
		    Rect<int>{0, 0, 2, 2},     // index 0: origin, centre 1,1
		    Rect<int>{14, 14, 16, 16}, // index 1: centre 15,15 (dx 14, dy 14), kept
		    Rect<int>{15, 0, 17, 2},   // index 2: centre 16,1 (dx 15), dropped
		};
		std::vector<bool> intact = {true, true, true};
		Vec2<int> origin = Building::boundsCenter(bounds[0]);
		ok &= expectRanked(bounds, intact, origin, 15, 15, {1}, "uses a square box range");
	}

	// Case 4: the origin building itself (distance 0) is never a candidate,
	// even when intact.
	{
		std::vector<Rect<int>> bounds = {Rect<int>{0, 0, 2, 2}};
		std::vector<bool> intact = {true};
		Vec2<int> origin = Building::boundsCenter(bounds[0]);
		ok &= expectRanked(bounds, intact, origin, 15, 15, {}, "excludes distance-zero self");
	}

	// Case 5: empty input yields an empty ranking.
	{
		std::vector<Rect<int>> bounds;
		std::vector<bool> intact;
		ok &= expectRanked(bounds, intact, Vec2<int>{0, 0}, 15, 15, {}, "handles empty input");
	}

	if (!ok)
	{
		return EXIT_FAILURE;
	}
	return EXIT_SUCCESS;
}
