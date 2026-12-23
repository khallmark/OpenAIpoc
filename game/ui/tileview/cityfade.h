#pragma once

#include "game/ui/tileview/tilerenderer.h"
#include "library/vec.h"
#include <chrono>
#include <vector>

namespace OpenApoc
{
class CityCamera;
struct CityInput;

// While the 3D view follows a vehicle nothing is lowered. Whatever stands between the camera and
// the vehicle turns transparent as a whole model instead, and comes back when the view is clear.
// A model is one building, one walkway, one stretch of people tube, one bridge, or one gate or
// tower of the city wall or the stretch between two of them.
class CityFade
{
	struct Model
	{
		int id;
		float hidden = 0;    // 0 to 1, how far it has faded
		float clear = 0;     // seconds since it last stood in the way
		double distance = 0; // from the vehicle, when it last did
	};
	std::vector<int> models; // for each part of the city, from 1, or zero for what never fades
	Model slots[255]{};      // its place is one less than its number in `parts`; free without an id
	std::vector<uint8_t> parts;
	std::vector<OAFade> fades;
	bool watching = false;
	float layers = 1; // how many fading models stand in a row, following changes smoothly
	std::chrono::steady_clock::time_point last{};
	void findModels(const CityInput &input);

  public:
	// Look from this place on the map to the camera, or at nothing. Models that are `falling`,
	// one more than the index of a part, stay solid.
	void update(const CityInput &input, const CityCamera &camera, const Vec3<double> *subject,
	            const std::vector<int> &falling);
	// For a frame: where the fading models stand, and how solid they are, farthest first.
	const uint8_t *where() const { return fades.empty() ? nullptr : parts.data(); }
	const std::vector<OAFade> &list() const { return fades; }
	// Whether this part has faded so far that a click goes through it.
	bool open(Vec3<int> part) const;
};
} // namespace OpenApoc
