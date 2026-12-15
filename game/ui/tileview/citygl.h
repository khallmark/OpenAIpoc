#pragma once

#include "game/ui/tileview/citymesh.h"

namespace OpenApoc
{
// Keep the 3D context separate from the framework's 2D renderer. The scene is
// immutable while the explorer is open, so upload it and bake sunlight once.
class CityGL
{
	struct State;
	sp<State> state;

  public:
	bool render(const CityMesh &mesh, const CityCamera &camera, Vec2<int> size,
	            const std::vector<Colour> &palette, Colour *pixels, CityMesh::Style style);
};
} // namespace OpenApoc
