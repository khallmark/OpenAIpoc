#pragma once

#include "game/ui/tileview/tilerenderer.h"
#include "library/vec.h"
#include <optional>

namespace OpenApoc
{
struct PickSegment
{
	Vec3<float> start, end;
};

// Borrowed from the module owned by the tile view.
struct SceneView
{
	// TileTransform needs a finite off-screen position for a clipped point.
	static constexpr float clipped = -1e7f;
	void *instance = nullptr;
	OAViewHooks hooks{};
	bool input(const OAInputEvent &event) const;
	Vec2<float> project(Vec3<float> position) const;
	Vec3<float> scroll(Vec2<float> pixels) const;
	std::optional<PickSegment> ray(Vec2<float> pixel, Vec3<float> low, Vec3<float> high) const;
};
} // namespace OpenApoc
