#include "game/ui/tileview/tilerenderer.h"
#include "tests/test_helpers.h"
#include <SDL_loadso.h>
#include <chrono>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <memory>
#include <thread>

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

static bool checkModule(const char *path, const char *fixture)
{
	std::unique_ptr<void, decltype(&SDL_UnloadObject)> library(SDL_LoadObject(path),
	                                                           SDL_UnloadObject);
	TEST_REQUIRE(library, "Could not load native tile module: {0}", SDL_GetError());
	auto entry = reinterpret_cast<decltype(&openapoc_tile_renderer_v1)>(
	    SDL_LoadFunction(library.get(), "openapoc_tile_renderer_v1"));
	TEST_REQUIRE(entry, "Missing renderer ABI v1");
	auto api = entry();
	TEST_REQUIRE(api && api->create && api->destroy && api->city && api->object,
	             "Voxel module must supply both passes");
	std::unique_ptr<void, decltype(api->destroy)> view(api->create(fixture), api->destroy);
	TEST_REQUIRE(view, "Could not create a tile view");
	OATileObject obj{OA_UNIT, 3, "TEST", "Idle"};
	OATileImage image{};
	TEST_REQUIRE(api->object(view.get(), &obj, &image), "Expected a model for this pose");
	TEST_REQUIRE(image.width == 2 && image.height == 1 && image.x == -9 && image.y == 7 &&
	                 image.rgba && !std::memcmp(image.rgba, "abcdefgh", 8),
	             "Model offset, dimensions or RGBA bytes changed");
	obj.facing = 4;
	TEST_REQUIRE(!api->object(view.get(), &obj, &image), "An unknown facing must draw classic");
	obj.facing = 3;
	obj.pose = "Prone";
	TEST_REQUIRE(!api->object(view.get(), &obj, &image), "An unknown pose must draw classic");

	// A solid tile at (0,0,2) projects its roof centre to (0,-32) relative
	// to the map origin. Exercise the actual ABI without private game data.
	std::vector<OACityTile> tiles(960);
	std::memset(tiles[1].sprite, 1, sizeof(tiles[1].sprite));
	std::memset(tiles[1].solid, 1, sizeof(tiles[1].solid));
	std::vector<int32_t> layout(100000);
	layout[20000] = 1;
	uint8_t palette[256 * 4] = {0, 0, 0, 0, 123, 87, 41, 255};
	OACityFrame frame{tiles.data(), layout.data(), nullptr, 0, palette, 0, 123, 97, 60, 58};
	using namespace std::chrono_literals;
	auto waitForFrame = [&]()
	{
		auto deadline = std::chrono::steady_clock::now() + 10s;
		while (!api->city(view.get(), &frame, &image))
		{
			if (std::chrono::steady_clock::now() >= deadline)
				return false;
			std::this_thread::sleep_for(5ms);
		}
		return true;
	};
	auto layerAt = [&](int x, int y)
	{
		x -= image.x;
		y -= image.y;
		if (!image.rgba || x < 0 || y < 0 || x >= image.width || y >= image.height)
			return -1;
		return int(image.rgba[(y * image.width + x) * 4 + 3]);
	};
	TEST_REQUIRE(waitForFrame() && layerAt(60, 26) == 3 && layerAt(8, 26) == 0,
	             "Expected an isolated third-floor tile at the game projection");
	auto revision = image.revision;
	frame.originX += 41;
	frame.originY -= 7;
	TEST_REQUIRE(api->city(view.get(), &frame, &image) && image.revision == revision &&
	                 layerAt(101, 19) == 3 && layerAt(60, 26) == 0,
	             "A small pan must translate the existing image immediately");
	layout[20000] = 0;
	TEST_REQUIRE(waitForFrame() && image.revision != revision && layerAt(101, 19) == 0,
	             "Removed scenery must disappear on the next accepted frame");
	return true;
}

// A red square lying flat, four units up, with one open mount.
static void writeModels(const std::filesystem::path &directory)
{
	std::filesystem::create_directories(directory);
	std::ofstream out(directory / "models.dat", std::ios::binary);
	out << "OAL2\nmodel HULL 0 4 128 6 152 0\npart 0 0 0 6 0 1 0 0 0 1 0 0 0 0\n"
	       "slot 3 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1\n\n";
	for (int i = 0; i < 4; i++)
	{
		const float vertex[] = {i & 1 ? 8.f : -8.f, 4, i & 2 ? 8.f : -8.f, 0, 1, 0, 0, 0};
		out.write(reinterpret_cast<const char *>(vertex), sizeof(vertex));
	}
	const uint32_t indices[] = {0, 1, 2, 2, 1, 3};
	out.write(reinterpret_cast<const char *>(indices), sizeof(indices));
}

static bool checkScene(const char *path)
{
	std::unique_ptr<void, decltype(&SDL_UnloadObject)> library(SDL_LoadObject(path),
	                                                           SDL_UnloadObject);
	TEST_REQUIRE(library, "Could not load the 3D module: {0}", SDL_GetError());
	auto entry = reinterpret_cast<decltype(&openapoc_tile_renderer_v2)>(
	    SDL_LoadFunction(library.get(), "openapoc_tile_renderer_v2"));
	TEST_REQUIRE(entry, "Missing renderer ABI v2");
	auto api = entry();
	TEST_REQUIRE(api && api->frameSize == sizeof(OASceneFrame) &&
	                 api->objectSize == sizeof(OASceneObject),
	             "The module and the game disagree about the frame");

	// Flat ground around one square model.
	std::vector<OACityTile> tiles(960);
	std::memset(tiles[1].sprite, 1, sizeof(tiles[1].sprite));
	std::memset(tiles[1].solid, 1, sizeof(tiles[1].solid));
	std::vector<int32_t> layout(100000);
	for (int y = 40; y < 60; y++)
		std::fill_n(layout.begin() + y * 100 + 40, 20, 1);
	uint8_t palette[256 * 4] = {0, 0, 0, 0, 120, 120, 120, 255};
	const uint8_t green[] = {0, 255, 0, 255};
	const OAMount unknown{"NOTHING", 3};
	OASceneObject object{};
	object.health = 1;
	object.id = "VEHICLE_1";
	object.type = "HULL";
	object.position[0] = object.position[1] = 1600;
	object.position[2] = object.shadow = 16;
	std::fill_n(object.tint, 4, 255);
	object.sprite = {green, 1, 1, -.5f, -.5f, 1};
	const OALight blast{{1580, 1600, 24}, {0, 0, 0}, {1, .6f, .2f}, 110};
	OASceneFrame frame{};
	frame.city = {tiles.data(), layout.data(), nullptr, 0, palette, 0, 160, 120, 0, 0};
	frame.yaw = 45;
	frame.pitch = 30;
	frame.scale = 4;
	frame.center[0] = frame.center[1] = 1600;
	frame.center[2] = 16;
	frame.cut = 2000;
	frame.objects = &object;
	frame.objectCount = 1;
	frame.dynamic = 1;
	frame.hour = 12;
	frame.dayPalette = frame.duskPalette = palette;
	OATileImage image{};
	using namespace std::chrono_literals;
	auto waitForScene = [&](void *view)
	{
		auto deadline = std::chrono::steady_clock::now() + 60s;
		while (!api->scene(view, &frame, &image))
		{
			if (std::chrono::steady_clock::now() >= deadline)
				return false;
			std::this_thread::sleep_for(20ms);
		}
		return true;
	};
	auto at = [&](int x, int y) { return image.rgba + (y * image.width + x) * 4; };
	auto sum = [&](int x, int y) { return at(x, y)[0] + at(x, y)[1] + at(x, y)[2]; };

	const auto folder = std::filesystem::temp_directory_path() / "openapoc-scene-fixture";
	std::filesystem::remove_all(folder);
	writeModels(folder);
	{
		std::unique_ptr<void, decltype(api->destroy)> view(api->create(folder.string().c_str()),
		                                                   api->destroy);
		TEST_REQUIRE(view && waitForScene(view.get()), "Expected a 3D frame");
		TEST_REQUIRE(image.width == 160 && image.height == 120, "The frame has the wrong size");
		// The square floats four library units, or 4.9 map units, above its position.
		const auto red = at(80, 60 - 14);
		TEST_REQUIRE(object.drawn == OA_DRAWN_MODEL && red[0] > 2 * red[1] && red[0] > 2 * red[2],
		             "Expected the red model above its position: {0} {1} {2}", red[0], red[1],
		             red[2]);
		const int noon = sum(20, 60);
		frame.hour = 0;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Night must draw");
		const int night = sum(20, 60), dark = sum(60, 60);
		TEST_REQUIRE(night > 0 && night < noon * 2 / 3, "Night {0} must be darker than noon {1}",
		             night, noon);
		frame.lights = &blast;
		frame.lightCount = 1;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && sum(60, 60) > dark * 5 / 4,
		             "A blast must light the ground beside it");
		// The wrong equipment would mislead, so the whole craft falls back.
		object.mounts = &unknown;
		object.mountCount = 1;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && object.drawn == OA_DRAWN_SPRITE,
		             "A craft with an unknown fitting must keep its classic picture");
	}
	std::filesystem::remove(folder / "models.dat");
	{
		std::unique_ptr<void, decltype(api->destroy)> view(api->create(folder.string().c_str()),
		                                                   api->destroy);
		TEST_REQUIRE(view, "Could not create a view without models");
		for (int i = 0; i < 100; i++)
		{
			TEST_REQUIRE(!api->scene(view.get(), &frame, &image),
			             "Without models the view must stay classic");
			std::this_thread::sleep_for(50ms);
		}
	}
	std::filesystem::remove_all(folder);
	return true;
}

int main(int argc, char **argv)
{
	// The framework's own options follow the modules.
	const bool scene = argc > 3 && std::strncmp(argv[3], "--", 2);
	return argc >= 3 && checkModule(argv[1], argv[2]) && (!scene || checkScene(argv[3]))
	           ? EXIT_SUCCESS
	           : EXIT_FAILURE;
}
