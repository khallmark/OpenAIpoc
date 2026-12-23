#include "game/ui/tileview/citygl.h"
#include "game/ui/tileview/cityinput.h"
#include "game/ui/tileview/live3d/air.h"
#include "game/ui/tileview/live3d/fleet.h"
#include <chrono>
#include <cstring>
#include <future>
#include <iostream>
#include <string_view>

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
	std::vector<Colour> palette;
	// The parts in the city being built or shown, and the game's own as of the last frame.
	std::vector<int> requested, built, latest;
	std::vector<uint8_t> gone;
	std::chrono::steady_clock::time_point changed;
	std::vector<Colour> day, dusk;
	up<City> city;
	up<CityGL> gpu;
	up<Fleet> fleet;
	up<Air> air;
	// Only the worker touches a city that is being built.
	std::future<up<City>> pending;
	bool failed = false;
	// The last picture, what it showed and how each object was drawn.
	const Colour *pixels = nullptr;
	std::vector<double> shown;
	std::vector<int32_t> drawnAs;
	uint64_t revision = 0;

	explicit View(const char *directory) : directory(directory) {}

	// Building a city takes longer than a frame. Until the first is ready the game draws the
	// classic one. After that the old city stays, without the parts that are gone, until the
	// new one can replace it.
	bool ready(const OASceneFrame &frame)
	{
		const auto &city = frame.city;
		const auto now = std::chrono::steady_clock::now();
		bool moved = latest.empty() || !std::equal(latest.begin(), latest.end(), city.layout);
		if (moved)
		{
			latest.assign(city.layout, city.layout + 100000);
			changed = now;
		}
		// A collapse changes the city many times. Build it once, when that is over.
		if (requested != latest && !pending.valid() && (!this->city || now - changed > 1s))
		{
			if (tiles.empty())
			{
				tiles.assign(city.tiles, city.tiles + 960);
				lots.assign(city.lots, city.lots + city.lotCount * 4);
				day.resize(256);
				dusk.resize(256);
				std::memcpy(day.data(), frame.dayPalette, 256 * 4);
				std::memcpy(dusk.data(), frame.duskPalette, 256 * 4);
			}
			requested = latest;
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
		if (pending.valid() && pending.wait_for(0ms) == std::future_status::ready)
		{
			this->city = pending.get();
			built = requested;
			moved = true;
			// They keep their GPU resources in the old city's context.
			pixels = nullptr;
			gpu = mkup<CityGL>();
			fleet = mkup<Fleet>(directory + "/models.dat");
			air = mkup<Air>();
			// Without models the classic view shows more than a city of sprites.
			failed = fleet->empty();
		}
		if (this->city && moved)
		{
			gone.resize(100000);
			for (int i = 0; i < 100000; i++)
				// What sticks out above a part goes with it.
				gone[i] = latest[i] ? 1 : built[i] || (i >= 10000 && gone[i - 10000] == 2) ? 2 : 0;
			pixels = nullptr;
		}
		return this->city && !failed;
	}

	// Everything the picture depends on. Rain and storms never hold still.
	static std::vector<double> contents(const OASceneFrame &frame)
	{
		std::vector<double> all{frame.yaw,
		                        frame.pitch,
		                        frame.scale,
		                        frame.center[0],
		                        frame.center[1],
		                        frame.center[2],
		                        frame.cut,
		                        frame.dynamic ? frame.hour : 0,
		                        double(frame.city.width),
		                        double(frame.city.height),
		                        double(frame.city.dusk),
		                        double(frame.dynamic)};
		const auto add = [&](const float *values, int count)
		{ all.insert(all.end(), values, values + count); };
		const auto name = [&](const char *text)
		{ all.push_back(double(text ? std::hash<std::string_view>{}(text) >> 11 : 0)); };
		for (int i = 0; i < frame.objectCount; i++)
		{
			const auto &object = frame.objects[i];
			add(object.position, 3);
			for (auto value :
			     {object.facing, object.bank, object.pitch, object.thrust, object.burner,
			      object.health, object.shield, object.hit, float(object.aiming), object.shadow})
				all.push_back(value);
			all.insert(all.end(), object.tint, object.tint + 4);
			name(object.type);
			for (int k = 0; k < object.mountCount; k++)
			{
				name(object.mounts[k].type);
				all.push_back(object.mounts[k].slot);
				all.push_back(object.mounts[k].shot);
			}
			all.push_back(double(object.sprite.key));
			// Fans and flames move by the clock, and so do the devices of the player's craft.
			if (object.thrust > 0 || (object.type && object.mountCount >= 0))
				all.push_back(frame.seconds);
		}
		for (int i = 0; i < frame.lightCount; i++)
		{
			const auto &light = frame.lights[i];
			for (auto values : {light.position, light.tail, light.color})
				add(values, 3);
			all.push_back(light.radius);
		}
		const auto colours = frame.dynamic ? frame.dayPalette : frame.city.palette;
		all.insert(all.end(), colours, colours + 252 * 4);
		return all;
	}

	bool scene(OASceneFrame &frame, OATileImage &image)
	{
		if (failed || !ready(frame))
			return false;
		auto now = contents(frame);
		const bool still = !frame.dynamic || frame.weather == OA_CLEAR;
		if (pixels && still && now == shown)
		{
			for (int i = 0; i < frame.objectCount; i++)
				frame.objects[i].drawn = drawnAs[i];
			image = picture(frame);
			return true;
		}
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
		pixels = nullptr;
		bool drawn = false;
		const std::function<void()> objects = [&]
		{ drawn = fleet->draw(frame, camera, dynamic ? &light : nullptr, *city->ground); };
		bool finished = true;
		const std::function<void(const std::array<unsigned, 3> &)> finish =
		    [&](const std::array<unsigned, 3> &targets)
		{ finished = air->draw(targets, camera, frame, light, *city->light); };
		if (!gpu->render(city->mesh, camera, size, palette, nullptr,
		                 {CityMesh::Style::Upscaled, true, !dynamic && view.dusk, nullptr, &objects,
		                  dynamic ? &light : nullptr, city->light.get(), focus, &finish, &pixels,
		                  &gone}) ||
		    !drawn || !finished)
		{
			std::cerr << "Live 3D: GLES3 pass unavailable, using the classic view\n";
			failed = true;
			return false;
		}
		shown = still ? std::move(now) : std::vector<double>{};
		drawnAs.clear();
		for (int i = 0; i < frame.objectCount; i++)
			drawnAs.push_back(frame.objects[i].drawn);
		++revision;
		image = picture(frame);
		return true;
	}

	OATileImage picture(const OASceneFrame &frame) const
	{
		return {reinterpret_cast<const uint8_t *>(pixels),
		        frame.city.width,
		        frame.city.height,
		        0,
		        0,
		        revision};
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
