#include "game/ui/tileview/citygl.h"
#include "game/ui/tileview/cityinput.h"
#include "game/ui/tileview/live3d/air.h"
#include "game/ui/tileview/live3d/fleet.h"
#include <chrono>
#include <cstring>
#include <future>
#include <iostream>

namespace
{
using namespace OpenApoc;
using namespace std::chrono_literals;

// A built city and what is worked out from it.
struct City
{
	CityMesh mesh;
	up<CityLightMap> light;
	up<Ground> ground;
};

struct View
{
	std::string directory;
	std::vector<OACityTile> tiles;
	std::vector<int> lots;
	std::vector<Colour> palette, pixels;
	std::vector<int> requested;
	std::vector<Colour> day, dusk;
	up<City> city;
	up<CityGL> gpu;
	up<Fleet> fleet;
	up<Air> air;
	// Only the worker touches a city that is being built.
	std::future<up<City>> pending;
	bool failed = false;

	explicit View(const char *directory) : directory(directory) {}

	// Rebuilding takes longer than a frame. Until the new city is ready the game draws
	// the classic one, which is always right.
	bool ready(const OASceneFrame &frame)
	{
		const auto &city = frame.city;
		if (requested.empty() || !std::equal(requested.begin(), requested.end(), city.layout))
		{
			if (pending.valid() && pending.wait_for(0ms) != std::future_status::ready)
				return false;
			if (tiles.empty())
			{
				tiles.assign(city.tiles, city.tiles + 960);
				lots.assign(city.lots, city.lots + city.lotCount * 4);
				day.resize(256);
				dusk.resize(256);
				std::memcpy(day.data(), frame.dayPalette, 256 * 4);
				std::memcpy(dusk.data(), frame.duskPalette, 256 * 4);
			}
			requested.assign(city.layout, city.layout + 100000);
			pending =
			    std::async(std::launch::async,
			               [this, layout = requested]
			               {
				               auto next = mkup<City>();
				               auto &mesh = next->mesh;
				               loadCityTiles(mesh, tiles.data(), lots.data(), int(lots.size() / 4));
				               mesh.layout = layout;
				               mesh.build();
				               next->light = mkup<CityLightMap>(mesh, day, dusk);
				               next->ground = mkup<Ground>(mesh);
				               return next;
			               });
		}
		if (pending.valid())
		{
			if (pending.wait_for(0ms) != std::future_status::ready)
				return false;
			this->city = pending.get();
			// They keep their GPU resources in the old city's context.
			gpu = mkup<CityGL>();
			fleet = mkup<Fleet>(directory + "/models.dat");
			air = mkup<Air>();
			// Without models the classic view shows more than a city of sprites.
			failed = fleet->empty();
		}
		return this->city && !failed;
	}

	bool scene(OASceneFrame &frame, OATileImage &image)
	{
		if (failed || !ready(frame))
			return false;
		const auto &view = frame.city;
		const Vec2<int> size{view.width, view.height};
		CityCamera camera;
		camera.yaw = frame.yaw;
		camera.pitch = frame.pitch;
		camera.scale = frame.scale;
		const Vec3<double> focus{frame.center[0], frame.center[1], frame.center[2]};
		// The renderer clips 5000 units before the center. Moving the center along the
		// view does not change the picture otherwise.
		camera.center = focus + camera.toward() * (frame.cut - 5000);
		CityLight light;
		const bool dynamic = frame.dynamic;
		if (dynamic)
		{
			light = CityLight::at(frame.hour, frame.weather != OA_CLEAR);
			for (int i = 0; i < frame.lightCount; i++)
			{
				const auto &shot = frame.lights[i];
				const auto point = [](const float *v) { return Vec3<float>{v[0], v[1], v[2]}; };
				light.sources.push_back(
				    {point(shot.position), point(shot.tail), shot.radius, point(shot.color), 1});
			}
		}
		// The last four entries pulse for UI indicators. A change repaints every texture.
		palette.resize(256);
		std::memcpy(palette.data(), dynamic ? frame.dayPalette : view.palette, 252 * 4);
		pixels.resize(size_t(size.x) * size.y);
		bool drawn = false;
		const std::function<void()> objects = [&]
		{ drawn = fleet->draw(frame, camera, dynamic ? &light : nullptr, *city->ground); };
		bool finished = true;
		const std::function<void(const std::array<unsigned, 3> &)> finish =
		    [&](const std::array<unsigned, 3> &targets)
		{ finished = air->draw(targets, camera, frame, light, *city->light); };
		if (!gpu->render(city->mesh, camera, size, palette, pixels.data(),
		                 {CityMesh::Style::Upscaled, true, !dynamic && view.dusk, nullptr, &objects,
		                  dynamic ? &light : nullptr, city->light.get(), focus, &finish}) ||
		    !drawn || !finished)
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
