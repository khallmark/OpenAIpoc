#include "game/ui/tileview/citymesh.h"
#include "tests/test_helpers.h"
#include <algorithm>
#include <cmath>

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

static bool cameraProjection()
{
	CityCamera camera;
	camera.scale = std::sqrt(2.0);
	const auto origin = camera.center;
	const auto x = camera.project(origin + Vec3<double>{32, 0, 0});
	const auto y = camera.project(origin + Vec3<double>{0, 32, 0});
	const auto z = camera.project(origin + Vec3<double>{0, 0, 16});
	TEST_REQUIRE(std::abs(x.x - 32) < 1e-6 && std::abs(y.x + 32) < 1e-6 &&
	                 std::abs(x.y - 16) < 1e-6 && std::abs(y.y - 16) < 1e-6 &&
	                 std::abs(z.y + 16) < 1e-6,
	             "The classic projection must match the sprite grid");
	camera.orbit(123, -50);
	const Vec2<double> cursor{80, -44};
	const auto anchor = camera.plane(cursor, 96);
	camera.zoom(2.5, cursor, 96);
	const auto after = camera.project(anchor);
	TEST_REQUIRE(std::abs(after.x - 80) < 1e-6 && std::abs(after.y + 44) < 1e-6,
	             "Zoom should leave the selected roof under the cursor");
	return true;
}

static bool exposedFaces()
{
	CityMesh mesh;
	mesh.tiles.resize(3);
	mesh.tiles[1].solid.set();
	mesh.tiles[1].sprite[4] = 27;
	mesh.tiles[2].solid.set(32 * 8 + 1024 * 5);
	mesh.tiles[2].sprite[0] = 11;
	mesh.layout[99] = mesh.layout[100] = mesh.layout[101] = 1;
	mesh.layout[102] = 2;
	mesh.build();
	int area = 0, tops = 0;
	for (const auto &face : mesh.faces)
	{
		area += face.width * face.height;
		if (face.direction == 4)
		{
			tops++;
		}
	}
	TEST_REQUIRE(tops == 4, "Each roof must be a single merged rectangle");
	TEST_REQUIRE(area == 3 * (4 * 512 + 1024) + 5 - 2 * (512 + 1),
	             "Only touching voxels hide faces, never a wrapped row or a whole partial wall");
	for (auto index : mesh.tiles[1].paint)
	{
		TEST_REQUIRE(index == 27, "Extend the only opaque texel to the entire surface");
	}
	return true;
}

static bool depthAndTexture()
{
	CityMesh mesh;
	mesh.tiles.resize(3);
	for (int i : {1, 2})
	{
		mesh.tiles[i].solid.set();
		mesh.tiles[i].sprite.fill(i);
	}
	mesh.layout[0] = 1;
	mesh.layout[10000] = 2;
	mesh.tiles[2].sprite[16 * 65 + 32] = 3;
	mesh.build();
	CityCamera camera;
	camera.center = {16, 16, 32};
	camera.scale = std::sqrt(2.0);
	std::vector<Colour> palette(256);
	palette[1] = COLOUR_RED;
	palette[2] = COLOUR_WHITE;
	palette[3] = {10, 20, 30};
	TEST_REQUIRE(std::abs(mesh.pickHeight(camera, {0, 0}) - 32) < 0.4,
	             "Zoom uses the front roof rather than the ground");
	std::vector<Colour> pixels(64 * 80);
	std::reverse(mesh.faces.begin(), mesh.faces.end());
	mesh.render(camera, {64, 80}, palette, pixels.data(), true);
	TEST_REQUIRE(pixels[40 * 64 + 32] == palette[3], "Sample original sprite at pixel centers");
	TEST_REQUIRE(pixels[40 * 64 + 33] == COLOUR_WHITE, "Preserve adjacent paint");
	TEST_REQUIRE(pixels[62 * 64 + 32] == COLOUR_WHITE, "Upper wall is visible");
	TEST_REQUIRE(pixels[79 * 64 + 32] == COLOUR_RED, "Lower storey is visible below the wall");
	camera.scale = 0.2;
	mesh.render(camera, {64, 80}, palette, pixels.data(), false);
	TEST_REQUIRE(pixels[40 * 64 + 32].r > 200, "Distant roofs average neighbouring paint");
	palette[2] = COLOUR_RED;
	mesh.render(camera, {64, 80}, palette, pixels.data(), false);
	TEST_REQUIRE(pixels[40 * 64 + 32].g < 10, "Changing the palette updates distant roofs");
	camera.scale = std::sqrt(2.0);
	palette[2] = COLOUR_WHITE;
	mesh.layout[20101] = 1;
	mesh.build();
	std::reverse(mesh.faces.begin(), mesh.faces.end());
	mesh.render(camera, {64, 80}, palette, pixels.data(), true);
	TEST_REQUIRE(pixels[62 * 64 + 32] == COLOUR_RED, "Closer roof wins even when drawn first");
	return true;
}

int main(int argc, char **argv)
{
	if (config().parseOptions(argc, argv))
		return EXIT_FAILURE;
	return runTestSuite({{"Orbit and zoom", cameraProjection},
	                     {"Exposed faces", exposedFaces},
	                     {"Sprite projection and depth", depthAndTexture}});
}
