#include "game/ui/tileview/battlerenderer.h"
#include "library/vec.h"
#include "tests/test_helpers.h"
#include <SDL_loadso.h>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <memory>
#include <random>
#include <thread>

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

// A new folder for one test, removed with it. Other runs may be using their own.
struct Folder
{
	std::filesystem::path path;
	Folder()
	{
		std::random_device random;
		do
			path = std::filesystem::temp_directory_path() /
			       ("openapoc-tile-renderer-" + std::to_string(random()));
		while (!std::filesystem::create_directory(path));
	}
	~Folder()
	{
		std::error_code ignored;
		std::filesystem::remove_all(path, ignored);
	}
	Folder(const Folder &) = delete;
	Folder &operator=(const Folder &) = delete;
};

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
		// The first frame loads Mesa and LLVM, which can take over 10 s from a slow disk.
		auto deadline = std::chrono::steady_clock::now() + 60s;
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

// A red square lying flat, four units up, with one open mount and an engine inside. The
// light of its nozzle, its gun and its lamps is blue and well above it.
static void writeModels(const std::filesystem::path &directory)
{
	std::filesystem::create_directories(directory);
	std::ofstream out(directory / "models.dat", std::ios::binary);
	const std::string place = " 1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1\n", mesh = " 0 4 128 6 152 0\n",
	                  part = "part 0 0 0 6 0 1 0 0 0 1 0 0 0 0 0\n";
	out << "OAL3\nmodel HULL" << mesh << part << "slot 3 0" << place << "slot 4 1" << place
	    << "size -8 4 -8 8 4 8\nend 0 12 0\nend 0 12 0\nend 0 12 0\nend 0 12 0\n"
	       "exhaust 0 12 0\n"
	    << "model UFO" << mesh << part << "port 1 3 -2 5\n"
	    << "model GUN" << mesh << part << "weapon gun 4 0 0 1\nmuzzle 0 12 0\n"
	    << "model TWIN" << mesh << part << "weapon gun 1 0 0 1\nmuzzle -2 0 6\nmuzzle 2 0 6\n"
	    << "model ENGINE" << mesh << part << "move flame 0 2" << place << "model LAMPS" << mesh
	    << part
	    << "device lamps 0 0 1\n"
	    // From afar it is green, with an error of a tenth of a unit.
	    << "model LEVELS" << mesh << part << "part 1 .1 0 6 0 0 1 0 0 1 0 0 0 0 0\n";
	for (auto shape : {"flame", "flash", "shield"})
		out << "model effect:" << shape << " 152 4 128 6 280 0\n";
	// A textured square with a socket five units to port and one internal socket.
	out << "model PREVIEW 152 4 128 6 280 2\npart 0 0 0 6 1 1 1 1 0 1 0 0 0 0 0\n"
	       "slot 3 0 1 0 0 0 0 1 0 0 0 0 1 0 5 0 0 1\nslot 4 1"
	    << place << "people 301\n\n";
	for (int i = 0; i < 4; i++)
	{
		const float vertex[] = {i & 1 ? 8.f : -8.f, 4, i & 2 ? 8.f : -8.f, 0, 1, 0, 0, 0};
		out.write(reinterpret_cast<const char *>(vertex), sizeof(vertex));
	}
	const uint32_t indices[] = {0, 1, 2, 2, 1, 3};
	out.write(reinterpret_cast<const char *>(indices), sizeof(indices));
	// Light is a flat square of one unit, with its picture spread over it.
	for (int i = 0; i < 4; i++)
	{
		const float u = float(i & 1), v = float(i / 2),
		            vertex[] = {u * 2 - 1, 0, v * 2 - 1, 0, 1, 0, u, v};
		out.write(reinterpret_cast<const char *>(vertex), sizeof(vertex));
	}

	// RGB colour (2x2 and 1x1), surface and normal (1x1 each).
	for (int i = 0; i < 5; ++i)
		out.write("\xff\0\0", 3);
	out.write("\0\xff\0\x80\x80\xff", 6);

	// A small red plate on one bone, four units above its feet. Walk moves it forward
	// fourteen units in two seconds. Slam and death lower it to the ground.
	// An offset always comes with one length, as in the packs, so death has a time of its own.
	const std::string walker =
	    R"({"format":2,"names":["root"],"clips":{},"models":{"overspawn":{)"
	    R"("kind":"alien","rig":"own","art":"","hands":1,"covers":["VEHICLETYPE_OVERSPAWN"],)"
	    R"("nodes":[[0,-1,0,0,0,0,0,0,1,1,1,1]],"skins":[[[0],280]],)"
	    R"("vertices":[0,4],"indices":[256,6],"pictures":[280,0],"errors":[],)"
	    R"("parts":[["body",0,0,0,0,6,0,1,0,0,0,1,0,0,0,1]],)"
	    R"("clips":{"idle":[2,[]],"walk":[2,[[0,0,2,344,352,0]]],)"
	    R"("slam":[2,[[0,0,2,344,376,0]]],"dead":[0,[[0,0,1,400,388,0]]]}}}})";
	const uint32_t length = uint32_t(walker.size());
	out.write(reinterpret_cast<const char *>(&length), sizeof(length));
	out << walker;
	for (int i = 0; i < 4; i++)
	{
		const float vertex[] = {
		    i & 1 ? 3.f : -3.f, 4, i & 2 ? 3.f : -3.f, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0};
		out.write(reinterpret_cast<const char *>(vertex), sizeof(vertex));
	}
	out.write(reinterpret_cast<const char *>(indices), sizeof(indices));
	const float bones[] = {1, 0, 0, 0, 0, 1, 0, 0,  0, 0, 1, 0, 0,  0, 0, 1,
	                       0, 2, 0, 0, 0, 0, 0, 14, 0, 0, 0, 0, -3, 0, 0};
	out.write(reinterpret_cast<const char *>(bones), sizeof(bones));
}

static bool checkScene(const char *path)
{
	std::unique_ptr<void, decltype(&SDL_UnloadObject)> library(SDL_LoadObject(path),
	                                                           SDL_UnloadObject);
	TEST_REQUIRE(library, "Could not load the 3D module: {0}", SDL_GetError());
	auto entry = reinterpret_cast<decltype(&openapoc_tile_renderer_v5)>(
	    SDL_LoadFunction(library.get(), "openapoc_tile_renderer_v5"));
	TEST_REQUIRE(entry && !SDL_LoadFunction(library.get(), "openapoc_tile_renderer_v4") &&
	                 !SDL_LoadFunction(library.get(), "openapoc_tile_renderer_v3") &&
	                 !SDL_LoadFunction(library.get(), "openapoc_tile_renderer_v2"),
	             "The live city must expose ABI v5 only");
	auto api = entry();
	TEST_REQUIRE(api && api->frameSize == sizeof(OASceneFrame) &&
	                 api->objectSize == sizeof(OASceneObject) && api->strike,
	             "The module and the game disagree about the frame");

	// Flat ground around one square model.
	std::vector<OACityTile> tiles(960);
	std::memset(tiles[1].sprite, 1, sizeof(tiles[1].sprite));
	std::memset(tiles[1].solid, 1, sizeof(tiles[1].solid));
	std::vector<int32_t> layout(100000);
	for (int y = 40; y < 60; y++)
		std::fill_n(layout.begin() + y * 100 + 40, 20, 1);
	uint8_t palette[256 * 4] = {0, 0, 0, 0, 120, 120, 120, 255};
	// Red as well, for the tall city. The frame keeps pointing at it until the end.
	uint8_t colours[256 * 4] = {0, 0, 0, 0, 120, 120, 120, 255, 200, 30, 30, 255};
	const uint8_t green[] = {0, 255, 0, 255};
	const OAMount unknown{"NOTHING", 3, -1};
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
	frame.objects = &object;
	frame.objectCount = 1;
	frame.dynamic = 1;
	frame.hour = 12;
	frame.dayPalette = frame.duskPalette = palette;
	frame.untouched = layout.data();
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

	const Folder owned;
	const auto &folder = owned.path;
	writeModels(folder);
	{
		auto preview = reinterpret_cast<decltype(&openapoc_model_preview_v1)>(
		    SDL_LoadFunction(library.get(), "openapoc_model_preview_v1"));
		TEST_REQUIRE(preview && preview(), "Missing offscreen model preview");
		auto service = preview();
		std::unique_ptr<void, decltype(service->destroy)> context(
		    service->create(folder.string().c_str()), service->destroy);
		TEST_REQUIRE(context, "Preview should open before the map");
		std::vector<uint8_t> pixels(258 * 315 * 4);
		const OAMount kit[] = {{"INTERNAL", 4, -1}, {"PREVIEW", 3, -1}};
		OAPreview view{};
		view.type = "PREVIEW";
		view.equipment = 1;
		view.yaw = 90;
		view.pitch = 124;
		view.zoom = 1;
		auto draw = [&](const OAMount *items, int count)
		{
			view.mounts = items;
			view.count = count;
			return service->draw(context.get(), &view, 258, 315, pixels.data());
		};
		auto alpha = [&](int x) { return pixels[(157 * 258 + x) * 4 + 3]; };
		TEST_REQUIRE(draw(kit, 2) && alpha(74) && alpha(129) && !alpha(184),
		             "The fitted weapon should appear only to port");
		TEST_REQUIRE(draw(kit, 1) && !alpha(74) && alpha(129),
		             "Removing the weapon should leave just the hull");
		view.yaw += 180;
		TEST_REQUIRE(draw(kit, 2) && !alpha(74) && alpha(184),
		             "Rotation should reverse the visible mount");
		TEST_REQUIRE(!draw(&unknown, 1), "A missing external weapon must keep Classic art");
	}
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
		// The hull centre is four library units above its pivot. Keep the camera and
		// position fixed so a cached full-size frame cannot pass for a crossing.
		{
			auto ship = object;
			ship.position[2] = 40;
			ship.shadow = -1;
			ship.mountCount = -1;
			frame.objects = &ship;
			const auto sizeAt = [&](int direction, float seconds)
			{
				ship.crossing = direction;
				ship.crossed = seconds;
				if (!api->scene(view.get(), &frame, &image) || ship.drawn != OA_DRAWN_MODEL)
					return -1.f;
				return (ship.drawCenter[2] - ship.position[2]) / (4 * std::sqrt(1.5f));
			};
			for (int way : {-1, 1})
				TEST_REQUIRE(std::abs(sizeAt(way, 0) - .15625f) < .001f &&
				                 std::abs(sizeAt(way, .2f) - .5f) < .001f &&
				                 std::abs(sizeAt(way, .6f) - 1) < .001f,
				             "Ship size must follow the gate curve in both directions");
			TEST_REQUIRE(std::abs(sizeAt(0, 0) - 1) < .001f, "Ordinary ships stay full size");
			frame.objects = &object;
		}
		{
			OAWalker walker{};
			auto actor = object;
			actor.sprite.y += 24;
			walker.shadow = walker.lower = actor.sprite;
			walker.lower.x -= 5;
			walker.shadow.x += 5;
			actor.walker = &walker;
			actor.type = "VEHICLETYPE_OVERSPAWN";
			actor.position[2] += 24; // middle of a three-storey walker
			actor.mountCount = -1;
			actor.road = 1;
			frame.objects = &actor;
			auto model = [&](int x, int y)
			{
				return api->scene(view.get(), &frame, &image) && actor.drawn == OA_DRAWN_MODEL &&
				       at(x, y)[0] > 2 * at(x, y)[1];
			};
			const auto greenAt = [&](int x) { return at(x, 60)[1] > 2 * at(x, 60)[0]; };
			TEST_REQUIRE(model(80, 45) && !greenAt(66) && !greenAt(80) && !greenAt(94),
			             "The idle walker must replace all three sprite layers on the road");
			const int unshaded = sum(105, 46);
			walker.action = OA_WALKER_WALK;
			walker.phase = .5f;
			TEST_REQUIRE(model(100, 35) && sum(105, 46) < unshaded * .8,
			             "Half a stride north must move the bone and its shadow");
			const auto revision = image.revision;
			frame.seconds += 1;
			TEST_REQUIRE(model(100, 35) && image.revision == revision,
			             "The clock must not advance a held stride");
			walker.phase = 0;
			TEST_REQUIRE(model(80, 45), "Changing the walk phase alone must repaint the city");
			walker.phase = .5f;
			actor.facing = std::acos(0.f);
			TEST_REQUIRE(model(100, 55), "The stride must turn east with the walker");
			const int bright = at(100, 55)[0];
			actor.tint[0] = 128;
			actor.health = .25f;
			TEST_REQUIRE(model(100, 55) && at(100, 55)[0] < bright,
			             "A damaged walker must keep its model and stun tint");
			actor.tint[0] = 255;
			walker.action = OA_WALKER_SLAM;
			TEST_REQUIRE(model(80, 50), "The slam follows the attack phase");
			actor.health = 0;
			TEST_REQUIRE(model(80, 55), "A wreck must use the dead pose");
			actor.type = "MISSING_WALKER";
			TEST_REQUIRE(api->scene(view.get(), &frame, &image) && actor.drawn == OA_DRAWN_SPRITE &&
			                 greenAt(66) && greenAt(80) && greenAt(94),
			             "A missing walker must use all three sprite layers");
			walker.lower.x -= 5;
			TEST_REQUIRE(api->scene(view.get(), &frame, &image) && greenAt(52) && !greenAt(66),
			             "Moving one sprite layer alone must repaint the city");
			frame.objects = &object;
			frame.seconds = 0;
			TEST_REQUIRE(api->scene(view.get(), &frame, &image) &&
			                 at(80, 46)[0] > 2 * at(80, 46)[1],
			             "Skinning must not affect the next rigid hull");
		}
		// Force a failed renderbuffer allocation without requesting a large pixel buffer.
		auto wide = frame;
		wide.city.width = 1 << 18;
		wide.city.height = 1;
		TEST_REQUIRE(!api->scene(view.get(), &wide, &image), "Oversize city must fall back");
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && sum(20, 60) == noon,
		             "City must recover its original picture on the next valid frame");
		const int normal = at(80, 46)[0];
		object.tint[0] = object.tint[1] = 128;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && object.drawn == OA_DRAWN_MODEL &&
		                 at(80, 46)[0] < normal,
		             "A stunned hull must keep its model and darken");
		object.tint[0] = object.tint[1] = 255;
		object.health = 0;
		object.mountCount = -1;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && object.drawn == OA_DRAWN_SPRITE,
		             "A wreck without a damaged hull must use its sprite");
		object.health = 1;
		// An aircraft using its sprite still casts the hull's shadow.
		object.mountCount = OA_SHADOW_ONLY;
		object.position[2] = 36;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && object.drawn == OA_DRAWN_SPRITE,
		             "A shadow-only hull must keep its sprite");
		// The noon sun throws it to the upper right.
		const int shadow = sum(105, 45);
		object.shadow = -1;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && sum(105, 45) > shadow * 3 / 2,
		             "The sprite craft must darken the ground only with a valid shadow");
		object.mountCount = 0;
		object.position[2] = object.shadow = 16;
		frame.hour = 0;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Night must draw");
		const int night = sum(20, 60), dark = sum(60, 60);
		TEST_REQUIRE(night > 0 && night < noon * 2 / 3, "Night {0} must be darker than noon {1}",
		             night, noon);
		// Equipment works as the game's state says, and only for a player who may know it.
		auto shown = [&](int channel = 2)
		{
			int total = 0;
			if (!api->scene(view.get(), &frame, &image))
				return -1;
			for (int y = 5; y < 32; y++)
				for (int x = 60; x < 100; x++)
					total += at(x, y)[channel];
			return total;
		};
		OAMount fitted[] = {{"GUN", 3, -1}, {"ENGINE", 4, -1}, {"LAMPS", -1, -1}};
		object.mounts = fitted;
		object.mountCount = 2;
		frame.seconds = .5;
		object.mountCount = -1;
		const int bare = shown();
		object.mountCount = 2;
		const int still = shown();
		TEST_REQUIRE(object.drawn == OA_DRAWN_MODEL && still >= 0, "Expected a fitted craft");
		fitted[0].shot = 0;
		const int flash = shown();
		TEST_REQUIRE(flash > still + 1000 && shown() == flash,
		             "A shot must flash, and hold while the clock stands: {0} {1}", still, flash);
		auto fireEntry = reinterpret_cast<decltype(&openapoc_tile_fire_v1)>(
		    SDL_LoadFunction(library.get(), "openapoc_tile_fire_v1"));
		TEST_REQUIRE(fireEntry && fireEntry(), "Missing City firing extension");
		const auto fire = fireEntry();
		OAMount twin{"TWIN", 3, 0};
		OAFire round{&twin, {1700, 1600, 16.4f}, 0, 1};
		float tip[3];
		TEST_REQUIRE(fire->muzzle(view.get(), 0, &object, &round, tip) &&
		                 std::abs(tip[0] - 1606) < .01f && std::abs(tip[1] - 1602) < .01f,
		             "A north-facing craft must turn its first barrel east");
		round.barrel = 1;
		TEST_REQUIRE(fire->muzzle(view.get(), 0, &object, &round, tip) &&
		                 std::abs(tip[0] - 1606) < .01f && std::abs(tip[1] - 1598) < .01f,
		             "The next shot must leave the other barrel");
		object.mountCount = -1;
		TEST_REQUIRE(fire->muzzle(view.get(), 0, &object, &round, tip) &&
		                 std::abs(tip[0] - 1606) < .01f && std::abs(tip[1] - 1598) < .01f &&
		                 shown() == bare,
		             "A craft must fire from a gun that the player may not see");
		object.mountCount = 2;
		object.type = "UFO";
		twin.slot = 1;
		TEST_REQUIRE(fire->muzzle(view.get(), 0, &object, &round, tip) &&
		                 std::abs(tip[0] - 1597) < .01f && std::abs(tip[1] - 1595) < .01f,
		             "A hull without mounts must fire from its port: {0} {1}", tip[0], tip[1]);
		twin.slot = 0;
		TEST_REQUIRE(!fire->muzzle(view.get(), 0, &object, &round, tip),
		             "A port must serve only its own slot");
		object.type = "HULL";
		twin.slot = 4;
		TEST_REQUIRE(!fire->muzzle(view.get(), 0, &object, &round, tip),
		             "A hidden mount has no visible muzzle");
		fitted[0].shot = 3;
		TEST_REQUIRE(shown() == still, "A flash must end");
		object.thrust = 1;
		TEST_REQUIRE(shown() > still + 1000, "A hidden engine must burn at the craft's nozzle");
		const int jet = shown(0);
		object.burner = 1;
		TEST_REQUIRE(shown(0) > jet + 1000, "A fast craft must burn with a full, warm flame");
		object.mountCount = -1;
		TEST_REQUIRE(shown() == still, "Unknown equipment must not show by its light");
		object.thrust = object.burner = 0;
		object.mountCount = 3;
		TEST_REQUIRE(shown() > still + 1000, "The lamps of a device must flash");
		object.mountCount = 0;
		object.shield = 1;
		const int shield = shown();
		object.hit = 1;
		TEST_REQUIRE(shield > still && shown() > shield,
		             "A shield must show, and more when struck");
		object.shield = object.hit = 0;
		// The red square hides the grey ground until it cloaks.
		shown();
		const int solid = at(80, 60 - 14)[1];
		object.tint[3] = 95;
		shown();
		const int cloaked = at(80, 60 - 14)[1];
		TEST_REQUIRE(object.drawn == OA_DRAWN_MODEL && cloaked > solid,
		             "The ground must show through a cloaked craft: {0} {1}", solid, cloaked);
		object.tint[3] = 255;
		// The simpler shape serves up to 7.5 pixels to a unit, and takes over again below 6.5.
		// These are the answers of choose() in models/tiers.js.
		object.type = "LEVELS";
		const std::pair<double, bool> zooms[] = {{8, false},   {7, false},  {6.6, false},
		                                         {6.4, true},  {7.4, true}, {7, true},
		                                         {7.6, false}, {7.4, false}};
		for (auto [scale, simpler] : zooms)
		{
			frame.scale = scale;
			TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Every zoom must draw");
			const auto pixel = at(80, 60 - int(3.5 * scale));
			TEST_REQUIRE((pixel[1] > pixel[0]) == simpler,
			             "Expected the {0} shape at {1} pixels to a unit: {2} {3}",
			             simpler ? "simpler" : "full", scale, pixel[0], pixel[1]);
		}
		frame.scale = 4;
		object.type = "HULL";
		frame.lights = &blast;
		frame.lightCount = 1;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && sum(60, 60) > dark * 5 / 4,
		             "A blast must light the ground beside it");
		// The wrong equipment would mislead, so the whole craft falls back.
		object.mounts = &unknown;
		object.mountCount = 1;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && object.drawn == OA_DRAWN_SPRITE,
		             "A craft with an unknown fitting must keep its classic picture");

		// At 45/30 a step of (24,24,24) is straight toward the eye. The two
		// vehicles cover the same pixel, well clear of one another and the ground.
		OASceneObject pair[] = {object, object};
		auto vehicles = frame;
		vehicles.objects = pair;
		vehicles.objectCount = 2;
		vehicles.hour = 12;
		vehicles.lightCount = 0;
		for (auto &craft : pair)
		{
			craft.mountCount = -1;
			craft.shadow = -1;
			craft.type = nullptr;
			craft.position[2] += 24;
		}
		vehicles.center[2] += 24;
		pair[1].id = "VEHICLE_2"; // sorting by ID alone would put the far vehicle in front
		for (auto &v : pair[0].position)
			v += 24;
		const uint8_t blue[] = {0, 0, 255, 255};
		pair[1].sprite = {blue, 1, 1, -.5f, -.5f, 2};
		const auto overlap = [&](const char *kind, int y)
		{
			TEST_REQUIRE(api->scene(view.get(), &vehicles, &image), "Expected overlapping {0}",
			             kind);
			const std::vector<uint8_t> first(image.rgba,
			                                 image.rgba + image.width * image.height * 4);
			std::swap(pair[0], pair[1]);
			TEST_REQUIRE(api->scene(view.get(), &vehicles, &image), "Expected reversed {0}", kind);
			std::swap(pair[0], pair[1]);
			TEST_CHECK(!std::memcmp(first.data(), image.rgba, first.size()),
			           "Reversing {0} changed the picture", kind);
			const auto pixel = first.data() + (y * image.width + 80) * 4;
			TEST_CHECK(pixel[1] > pixel[0] && pixel[1] > pixel[2],
			           "{0} must show green in front: {1} {2} {3}", kind, pixel[0], pixel[1],
			           pixel[2]);
			if (pair[0].type)
			{
				vehicles.objectCount = 1;
				TEST_REQUIRE(api->scene(view.get(), &vehicles, &image), "Expected the near cloak");
				TEST_CHECK(std::memcmp(pixel, at(80, y), 3), "{0} must show through the cloak",
				           kind);
				vehicles.objectCount = 2;
			}
			return true;
		};
		TEST_REQUIRE(overlap("sprites", 60), "Sprite draw failed");
		pair[0].type = "LEVELS"; // green at this scale
		pair[0].tint[3] = pair[1].tint[3] = 128;
		pair[1].type = "HULL"; // red
		TEST_REQUIRE(overlap("cloaks", 46), "Cloak draw failed");
		pair[1].type = nullptr;
		pair[1].sprite.y -= 5;
		TEST_REQUIRE(overlap("cloak and sprite", 46), "Mixed draw failed");
		// The game puts the small blasts of a falling craft within 0.3 tile of it, also behind its
		// centre. As in Classic, the craft must not cover them.
		pair[1].sprite.y += 5;
		pair[0].tint[3] = pair[1].tint[3] = 255;
		pair[0].id = nullptr;
		pair[0].type = nullptr;
		for (float behind : {0.f, 4.8f})
		{
			for (int axis = 0; axis < 3; axis++)
				pair[0].position[axis] = pair[1].position[axis] - behind;
			TEST_REQUIRE(overlap("a blast and its craft", 60), "Blast draw failed");
		}
		// At the lowest pitch a blast 0.3 tile behind on both axes still covers the centre.
		vehicles.pitch = 9;
		pair[0].position[0] = pair[1].position[0] - 9.6f;
		pair[0].position[1] = pair[1].position[1] - 9.6f;
		pair[0].position[2] = pair[1].position[2] - 3.2f;
		TEST_REQUIRE(overlap("a low-angle blast and its craft", 61), "Low blast draw failed");
	}
	// A tower and a hill of the original city, red on grey ground, in front of a vehicle. From
	// low and close they must keep their full height, whether or not there is a vehicle.
	{
		const auto paint = [&](int id, int colour)
		{
			std::memset(tiles[id].sprite, colour, sizeof(tiles[id].sprite));
			std::memset(tiles[id].solid, 1, sizeof(tiles[id].solid));
		};
		const int tower[] = {908, 907, 906, 904, 908, 907, 896}, soil = 2, slope = 60;
		for (int id : {908, 907, 906, 904, 896, soil, slope})
			paint(id, 2);
		for (int i = 0; i < 16384; i++)
			tiles[slope].solid[i] = i % 32 / 2 >= i / 1024;
		for (int z = 1; z <= 7; z++)
			layout[z * 10000 + 5252] = tower[z - 1];
		for (int z = 1; z <= 4; z++)
			layout[z * 10000 + 5054] = soil;
		layout[5 * 10000 + 5054] = slope;
		frame.dayPalette = frame.duskPalette = frame.city.palette = colours;
		frame.city.width = 320;
		frame.city.height = 280;
		frame.pitch = 12;
		frame.scale = 1.5;
		frame.hour = 12;
		frame.lightCount = object.mountCount = 0;
		std::unique_ptr<void, decltype(api->destroy)> view(api->create(folder.string().c_str()),
		                                                   api->destroy);
		TEST_REQUIRE(view && waitForScene(view.get()), "Expected a city with a tower and a hill");
		const auto red = [&](double x, double y, double z)
		{
			// CityCamera::project(), where a height is drawn sqrt(2 / 3) as long.
			const double turn = std::sqrt(.5), pitch = std::acos(-1.) * frame.pitch / 180;
			x -= frame.center[0];
			y -= frame.center[1];
			const auto pixel =
			    at(int(160 + frame.scale * (x - y) * turn),
			       int(140 + frame.scale *
			                     ((x + y) * turn * std::sin(pitch) -
			                      (z - frame.center[2]) * std::sqrt(2. / 3) * std::cos(pitch))));
			return pixel[0] > 1.5 * pixel[1];
		};
		for (int vehicles : {0, 1})
		{
			frame.objectCount = vehicles;
			TEST_REQUIRE(api->scene(view.get(), &frame, &image), "The tall city must draw");
			TEST_REQUIRE(!red(1600, 1680, 60), "The ground must not pass for a building");
			for (int z : {100, 120})
				TEST_REQUIRE(red(1680, 1680, z), "The tower is missing at height {0} of 120", z);
			for (int z : {50, 84})
				TEST_REQUIRE(red(1744, 1616, z), "The hill is missing at height {0} of 88", z);
		}

		// Skip the fade pass while resizing away and back. The same tower must
		// still blend into the colour texture used for the final picture.
		std::vector<uint8_t> faded(layout.size());
		for (int z = 1; z <= 7; z++)
			faded[z * 10000 + 5252] = 1;
		OAFade fade{1, 0};
		frame.faded = faded.data();
		frame.fades = &fade;
		frame.fadeCount = 1;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Expected a hidden tower");
		const int hidden = at(160, 75)[0];
		fade.opacity = .5f;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Expected a translucent tower");
		const int before = at(160, 75)[0];
		TEST_REQUIRE(before != hidden, "The tower must affect the sampled pixel");
		frame.faded = nullptr;
		frame.fadeCount = 0;
		for (int width : {360, 320})
		{
			frame.city.width = width;
			TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Expected a resized city");
		}
		frame.faded = faded.data();
		frame.fadeCount = 1;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Expected the tower to fade again");
		TEST_CHECK(at(160, 75)[0] == before, "Faded tower before resize {0}, after {1}, hidden {2}",
		           before, at(160, 75)[0], hidden);
		frame.faded = nullptr;
		frame.fades = nullptr;
		frame.fadeCount = 0;

		// The top of the tower starts falling. Pan away on pause, long enough
		// for the debounce and a rebuild, then return to the same falling part.
		const int cell = 75252;
		layout[cell] = 0;
		frame.collapsing = 1;
		OASceneObject part{};
		part.cell = cell + 1;
		part.position[0] = part.position[1] = 1680;
		part.position[2] = 116;
		part.sprite = object.sprite;
		frame.objects = &part;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && !part.sprite.rgba,
		             "The original mesh must supply the falling part");
		frame.center[0] += 800;
		frame.objectCount = 0;
		for (int i = 0; i < 30; i++)
		{
			std::this_thread::sleep_for(100ms);
			TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Expected a panned frame");
		}
		frame.center[0] -= 800;
		frame.objectCount = 1;
		part.sprite = object.sprite;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Expected the original view");
		TEST_CHECK(!part.sprite.rgba, "Offscreen collapse rebuilt the city and lost the mesh");

		// Once the part is down, adopting the rebuilt city repaints a still view.
		frame.objects = &object;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Expected the settled view");
		const auto revision = image.revision;
		frame.collapsing = 0;
		const auto deadline = std::chrono::steady_clock::now() + 10s;
		while (image.revision == revision && std::chrono::steady_clock::now() < deadline)
		{
			std::this_thread::sleep_for(20ms);
			TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Expected the rebuilt view");
		}
		TEST_CHECK(image.revision != revision, "The city never rebuilt after the collapse");
	}
	// The street from close and low, as one drives along it: a lamp, a transfer tower with a
	// people tube, the Garden of Delights with its leaves, and a tower block. Each has a colour
	// of its own. The view has no perspective, so moving it only moves the picture: as much of
	// each must show wherever the view is centred, in front of it, on it or behind it.
	{
		const auto fill = [&](int id, int colour)
		{ std::memset(tiles[id].sprite, colour, sizeof(tiles[id].sprite)); };
		const auto colour = [&](int index, int r, int g, int b)
		{
			const uint8_t rgba[] = {uint8_t(r), uint8_t(g), uint8_t(b), 255};
			std::memcpy(palette + index * 4, rgba, 4);
		};
		std::fill(layout.begin() + 10000, layout.end(), 0);
		// A lamp is a road tile with a lit pixel at its head.
		const int lamp = 14, garden = 466, block[] = {908, 907, 906, 904, 908, 907, 896};
		fill(lamp, 1);
		fill(15, 4);
		tiles[lamp].sprite[13 * 65 + 56] = 185;
		for (int index : {185, 191, 229})
			colour(index, 230, 210, 20);
		layout[10000 + 4650] = lamp;
		// The tower is three tiles high. The tube leaves it on its top floor.
		for (int z = 1; z <= 3; z++)
		{
			fill(91 - z, 5);
			layout[z * 10000 + 5046] = 91 - z;
		}
		colour(5, 200, 30, 200);
		fill(73, 4);
		colour(4, 30, 30, 220);
		// The glass of the tube's model has inks of its own.
		for (int index : {6, 7, 8, 224})
			colour(index, 30, 30, 220);
		for (int x : {47, 48, 49})
			layout[30000 + 5000 + x] = 73;
		// The Garden's podium, and a part at each corner of the floor above for a leaf to rise.
		layout[10000 + 5445] = garden;
		layout[20000 + 5445] = 441;
		for (int corner : {5344, 5347, 5644, 5647})
			layout[20000 + corner] = 450;
		for (int index = 138; index <= 143; index++)
			colour(index, 30, 200, 200);
		for (int index : {105, 106, 107, 109})
			colour(index, 30, 200, 30);
		for (int z = 1; z <= 7; z++)
			layout[z * 10000 + 5252] = block[z - 1];
		colour(2, 200, 30, 30);
		frame = {};
		frame.city = {tiles.data(), layout.data(), nullptr, 0, palette, 0, 480, 400, 0, 0};
		frame.untouched = layout.data();
		frame.yaw = 45;
		frame.pitch = 12;
		frame.scale = 2;
		frame.center[2] = 56;
		// A vehicle that has none of their colours.
		const uint8_t white[] = {255, 255, 255, 255};
		auto car = object;
		car.type = nullptr;
		car.sprite = {white, 1, 1, -.5f, -.5f, 1};
		frame.objects = &car;
		frame.dynamic = 1;
		frame.hour = 12;
		frame.dayPalette = frame.duskPalette = palette;
		std::unique_ptr<void, decltype(api->destroy)> view(api->create(folder.string().c_str()),
		                                                   api->destroy);
		TEST_REQUIRE(view && waitForScene(view.get()), "Expected a street");
		enum Hue
		{
			Yellow,
			Blue,
			Magenta,
			Green,
			Cyan,
			Red
		};
		const auto is = [](const uint8_t *p, Hue hue)
		{
			const int r = p[0], g = p[1], b = p[2];
			switch (hue)
			{
				case Yellow:
					return r > 60 && 2 * r > 3 * b && 2 * g > 3 * b && 2 * g > r && 2 * r > g;
				case Blue:
					return b > 60 && 2 * b > 3 * r && 2 * b > 3 * g;
				case Magenta:
					return r > 60 && 2 * r > 3 * g && 2 * b > 3 * g && 2 * b > r;
				case Green:
					return g > 60 && 2 * g > 3 * r && 2 * g > 3 * b;
				case Cyan:
					return g > 110 && 2 * g > 3 * r && 2 * b > 3 * r && 2 * b > g;
				default:
					return r > 60 && 2 * r > 3 * g && 2 * r > 3 * b;
			}
		};
		// How many pixels of this colour stand within `reach` of the middle column, and how far
		// up the picture the highest of them is.
		const auto measure = [&](Hue hue, int reach)
		{
			std::pair<int, int> result{0, 0};
			for (int y = 0; y < image.height; y++)
				for (int x = image.width / 2 - reach; x < image.width / 2 + reach; x++)
					if (is(at(x, y), hue) && !result.first++)
						result.second = image.height - y;
			return result;
		};
		struct Thing
		{
			const char *name;
			Hue hue;
			double x, y;
			int reach, top; // in pixels: to either side, and above the ground it stands on
		};
		const Thing things[] = {{"lamp", Yellow, 1616, 1488, 60, 28},
		                        {"people tube", Blue, 1552, 1616, 110, 83},
		                        // Without the tower's socket, the highest blue above.
		                        {"tube beside the tower", Blue, 1552, 1616, 50, 79},
		                        {"transfer tower", Magenta, 1488, 1616, 50, 82},
		                        {"leaves of the Garden", Green, 1472, 1760, 150, 81},
		                        {"podium of the Garden", Cyan, 1472, 1760, 150, 41},
		                        {"tower block", Red, 1680, 1680, 50, 176}};
		for (const auto &thing : things)
			for (int vehicles : {0, 1})
			{
				frame.objectCount = vehicles;
				int whole = 0;
				// Along the line of sight, from views that end behind it to views that end in
				// front of it.
				for (int nearer : {-96, -48, 0, 48, 96})
				{
					frame.center[0] = thing.x + nearer;
					frame.center[1] = thing.y + nearer;
					car.position[0] = float(frame.center[0]);
					car.position[1] = float(frame.center[1]);
					TEST_REQUIRE(api->scene(view.get(), &frame, &image), "The street must draw");
					const auto seen = measure(thing.hue, thing.reach);
					// The ground at the thing is 64 pixels below the middle, since the view looks
					// 40 above it. A step of 48 moves the picture 28 pixels.
					const int top =
					    seen.second - image.height / 2 + 64 - int(std::lround(nearer * .588));
					TEST_REQUIRE(
					    seen.first > 0 && std::abs(top - thing.top) <= 3,
					    "The {0} must reach {1} pixels up, not {2}, when the view ends {3} "
					    "nearer, with {4} vehicles",
					    thing.name, thing.top, top, nearer, vehicles);
					if (!whole)
						whole = seen.first;
					// Glass and gold shine a little differently from place to place.
					TEST_REQUIRE(std::abs(seen.first - whole) <= whole / 10 + 3,
					             "As much of the {0} must show when the view ends {1} nearer: {2} "
					             "pixels, not {3}, with {4} vehicles",
					             thing.name, nearer, whole, seen.first, vehicles);
				}
			}
		frame.objectCount = 0;
		frame.center[0] = 1616;
		frame.center[1] = 1488;
		frame.center[2] = 24;
		frame.collapsing = 1;
		layout[14650] = 15;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Damaged road must draw");
		TEST_CHECK(is(at(240, 200), Blue) && measure(Yellow, 60).first == 0,
		           "The damaged road must replace the standing lamp during collapse");
		frame.dynamic = 1;
		frame.hour = 0;
		layout[14650] = 0;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Destroyed lamp must draw");
		const int darkRoad = sum(240, 220);
		std::unique_ptr<void, decltype(api->destroy)> fresh(api->create(folder.string().c_str()),
		                                                    api->destroy);
		TEST_REQUIRE(fresh && waitForScene(fresh.get()), "Lamp-free street must draw");
		TEST_CHECK(std::abs(darkRoad - sum(240, 220)) <= 3,
		           "A destroyed lamp must not light the pavement");
		frame.collapsing = 0;
		frame.objectCount = 1;
		frame.objects = &object;
		frame.center[0] = frame.center[1] = 1600;
	}
	// The real ruins of Toronto, which lie beside the module. Shots at the foot of the highest one
	// near the city bring it down, and it is down as well in a game that starts from these hits.
	const auto toronto = std::filesystem::path(path).parent_path() / "toronto.bin";
	if (std::filesystem::exists(toronto))
	{
		std::filesystem::copy_file(toronto, folder / "toronto.bin");
		const auto create = [&]
		{
			return std::unique_ptr<void, decltype(api->destroy)>(
			    api->create(folder.string().c_str()), api->destroy);
		};
		// The game keeps them in tiles, and gives them back from those.
		const Vec3<float> tile{32, 32, 16}, border{20, 20, 1};
		std::vector<OARuinHit> hits;
		bool exact = true;
		const auto strike =
		    [&](void *view, Vec3<float> from, Vec3<float> to, float power, Vec3<float> &at)
		{
			const int struck = api->strike(view, &from.x, &to.x, power, &at.x);
			if (power > 0 && struck >= OA_STRUCK_RUIN)
			{
				const Vec3<float> kept = at / tile + border, back = (kept - border) * tile;
				hits.push_back({{back.x, back.y, back.z}, power});
				exact &= back == at;
			}
			return struck;
		};
		// How high the ruins are at a place.
		const auto height = [&](void *view, float x, float y)
		{
			Vec3<float> at{x, y, 0};
			return strike(view, {x, y, 900}, {x, y, 0}, 0, at) == OA_STRUCK_RUIN ? at.z : 0;
		};
		auto view = create();
		TEST_REQUIRE(view && waitForScene(view.get()), "Expected a city among ruins");
		Vec3<float> top{0, 0, 0};
		for (float y = 3300; y < 4200; y += 20)
			for (float x = 0; x < 3200; x += 20)
				if (const float z = height(view.get(), x, y); z > top.z)
					top = {x, y, z};
		TEST_REQUIRE(top.z > 100, "Expected a tower south of the city, not {0} units", top.z);
		frame.center[0] = top.x;
		frame.center[1] = top.y;
		frame.center[2] = top.z / 2;
		frame.pitch = 30;
		frame.scale = 1;
		const auto draw = [&](void *view)
		{
			std::vector<uint8_t> copy;
			if (api->scene(view, &frame, &image))
				copy.assign(image.rgba, image.rgba + image.width * image.height * 4);
			return copy;
		};
		// The part of the pixels that differ.
		const auto differ = [](const std::vector<uint8_t> &a, const std::vector<uint8_t> &b)
		{
			if (a.empty() || a.size() != b.size())
				return 1.;
			int count = 0;
			for (size_t i = 0; i < a.size(); i += 4)
				count += std::abs(a[i] - b[i]) + std::abs(a[i + 1] - b[i + 1]) +
				             std::abs(a[i + 2] - b[i + 2]) >
				         30;
			return count * 4. / double(a.size());
		};
		frame.scale = .2;
		const auto wideWhole = draw(view.get());
		frame.scale = 1;
		const auto whole = draw(view.get());
		Vec3<float> at;
		// A hit through the station lobby or stadium arcade opens that bay all the way
		// through. Adjacent bays must still stop a shot, including after a save reload.
		const auto bays = [&](void *scene, float x, float y, float end, bool intact)
		{
			return strike(scene, {x, y, 32}, {x, end, 32}, 0, at) ==
			           (intact ? OA_STRUCK_RUIN : OA_STRUCK_NOTHING) &&
			       strike(scene, {x + 60, y, 32}, {x + 60, end, 32}, 0, at) == OA_STRUCK_RUIN;
		};
		for (auto bay : {Vec3<float>{1625, 3201, 3310}, Vec3<float>{316, 3820, 3600}})
		{
			TEST_REQUIRE(bays(view.get(), bay.x, bay.y, bay.z, true), "Missing intact bay");
			TEST_REQUIRE(strike(view.get(), {bay.x, bay.y, 32}, {bay.x, bay.z, 32}, 45, at) ==
			                 OA_STRUCK_COLLAPSE,
			             "The bay must lose its supported sections");
			TEST_REQUIRE(bays(view.get(), bay.x, bay.y, bay.z, false), "Wrong bay removed");
		}
		TEST_REQUIRE(strike(view.get(), {top.x, top.y, top.z + 60}, {0, top.y, top.z + 60}, 80,
		                    at) == OA_STRUCK_NOTHING &&
		                 height(view.get(), top.x, top.y) == top.z,
		             "A shot over the ruins must not touch them");
		const float foot = 16 + (top.z - 16) / 3;
		bool collapsed = false;
		for (int i = 0; i < 60 && !collapsed; i++)
		{
			const float aside = float(i % 5 - 2) * 12;
			collapsed =
			    strike(view.get(), {top.x + aside, top.y - 150.3f, foot + .7f},
			           {top.x + aside + .1f, top.y + 150, foot}, 80, at) == OA_STRUCK_COLLAPSE &&
			    height(view.get(), top.x, top.y) < top.z / 2;
		}
		TEST_REQUIRE(collapsed, "{0} hits did not bring the tower down", hits.size());
		TEST_REQUIRE(exact, "The game's units must keep the exact place of a hit");

		// Damaged ground at the edge of the city looks like bare land. It is no new room for ruins.
		const auto untouched = layout;
		frame.untouched = untouched.data();
		std::fill_n(layout.begin() + 9700, 300, 169);
		frame.ruinHits = hits.data();
		frame.ruinHitCount = int(hits.size());
		auto later = create();
		TEST_REQUIRE(later && waitForScene(later.get()), "Expected the city among broken ruins");
		TEST_REQUIRE(bays(later.get(), 1625, 3201, 3310, false) &&
		                 bays(later.get(), 316, 3820, 3600, false),
		             "Reload changed which bays stand");
		for (float y = top.y - 200; y <= top.y + 200; y += 5)
			for (float x = top.x - 200; x <= top.x + 200; x += 5)
				TEST_REQUIRE(height(view.get(), x, y) == height(later.get(), x, y),
				             "The same hits left other ruins at {0}, {1}", x, y);
		// The view that saw it fall ends with the same picture.
		const auto broken = draw(later.get());
		frame.scale = .2;
		const auto wideBroken = draw(later.get());
		frame.scale = 1;
		later.reset();
		TEST_REQUIRE(differ(whole, broken) > .01, "The picture does not show the collapse");
		const auto deadline = std::chrono::steady_clock::now() + 60s;
		double left = 1;
		while ((left = differ(draw(view.get()), broken)) > .001)
		{
			TEST_REQUIRE(std::chrono::steady_clock::now() < deadline,
			             "The ruins fell to another picture: {0} of it differs", left);
			frame.seconds += .5;
			std::this_thread::sleep_for(20ms);
		}
		frame.scale = .2;
		TEST_REQUIRE(!wideWhole.empty() && differ(wideWhole, wideBroken) > .001 &&
		                 differ(draw(view.get()), wideBroken) < .001,
		             "Zooming out must still show the same collapse as the reloaded city");
		frame.scale = 1;
		frame.untouched = layout.data();
		frame.ruinHits = nullptr;
		frame.ruinHitCount = 0;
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
	return !testCheckFailed;
}

// A green floor and a red square that lies flat, 20 library units above the feet of a unit. From
// afar the square is blue, with an error of .6 units.
static void writeBattle(const std::filesystem::path &directory, bool damaged = false,
                        uint32_t ground = 0xff28a028)
{
	std::filesystem::create_directories(directory / "battle");
	auto write = [](std::ofstream &out, const auto &data)
	{ out.write(reinterpret_cast<const char *>(data.data()), data.size() * sizeof(data[0])); };
	const int corners[] = {0, 1, 2, 2, 1, 3};
	std::vector<float> floor;
	for (int i : corners)
		for (float value : {i % 2 * 24.f, i / 2 * 24.f, 2.f, 0.f, 0.f, 1.f, 24.f, 50.f})
			floor.push_back(value);
	// A prop: the same square a little higher, with a smooth normal that points up. Its picture
	// is blue on the left, for the full shape, and white on the right, for the simpler one.
	std::vector<uint16_t> coat(12);
	for (int left : {1024, 3072})
		for (int i : corners)
		{
			for (float value : {i % 2 * 24.f, i / 2 * 24.f, 4.f, 0.f, 0.f, 1.f, -1.f,
			                    128.f + 255 + 512 * 255 + (15 << 18)})
				floor.push_back(value);
			coat.push_back(uint16_t(left | 1 << 12));
			coat.push_back(2048);
		}
	// A lift draws its beam from more corners than its own shape has: the rest is this point.
	const size_t shapes = floor.size() / 8;
	floor.resize(floor.size() + 600 * 8);
	// A pane of glass lies 16 texels above the floor.
	const size_t pane = floor.size() / 8;
	for (int i : corners)
		for (float value : {i % 2 * 24.f, i / 2 * 24.f, 18.f, 0.f, 0.f, 1.f, 24.f, 50.f})
			floor.push_back(value);
	coat.resize(floor.size() / 4);
	// The blade of a fan, in white: a plate beside the middle of its tile, 10 texels up.
	const size_t blade = floor.size() / 8;
	for (int i : corners)
	{
		for (float value : {15.f + i % 2 * 8, 9.f + i / 2 * 6, 10.f, 0.f, 0.f, 1.f, -1.f,
		                    128.f + 255 + 512 * 255 + (15 << 18)})
			floor.push_back(value);
		coat.push_back(uint16_t(3072 | 1 << 12));
		coat.push_back(2048);
	}
	// The second picture is red: ground 3 is the floor in that colour, and feature 4 a lift.
	// The third is blue on every other texel, as the game paints glass: feature 5 is the pane.
	std::vector<uint32_t> atlas(2048 * 80, ground);
	for (size_t i = 0; i < atlas.size(); i++)
		if (i % 2048 / 64 == 1)
			atlas[i] = 0xff2020c8;
		else if (i % 2048 / 64 == 2)
			atlas[i] = (i % 2048 + i / 2048) % 2 ? 0 : 0xffc82020;
	const std::string tileset = R"({"set":"09TEST","finishes":[],"tops":[],)"
	                            R"("meshes":[[0,6,0,0,-1,-1,-1,-1,-1,""],[)" +
	                            std::to_string(shapes) + R"(,3,0,0,-1,-1,-1,-1,-1,"lift"],[)" +
	                            std::to_string(pane) +
	                            R"(,6,1,0,-1,-1,-1,-1,-1,""]],)"
	                            R"("parts":[[1,0,0,0,0,"09G1"],[3,1,0,0,0,"09G3"],)"
	                            R"([257,0,0,0,0,"09L1"],)"
	                            R"([258,0,0,0,0,"09L2"],[769,0,0,0,0,"09F1"],)"
	                            R"([770,0,0,0,0,"09F2"],[772,0,1,0,0,"09F4"],)"
	                            R"([773,2,2,0,0,"09F5"],[774,0,0,0,0,"09F6"]],)"
	                            R"("tube":-1,"joined":-1,"faces":[-1,-1,-1],)"
	                            R"("props":{"whole":[[[0,0,0,0,["09F1"],[[6,6,0],[12,6,0.5]],[]],)"
	                            R"([0,1,0,0,["09F2"],[[6,6,0],[12,6,0.5]],[]]]],)"
	                            // Feature 6 is a fan: the blue square, and the blade that turns
	                            // about the middle of the tile 1.6 times a second.
	                            R"("single":[["09F6",[[6,6,0]],[["spin",)" +
	                            std::to_string(blade) +
	                            R"(,6,1,12,12,10,0,0,1,1.6]]]],"old":[],"layers":1,)"
	                            R"("fixtures":[["09L1",[[6,6,0],[12,6,0.5]],[]]],)"
	                            R"("pictures":[["test",0,0,0,1024]]}})";
	std::ofstream tiles(directory / "battle/09test.bin", std::ios::binary);
	write(tiles, std::vector<uint32_t>{0x324c4e47, uint32_t(floor.size()), 2048, 80,
	                                   uint32_t(tileset.size())});
	write(tiles, floor);
	write(tiles, coat);
	write(tiles, atlas);
	write(tiles, tileset);

	const std::string place = R"({"test":[0,512]})";
	std::vector<uint32_t> color(512 * 512), form(512 * 512, 0xff008080);
	for (size_t i = 0; i < color.size(); i++)
		color[i] = i % 512 < 256 ? 0xffc82020 : 0xffe0e0e0;
	std::ofstream pictures(directory / "battle/props.dat", std::ios::binary);
	write(pictures, std::vector<uint32_t>{uint32_t(place.size())});
	write(pictures, place);
	write(pictures, color);
	write(pictures, form);

	// Five clips of one key each: where the root goes is at 296 for level and from 1148 on for
	// the four others.
	const auto tilted = [](const std::string &verb)
	{
		std::string clips = '"' + verb + R"(":[1,[[0,0,1,280,296,0]]])";
		int values = 1148;
		for (const char *way : {"_up1", "_up2", "_down1", "_down2"})
		{
			clips += ",\"" + verb + way + R"(":[1,[[0,0,1,280,)" + std::to_string(values) + ",0]]]";
			values += 12;
		}
		return clips;
	};
	// A left arm that lies level, one unit above the floor: the shoulder, the elbow 6 units
	// ahead of it and the hand another 4 ahead and 4 to the side.
	const std::string arm = R"([2,0,-10,1,0,0,0,0,1,1,1,1],[3,2,0,0,6,0,0,0,1,1,1,1],)"
	                        R"([4,3,4,0,4,0,0,0,1,1,1,1])";
	// A person whose right hand is 40 units to the side, with that left arm and a grip in its
	// hand. The fall from standing starts 20
	// units higher than the three other falls.
	const std::string unit =
	    R"({"format":2,"names":["root","grip_r","upperarm_l","forearm_l","hand_l","grip_l",)"
	    R"("support","spine","muzzle","muzzle_l","muzzle_r"],)"
	    R"("clips":{"fall":[1,[[0,0,1,280,284,0]]],"fall_kneel":[1,[[0,0,1,280,296,0]]],)"
	    R"("fall_prone":[1,[[0,0,1,280,296,0]]],"fall_fly":[1,[[0,0,1,280,296,0]]],)"
	    // Steps aside and flight each way put the root at another height: 3 units up to the
	    // left and down to the right, 6 up forward and down back.
	    R"("strafe_left":[1,[[0,0,1,280,1148,0]]],"strafe_right":[1,[[0,0,1,280,1172,0]]],)"
	    R"("fly_left":[1,[[0,0,1,280,1148,0]]],"fly_right":[1,[[0,0,1,280,1172,0]]],)"
	    R"("fly_forward":[1,[[0,0,1,280,1160,0]]],"fly_back":[1,[[0,0,1,280,1184,0]]],)"
	    R"("prone":[1,[[0,0,1,280,296,0]]]},)"
	    R"("models":{"test":{"kind":"agent","art":"","rig":"humanoid","hands":1,)"
	    R"("nodes":[[0,-1,0,0,0,0,0,0,1,1,1,1],[1,0,40,20,0,0,0,0,1,1,1,1],)" +
	    arm +
	    R"(,[5,4,0,0,0,0,0,0,1,1,1,1]],"skins":[],)"
	    R"("parts":[["body",0,0,-1,0,6,0,1,0,0,0,1,0,0,0,1],)"
	    R"(["body",1,0,-1,0,6,0,0,0,1,0,1,0,0,0,1]],"errors":[0.6],"clips":{},)"
	    R"("vertices":[0,4],)"
	    R"("indices":[256,6],"pictures":[280,0],"covers":["AGENTTYPE_TEST"]},)"
	    // Reuse the square upright for the arc, and as a test missile.
	    R"("battle-hits":{"kind":"prop","art":"","rig":"","hands":1,)"
	    R"("nodes":[[0,-1,0,0,-2,0.7071068,0,0,0.7071068,0.1,0.1,0.1]],"skins":[],)"
	    R"("parts":[["arc",0,0,-1,0,6,0,1,1,1,0,1,0,0,0,1]],"errors":[],"clips":{},)"
	    R"("vertices":[0,4],"indices":[256,6],"pictures":[280,0],"covers":["TEST_MISSILE"]},)"
	    // A suit of armour: a red body and above it a blue helmet.
	    R"("suit":{"kind":"agent","art":"","rig":"","hands":1,)"
	    R"("nodes":[[0,-1,0,0,0,0,0,0,1,1,1,1]],"skins":[],)"
	    R"("parts":[["body",0,0,-1,0,6,0,1,0,0,0,1,0,0,0,1],)"
	    R"(["helmet",0,0,-1,6,6,0,0,0,1,0,1,0,0,0,1]],"errors":[],"clips":{},)"
	    R"("vertices":[308,8],"indices":[820,12],"pictures":[868,0],)"
	    R"("covers":["AEQUIPMENTTYPE_TEST_BODY","AEQUIPMENTTYPE_TEST_HELMET"]},)"
	    // A gun: a blue plate, all of it to the right of the grip.
	    R"("gun":{"kind":"weapon","art":"","rig":"","hands":1,)"
	    R"("nodes":[[0,-1,0,0,0,0,0,0,1,1,1,1]],"skins":[],)"
	    R"("parts":[["gun",0,0,-1,0,6,0,0,0,1,0,1,0,0,0,1]],"errors":[],"clips":{},)"
	    R"("vertices":[868,4],"indices":[1124,6],"pictures":[1148,0],)"
	    R"("covers":["AEQUIPMENTTYPE_TEST_GUN"]},)"
	    // Armour for the left arm: the square of the unit in blue. Its own clip lifts the arm of
	    // whoever lies in it from 3 units below the body to 6 above.
	    R"("sleeve":{"kind":"agent","art":"","rig":"humanoid","hands":1,)"
	    R"("nodes":[[2,-1,0,0,0,0,0,0,1,1,1,1]],"skins":[],)"
	    R"("parts":[["left_arm",0,0,-1,0,6,0,0,0,1,0,1,0,0,0,1]],"errors":[],)"
	    R"("clips":{"prone":[1,[[2,0,1,280,1160,0]]]},)"
	    R"("vertices":[0,4],"indices":[256,6],"pictures":[280,0],)"
	    R"("covers":["AEQUIPMENTTYPE_TEST_SLEEVE"]},)"
	    // Armour for the left arm with a blue fin that hangs from the forearm behind the elbow,
	    // from 1.2 to 6 units below it: all of it is under the floor.
	    R"("fin":{"kind":"agent","art":"","rig":"humanoid","hands":1,)"
	    R"("nodes":[)" +
	    arm +
	    R"(],"skins":[[[1],1804]],)"
	    R"("parts":[["left_arm",0,1,0,0,24,0,0,0,1,0,1,0,0,0,1]],"errors":[],"clips":{},)"
	    R"("vertices":[1196,8],"indices":[1708,24],"pictures":[1868,0],)"
	    R"("covers":["AEQUIPMENTTYPE_TEST_FIN"]},)"
	    // A red weapon for two hands. The left one holds it 8 units ahead of its shoulder and 2
	    // to the side, level with it.
	    R"("rifle":{"kind":"weapon","art":"","rig":"","hands":2,)"
	    R"("nodes":[[0,-1,0,0,0,0,0,0,1,1,1,1],[6,0,-48,-19,8,0,0,0,1,1,1,1]],"skins":[],)"
	    R"("parts":[["gun",0,0,-1,0,6,0,1,0,0,0,1,0,0,0,1]],"errors":[],"clips":{},)"
	    R"("vertices":[868,4],"indices":[1124,6],"pictures":[1148,0],)"
	    R"("covers":["AEQUIPMENTTYPE_TEST_RIFLE"]},)"
	    // A blue lens that is seen through. Whoever holds it has it 2 units above its own square.
	    R"("lens":{"kind":"item","art":"","rig":"","hands":1,)"
	    R"("nodes":[[0,-1,0,0,0,0,0,0,1,1,1,1]],"skins":[],)"
	    R"("parts":[["lens",0,0,-1,0,6,0,0,0,1,0,1,0,0,0,0.5]],"errors":[],"clips":{},)"
	    R"("vertices":[1868,4],"indices":[2124,6],"pictures":[2148,0],)"
	    R"("covers":["AEQUIPMENTTYPE_TEST_LENS"]},)"
	    // A creature with clips of its own to aim and fire level and four ways up and down.
	    // Each moves it as far up or down, 3 units for a step.
	    R"("spawn":{"kind":"agent","art":"","rig":"","hands":1,)"
	    R"("nodes":[[0,-1,0,0,0,0,0,0,1,1,1,1]],"skins":[],)"
	    R"("parts":[["body",0,0,-1,0,6,0,1,0,0,0,1,0,0,0,1]],"errors":[],"clips":{)" +
	    tilted("aim") + "," + tilted("fire") +
	    R"(},"vertices":[0,4],"indices":[256,6],"pictures":[280,0],)"
	    R"("covers":["AGENTTYPE_TEST_SPAWN"]},)"
	    R"("shooter":{"kind":"agent","art":"","rig":"humanoid","hands":1,)"
	    R"("nodes":[[0,-1,0,0,0,0,0,0,1,1,1,1],[7,0,0,10,0,0,0,0,1,1,1,1],)"
	    R"([1,1,2,0,3,0,0,0,1,1,1,1]],"skins":[],)"
	    R"("parts":[["body",0,0,-1,0,6,0,1,0,0,0,1,0,0,0,1]],"errors":[],"clips":{},)"
	    R"("vertices":[0,4],"indices":[256,6],"pictures":[280,0],"covers":["AGENTTYPE_SHOOTER"]},)"
	    R"("beast":{"kind":"alien","art":"","rig":"own","hands":1,"skins":[],)"
	    R"("nodes":[[0,-1,0,0,0,0,0,0,1,1,1,1],[9,0,4,8,6,0,0,0,1,1,1,1],)"
	    R"([10,0,-4,8,6,0,0,0,1,1,1,1]],"parts":[["body",0,0,-1,0,6,0,1,0,0,0,1,0,0,0,1]],)"
	    R"("errors":[],"clips":{},"vertices":[0,4],"indices":[256,6],"pictures":[280,0],)"
	    R"("covers":["AGENTTYPE_BEAST"]},)"
	    R"("barrel":{"kind":"weapon","art":"","rig":"","hands":1,"skins":[],"parts":[],)"
	    R"("nodes":[[0,-1,0,2,1,0,0,0,1,1,1,1],[8,0,0,0,5,0,0,0,1,1,1,1]],)"
	    R"("errors":[],"clips":{},"vertices":[0,4],"indices":[256,6],"pictures":[280,0],)"
	    R"("covers":["AEQUIPMENTTYPE_TEST"]}}})";
	std::ofstream models(directory / "battle/models.dat", std::ios::binary);
	write(models, std::vector<uint32_t>{uint32_t(unit.size())});
	write(models, unit);
	for (int i = 0; i < 4; i++)
	{
		std::vector<float> vertex(16);
		vertex[0] = i % 2 ? 8 : -8;
		vertex[1] = 20;
		vertex[2] = i / 2 ? 8 : -8;
		vertex[4] = 1;
		write(models, vertex);
	}
	write(models, std::vector<uint32_t>{0, 1, damaged ? 4u : 2u, 2, 1, 3});
	// The time of the only key of every clip, then where the two kinds of fall put the root.
	write(models, std::vector<float>{0, 0, 20, 0, 0, 0, 0});
	// A plate of the suit faces the model's right, which is up for a thing that lies on its
	// side. It rises by 2 units from its lower edge to its upper one.
	const auto plate = [&](float edge, float bottom, float top, float half)
	{
		for (int i = 0; i < 4; i++)
		{
			std::vector<float> vertex(16);
			vertex[0] = i % 2 ? edge + 2 : edge;
			vertex[1] = i % 2 ? top : bottom;
			vertex[2] = i / 2 ? half : -half;
			vertex[3] = 1;
			write(models, vertex);
		}
	};
	plate(0, 0, 12, 6);
	plate(0, 14, 22, 4);
	write(models, std::vector<uint32_t>{0, 1, 2, 2, 1, 3, 4, 5, 6, 6, 5, 7});
	plate(-3, -6, 6, 6);
	write(models, std::vector<uint32_t>{0, 1, 2, 2, 1, 3});
	write(models, std::vector<float>{0, 3, 0, 0, 6, 0, 0, -3, 0, 0, -6, 0});
	// The fin in the space of the forearm, which is its only bone: a plate from 1 to 5 units
	// behind the elbow, away from the hand, and one across it, so that one of them shows from
	// any side. Then both sides of each, and where the bone is at rest.
	for (int i = 0; i < 8; i++)
	{
		const float back = (i >= 4  ? 3
		                    : i % 2 ? 5
		                            : 1) *
		                   std::sqrt(.5f),
		            across = (i < 4   ? 0
		                      : i % 2 ? 2
		                              : -2) *
		                     std::sqrt(.5f);
		std::vector<float> vertex(16);
		vertex[0] = -back + across;
		vertex[2] = -back - across;
		vertex[1] = i % 4 / 2 ? -6 : -1.2f;
		vertex[3] = 1;
		vertex[12] = 1;
		write(models, vertex);
	}
	write(models, std::vector<uint32_t>{0, 1, 2, 2, 1, 3, 0, 2, 1, 1, 2, 3,
	                                    4, 5, 6, 6, 5, 7, 4, 6, 5, 5, 6, 7});
	write(models, std::vector<float>{1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1});
	// The lens: the square of the unit as seen from the hand, which is 40 units to its side.
	for (int i = 0; i < 4; i++)
	{
		std::vector<float> vertex(16);
		vertex[0] = (i % 2 ? 8 : -8) - 40;
		vertex[1] = 2;
		vertex[2] = i / 2 ? 8 : -8;
		vertex[4] = 1;
		write(models, vertex);
	}
	write(models, std::vector<uint32_t>{0, 1, 2, 2, 1, 3});

	// Every broken piece of a floor is a blue square.
	const std::string broken =
	    R"({"shapes":{"block_0":[0,6],"block_1":[0,6],"block_2":[0,6],"block_3":[0,6],)"
	    R"("grit_0":[0,6],"grit_1":[0,6]},"vertices":6,"size":1})";
	std::ofstream pieces(directory / "battle/debris.dat", std::ios::binary);
	write(pieces, std::vector<uint32_t>{uint32_t(broken.size())});
	write(pieces, broken);
	for (int i : corners)
		write(pieces, std::vector<float>{i % 2 * 2.f - 1, i / 2 * 2.f - 1, 1, 0, 0, 1, 0, 0, 1});
	write(pieces, std::vector<uint32_t>{0xffff2020});
}

// Drivers finish compiling a shader when it first draws, so only a drawn battle proves that its
// shaders work.
static bool checkBattle(const char *path, const std::filesystem::path &fixture)
{
	std::unique_ptr<void, decltype(&SDL_UnloadObject)> library(SDL_LoadObject(path),
	                                                           SDL_UnloadObject);
	TEST_REQUIRE(library, "Could not load the 3D module: {0}", SDL_GetError());
	auto entry = reinterpret_cast<decltype(&openapoc_battle_renderer_v4)>(
	    SDL_LoadFunction(library.get(), "openapoc_battle_renderer_v4"));
	TEST_REQUIRE(entry, "Missing battle renderer");
	// A game that knows pieces of armour and steps to the right must not take a module that
	// does not, and the other way round: neither changed the size of anything.
	TEST_REQUIRE(!SDL_LoadFunction(library.get(), "openapoc_battle_renderer_v1") &&
	                 !SDL_LoadFunction(library.get(), "openapoc_battle_renderer_v2") &&
	                 !SDL_LoadFunction(library.get(), "openapoc_battle_renderer_v3"),
	             "The module still answers to an older version of the battle's frame");
	auto api = entry();
	TEST_REQUIRE(api && api->frameSize == sizeof(OABattleFrame) &&
	                 api->unitSize == sizeof(OABattleUnit) && api->blastSize == sizeof(OABlast) &&
	                 api->cloudSize == sizeof(OACloud) && api->shotSize == sizeof(OAShot),
	             "The module and the game disagree about the battle's frame");

	std::vector<OABattlePart> parts;
	for (uint16_t i = 0; i < 64; i++)
		parts.push_back({uint16_t(i % 8), uint16_t(i / 8), 0, OA_GROUND, 1});
	OABattleUnit unit{};
	unit.type = "AGENTTYPE_TEST";
	unit.look = "";
	unit.position[0] = unit.position[1] = 96;
	unit.position[2] = 1.5;
	unit.ground = -1;
	OABattleFrame frame{};
	frame.tileset = "09test";
	frame.size[0] = frame.size[1] = 8;
	frame.size[2] = 1;
	frame.parts = parts.data();
	frame.partCount = int(parts.size());
	frame.revision = 1;
	frame.units = &unit;
	frame.unitCount = 1;
	frame.yaw = 45;
	frame.pitch = 30;
	frame.scale = 2;
	frame.center[0] = frame.center[1] = 96;
	frame.center[2] = 2;
	frame.level = frame.walls = 1;
	frame.width = 160;
	frame.height = 120;
	OATileImage image{};
	// PTANG 174 and 188 with the tactical palette, as sent by BattlePlugin::hue.
	// Keep the light on in both pictures so illuminating a floor alone cannot pass.
	const OACloud hits[] = {
	    {OA_STUN, {96, 96, 10}, 4.54f, {.3508f, .5245f, 1}, .6562f, 4.f / 11, 0},
	    {OA_ENZYME, {96, 96, 10}, 4.56f, {.1574f, 1, .4849f}, .5114f, 2.f / 6, 0}};
	for (uint32_t ground : {0xffeeeeeeu, 0xff282828u})
	{
		const Folder room;
		writeBattle(room.path, false, ground);
		std::filesystem::copy_file(fixture / "battle-hits.dat", room.path / "battle/models.dat",
		                           std::filesystem::copy_options::overwrite_existing);
		std::unique_ptr<void, decltype(api->destroy)> view(api->create(room.path.string().c_str()),
		                                                   api->destroy);
		auto trial = frame;
		trial.scale = std::sqrt(2.);
		trial.unitCount = 0;
		for (const auto &hit : hits)
		{
			OALight light{{96, 96, 10}, {}, {}, 12 + hit.radius * 2};
			for (int i = 0; i < 3; i++)
				light.color[i] = hit.color[i] * hit.alpha * (1 - hit.age);
			trial.lights = &light;
			trial.lightCount = 1;
			trial.clouds = &hit;
			trial.cloudCount = 0;
			TEST_REQUIRE(view && api->scene(view.get(), &trial, &image), "hit floor failed");
			const std::vector<uint8_t> before(image.rgba,
			                                  image.rgba + 4 * image.width * image.height);
			trial.cloudCount = 1;
			TEST_REQUIRE(api->scene(view.get(), &trial, &image), "hit failed");
			int changed = 0;
			const int channel = hit.kind == OA_STUN ? 2 : 1;
			for (size_t i = 0; i < before.size(); i += 4)
			{
				const int red = image.rgba[i] - before[i];
				const int peak = image.rgba[i + channel] - before[i + channel];
				if (peak - red >= 48 && (peak >= 32 || red <= -32))
					changed++;
			}
			// At zoom one the old meshes cover only about 9 and 29 pixel centres.
			TEST_REQUIRE(changed >= 60, "hit {0} on {1} changed only {2} pixels", hit.kind, ground,
			             changed);
		}
	}
	const Folder owned;
	const auto &folder = owned.path;
	writeBattle(folder);
	{
		std::filesystem::copy_file(folder / "battle/09test.bin", folder / "battle/08port.bin");
		std::unique_ptr<void, decltype(api->destroy)> wrong(api->create(folder.string().c_str()),
		                                                    api->destroy);
		auto other = frame;
		other.tileset = "08port";
		TEST_REQUIRE(wrong && !api->scene(wrong.get(), &other, &image),
		             "Renaming a pack must not change its tileset");
	}
	// A roof that fills the image must stay identical, even with the blast light.
	{
		std::unique_ptr<void, decltype(api->destroy)> view(api->create(folder.string().c_str()),
		                                                   api->destroy);
		auto trial = frame;
		auto room = parts;
		for (auto p : parts)
		{
			p.z = 1;
			room.push_back(p);
		}
		trial.parts = room.data();
		trial.partCount = int(room.size());
		trial.size[2] = trial.level = 2;
		trial.unitCount = 0;
		trial.pitch = 65;
		trial.center[2] = 22;
		OABlast blast{1, OA_LAUNCHER, {108, 108, 10}, 62, {1, .5f, .2f}, .07f};
		OALight light{{108, 108, 10}, {}, {1, .5f, .2f}, 112};
		trial.blasts = &blast;
		trial.lights = &light;
		const auto pixels = [&]()
		{ return std::vector<uint8_t>(image.rgba, image.rgba + 4 * image.width * image.height); };
		const OAScorch mark{{108, 108, 3}, 38};
		trial.scorches = &mark;
		for (int level : {2, 1})
		{
			trial.level = level;
			trial.center[2] = level == 2 ? 22 : 2;
			trial.lightCount = trial.blastCount = 0;
			TEST_REQUIRE(view && api->scene(view.get(), &trial, &image), "empty room failed");
			const auto before = pixels();
			if (level == 1)
			{
				OACloud arc{OA_STUN, {108, 108, 10}, 10, {0, 0, 1}, 1, .25f, 0};
				trial.clouds = &arc;
				trial.cloudCount = 1;
				TEST_REQUIRE(api->scene(view.get(), &trial, &image) && before != pixels(),
				             "stun mesh missing");
				const auto mesh = pixels();
				arc.kind = OA_IMPACT;
				TEST_REQUIRE(api->scene(view.get(), &trial, &image) && before != pixels() &&
				                 mesh != pixels(),
				             "stun mesh must differ from the tinted sprite");
				const auto sprite = pixels();
				// This pack has no drops in battle-hits and no effects model at all.
				for (int kind : {OA_ENZYME, OA_DEVASTATOR})
				{
					arc.kind = kind;
					TEST_REQUIRE(api->scene(view.get(), &trial, &image) && sprite == pixels(),
					             "missing mesh lost the tinted hit for {0}", kind);
				}
				trial.cloudCount = 0;
				trial.clouds = nullptr;
				// Compare the missile with its trail alone, starting at the same exhaust.
				OAShot shot{{108, 80, 10}, {108, 108, 10}, {}, 1, {}, .1f, 0, "TEST_MISSILE"};
				trial.shots = &shot;
				trial.shotCount = 1;
				TEST_REQUIRE(api->scene(view.get(), &trial, &image), "missile failed");
				const auto missile = pixels();
				shot.missile = nullptr;
				shot.to[1] -= .8f; // Half of the square at one tenth scale.
				TEST_REQUIRE(api->scene(view.get(), &trial, &image) && missile != pixels(),
				             "missile model missing");
				trial.shotCount = 0;
				trial.shots = nullptr;
			}
			trial.scorchCount = 1;
			TEST_REQUIRE(api->scene(view.get(), &trial, &image) &&
			                 (before == pixels()) == (level == 2),
			             "scorch leaked through or missed its floor");
			trial.scorchCount = 0;
			trial.lightCount = trial.blastCount = 1;
			for (float age : {.07f, .35f, .9f})
			{
				blast.seconds = age;
				TEST_REQUIRE(api->scene(view.get(), &trial, &image) &&
				                 (before == pixels()) == (level == 2),
				             "blast at {0} seconds on level {1} leaked or vanished", age, level);
			}
		}
	}
	// Under the open sky the light follows the clock. A room looks the same at any hour.
	{
		std::ifstream packed(folder / "battle/09test.bin", std::ios::binary);
		std::string pack{std::istreambuf_iterator<char>(packed), {}};
		pack.replace(pack.find("09TEST"), 6, "11TEST");
		std::ofstream(folder / "battle/11test.bin", std::ios::binary) << pack;
		for (const char *tileset : {"11test", "09test"})
		{
			std::unique_ptr<void, decltype(api->destroy)> view(api->create(folder.string().c_str()),
			                                                   api->destroy);
			auto now = frame;
			now.tileset = tileset;
			// The green floor on the second day, from one view, so that a kept picture shows too.
			const auto green = [&](double hour)
			{
				now.seconds = (24 + hour) * 3600;
				return view && api->scene(view.get(), &now, &image)
				           ? int(image.rgba[(60 * image.width + 30) * 4 + 1])
				           : -1;
			};
			const int dark = green(23), noon = green(12), dusk = green(18), late = green(23);
			if (*tileset == '1')
				TEST_REQUIRE(dark > 0 && noon > dark * 5 / 4 && dusk > dark && dusk < noon &&
				                 late == dark,
				             "Expected daylight outdoors: {0} at 23:00, {1} at 12:00, {2} at "
				             "18:00, {3} at 23:00",
				             dark, noon, dusk, late);
			else
				TEST_REQUIRE(dark > 0 && noon == dark && dusk == dark,
				             "The hour must not change a room: {0} {1} {2}", dark, noon, dusk);
		}
	}
	{
		std::unique_ptr<void, decltype(api->destroy)> view(api->create(folder.string().c_str()),
		                                                   api->destroy);
		TEST_REQUIRE(view && api->scene(view.get(), &frame, &image),
		             "The battle fell back to the classic view");
		TEST_REQUIRE(image.width == 160 && image.height == 120, "The battle has the wrong size");
		auto at = [&](int x, int y) { return image.rgba + (y * image.width + x) * 4; };
		// A height is drawn sqrt(2) * cos(pitch) / sqrt(3 / 2) times as long as in the map.
		const auto floor = at(30, 60), red = at(80, 60 - 34);
		TEST_REQUIRE(floor[1] > 40 && floor[1] > 3 * floor[0] / 2 && floor[1] > 3 * floor[2] / 2,
		             "Expected the green floor: {0} {1} {2}", floor[0], floor[1], floor[2]);
		TEST_REQUIRE(unit.drawn == OA_DRAWN_MODEL && red[0] > 2 * red[1] && red[0] > 2 * red[2],
		             "Expected the red model above the unit's feet: {0} {1} {2}", red[0], red[1],
		             red[2]);
		auto wide = frame;
		wide.width = 1 << 18;
		wide.height = 1;
		TEST_REQUIRE(!api->scene(view.get(), &wide, &image), "Oversize battle must fall back");
		TEST_REQUIRE(api->scene(view.get(), &frame, &image),
		             "Battle must recover on the next valid frame");
		// The simpler shape serves up to 1.25 pixels to a unit, and takes over again below 1.09.
		// A unit of a model is a texel of the map, which the scale draws that many pixels long.
		const std::pair<double, bool> zooms[] = {{1.2, false}, {1.1, false}, {1.07, true},
		                                         {1.2, true},  {1.3, false}, {1.2, false}};
		for (auto [zoom, simpler] : zooms)
		{
			frame.scale = zoom;
			TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Every zoom must draw");
			const auto pixel = at(80, 60 - int(24 * zoom / std::sqrt(2.)));
			TEST_REQUIRE((pixel[2] > pixel[0]) == simpler && pixel[1] < pixel[0] + pixel[2],
			             "Expected the {0} shape at {1} pixels to a unit: {2} {3} {4}",
			             simpler ? "simpler" : "full", zoom, pixel[0], pixel[1], pixel[2]);
		}
		frame.scale = 2;
		// Whether a unit that passes out is still where it stood when its fall begins.
		const auto falls = [&](int from)
		{
			unit.body = from;
			unit.nextBody = OA_DOWNED;
			const bool drew = api->scene(view.get(), &frame, &image);
			unit.body = unit.nextBody = OA_STANDING;
			const auto pixel = at(80, 60 - 34);
			return drew && pixel[0] > 2 * pixel[1] && pixel[0] > 2 * pixel[2];
		};
		TEST_REQUIRE(!falls(OA_STANDING), "A standing unit must fall as from standing");
		for (int from : {OA_KNEELING, OA_PRONE, OA_FLYING})
			TEST_REQUIRE(falls(from), "A unit in stance {0} fell as from standing", from);
		// Both lines cross the centre of the red square at (80,26), one on either side
		// of it in depth. Measure the blue light added by the line alone.
		{
			const auto tracer = [&](float z, int units, bool cloak, bool wall)
			{
				auto trial = frame;
				auto soldier = unit;
				soldier.cloaked = cloak;
				trial.units = &soldier;
				trial.unitCount = units;
				OAMovingPart barrier{{78, 78, 9}, OA_LEFT_WALL, 2, 0};
				trial.moving = &barrier;
				trial.movingCount = wall;
				const float mid = 96 + 2 * (z - 14);
				const OAShot line{{mid - 32, mid + 32, z}, {mid + 32, mid - 32, z}, {0, 0, .5f}, 4};
				trial.shots = &line;
				if (!api->scene(view.get(), &trial, &image))
					return -1000;
				const int dark = at(80, 26)[2];
				trial.shotCount = 1;
				if (!api->scene(view.get(), &trial, &image))
					return -1000;
				return at(80, 26)[2] - dark;
			};
			const int clear = tracer(8, 0, false, false), behind = tracer(8, 1, true, false);
			TEST_REQUIRE(behind > 10 && behind < clear,
			             "Cloak must transmit part of a tracer: {0}/{1}", behind, clear);
			TEST_REQUIRE(std::abs(tracer(8, 1, false, false)) <= 2 &&
			                 std::abs(tracer(8, 1, true, true)) <= 2,
			             "A solid soldier or wall must block the tracer");
			const int front = tracer(19, 0, false, false);
			TEST_REQUIRE(front > 10 && std::abs(tracer(19, 1, true, false) - front) <= 3,
			             "A cloak behind a tracer must not dim it");
		}
		// A cloaked unit stands higher and so nearer the eye: its square covers the upper half
		// of the square of a plain unit. Whoever the game names first, the plain one shows
		// through it.
		{
			OABattleUnit pair[2]{unit, unit};
			pair[0].cloaked = 1;
			pair[0].position[2] += 4;
			frame.units = pair;
			frame.unitCount = 2;
			TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Two units must draw");
			const std::vector<uint8_t> first(image.rgba, image.rgba + 160 * 120 * 4);
			const auto veil = at(80, 8), both = at(80, 20), plain = at(80, 32);
			TEST_REQUIRE(
			    plain[0] > 2 * plain[1] && veil[1] > veil[0],
			    "Expected a plain unit and the floor through a cloaked one: {0} {1}, {2} {3}",
			    plain[0], plain[1], veil[0], veil[1]);
			TEST_REQUIRE(both[0] > 2 * both[1],
			             "A unit behind a cloaked one is missing: {0} {1} {2}", both[0], both[1],
			             both[2]);
			std::swap(pair[0], pair[1]);
			TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Two units must draw");
			int worst = 0;
			for (size_t i = 0; i < first.size(); i++)
				worst = std::max(worst, std::abs(int(first[i]) - int(image.rgba[i])));
			TEST_REQUIRE(worst <= 2, "The order of two units changes the picture by {0}", worst);
			// Two cloaked units: the farther one shows through the nearer, whichever the game
			// names first and whichever of them is on a lift.
			pair[0].cloaked = 1;
			TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Two cloaked units must draw");
			const std::vector<uint8_t> veils(image.rgba, image.rgba + 160 * 120 * 4);
			TEST_REQUIRE(both[0] > veil[0] + 8 && both[0] > plain[0] + 8,
			             "A cloaked unit behind another is missing: {0} against {1} and {2}",
			             both[0], veil[0], plain[0]);
			const int cases[][3] = {{1, 0, 0}, {0, 1, 0}, {0, 0, 1}, {0, 1, 1}, {1, 0, 1}};
			for (const auto &[swapped, first, second] : cases)
			{
				OABattleUnit other[2]{pair[swapped], pair[!swapped]};
				other[0].lift = first;
				other[1].lift = second;
				frame.units = other;
				TEST_REQUIRE(api->scene(view.get(), &frame, &image), "Two cloaked units must draw");
				worst = 0;
				for (size_t i = 0; i < veils.size(); i++)
					worst = std::max(worst, std::abs(int(veils[i]) - int(image.rgba[i])));
				TEST_REQUIRE(worst <= 2,
				             "Two cloaked units change by {0}: swapped {1}, on a lift {2} {3}",
				             worst, swapped, first, second);
			}
			frame.units = &unit;
			frame.unitCount = 1;
			// A cloaked unit does not show its own insides. The blue sleeve lies over a part of
			// the red body, and nowhere but on their edges do both colours show.
			const auto ground = at(30, 60);
			const int floorRed = ground[0], floorBlue = ground[2];
			unit.cloaked = 1;
			unit.armour[2] = "AEQUIPMENTTYPE_TEST_SLEEVE";
			const bool drew = api->scene(view.get(), &frame, &image);
			unit.cloaked = 0;
			unit.armour[2] = nullptr;
			TEST_REQUIRE(drew && unit.drawn == OA_DRAWN_MODEL,
			             "A cloaked unit in armour must draw");
			int body = 0, sleeve = 0, mixed = 0;
			for (int i = 0; i < image.width * image.height; i++)
			{
				const bool red = image.rgba[i * 4] > floorRed + 10,
				           blue = image.rgba[i * 4 + 2] > floorBlue + 10;
				body += red && !blue;
				sleeve += blue && !red;
				mixed += red && blue;
			}
			TEST_REQUIRE(body > 100 && sleeve > 100 && mixed < 40,
			             "A cloaked unit shows its insides: {0} of the body, {1} of the sleeve, "
			             "{2} of both",
			             body, sleeve, mixed);
		}
		// The middle row of the red in the column of the unit's feet.
		const auto middle = [&](const OABattleUnit &who)
		{
			if (!api->scene(view.get(), &frame, &image) || who.drawn != OA_DRAWN_MODEL)
				return -1000.f;
			int sum = 0, count = 0;
			for (int y = 0; y < 60; y++)
				if (at(80, y)[0] > 2 * at(80, y)[1] && at(80, y)[0] > 2 * at(80, y)[2])
					sum += y, count++;
			return count ? float(sum) / count : -1000.f;
		};
		// A unit steps aside to its left or to its right, and flies as it goes: forward, back
		// or to a side.
		{
			struct Move
			{
				int body, gait;
				float up; // where its clip puts it, in units of the model
				const char *clip;
			};
			const Move moves[] = {{OA_STANDING, OA_STRAFE, 3, "strafe_left"},
			                      {OA_STANDING, OA_STRAFE_RIGHT, -3, "strafe_right"},
			                      {OA_FLYING, OA_WALK, 6, "fly_forward"},
			                      {OA_FLYING, OA_RUN, 6, "fly_forward"},
			                      {OA_FLYING, OA_BACKWARD, -6, "fly_back"},
			                      {OA_FLYING, OA_STRAFE, 3, "fly_left"},
			                      {OA_FLYING, OA_STRAFE_RIGHT, -3, "fly_right"}};
			const float rest = middle(unit);
			for (const auto &move : moves)
			{
				unit.body = unit.nextBody = move.body;
				unit.gait = move.gait;
				// A unit of the model is 1.7 pixels high here.
				const float up = (rest - middle(unit)) / 1.7f;
				unit.body = unit.nextBody = OA_STANDING;
				unit.gait = OA_STILL;
				TEST_REQUIRE(std::abs(up - move.up) < .5f,
				             "Expected {0} for gait {1} in stance {2}, {3} units up: {4}",
				             move.clip, move.gait, move.body, move.up, up);
			}
		}
		// Armour on the left arm brings its own turns of that arm for whoever wears it. They
		// keep it out of the floor when its wearer lies down.
		{
			const float rest = middle(unit);
			unit.armour[2] = "AEQUIPMENTTYPE_TEST_SLEEVE";
			unit.body = unit.nextBody = OA_PRONE;
			const bool drew = api->scene(view.get(), &frame, &image);
			unit.armour[2] = nullptr;
			unit.body = unit.nextBody = OA_STANDING;
			TEST_REQUIRE(drew && unit.drawn == OA_DRAWN_MODEL, "A unit in armour must draw");
			int sum = 0, count = 0;
			for (int y = 0; y < 60; y++)
				if (at(80, y)[2] > 2 * at(80, y)[0] && at(80, y)[2] > 2 * at(80, y)[1])
					sum += y, count++;
			const float up = count ? (rest - float(sum) / count) / 1.7f : -1000;
			TEST_REQUIRE(std::abs(up - 6) < .5f,
			             "Expected the armoured arm of a lying unit 6 units up: {0}", up);
		}
		// The left hand goes to a weapon for two hands. Armour whose hard edge would then be in
		// the floor turns about the line from shoulder to hand until that edge is out of it.
		{
			unit.armour[2] = "AEQUIPMENTTYPE_TEST_FIN";
			unit.item = "AEQUIPMENTTYPE_TEST_RIFLE";
			const bool drew = api->scene(view.get(), &frame, &image);
			unit.armour[2] = unit.item = nullptr;
			TEST_REQUIRE(drew && unit.drawn == OA_DRAWN_MODEL, "A unit with a weapon must draw");
			int blue = 0;
			for (int i = 0; i < image.width * image.height; i++)
				blue += image.rgba[i * 4 + 2] > 2 * image.rgba[i * 4] &&
				        image.rgba[i * 4 + 2] > 2 * image.rgba[i * 4 + 1];
			TEST_REQUIRE(blue >= 20, "The fin of an armoured arm is in the floor: {0} pixels of it",
			             blue);
		}
		// A creature with clips to aim up and down takes the one for Classic's five steps:
		// level within 10 degrees of it, one step up to 20 and two beyond.
		{
			OABattleUnit spawn = unit;
			spawn.type = "AGENTTYPE_TEST_SPAWN";
			frame.units = &spawn;
			// The middle row of its red, for a target this many tiles away and this many floors
			// up. As drawn a floor is 1.361 times as high as a tile is wide.
			const auto row = [&](int hand, float floors, float away = 3)
			{
				spawn.hand = spawn.nextHand = hand;
				spawn.aim = std::atan2(floors * OA_AIM_RISE, away);
				return middle(spawn);
			};
			const std::pair<float, int> targets[] = {{.4f, 0},  {1, 1},   {3, 2},
			                                         {-.4f, 0}, {-1, -1}, {-3, -2}};
			// A target in the creature's own column is a quarter turn up or down, which as a
			// float is a little more than that.
			const std::pair<float, int> overhead[] = {{1, 2}, {3, 2}, {-1, -2}, {-3, -2}};
			for (int hand : {OA_AIMING, OA_FIRING})
			{
				const float level = row(hand, 0);
				TEST_REQUIRE(std::abs(level - 26) < 2, "Expected a creature that aims level: {0}",
				             level);
				// A unit of the model is 1.7 pixels high here, and a step 3 units.
				for (auto [floors, steps] : targets)
				{
					const float up = (level - row(hand, floors)) / (3 * 1.7f);
					TEST_REQUIRE(
					    std::abs(up - steps) < .3f,
					    "A target {0} floors up moves the aim by {1} steps, not {2}: hand {3}",
					    floors, up, steps, hand);
				}
				for (auto [floors, steps] : overhead)
				{
					const float up = (level - row(hand, floors, 0)) / (3 * 1.7f);
					TEST_REQUIRE(
					    std::abs(up - steps) < .3f,
					    "A target {0} floors straight up moves the aim by {1} steps, not {2}: "
					    "hand {3}",
					    floors, up, steps, hand);
				}
			}
			frame.units = &unit;
		}
		// Units on a lift are drawn again for its beam. Where no beam is, that changes nothing,
		// not even for a cloaked unit.
		for (int cloaked : {0, 1})
		{
			unit.cloaked = cloaked;
			TEST_REQUIRE(api->scene(view.get(), &frame, &image), "A unit must draw");
			const std::vector<uint8_t> afoot(image.rgba, image.rgba + 160 * 120 * 4);
			unit.lift = 1;
			const bool drew = api->scene(view.get(), &frame, &image);
			unit.lift = unit.cloaked = 0;
			TEST_REQUIRE(drew && unit.drawn == OA_DRAWN_MODEL, "A unit on a lift must draw");
			int worst = 0;
			for (size_t i = 0; i < afoot.size(); i++)
				worst = std::max(worst, std::abs(int(afoot[i]) - int(image.rgba[i])));
			TEST_REQUIRE(worst <= 2, "A lift without a beam changes its rider by {0}: cloaked {1}",
			             worst, cloaked);
		}
		TEST_REQUIRE(api->scene(view.get(), &frame, &image), "The first view must draw again");
		const int before = at(30, 60)[0];
		const OAShot shot{{0, 96, 2}, {192, 96, 2}, {1, 0, 0}, 4, {}, 0, 0};
		const OACloud smoke{OA_SMOKE, {96, 140, 2}, 12, {.5f, .5f, .5f}, 1, .5f, .5f};
		const OALight light{{40, 150, 8}, {0, 0, 0}, {1, .2f, .1f}, 90};
		frame.shots = &shot;
		frame.clouds = &smoke;
		frame.lights = &light;
		frame.shotCount = frame.cloudCount = frame.lightCount = 1;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image), "A shot must draw");
		TEST_REQUIRE(at(30, 60)[0] > before + 10, "A red light must reach the floor: {0} {1}",
		             before, at(30, 60)[0]);

		frame.shotCount = frame.cloudCount = frame.lightCount = 0;
		unit.type = "AGENTTYPE_SHOOTER";
		unit.item = "AEQUIPMENTTYPE_TEST";
		unit.hand = unit.nextHand = OA_AIMING;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && unit.hasMuzzle &&
		                 std::abs(unit.muzzle[0] - 94) < .01f &&
		                 std::abs(unit.muzzle[1] - 87) < .01f &&
		                 std::abs(unit.muzzle[2] - (2 + 12 / 1.633f)) < .01f,
		             "The muzzle must include the grip and the weapon's parent transform");
		unit.position[0] += 7;
		unit.aim = .4f;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && unit.hasMuzzle &&
		                 std::abs(unit.muzzle[0] - 101) < .01f && unit.muzzle[2] > 11,
		             "The muzzle must follow movement and pitched aim");
		unit.position[0] -= 7;
		unit.aim = 0;
		unit.hand = unit.nextHand = OA_AT_EASE;
		unit.item = nullptr;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && !unit.hasMuzzle,
		             "Removing the weapon must clear the muzzle");
		// An alien shoots from its own body, and one with two weapons from the right side.
		unit.type = "AGENTTYPE_BEAST";
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && !unit.hasMuzzle,
		             "An alien that does not attack has no muzzle");
		unit.item = "AEQUIPMENTTYPE_BUILT_IN";
		for (const int left : {0, 1})
		{
			unit.leftHand = left;
			TEST_REQUIRE(api->scene(view.get(), &frame, &image) && unit.hasMuzzle &&
			                 std::abs(unit.muzzle[0] - (left ? 92 : 100)) < .01f &&
			                 std::abs(unit.muzzle[1] - 90) < .01f &&
			                 std::abs(unit.muzzle[2] - (2 + 8 / 1.633f)) < .01f,
			             "Each built-in weapon must fire from its own arm: {0} {1}", left,
			             unit.muzzle[0]);
		}
		unit.type = "AGENTTYPE_TEST";
		unit.item = nullptr;
		unit.leftHand = 0;
		// Compare the rendered round, not just the socket returned by the model. Even
		// with no gun left in hand, its trail must start at the saved barrel tip.
		OAShot round{
		    {96, 96, 8}, {96, 84, 8}, {0, 0, 1}, 3, {0, {96, 96, 8}, {104, 88, 8}, 1}, .1f, 8};
		frame.shots = &round;
		frame.shotCount = 1;
		const auto pixels = [&]()
		{ return std::vector<uint8_t>(image.rgba, image.rgba + 4 * image.width * image.height); };
		TEST_REQUIRE(api->scene(view.get(), &frame, &image), "A released round must draw");
		const auto released = pixels();
		round.release = {};
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && pixels() != released,
		             "The round must not fire from the body centre");
		round.from[0] = 104;
		round.from[1] = 88;
		round.to[0] = 102;
		round.to[1] = 78;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && pixels() == released,
		             "The rendered path must match the barrel after switching weapons");
		// A large alien fires from the storey above the one in view.
		frame.shotCount = 0;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image), "An empty view must draw");
		const auto empty = pixels();
		frame.shotCount = 1;
		for (const auto &[height, drawn] : {std::pair<float, bool>{21, true}, {41, false}})
		{
			// Nearer the camera by as much, so that both would land in the picture.
			round.from[0] = round.from[1] = 88 + height;
			round.to[0] = round.to[1] = 100 + height;
			round.from[2] = round.to[2] = height;
			TEST_REQUIRE(api->scene(view.get(), &frame, &image) && (pixels() != empty) == drawn,
			             "A shot must show up to one storey above the view: {0}", height);
		}
		frame.shotCount = 0;
		// The pieces of a floor that broke fly, land and stay, until an older save is loaded.
		const auto blue = [&]()
		{
			int count = 0;
			for (int i = 0; i < image.width * image.height; i++)
				count += image.rgba[i * 4 + 2] > 2 * image.rgba[i * 4 + 1];
			return count;
		};
		const int whole = blue();
		const OABreak broken{1, OA_GROUND, 1, {84, 84, 0}, {}, 0};
		frame.breaks = &broken;
		frame.breakCount = 1;
		frame.seconds = 10;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && blue() > whole + 20,
		             "What broke must show its pieces: {0} {1}", whole, blue());
		frame.breakCount = 0;
		frame.seconds = 12;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && blue() > whole + 20,
		             "The pieces must stay: {0} {1}", whole, blue());
		const auto landed = pixels();
		frame.seconds = 14;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && pixels() == landed,
		             "The pieces must come to rest");
		frame.seconds = 0;
		TEST_REQUIRE(api->scene(view.get(), &frame, &image) && pixels() == empty,
		             "An older save must not keep the pieces");
		// Whether the pixel at the middle of a tile of the prop is blue, white or neither.
		const auto look = [&](int y)
		{
			const float across = 5.5f - 4 - (y + .5f - 4), down = 5.5f - 4 + (y + .5f - 4);
			const float step = 24 * std::sqrt(.5f) * float(frame.scale);
			const auto pixel =
			    at(int(80 + across * step), int(60 + down * step / 2 - 2.8f * float(frame.scale)));
			return pixel[2] > 3 * pixel[0] / 2 && pixel[2] > 3 * pixel[1] / 2   ? "blue"
			       : pixel[0] > 3 * pixel[1] / 4 && pixel[2] > 3 * pixel[1] / 4 ? "white"
			                                                                    : "neither";
		};
		const auto expect = [&](double scale, std::string first, std::string second)
		{
			frame.scale = scale;
			TEST_REQUIRE(api->scene(view.get(), &frame, &image), "A prop must draw");
			TEST_REQUIRE(look(3) == first && look(4) == second,
			             "Expected {0} and {1} at {2} pixels to a unit: {3} {4}", first, second,
			             scale, look(3), look(4));
			return true;
		};
		parts.push_back({5, 3, 0, OA_FEATURE, 1});
		parts.push_back({5, 4, 0, OA_FEATURE, 2});
		frame.parts = parts.data();
		frame.partCount = int(parts.size());
		frame.revision = 2;
		// The rule of models/tiers.js, for an error of half a unit.
		if (!expect(2, "blue", "blue") || !expect(1.4, "blue", "blue") ||
		    !expect(1.2, "white", "white") || !expect(1.4, "white", "white") ||
		    !expect(1.6, "blue", "blue"))
			return false;
		// What is left of a prop that lost a tile keeps its part of the model.
		frame.partCount--;
		frame.revision = 3;
		if (!expect(2, "blue", "neither"))
			return false;
		// A lamp hangs on one kind of wall only, and has its own levels.
		parts.pop_back();
		parts.back() = {5, 3, 0, OA_LEFT_WALL, 1};
		parts.push_back({5, 4, 0, OA_LEFT_WALL, 2});
		frame.parts = parts.data();
		frame.partCount = int(parts.size());
		frame.revision = 4;
		if (!expect(2, "blue", "neither") || !expect(1.2, "white", "neither"))
			return false;

		// The same lamp must travel with its wall when both walls leave the resting list.
		OAMovingPart walls[] = {{{120, 72, 1}, OA_LEFT_WALL, 1, 0},
		                        {{120, 96, 1}, OA_LEFT_WALL, 2, 0}};
		frame.partCount -= 2;
		frame.revision = 40;
		frame.moving = walls;
		frame.movingCount = 2;
		if (!expect(2, "blue", "neither"))
			return false;

		// A red part of the floor falls where the floor is missing, in sight of a lift.
		parts.resize(64);
		parts.erase(parts.begin() + 5 * 8 + 3);
		parts.push_back({1, 5, 0, OA_FEATURE, 4});
		OAMovingPart falling{{3 * 24, 5 * 24, 0}, OA_GROUND, 3, 0};
		frame.parts = parts.data();
		frame.partCount = int(parts.size());
		frame.revision = 5;
		frame.moving = &falling;
		frame.movingCount = 1;
		frame.scale = 2;
		// Whether its middle is red, this many texels above the floor.
		const auto fallen = [&](float height)
		{
			falling.position[2] = height;
			if (!api->scene(view.get(), &frame, &image))
				return -1;
			const auto pixel = at(12, int(77 - 2 * std::sqrt(2.f) * height));
			return int(pixel[0] > 3 * pixel[1] / 2 && pixel[0] > 3 * pixel[2] / 2);
		};
		// The rotor of a lift turns a quarter in 7.5 seconds. Nothing else turns with it.
		for (double seconds : {0., 7.5})
		{
			frame.seconds = seconds;
			TEST_REQUIRE(fallen(0) == 1, "A falling part left its place after {0} seconds",
			             seconds);
		}
		frame.seconds = 0;
		// It stays in sight for as long as its foot is on the highest floor shown.
		for (float height : {5.f, 10.f, 19.5f})
			TEST_REQUIRE(fallen(height) == 1, "A falling part is missing {0} texels up", height);
		TEST_REQUIRE(fallen(20) == 0, "A falling part shows on the floor above the last one");

		// Whoever rides the lift is drawn over its beam, which covers a unit that only stands
		// there.
		falling.position[2] = 0;
		unit.position[0] = frame.center[0] = 36;
		unit.position[1] = frame.center[1] = 132;
		frame.seconds = .3;
		const auto covered = [&](int lift)
		{
			unit.lift = lift;
			const bool drew = api->scene(view.get(), &frame, &image);
			unit.lift = 0;
			if (!drew)
				return -1;
			int count = 0;
			for (int y = 22; y <= 29; y++)
				for (int x = 70; x <= 90; x++)
					count += !(at(x, y)[0] > 2 * at(x, y)[1] && at(x, y)[0] > 2 * at(x, y)[2]);
			return count;
		};
		TEST_REQUIRE(covered(0) > 0, "Expected the beam of the lift over a unit that stands in it");
		TEST_REQUIRE(covered(1) == 0, "The beam of a lift covers its rider");
		// So it is with what is seen through: the lens that a rider holds over itself looks as
		// it does away from the lift.
		const auto lens = [&](float x, float y, int lift)
		{
			unit.position[0] = frame.center[0] = x;
			unit.position[1] = frame.center[1] = y;
			unit.item = "AEQUIPMENTTYPE_TEST_LENS";
			unit.lift = lift;
			const bool drew = api->scene(view.get(), &frame, &image);
			unit.item = nullptr;
			unit.lift = 0;
			std::vector<int> seen;
			for (int y = 22; drew && y <= 29; y++)
				for (int x = 70; x <= 90; x++)
					for (int c = 0; c < 3; c++)
						seen.push_back(at(x, y)[c]);
			return seen;
		};
		const auto unlike = [](const std::vector<int> &one, const std::vector<int> &other)
		{
			int worst = one.empty() || one.size() != other.size() ? 255 : 0;
			for (size_t i = 0; i < one.size() && i < other.size(); i++)
				worst = std::max(worst, std::abs(one[i] - other[i]));
			return worst;
		};
		const auto away = lens(96, 96, 0);
		TEST_REQUIRE(!away.empty() && away[2] > away[1] + 30 && away[0] > away[1] + 30,
		             "Expected a blue lens over the red unit");
		TEST_REQUIRE(unlike(away, lens(36, 132, 0)) > 24,
		             "Expected the beam of the lift over the lens of a unit that stands in it");
		TEST_REQUIRE(unlike(away, lens(36, 132, 1)) <= 24,
		             "The beam of a lift covers the lens of its rider: {0}",
		             unlike(away, lens(36, 132, 1)));
		unit.position[0] = unit.position[1] = frame.center[0] = frame.center[1] = 96;
		frame.seconds = 0;

		// A pane of glass between a unit and the eye tints it. So it does on a lift.
		parts.clear();
		for (uint16_t i = 0; i < 64; i++)
			parts.push_back({uint16_t(i % 8), uint16_t(i / 8), 0, OA_GROUND, 1});
		parts.push_back({4, 4, 0, OA_FEATURE, 5});
		frame.parts = parts.data();
		frame.partCount = int(parts.size());
		frame.revision = 6;
		frame.movingCount = 0;
		{
			TEST_REQUIRE(api->scene(view.get(), &frame, &image), "A pane of glass must draw");
			const std::vector<uint8_t> afoot(image.rgba, image.rgba + 160 * 120 * 4);
			const auto tinted = at(80, 26);
			TEST_REQUIRE(tinted[0] > tinted[1] && tinted[2] > tinted[1],
			             "Expected a red unit behind blue glass: {0} {1} {2}", tinted[0], tinted[1],
			             tinted[2]);
			unit.lift = 1;
			const bool drew = api->scene(view.get(), &frame, &image);
			unit.lift = 0;
			TEST_REQUIRE(drew, "A rider behind glass must draw");
			int worst = 0;
			for (size_t i = 0; i < afoot.size(); i++)
				worst = std::max(worst, std::abs(int(afoot[i]) - int(image.rgba[i])));
			TEST_REQUIRE(worst <= 2, "Glass before the rider of a lift changes by {0}", worst);
		}

		// The blade of a fan turns about its own point, and the rest of the fan stays.
		parts.back() = {4, 3, 0, OA_FEATURE, 6};
		frame.revision = 7;
		frame.unitCount = 0;
		{
			// The colour at a point of the fan's tile.
			const auto colour = [&](float x, float y, float z)
			{
				const float across = 4 * 24 + x - 96, down = 3 * 24 + y - 96;
				const auto pixel =
				    at(int(80 + 2 * (across - down) * std::sqrt(.5f)),
				       int(60 + (across + down) * std::sqrt(.5f) - 2 * std::sqrt(2.f) * (z - 2)));
				return pixel[2] > 3 * pixel[0] / 2 && pixel[2] > 3 * pixel[1] / 2   ? "blue"
				       : pixel[0] > 3 * pixel[1] / 4 && pixel[2] > 3 * pixel[1] / 4 ? "white"
				                                                                    : "neither";
			};
			// Half a turn takes .3125 seconds.
			for (double seconds : {0., .3125})
			{
				frame.seconds = seconds;
				TEST_REQUIRE(api->scene(view.get(), &frame, &image), "A fan must draw");
				const std::string here = colour(19, 12, 10), across = colour(5, 12, 10);
				TEST_REQUIRE((here == "white") == (seconds == 0) &&
				                 (across == "white") == (seconds != 0),
				             "After {0} seconds the blade of a fan is {1} where it starts and {2} "
				             "half a turn on",
				             seconds, here, across);
				TEST_REQUIRE(colour(12, 12, 4) == std::string("blue"),
				             "The rest of a fan moved after {0} seconds", seconds);
			}
			frame.seconds = 0;
		}

		// Things on a whole floor, with nobody about. One lies where the view is centred.
		parts.clear();
		for (uint16_t i = 0; i < 64; i++)
			parts.push_back({uint16_t(i % 8), uint16_t(i / 8), 0, OA_GROUND, 1});
		frame.parts = parts.data();
		frame.partCount = int(parts.size());
		frame.revision = 8;
		frame.movingCount = frame.unitCount = 0;
		OABattleItem thing{};
		thing.position[0] = thing.position[1] = 96;
		thing.position[2] = 1.5f;
		frame.items = &thing;
		frame.itemCount = 1;
		const auto reddish = [](const uint8_t *pixel)
		{ return pixel[0] > 3 * pixel[1] / 2 && pixel[0] > 3 * pixel[2] / 2; };
		const auto bluish = [](const uint8_t *pixel)
		{ return pixel[2] > 3 * pixel[0] / 2 && pixel[2] > 3 * pixel[1] / 2; };
		// How much of the picture has a colour, after drawing the thing.
		const auto share = [&](const char *type, int piece, bool (*colour)(const uint8_t *))
		{
			thing.type = type;
			thing.piece = piece;
			if (!api->scene(view.get(), &frame, &image) || thing.drawn != OA_DRAWN_MODEL)
				return -1;
			int count = 0;
			for (int i = 0; i < image.width * image.height; i++)
				count += colour(image.rgba + i * 4);
			return count;
		};
		// A piece of a suit of armour is that piece alone, with its own middle over its place.
		TEST_REQUIRE(share("AEQUIPMENTTYPE_TEST_HELMET", 2, reddish) == 0,
		             "A helmet on the ground shows the body of its suit");
		TEST_REQUIRE(share("AEQUIPMENTTYPE_TEST_HELMET", 2, bluish) > 0 && bluish(at(80, 59)),
		             "A helmet on the ground is not where it lies");
		TEST_REQUIRE(share("AEQUIPMENTTYPE_TEST_BODY", 1, bluish) == 0,
		             "A body armour on the ground shows the helmet of its suit");
		TEST_REQUIRE(share("AEQUIPMENTTYPE_TEST_BODY", 1, reddish) > 0 && reddish(at(80, 59)),
		             "A body armour on the ground is not where it lies");
		// So it is in a hand, with its middle in the grip.
		frame.itemCount = 0;
		frame.unitCount = 1;
		const auto held = [&](const char *type, int piece, bool (*colour)(const uint8_t *))
		{
			unit.item = type;
			unit.itemPiece = piece;
			const bool drew = api->scene(view.get(), &frame, &image);
			unit.item = nullptr;
			if (!drew || unit.drawn != OA_DRAWN_MODEL)
				return -1;
			int count = 0;
			for (int i = 0; i < image.width * image.height; i++)
				count += colour(image.rgba + i * 4);
			return count;
		};
		const int alone = held(nullptr, 0, reddish);
		TEST_REQUIRE(alone > 0 && held(nullptr, 0, bluish) == 0, "Expected the red unit alone");
		TEST_REQUIRE(held("AEQUIPMENTTYPE_TEST_HELMET", 2, bluish) > 0,
		             "A helmet in a hand is missing");
		TEST_REQUIRE(held("AEQUIPMENTTYPE_TEST_HELMET", 2, reddish) == alone,
		             "A helmet in a hand shows the body of its suit");
		TEST_REQUIRE(held("AEQUIPMENTTYPE_TEST_HELMET", 0, reddish) > alone,
		             "A whole suit in a hand must show its body");
		frame.itemCount = 1;
		frame.unitCount = 0;
		// Anything else is its whole model, and so is a piece that its model does not have.
		for (int piece : {0, 5})
			TEST_REQUIRE(share("AEQUIPMENTTYPE_TEST_BODY", piece, reddish) > 0 &&
			                 share("AEQUIPMENTTYPE_TEST_BODY", piece, bluish) > 0,
			             "A thing that is no piece of armour must be drawn whole: {0}", piece);
		// What lies on its side has its right below its grip. It rests on its lowest point,
		// and keeps that much above its place on the way there.
		for (float height : {0.f, 10.f})
		{
			thing.position[2] = 1.5f + height;
			TEST_REQUIRE(share("AEQUIPMENTTYPE_TEST_GUN", 0, bluish) > 0 &&
			                 bluish(at(80, 59 - int(2 * std::sqrt(2.f) * height))),
			             "A gun {0} texels above the floor is not where it should be", height);
		}
	}
	// The fallen surface reads the indices before the model is uploaded.
	writeBattle(folder, true);
	std::unique_ptr<void, decltype(api->destroy)> broken(api->create(folder.string().c_str()),
	                                                     api->destroy);
	unit = {};
	unit.type = "AGENTTYPE_TEST";
	unit.look = "";
	unit.body = unit.nextBody = OA_DOWNED;
	unit.position[0] = unit.position[1] = 96;
	frame.units = &unit;
	frame.unitCount = 1;
	frame.itemCount = 0;
	TEST_REQUIRE(broken && api->scene(broken.get(), &frame, &image) && unit.drawn == OA_NOT_DRAWN,
	             "Only the unit whose model indexes past its last vertex must stay a sprite");

	// The arc shares those invalid indices. Its very first frame needs the tinted sprite.
	frame.unitCount = 0;
	OACloud hit{OA_IMPACT, {108, 108, 10}, 10, {0, 0, 1}, 1, .25f, 0};
	frame.clouds = &hit;
	frame.cloudCount = 1;
	TEST_REQUIRE(api->scene(broken.get(), &frame, &image), "could not draw the reference hit");
	const std::vector<uint8_t> sprite(image.rgba, image.rgba + 4 * image.width * image.height);
	hit.kind = OA_STUN;
	TEST_REQUIRE(api->scene(broken.get(), &frame, &image) &&
	                 std::equal(sprite.begin(), sprite.end(), image.rgba),
	             "bad arc data lost the first frame of the hit");
	return true;
}

int main(int argc, char **argv)
{
	// The framework's own options follow the modules.
	const bool scene = argc > 3 && std::strncmp(argv[3], "--", 2);
	return argc >= 3 && checkModule(argv[1], argv[2]) &&
	               (!scene || (checkScene(argv[3]) && checkBattle(argv[3], argv[2])))
	           ? EXIT_SUCCESS
	           : EXIT_FAILURE;
}
