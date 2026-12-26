#include "framework/framefilter.h"
#include "framework/event.h"
#include "framework/filesystem.h"
#include "framework/image.h"
#include "framework/logger.h"
#include "framework/renderer.h"
#include <SDL_loadso.h>
#include <chrono>
#include <cstring>

namespace OpenApoc
{
up<FrameFilter> FrameFilter::load(const UString &path)
{
	if (path.empty())
		return nullptr;
	if (!fs::u8path(path).is_absolute())
	{
		LogWarning("Frame filter requires an absolute library path: {0}", path);
		return nullptr;
	}
	up<FrameFilter> filter(new FrameFilter);
	filter->library = SDL_LoadObject(path.c_str());
	if (!filter->library)
	{
		LogWarning("Cannot load frame filter {0}: {1}", path, SDL_GetError());
		return nullptr;
	}
	auto init = reinterpret_cast<decltype(&openapoc_frame_filter_v1)>(
	    SDL_LoadFunction(filter->library, "openapoc_frame_filter_v1"));
	OAFrameFilter mod{};
	if (!init || !init(&mod))
	{
		LogWarning("Cannot initialize v1 frame filter {0}, keeping Classic", path);
		return nullptr;
	}
	filter->mod = mod;
	if (!mod.render || !mod.destroy)
	{
		LogWarning("Incomplete v1 frame filter {0}, keeping Classic", path);
		return nullptr;
	}
	LogInfo("Loaded v1 frame filter {0}", path);
	return filter;
}

FrameFilter::~FrameFilter()
{
	if (mod.destroy)
		mod.destroy(mod.instance);
	if (library)
		SDL_UnloadObject(library);
}

void FrameFilter::observe(const Event &event)
{
	const auto type = event.type();
	if (type == EVENT_KEY_DOWN || type == EVENT_KEY_UP)
		events.push_back({type == EVENT_KEY_DOWN ? OA_KEY_DOWN : OA_KEY_UP,
		                  event.keyboard().KeyCode, 0, 0, 0, 0});
	else if (type == EVENT_MOUSE_DOWN || type == EVENT_MOUSE_UP || type == EVENT_MOUSE_MOVE ||
	         type == EVENT_MOUSE_SCROLL)
	{
		const auto &m = event.mouse();
		const auto kind = type == EVENT_MOUSE_DOWN   ? OA_MOUSE_DOWN
		                  : type == EVENT_MOUSE_UP   ? OA_MOUSE_UP
		                  : type == EVENT_MOUSE_MOVE ? OA_MOUSE_MOVE
		                                             : OA_WHEEL;
		events.push_back({kind, m.Button, m.X, m.Y, m.WheelHorizontal, m.WheelVertical});
	}
}

bool FrameFilter::process(sp<RGBImage> image, OAView view, Vec2<int> displaySize)
{
	using namespace std::chrono;
	const auto now = duration_cast<milliseconds>(steady_clock::now().time_since_epoch());
	RGBImageLock lock(image, ImageLockUse::ReadWrite);
	const OAFrame frame{
	    {static_cast<const uint8_t *>(lock.getData()), image->size.x, image->size.y},
	    static_cast<uint32_t>(displaySize.x),
	    static_cast<uint32_t>(displaySize.y),
	    view,
	    events.data(),
	    static_cast<uint32_t>(events.size()),
	    static_cast<uint64_t>(now.count())};
	OAPixels output{};
	mod.render(mod.instance, &frame, &output);
	events.clear();
	if (!output.rgba || output.width != image->size.x || output.height != image->size.y)
		return false;
	std::memmove(lock.getData(), output.rgba, sizeof(Colour) * output.width * output.height);
	return true;
}

void FrameFilter::present(Renderer &renderer, OAView view, Vec2<int> displaySize)
{
	auto surface = renderer.getDefaultSurface();
	RendererSurfaceBinding bind(renderer, surface);
	renderer.flush();
	auto image = std::dynamic_pointer_cast<RGBImage>(surface->rendererPrivateData->readBack());
	if (!image)
	{
		events.clear();
		return;
	}
	if (process(image, view, displaySize))
		renderer.draw(image, {0, 0});
}
} // namespace OpenApoc
