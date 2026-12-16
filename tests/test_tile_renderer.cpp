#include "game/ui/tileview/tilerenderer.h"
#include "tests/test_helpers.h"
#include <SDL_loadso.h>
#include <cstring>
#include <memory>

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
	return true;
}

int main(int argc, char **argv)
{
	return argc >= 3 && checkModule(argv[1], argv[2]) ? EXIT_SUCCESS : EXIT_FAILURE;
}
