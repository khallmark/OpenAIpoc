#include "game/ui/tileview/citygl.h"
#include "game/ui/tileview/cityinput.h"
#include "game/ui/tileview/live3d/fleet.h"
#include <chrono>
#include <cstring>
#include <future>
#include <iostream>

namespace
{
using namespace OpenApoc;
using namespace std::chrono_literals;

struct View
{
	std::string directory;
	std::vector<OACityTile> tiles;
	std::vector<int> lots;
	std::vector<Colour> palette, pixels;
	std::vector<int> requested;
	up<CityMesh> mesh;
	up<CityGL> gpu;
	up<Fleet> fleet;
	// Only the worker touches a mesh that is being built.
	std::future<up<CityMesh>> pending;
	bool failed = false;

	explicit View(const char *directory) : directory(directory) {}

	// Rebuilding takes longer than a frame. Until the new city is ready the game draws
	// the classic one, which is always right.
	bool ready(const OACityFrame &city)
	{
		if (requested.empty() || !std::equal(requested.begin(), requested.end(), city.layout))
		{
			if (pending.valid() && pending.wait_for(0ms) != std::future_status::ready)
				return false;
			if (tiles.empty())
			{
				tiles.assign(city.tiles, city.tiles + 960);
				lots.assign(city.lots, city.lots + city.lotCount * 4);
			}
			requested.assign(city.layout, city.layout + 100000);
			pending = std::async(std::launch::async,
			                     [this, layout = requested]
			                     {
				                     auto next = mkup<CityMesh>();
				                     loadCityTiles(*next, tiles.data(), lots.data(),
				                                   int(lots.size() / 4));
				                     next->layout = layout;
				                     next->build();
				                     return next;
			                     });
		}
		if (pending.valid())
		{
			if (pending.wait_for(0ms) != std::future_status::ready)
				return false;
			mesh = pending.get();
			// Both keep their GPU resources in the old city's context.
			gpu = mkup<CityGL>();
			fleet = mkup<Fleet>(directory + "/models.dat");
			// Without models the classic view shows more than a city of sprites.
			failed = fleet->empty();
		}
		return mesh && !failed;
	}

	bool scene(OASceneFrame &frame, OATileImage &image)
	{
		if (failed || !ready(frame.city))
			return false;
		const auto &city = frame.city;
		const Vec2<int> size{city.width, city.height};
		CityCamera camera;
		camera.yaw = frame.yaw;
		camera.pitch = frame.pitch;
		camera.scale = frame.scale;
		camera.center = {frame.center[0], frame.center[1], frame.center[2]};
		// The last four entries pulse for UI indicators. A change repaints every texture.
		palette.resize(256);
		std::memcpy(palette.data(), city.palette, 252 * 4);
		pixels.resize(size_t(size.x) * size.y);
		bool drawn = false;
		const std::function<void()> objects = [&] { drawn = fleet->draw(frame); };
		if (!gpu->render(*mesh, camera, size, palette, pixels.data(),
		                 {CityMesh::Style::Upscaled, true, bool(city.dusk), nullptr, &objects}) ||
		    !drawn)
		{
			std::cerr << "Live 3D: GLES3 pass unavailable, using the classic view\n";
			failed = true;
			return false;
		}
		for (int y = 0; y < size.y; y++)
			for (int x = 0; x < size.x; x++)
			{
				auto &pixel = pixels[size_t(y) * size.x + x];
				if (!pixel.a)
					pixel = CityMesh::background(size, x, y);
				pixel.a = 255;
			}
		image = {reinterpret_cast<const uint8_t *>(pixels.data()), size.x, size.y, 0, 0, 0};
		return true;
	}
};

void *create(const char *directory)
{
	try
	{
		return new View(directory);
	}
	catch (...)
	{
		return nullptr;
	}
}
void destroy(void *instance) { delete static_cast<View *>(instance); }
int scene(void *instance, OASceneFrame *frame, OATileImage *image)
{
	auto &view = *static_cast<View *>(instance);
	try
	{
		return view.scene(*frame, *image);
	}
	catch (const std::exception &e)
	{
		std::cerr << "Live 3D: " << e.what() << '\n';
		view.failed = true;
		return 0;
	}
}
} // namespace

#ifdef _WIN32
#define OA_EXPORT __declspec(dllexport)
#else
#define OA_EXPORT __attribute__((visibility("default")))
#endif
extern "C" OA_EXPORT const OATileRendererV2 *openapoc_tile_renderer_v2()
{
	static const OATileRendererV2 api{sizeof(OASceneFrame), sizeof(OASceneObject), create, destroy,
	                                  scene};
	return &api;
}
