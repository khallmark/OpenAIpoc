#include "game/ui/tileview/sceneview.h"
#include <algorithm>
#include <cmath>

namespace OpenApoc
{
bool SceneView::input(const OAInputEvent &event) const
{
	return hooks.input && hooks.input(instance, &event);
}

Vec2<float> SceneView::project(Vec3<float> position) const
{
	const OAPoint3 point{position.x, position.y, position.z};
	OAPoint2 pixel{};
	if (hooks.project(instance, &point, &pixel) && std::abs(pixel.x) < -clipped &&
	    std::abs(pixel.y) < -clipped)
		return {pixel.x, pixel.y};
	return {clipped, clipped};
}

Vec3<float> SceneView::scroll(Vec2<float> pixels) const
{
	const OAPoint2 delta{pixels.x, pixels.y};
	OAPoint2 tiles{};
	if (!hooks.scroll(instance, &delta, &tiles) || !std::isfinite(tiles.x) ||
	    !std::isfinite(tiles.y))
		return {0, 0, 0};
	return {tiles.x, tiles.y, 0};
}

std::optional<PickSegment> SceneView::ray(Vec2<float> pixel, Vec3<float> low,
                                          Vec3<float> high) const
{
	const OAPoint2 screen{pixel.x, pixel.y};
	OARay ray{};
	if (!hooks.unproject(instance, &screen, &ray))
		return {};
	// Clip to game bounds before walking voxels. Preserve near-to-far order even when
	// looking up or along a floor from inside the map.
	const Vec3<double> start{ray.start.x, ray.start.y, ray.start.z};
	const auto delta = Vec3<double>{ray.end.x, ray.end.y, ray.end.z} - start;
	double from = 0, to = 1;
	for (int i = 0; i < 3; i++)
	{
		if (!std::isfinite(start[i]) || !std::isfinite(delta[i]) || low[i] >= high[i])
			return {};
		if (delta[i] == 0)
		{
			if (start[i] < low[i] || start[i] > high[i])
				return {};
			continue;
		}
		const double a = (low[i] - start[i]) / delta[i], b = (high[i] - start[i]) / delta[i];
		from = std::max(from, std::min(a, b));
		to = std::min(to, std::max(a, b));
		if (from >= to)
			return {};
	}
	const Vec3<float> a = start + delta * from, b = start + delta * to;
	if (a == b)
		return {};
	return PickSegment{a, b};
}
} // namespace OpenApoc
