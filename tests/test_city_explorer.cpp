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
	mesh.render(camera, {64, 80}, palette, pixels.data(), CityMesh::Style::Projection);
	TEST_REQUIRE(pixels[40 * 64 + 32] == palette[3], "Sample original sprite at pixel centers");
	TEST_REQUIRE(pixels[40 * 64 + 33] == COLOUR_WHITE, "Preserve adjacent paint");
	TEST_REQUIRE(pixels[62 * 64 + 32] == COLOUR_WHITE, "Upper wall is visible");
	TEST_REQUIRE(pixels[79 * 64 + 32] == COLOUR_RED, "Lower storey is visible below the wall");
	camera.scale = 0.2;
	mesh.render(camera, {64, 80}, palette, pixels.data(), CityMesh::Style::Filled);
	TEST_REQUIRE(pixels[40 * 64 + 32].r > 200, "Distant roofs average neighbouring paint");
	palette[2] = COLOUR_RED;
	mesh.render(camera, {64, 80}, palette, pixels.data(), CityMesh::Style::Filled);
	TEST_REQUIRE(pixels[40 * 64 + 32].g < 10, "Changing the palette updates distant roofs");
	camera.scale = std::sqrt(2.0);
	palette[2] = COLOUR_WHITE;
	mesh.layout[20101] = 1;
	mesh.build();
	std::reverse(mesh.faces.begin(), mesh.faces.end());
	mesh.render(camera, {64, 80}, palette, pixels.data(), CityMesh::Style::Projection);
	TEST_REQUIRE(pixels[62 * 64 + 32] == COLOUR_RED, "Closer roof wins regardless of draw order");

	// Two coincident roofs straddle every strip of an odd-width viewport.
	mesh.faces = {{{0, 0, 1}, 1, 4, 16, 0, 0, 32, 32}, {{0, 0, 1}, 2, 4, 16, 0, 0, 32, 32}};
	for (auto expected : {COLOUR_RED, COLOUR_WHITE})
	{
		mesh.render(camera, {53, 9}, palette, pixels.data(), CityMesh::Style::Projection);
		for (int x = 0; x < 53; x++)
			TEST_REQUIRE(pixels[3 * 53 + x] == expected,
			             "First roof wins depth ties across strips");
		std::reverse(mesh.faces.begin(), mesh.faces.end());
	}
	return true;
}

static bool rebuiltRamp()
{
	CityMesh mesh;
	mesh.tiles.resize(941);
	for (int id : {14, 54, 937, 940})
		mesh.tiles[id].solid.set();
	mesh.tiles[14].sprite.fill(1);
	mesh.tiles[14].sprite[13 * 65 + 56] = 185;
	mesh.layout[10101] = 937;
	mesh.layout[10102] = 940;
	mesh.layout[10301] = 54;
	mesh.layout[10302] = 14;
	mesh.build();
	auto height = [&](double x, double y) { return mesh.scene.detailHeight({x, y, 0}, {0, 0, 1}); };
	TEST_REQUIRE(height(32, 112) == 34 && height(48, 112) == 26 && height(64, 112) == 18 &&
	                 height(80, 112) == 18,
	             "Bridge and street must meet at the landing");
	TEST_REQUIRE(height(33, 112) > 33.9 && height(63, 112) < 18.1,
	             "The free ramp must ease into both landings");
	TEST_REQUIRE(std::abs(height(91, 98) - 31.6) < .001,
	             "Rebuilding a road must preserve its lamp");
	CityCamera camera;
	camera.pitch = 90;
	camera.scale = 2;
	camera.center = {56, 48, 0};
	// The reconstructed slope drops from 34 to 18. Its rotated neighbour rises again.
	TEST_REQUIRE(std::abs(mesh.pickHeight(camera, {0, 0}) - 22) < .001,
	             "Zoom must intersect the sloping road");
	TEST_REQUIRE(std::abs(mesh.pickHeight(camera, {0, 0}, CityMesh::Style::Voxels) - 32) < .4,
	             "Raw mode must retain the original hit box");
	camera.center.x = 88;
	TEST_REQUIRE(std::abs(mesh.pickHeight(camera, {0, 0}) - 30) < .001,
	             "Uphill ramps must face the opposite way");
	camera.center.y += 5;
	std::vector<Colour> palette(256), pixels(32 * 32);
	palette[1] = COLOUR_RED;
	mesh.render(camera, {32, 32}, palette, pixels.data(), CityMesh::Style::Upscaled);
	auto surface = pixels[16 * 32 + 16];
	TEST_REQUIRE(surface.r > 150 && surface.b < 30,
	             "Continue the street asphalt up the tunnel ramp");
	mesh.render(camera, {32, 32}, palette, pixels.data(), CityMesh::Style::Mesh);
	TEST_REQUIRE(pixels[16 * 32 + 16].b > pixels[16 * 32 + 16].r, "Mesh mode must ignore paint");
	return true;
}

static bool plantFinJoints()
{
	CityMesh mesh;
	mesh.tiles.resize(703);
	// Minimal twin plant with a single link section at (1, 3).
	mesh.layout[30000] = 694;
	mesh.layout[30201] = 686;
	mesh.layout[30301] = 684;
	mesh.layout[30401] = 673;
	mesh.layout[50401] = 676;
	mesh.build();
	// Both stack mouths and all four banks mirror around the pipe crown.
	TEST_REQUIRE(mesh.scene.detailHeight({50, 106.1, 0}, {0, 0, 1}) == 68,
	             "The pipe crown must bisect the opening");
	for (int wing : {-1, 1})
		for (int side : {-1, 1})
		{
			auto height = [&](double x, double y)
			{ return mesh.scene.detailHeight({50 + side * x, 106.1 + wing * y, 0}, {0, 0, 1}); };
			TEST_REQUIRE(height(10.5, 41) == 86, "Stack rims must line up with the pipe");
			for (int i : {0, 1, 2})
			{
				double x = 14 + 4 * i, y = 12 + 4 * i;
				TEST_REQUIRE(height(x, 22.11) == 60 && height(x, 22.09) == 60,
				             "Each fin must sit flush with the wing roof");
				TEST_REQUIRE(height(11.99, y) == 60 && height(12.01, y) == 60,
				             "Fin must sit flush with the link roof");
				TEST_REQUIRE(height(x, y) == 60 && height(x, y - 4) == 0,
				             "Each corner must have a stepped triangular footprint");
			}
		}
	return true;
}

int compareCityExplorer(bool frames);
int main(int argc, char **argv)
{
	if (argc == 2 &&
	    (std::string(argv[1]) == "--compare-js" || std::string(argv[1]) == "--render-js"))
		return compareCityExplorer(std::string(argv[1]) == "--render-js");
	if (config().parseOptions(argc, argv))
		return EXIT_FAILURE;
	return runTestSuite({{"Orbit and zoom", cameraProjection},
	                     {"Exposed faces", exposedFaces},
	                     {"Reconstructed road and raw collision geometry", rebuiltRamp},
	                     {"Twin plant fin joints", plantFinJoints},
	                     {"Sprite projection and depth", depthAndTexture}});
}
