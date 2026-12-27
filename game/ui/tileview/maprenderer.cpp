#include "game/ui/tileview/maprenderer.h"
#include "framework/filesystem.h"
#include "framework/logger.h"
#include <SDL_loadso.h>
#include <array>
#include <cmath>

namespace OpenApoc
{
namespace
{
using Reason = std::array<char, 512>;

UString text(Reason &reason, const char *otherwise)
{
	reason.back() = 0;
	return reason.front() ? UString(reason.data()) : UString(otherwise);
}

template <size_t N> bool finite(const float (&values)[N])
{
	for (const auto value : values)
		if (!std::isfinite(value))
			return false;
	return true;
}
} // namespace

up<MapRenderer> MapRenderer::load(const UString &path)
{
	if (path.empty())
		return nullptr;
	auto renderer = mkup<MapRenderer>();
	const auto file = fs::u8path(path);
	if (!file.is_absolute())
	{
		renderer->fail("The map renderer needs an absolute library path: " + path);
		return renderer;
	}
	renderer->library = SDL_LoadObject(path.c_str());
	if (!renderer->library)
	{
		renderer->fail(SDL_GetError());
		return renderer;
	}
	auto entry = reinterpret_cast<decltype(&openapoc_map_renderer_v1)>(
	    SDL_LoadFunction(renderer->library, "openapoc_map_renderer_v1"));
	renderer->start(entry ? entry() : nullptr, file.parent_path().u8string());
	return renderer;
}

void MapRenderer::start(const OAMapRendererV1 *table, const UString &directory)
{
	if (!table || table->size != sizeof(OAMapRendererV1) || table->sceneSize != OA_MAP_SCENE_SIZE)
		return fail("This map renderer was built for another version of the game");
	if (!table->create || !table->destroy || !table->render || !table->project || !table->ray ||
	    !table->scroll)
		return fail("This map renderer is incomplete");
	Reason error{};
	instance = table->create(directory.c_str(), error.data(), uint32_t(error.size()));
	if (!instance)
		return fail(text(error, "The map renderer could not start"));
	api = table;
	LogInfo("Loaded v1 map renderer from {0}", directory);
}

MapRenderer::~MapRenderer()
{
	if (instance)
		api->destroy(instance);
	if (library)
		SDL_UnloadObject(library);
}

void MapRenderer::fail(const UString &why)
{
	failed = true;
	shownFrame = 0;
	// A failed module cannot receive the key-ups that normally drain this set on focus loss.
	held.clear();
	reason = why;
	LogWarning("Keeping the Classic map: {0}", why);
}

const uint8_t *MapRenderer::render(OAMapFrame frame)
{
	shownFrame = 0;
	if (failed || !instance || !frame.width || !frame.height)
		return nullptr;
	frame.id = ++lastFrame;
	OAMapImage image{};
	Reason error{};
	const auto status = api->render(instance, &frame, &image, error.data(), uint32_t(error.size()));
	if (status == OA_MAP_PREPARING || status == OA_MAP_UNSUPPORTED)
		return nullptr;
	if (status != OA_MAP_DRAWN)
	{
		fail(text(error, "The map renderer stopped"));
		return nullptr;
	}
	if (image.frameId != frame.id || !image.pixels.rgba || image.pixels.width != frame.width ||
	    image.pixels.height != frame.height ||
	    image.byteCount / 4 != uint64_t(frame.width) * frame.height || image.byteCount % 4)
	{
		fail("The map renderer returned an invalid image");
		return nullptr;
	}
	shownFrame = frame.id;
	return image.pixels.rgba;
}

std::optional<Vec2<float>> MapRenderer::project(Vec3<float> world) const
{
	const float from[3]{world.x, world.y, world.z};
	float to[2]{};
	if (!shownFrame || !api->project(instance, shownFrame, from, to) || !finite(to))
		return {};
	return Vec2<float>{to[0], to[1]};
}

std::optional<std::pair<Vec3<float>, Vec3<float>>> MapRenderer::ray(Vec2<float> screen) const
{
	const float at[2]{screen.x, screen.y};
	float from[3]{}, to[3]{};
	if (!shownFrame || !api->ray(instance, shownFrame, at, from, to) || !finite(from) ||
	    !finite(to))
		return {};
	const Vec3<float> a{from[0], from[1], from[2]}, b{to[0], to[1], to[2]};
	if (a == b)
		return {};
	return std::pair{a, b};
}

std::optional<Vec2<float>> MapRenderer::scroll(Vec2<float> pixels) const
{
	const float from[2]{pixels.x, pixels.y};
	float to[2]{};
	if (!shownFrame || !api->scroll(instance, shownFrame, from, to) || !finite(to))
		return {};
	return Vec2<float>{to[0], to[1]};
}

bool MapRenderer::input(const OAInput &event)
{
	if (failed || !instance || !api->input)
		return false;
	if (event.kind == OA_KEY_DOWN)
		held.insert(event.code);
	else if (event.kind == OA_KEY_UP)
		held.erase(event.code);
	return api->input(instance, &event);
}

void MapRenderer::releaseKeys()
{
	while (!held.empty())
		input({OA_KEY_UP, *held.begin(), 0, 0, 0, 0});
}
} // namespace OpenApoc
