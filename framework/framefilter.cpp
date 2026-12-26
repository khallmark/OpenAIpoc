#include "framework/framefilter.h"
#include "framework/event.h"
#include "framework/filesystem.h"
#include "framework/image.h"
#include "framework/logger.h"
#include "framework/renderer.h"
#include <SDL_loadso.h>
#include <chrono>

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

std::optional<OAInput> nativeInput(const Event &event)
{
	const auto type = event.type();
	if (type == EVENT_KEY_DOWN || type == EVENT_KEY_UP)
		return OAInput{
		    type == EVENT_KEY_DOWN ? OA_KEY_DOWN : OA_KEY_UP, event.keyboard().KeyCode, 0, 0, 0, 0};
	if (type != EVENT_MOUSE_DOWN && type != EVENT_MOUSE_UP && type != EVENT_MOUSE_MOVE &&
	    type != EVENT_MOUSE_SCROLL)
		return {};
	const auto &m = event.mouse();
	const auto kind = type == EVENT_MOUSE_DOWN   ? OA_MOUSE_DOWN
	                  : type == EVENT_MOUSE_UP   ? OA_MOUSE_UP
	                  : type == EVENT_MOUSE_MOVE ? OA_MOUSE_MOVE
	                                             : OA_WHEEL;
	return OAInput{kind, m.Button, m.X, m.Y, m.WheelHorizontal, m.WheelVertical};
}

void FrameFilter::observe(const Event &event)
{
	if (const auto input = nativeInput(event))
		events.push_back(*input);
}

const uint8_t *FrameFilter::process(sp<RGBImage> image, OAView view, Vec2<int> displaySize)
{
	using namespace std::chrono;
	const auto now = duration_cast<milliseconds>(steady_clock::now().time_since_epoch());
	RGBImageLock lock(image, ImageLockUse::Read);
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
	if (output.width != image->size.x || output.height != image->size.y)
		return nullptr;
	return output.rgba;
}

void FrameFilter::present(Renderer &renderer, OAView view, Vec2<int> displaySize)
{
	auto surface = renderer.getDefaultSurface();
	RendererSurfaceBinding bind(renderer, surface);
	renderer.flush();
	readback = surface->rendererPrivateData->readBack(readback);
	if (!readback)
	{
		events.clear();
		return;
	}
	if (const auto *rgba = process(readback, view, displaySize))
		renderer.drawFrame(rgba);
}
} // namespace OpenApoc
