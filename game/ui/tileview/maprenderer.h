#pragma once

#include "game/ui/tileview/mapframe_api.h"
#include "library/sp.h"
#include "library/strings.h"
#include "library/vec.h"
#include <optional>
#include <set>
#include <utility>

namespace OpenApoc
{
// One view's instance of the player's map module. Every answer about the camera belongs to the
// image that render() last accepted. Without one the caller uses the Classic transforms.
class MapRenderer
{
	void *library = nullptr;
	const OAMapRendererV1 *api = nullptr;
	void *instance = nullptr;
	uint64_t lastFrame = 0;
	uint64_t shownFrame = 0;
	bool failed = false;
	std::set<int32_t> held;
	UString reason;

	void fail(const UString &why);

  public:
	MapRenderer() = default;
	MapRenderer(const MapRenderer &) = delete;
	MapRenderer &operator=(const MapRenderer &) = delete;
	~MapRenderer();

	// Null when no module is selected. Otherwise problem() tells whether it can draw.
	static up<MapRenderer> load(const UString &path);
	void start(const OAMapRendererV1 *table, const UString &directory);

	// Numbers the frame. Returns the pixels to show, or null for Classic.
	const uint8_t *render(OAMapFrame frame);
	// Classic is on screen, so the last image no longer answers for the pointer.
	void hide() { shownFrame = 0; }

	bool shown() const { return shownFrame != 0; }
	// Why this view stays Classic. Empty while the module works or prepares.
	const UString &problem() const { return reason; }

	std::optional<Vec2<float>> project(Vec3<float> world) const;
	std::optional<std::pair<Vec3<float>, Vec3<float>>> ray(Vec2<float> screen) const;
	std::optional<Vec2<float>> scroll(Vec2<float> pixels) const;
	// Also while Classic is on screen, so that the module's own key can bring its map back.
	bool input(const OAInput &event);
	// The view loses the keyboard. Release every key that the module saw go down.
	void releaseKeys();
};
} // namespace OpenApoc
