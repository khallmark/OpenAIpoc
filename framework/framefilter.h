#pragma once

#include "framework/framefilter_api.h"
#include "library/sp.h"
#include "library/strings.h"
#include "library/vec.h"
#include <optional>
#include <vector>

namespace OpenApoc
{
class Event;
class Renderer;
class RGBImage;

// Key and mouse events in the form native modules read.
std::optional<OAInput> nativeInput(const Event &event);

class FrameFilter
{
	void *library = nullptr;
	OAFrameFilter mod{};
	std::vector<OAInput> events;
	sp<RGBImage> readback;

	FrameFilter() = default;
	FrameFilter(const FrameFilter &) = delete;
	FrameFilter &operator=(const FrameFilter &) = delete;

  public:
	static up<FrameFilter> load(const UString &path);
	~FrameFilter();
	void observe(const Event &event);
	const uint8_t *process(sp<RGBImage> image, OAView view, Vec2<int> displaySize);
	void present(Renderer &renderer, OAView view, Vec2<int> displaySize);
};
} // namespace OpenApoc
