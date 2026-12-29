#include "game/state/city/scenery.h"
#include "game/state/city/vehicle.h"
#include "game/state/rules/city/scenerytiletype.h"
#include "game/ui/tileview/cityfade.h"
#include "game/ui/tileview/cityinput.h"
#include "game/ui/tileview/citymesh.h"
#include "game/ui/tileview/live3d/toronto.h"
#ifdef CITY_FLIGHT
#include "game/ui/tileview/cityflight.h"
#endif
#ifdef CITY_GLES
#include "game/ui/tileview/citygl.h"
#endif
#ifdef GROUND_GLES
#include "game/ui/tileview/groundgl.h"
#endif
#include "game/ui/tileview/groundlighting.h"
#include "game/ui/tileview/tileplugin.h"
#include "tests/test_helpers.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstring>
#include <glm/common.hpp>
#include <glm/geometric.hpp>
#include <iostream>
#include <iterator>
#include <set>
#include <thread>

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

static bool sceneryChanges()
{
	GameState state;
	auto city = mksp<City>();
	city->id = "CITYMAP_HUMAN";
	city->size = {24, 24, 5};
	state.cities[city->id] = city;
	state.current_city = {&state, city->id};
	for (auto id : {"CITYTILE_CITYMAP_31", "CITYTILE_CITYMAP_215"})
	{
		auto type = mksp<SceneryTileType>();
		type->tile_type = SceneryTileType::TileType::General;
		type->connection.assign(4, false);
		type->hill.assign(4, false);
		type->tube.assign(6, false);
		state.scenery_tile_types[id] = type;
	}
	auto part = mksp<Scenery>();
	part->initialPosition = {22, 21, 2};
	part->currentPosition = part->initialPosition;
	part->type = {&state, "CITYTILE_CITYMAP_31"};
	city->initial_tiles[part->initialPosition] = part->type;
	city->scenery.push_back(part);
	city->initCity(state);
	CityInput input;
	constexpr int cell = 10102;
	TEST_REQUIRE(input.update(state) && input.layout[cell] == 31, "Missing intact part");
	part->becomeRubble({&state, "CITYTILE_CITYMAP_215"});
	TEST_REQUIRE(input.update(state) && input.layout[cell] == 215, "Missing rubble");
	part->repair(state);
	TEST_REQUIRE(input.update(state) && input.layout[cell] == 31, "Repair left rubble behind");
	return true;
}

static bool overspawnPose()
{
	Vehicle v;
	auto &mission = v.missions.emplace_back();
	mission.type = VehicleMission::MissionType::Rampage;
	v.animationDelay = 145;
	TEST_REQUIRE(TilePlugin::walkerPose(v).action == OA_WALKER_IDLE,
	             "Waiting for a path must leave the Overspawn standing");
	mission.currentPlannedPath.push_back({1, 2, 3});
	for (int tick : {0, 29, 145, 289, 290, 319})
	{
		v.animationDelay = tick;
		const auto pose = TilePlugin::walkerPose(v);
		TEST_REQUIRE(pose.action == OA_WALKER_WALK &&
		                 std::abs(pose.phase * 10 - tick % 290 / 29.f) < .0001f,
		             "Stride out of step with the sprite at tick {0}", tick);
	}
	mission.timeToSnooze = VehicleMission::RAMPAGE_TICKS_PER_TILE / 2;
	const auto hit = TilePlugin::walkerPose(v);
	TEST_REQUIRE(hit.action == OA_WALKER_SLAM && hit.phase == .5f,
	             "Breaking an obstacle must interrupt the stride");
	return true;
}

#ifdef TEST_GROUND_LIGHTING
static bool floodlightLens()
{
	// The west-facing floodlight has a lens but no cone.
	GroundMesh room;
	room.size = {3, 3, 1};
	room.tileset = "08";
	room.instances.push_back({1, 1, 0, (334 << 3) | 3});
	const GroundLighting lighting(room, room.instances);
	TEST_REQUIRE(lighting.halos.size() == 7 && std::abs(lighting.halos[0] - 30.44f) < .001f &&
	                 std::abs(lighting.halos[1] - 35.15f) < .001f,
	             "The floodlight must shine from its lens");
	return true;
}

static bool lampRoomsEndAtWalls()
{
	// A lamp stands in the west room. A roof covers it, and a wall parts it from the east room.
	GroundMesh map;
	map.size = {8, 3, 2};
	map.tileset = "37";
	map.instances.push_back({1, 1, 0, (119 << 3) | 3});
	for (uint16_t y = 0; y < 3; y++)
	{
		map.instances.push_back({3, y, 0, (1 << 3) | 1});
		for (uint16_t x = 0; x < 8; x++)
			map.instances.push_back({x, y, 1, 2 << 3});
	}
	auto dimmed = [&](const GroundLighting &lighting, int x, int y, int z)
	{ return int(lighting.light[x * 2 + 16 * (y * 2 + 6 * (z * 2))][3]); };
	const GroundLighting whole(map, map.instances);
	TEST_REQUIRE(dimmed(whole, 1, 1, 0) == 255, "The lamp must rule its own room");
	TEST_REQUIRE(!dimmed(whole, 1, 1, 1), "The lamp must not darken the roof above it");
	TEST_REQUIRE(!dimmed(whole, 4, 1, 0), "The lamp must not darken the room behind the wall");
	auto roof = map.instances;
	map.instances.erase(std::find_if(map.instances.begin(), map.instances.end(), [](auto &part)
	                                 { return part[0] == 1 && part[1] == 1 && part[2] == 1; }));
	const GroundLighting shaft(map, map.instances);
	TEST_REQUIRE(dimmed(shaft, 1, 1, 1) == 255 && !dimmed(shaft, 2, 1, 1),
	             "A shaft over the lamp must not darken the roof beside it");
	map.instances = roof;
	// Without the wall both sides are one room, but damage does not change the even light.
	auto broken = map.instances;
	for (size_t i = 1; i < broken.size(); i++)
		if ((broken[i][3] & 3) == 1)
			broken[i][2] = 2;
	TEST_REQUIRE(!dimmed({map, broken}, 4, 1, 0), "Damage must not darken the next room");
	map.instances = broken;
	TEST_REQUIRE(dimmed({map, broken}, 4, 1, 0) == 255, "An open hall is one room");
	return true;
}
#endif

static bool fallingCraftBlasts()
{
	CityCamera camera;
	camera.pitch = 9;
	const auto craft = camera.center;
	const auto blast = craft - Vec3<double>{9.6, 9.6, 3.2};
	TEST_REQUIRE(camera.effectDepth(blast) > camera.depth(craft),
	             "The falling craft covers its blast at depth {0}", camera.effectDepth(blast));
	return true;
}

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
	// The live view hides what is nearer than a depth, for the picture and for clicks.
	const auto nearer = anchor + camera.toward() * 40.0;
	const auto moved = camera.project(nearer);
	TEST_REQUIRE(std::abs(moved.x - 80) < 1e-6 && std::abs(moved.y + 44) < 1e-6 &&
	                 std::abs(camera.depth(nearer) - camera.depth(anchor) - 40) < 1e-6 &&
	                 camera.depth(anchor + Vec3<double>{0, 0, 16}) > camera.depth(anchor),
	             "Depth must grow toward the viewer without moving the picture");
	return true;
}

static bool followFade()
{
	// Two towers in one lot, one on each side of a car, and a walkway over the road further on.
	CityInput input;
	input.tiles.resize(960);
	input.walls.assign(960, false);
	input.closed.assign(960, false);
	input.closed[300] = true;
	for (int id : {1, 104, 200, 209, 300})
		std::memset(input.tiles[id].solid, 1, sizeof(input.tiles[id].solid));
	input.tiles[200].general = input.tiles[200].building = 1;
	input.lots = {40, 40, 60, 60};
	input.layout.assign(100000, 0);
	const auto cell = [](int x, int y, int z) { return x + y * 100 + z * 10000; };
	std::fill_n(input.layout.begin(), 10000, 1);
	for (int z = 1; z < 8; z++)
		input.layout[cell(47, 47, z)] = input.layout[cell(53, 53, z)] = 200;
	// The far tower has an entrance, which is a road and no part of a building, and a tree.
	input.layout[cell(53, 53, 1)] = 300;
	input.layout[cell(54, 53, 1)] = 104;
	for (int x = 45; x < 56; x++)
		input.layout[cell(x, 30, 2)] = 209;
	// Another tower, at the edge of its lot. Outside the lot stand a wing, and a shed that touches
	// only the lowest storeys.
	input.lots.insert(input.lots.end(), {70, 70, 74, 74});
	for (int z = 1; z < 8; z++)
		input.layout[cell(73, 73, z)] = 200;
	for (int z = 1; z < 6; z++)
		input.layout[cell(74, 73, z)] = 200;
	input.layout[cell(73, 74, 1)] = 200;
	input.findMasses();

	CityCamera camera;
	camera.pitch = 20;
	CityFade fade;
	const auto watch = [&](const Vec3<double> *car, float seconds, std::vector<int> falling = {})
	{
		using Clock = std::chrono::steady_clock;
		for (const auto end = Clock::now() + std::chrono::duration<float>(seconds);
		     Clock::now() < end;)
		{
			fade.update(input, camera, car, falling);
			std::this_thread::sleep_for(std::chrono::milliseconds(20));
		}
		fade.update(input, camera, car, falling);
	};
	const Vec3<double> between{50.5 * 32, 50.5 * 32, 16}, under{50.5 * 32, 30.5 * 32, 16};
	// Step by hand. An update never counts for more than 0.1 s, so waking up late does no harm.
	fade.update(input, camera, &between, {});
	TEST_REQUIRE(fade.list().size() == 1 && fade.list()[0].opacity > .5f && !fade.open({53, 53, 3}),
	             "A tower must fade smoothly");
	fade.update(input, camera, &between, {});
	TEST_REQUIRE(fade.list().size() == 1 && fade.list()[0].opacity > .4f,
	             "A tower must go on fading smoothly");
	watch(&between, .5f);
	TEST_REQUIRE(fade.list().size() == 1 && fade.list()[0].opacity < .5f,
	             "Only the tower before the car must fade, not {0} models", fade.list().size());
	for (int z = 1; z < 8; z++)
		TEST_REQUIRE(fade.open({53, 53, z}) && !fade.open({47, 47, z}),
		             "All of that tower must fade, and nothing of the one behind, at {0}", z);
	TEST_REQUIRE(!fade.open({53, 53, 0}) && !fade.open({54, 53, 1}),
	             "The ground and the tree must stay");
	// The repaired storey joins a tower that is already fading.
	input.layout[cell(53, 53, 8)] = 200;
	fade.update(input, camera, &between, {});
	TEST_REQUIRE(fade.open({53, 53, 8}) && fade.open({53, 53, 3}),
	             "Repair must extend the fade without restarting it");
	const Vec3<double> behind{44.5 * 32, 44.5 * 32, 16};
	camera.pitch = 12;
	watch(&behind, .5f);
	float clear = 1;
	for (const auto &layer : fade.list())
		clear *= 1 - layer.opacity;
	TEST_REQUIRE(fade.list().size() == 2 && clear > .59f,
	             "Two towers must not cover the car more than 40%, but {0} leave {1}",
	             fade.list().size(), clear);
	camera.pitch = 20;
	watch(&under, 1.2f);
	TEST_REQUIRE(fade.open({45, 30, 2}) && fade.open({55, 30, 2}) && !fade.open({53, 53, 3}) &&
	                 fade.list().size() == 1,
	             "The walkway must fade from end to end, and the tower must be back");
	const Vec3<double> beside{70.5 * 32, 70.5 * 32, 16};
	watch(&beside, 1.2f);
	TEST_REQUIRE(fade.open({73, 73, 7}) && fade.open({74, 73, 1}) && fade.open({74, 73, 5}) &&
	                 !fade.open({73, 74, 1}) && fade.list().size() == 1,
	             "A wing outside the lot must fade with its tower, and a shed must not");
	watch(&between, 1.2f, {1 + cell(53, 53, 7)});
	TEST_REQUIRE(fade.list().empty(), "A tower that falls must be solid");
	watch(&between, .5f);
	watch(nullptr, 1.f);
	TEST_REQUIRE(!fade.where() && fade.list().empty(), "Without a car nothing may stay faded");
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

// The voxels still decide what is hit and how high the ground is, so the model must fit them.
static bool groundFitsVoxels()
{
	CityMesh mesh;
	mesh.tiles.resize(960);
	std::vector<int> ids;
	for (auto [first, last] : {std::pair{1, 12}, {169, 176}, {875, 883}, {941, 946}})
		for (int id = first; id <= last; id++)
		{
			mesh.tiles[id].solid.set();
			mesh.tiles[id].sprite.fill(1);
			mesh.layout[202 * ids.size() % 10000 + 10101] = id;
			ids.push_back(id);
		}
	mesh.build();
	TEST_REQUIRE(mesh.faces.size() == ids.size() * 5, "Each part of the ground stands alone");
	for (auto face : mesh.faces)
	{
		TEST_REQUIRE(face.side, "Ground {0} must come from the GLB models", face.tile);
		// Whole, cut, and a rear side with paint from further in and turned round.
		for (int i = 0; i < 4; i++)
		{
			if (i == 1)
				face.u = 5, face.v = 3, face.width = 9, face.height = 11;
			if (i > 1 && face.direction % 2)
				face.rear = face.tile + 1024 * 20 + (i == 3 ? 32768 : 0);
			const auto surface = face.surface();
			auto plain = face;
			plain.side = nullptr;
			const auto expected = plain.surface();
			TEST_REQUIRE(surface.points == expected.points && surface.uv == expected.uv &&
			                 std::abs(surface.light - expected.light) < 1e-6,
			             "Side {0} of ground {1} left its voxels", face.direction, face.tile);
		}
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
	mesh.render(camera, {64, 80}, palette, pixels.data(), {CityMesh::Style::Projection});
	TEST_REQUIRE(pixels[40 * 64 + 32] == palette[3], "Sample original sprite at pixel centers");
	TEST_REQUIRE(pixels[40 * 64 + 33] == COLOUR_WHITE, "Preserve adjacent paint");
	TEST_REQUIRE(pixels[62 * 64 + 32] == COLOUR_WHITE, "Upper wall is visible");
	TEST_REQUIRE(pixels[79 * 64 + 32] == COLOUR_RED, "Lower storey is visible below the wall");
	camera.scale = 0.2;
	mesh.render(camera, {64, 80}, palette, pixels.data(), {CityMesh::Style::Filled});
	TEST_REQUIRE(pixels[40 * 64 + 32].r > 200, "Distant roofs average neighbouring paint");
	palette[2] = COLOUR_RED;
	mesh.render(camera, {64, 80}, palette, pixels.data(), {CityMesh::Style::Filled});
	TEST_REQUIRE(pixels[40 * 64 + 32].g < 10, "Changing the palette updates distant roofs");
	camera.scale = std::sqrt(2.0);
	palette[2] = COLOUR_WHITE;
	mesh.layout[20101] = 1;
	mesh.build();
	std::reverse(mesh.faces.begin(), mesh.faces.end());
	mesh.render(camera, {64, 80}, palette, pixels.data(), {CityMesh::Style::Projection});
	TEST_REQUIRE(pixels[62 * 64 + 32] == COLOUR_RED, "Closer roof wins regardless of draw order");

	// Two coincident roofs straddle every strip of an odd-width viewport.
	mesh.faces = {{{0, 0, 1}, 1, 4, 16, 0, 0, 32, 32}, {{0, 0, 1}, 2, 4, 16, 0, 0, 32, 32}};
	for (auto expected : {COLOUR_RED, COLOUR_WHITE})
	{
		mesh.render(camera, {53, 9}, palette, pixels.data(), {CityMesh::Style::Projection});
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
	mesh.render(camera, {32, 32}, palette, pixels.data(),
	            {CityMesh::Style::Upscaled, true, false, true});
	TEST_REQUIRE(pixels[16 * 32 + 16].r > 150 && pixels[16 * 32 + 16].b < 30,
	             "Camera motion must paint ramps before the full texture cache exists");
	mesh.render(camera, {32, 32}, palette, pixels.data(), {CityMesh::Style::Upscaled});
	auto surface = pixels[16 * 32 + 16];
	TEST_REQUIRE(surface.r > 150 && surface.b < 30,
	             "Continue the street asphalt up the tunnel ramp");
	mesh.render(camera, {32, 32}, palette, pixels.data(), {CityMesh::Style::Mesh});
	TEST_REQUIRE(pixels[16 * 32 + 16].b > pixels[16 * 32 + 16].r, "Mesh mode must ignore paint");
	return true;
}

static bool narrowSunBed()
{
	CityMesh mesh;
	mesh.tiles.resize(253);
	mesh.layout[10100] = 249;
	mesh.layout[10101] = 251;
	mesh.layout[10200] = 246;
	mesh.layout[10201] = 248;
	mesh.layout[20100] = 243;
	mesh.layout[20101] = 240;
	mesh.build();
	CityCamera camera;
	camera.center = {16, 80, 0};
	camera.pitch = 90;
	std::vector<Colour> palette(256), pixels(9 * 9);
	// Even the smallest bed has a copper dome.
	for (int ink = 66; ink <= 75; ink++)
		palette[ink] = COLOUR_RED;
	mesh.render(camera, {9, 9}, palette, pixels.data(), {CityMesh::Style::Upscaled, false});
	TEST_REQUIRE(pixels[40].r > 150 && pixels[40].b < 30, "Missing copper dome");
	return true;
}

static bool rotundaCourses()
{
	CityMesh mesh;
	mesh.tiles.resize(875);
	// The 4×4 footprint starts at (0,0). Insert an extra drum on the second dome.
	for (int i : {0, 1})
	{
		int p = 10302 + 6 * i;
		mesh.layout[p - 202] = 832;
		mesh.layout[p] = 824;
		mesh.layout[p + 10000] = 835;
		if (i)
			mesh.layout[p + 20000] = 835;
		mesh.layout[p + (5 + i) * 10000] = 868;
	}
	mesh.build();
	for (int i : {0, 1})
	{
		// The cap is offset from the tile center to match its painted silhouette.
		double x = 49 + 192 * i;
		auto height = [&](double y) { return mesh.scene.detailHeight({x, y, 0}, {0, 0, 1}); };
		TEST_REQUIRE(std::abs(height(75) - (96 + 16 * i)) < .001,
		             "An extra drum must raise the dome by one floor");
		TEST_REQUIRE(height(135) == 59 + 16 * i && height(139) == 0,
		             "Entrance must follow the same offset and extend past the dome");
	}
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

#ifdef CITY_FLIGHT
static bool manualFlight()
{
	CityMesh mesh;
	mesh.scene.height.resize(3200 * 3200);
	// A vertical wall leaves no height sample. Rotate it to face the bike.
	auto wall = mksp<City3D::Model>();
	wall->quad({0, -8, 0}, {0, 8, 0}, {0, 8, 100}, {0, -8, 100}, 1);
	mesh.scene.instances.push_back({wall, {1616, 1764, 0}, 1, 12});
	CityFlight flight(mesh, {50, 50}, 17);
	flight.paused = true;
	flight.following = false;
	auto &bike = flight.actors[0];
	auto wing = flight.actors[1].position;
	flight.advance(.5, 1, 0, 0);
	TEST_REQUIRE(bike.position.y >= 1769 && bike.position.y < 1769.4,
	             "The five-unit clearance must stop the bike before the wall");
	flight.advance(.5, 0, 0, 1);
	flight.advance(.5, 1, 0, 0);
	TEST_REQUIRE(std::abs(bike.position.z - 116) < 1e-8 && bike.position.y < 1742,
	             "Climbing above the roof must allow forward movement");
	TEST_REQUIRE(flight.ticks == 0 && flight.actors[1].position == wing && flight.pulses.empty(),
	             "Manual controls must leave the paused encounter frozen");
	flight.paused = false;
	flight.following = true;
	for (int i = 0; i < 30; i++)
		flight.advance(1. / 60, 0, 0, 0);
	TEST_REQUIRE(flight.ticks == 72 && flight.view({640, 360}).camera.center == bike.position,
	             "Follow must resume on the rider and preserve fractional simulation steps");
	flight.paused = true;
	flight.following = false;
	flight.angle = bike.angle = City3D::pi / 2;
	bike.speed = 36 * 32;
	auto crosses = [&](double x, double z)
	{
		bike.position = {x, 1780, z};
		flight.advance(1. / 144, 1, 0, 0);
		return bike.position.y < 1764;
	};
	TEST_REQUIRE(!crosses(1616, 88), "One fast step must not tunnel through the wall");
	TEST_REQUIRE(!crosses(1627, 103) && crosses(1628, 104), "Round the corner with hull clearance");
	mesh.scene.instances.clear();
	mesh.faces.push_back({{50, 55, 6}, 1, 4, 4, 0, 0, 32, 32});
	mesh.scene.height[1764 * 3200 + 1616] = 100;
	CityFlight bridge(mesh, {50, 50}, 17);
	bridge.paused = true;
	bridge.following = false;
	auto &pilot = bridge.actors[0];
	pilot.position = {1616, 1800, 88};
	bridge.advance(1, 1, 0, 0);
	TEST_REQUIRE(pilot.position.y < 1750, "Pass under the deck after the wall is removed");
	pilot.position = {1616, 1776, 88};
	bridge.advance(.5, 0, 0, 1);
	TEST_REQUIRE(pilot.position.z <= 95 && pilot.position.z > 94.6, "Stop at the underside");
	return true;
}
#endif

#ifdef CITY_GLES
static bool citySprites()
{
	std::vector<uint8_t> image(BakedCity::spriteBytes);
	image[4] = image[7] = image[1029] = image[1031] = 255;
	// (0, 3200, 16) projects to the very left edge at row 1744. At this
	// density each output column spans two source pixels and each row three.
	CityCamera camera{45, 30, {0, 3200, 16}, std::sqrt(2.)};
	image[2048 + 1744 * 6400] = image[2048 + 1747 * 6400 + 2] = 1;
	std::array<Colour, 9> pixels;
	for (bool dusk : {false, true})
	{
		pixels.fill(COLOUR_WHITE);
		BakedCity::drawSprites(image, camera, {6, 9}, {3, 3}, dusk, pixels.data());
		for (int i = 0; i < 9; i++)
		{
			Colour expected = dusk ? Colour{0, 255, 0} : COLOUR_RED;
			TEST_REQUIRE((i == 4 || i == 8) ? pixels[i] == expected : !pixels[i].a,
			             "City sprite sampling must preserve pixel centers, clipping and palette");
		}
	}
	return true;
}
#endif

#ifdef GROUND_GLES
static bool groundMotion()
{
	GroundMesh map;
	map.size = {2, 1, 2};
	map.atlasSize = {1024, 40};
	map.atlas.resize(1024 * 40);
	// Two instances use the same upward-facing triangle, different sprite columns.
	map.vertices = {0, 0, 0, 0, 0, 1, 4, 4, 24, 0, 0, 0, 0, 1, 4, 4, 0, 24, 0, 0, 0, 1, 4, 4};
	map.atlas[10 * 1024 + 6] = COLOUR_RED;
	map.atlas[10 * 1024 + 38] = {0, 255, 0};
	map.instances = {{0, 0, 0, 0}, {1, 0, 0, 8}, {0, 0, 1, 9}};
	map.batches = {{0, 3, 2, 0, 0}, {0, 3, 1, 1, 16}};
	double top = City3D::pi / 2;
	GroundCamera camera{top, top, 1 / sqrt(2.), {3, -2}, 2, false, true, false, 0};
	std::vector<Colour> pixels(64 * 40);
	const auto &left = pixels[10 * 64 + 15], &right = pixels[10 * 64 + 39];
	map.drawMotion(camera, {64, 40}, pixels.data());
	TEST_REQUIRE(left.g > 200 && right.g > 200, "Upper wall must cover the left floor");
	camera.walls = false;
	map.drawMotion(camera, {64, 40}, pixels.data());
	TEST_REQUIRE(left.r > 200 && right.g > 200, "Hiding walls must reveal both floor textures");
	for (size_t i = 6; i < map.vertices.size(); i += 8)
		map.vertices[i] += 1024;
	map.drawMotion(camera, {64, 40}, pixels.data());
	TEST_REQUIRE(left.r > 200 && right.g > 200,
	             "Sides that the original never drew must show their own sprite");
	camera.solo = true;
	map.drawMotion(camera, {64, 40}, pixels.data());
	TEST_REQUIRE(!left.a && !right.a, "Solo must leave hidden floors transparent");
	map.sprites = {{1, 0, 1, 0}, {1, 0, 1, 8}};
	map.atlasSize = {2048, 160};
	map.atlas.assign(2048 * 160, {0, 0, 0, 0});
	map.atlas[56 * 2048 + 32] = COLOUR_RED;
	map.atlas[56 * 2048 + 96] = COLOUR_WHITE;
	camera = {City3D::pi / 4, City3D::pi / 6, 1, {0, 0}, 2, true, true, false, .75};
	map.drawMotion(camera, {64, 40}, pixels.data());
	TEST_REQUIRE(pixels[14 * 64 + 44] == COLOUR_WHITE,
	             "Overlapping sprites must retain painter order while panning");
	camera.spriteFraction = .5;
	map.drawMotion(camera, {64, 40}, pixels.data());
	TEST_REQUIRE(!pixels[14 * 64 + 44].a, "Sprites must stop at the moving comparison split");
	return true;
}

static bool groundDestination()
{
	BakedCity city;
	city.views = {{"57", {100, 200, 60}, 1, 1, 45, 30},
	              {"62", {180, 200, 18}, 1, 1, 45, 30},
	              {"ramp", {141, 200, 0}, 1, 1, 45, 30}};
	TEST_REQUIRE(city.groundSet(1, {4, 200, 60}) == 2 && city.groundSet(1, {5, 200, 0}) == 32,
	             "Only landmarks strictly within three tiles count, regardless of altitude");
	TEST_REQUIRE(city.groundSet(1, {140, 200, 18}) == 32 && city.groundSet(1, {141, 200, 0}) == 25,
	             "Nearest mapped view wins, with the first view breaking ties");
	TEST_REQUIRE(city.groundSet(2, {180, 200, 0}) == 22 && city.groundSet(5, {180, 200, 0}) == 26,
	             "The same landmark can have a different function on another difficulty");
	return true;
}
#endif

// The end of a wall shows when the section beside it fades or falls. Its faces must fill the
// outline, apart from the groove of the red stripe, or the hollow inside shows. They stay a hair
// inside, because on the same edge they show through the wall as a dark line at some zooms.
static bool wallEnds()
{
	for (std::string shape : {"wall-straight-outer", "wall-straight-inner", "wall-bent-outer",
	                          "wall-bent-inner", "round-tower"})
		for (std::string level : {"lower", "top"})
		{
			const auto name = shape + "-" + level;
			double first = 0, second = 0;
			const auto model = City3D::authored(
			    name, {{"steel", [](double u, double v) { return City3D::UV(u, v); }}});
			for (const auto &q : model->quads)
			{
				const auto &p = q.points;
				const auto on = [&](int axis, double at)
				{
					return std::all_of(p.begin(), p.end(), [&](const auto &v)
					                   { return std::abs(v[axis] - at) < 1e-3; });
				};
				const double area = glm::length(glm::cross(p[2] - p[0], p[3] - p[1])) / 2;
				if (on(1, -16))
					first += area;
				if (shape.find("straight") == std::string::npos ? on(0, -16) : on(1, 16))
					second += area;
			}
			// 32 wide and 16 high, less the slanted corners and a groove of 2.5 by .5. The
			// foot, 28 wide, reaches .1 into the storey below.
			double outline = (level == "top" ? 495.25 : 496.5) + 2.8;
			if (shape == "round-tower")
			{
				// Tower quarters have a .75-deep recess between projecting rims, a
				// 30-wide foot and a raised roof with a narrower red groove.
				outline = 32 * 16 - 8 - .75 * 13 + 30 * .1;
				if (level == "top")
					outline += 30 * 1.35 - 1.6 * .35;
			}
			for (double area : {first, second})
				TEST_REQUIRE(area > outline - 4 && area < outline - 1,
				             "The ends of " + name + " do not fit its outline");
		}
	return true;
}

// A tube goes on through its neighbours and into the towers, so every part that reaches the
// border of its tile needs the same outline there, seen from its own side.
static bool tubeRims()
{
	const std::string sides = "nesw";
	const auto rim = [](const City3D::Model &model, int k)
	{
		std::set<std::pair<float, float>> outline;
		for (const auto &q : model.quads)
			for (const auto &p : q.points)
				if (const auto at = City3D::turn(p.x, p.y, -k); at.y == -16)
					outline.insert({k % 2 ? p.y : p.x, p.z});
		return outline;
	};
	const auto expected = rim(*City3D::authored("tube-ns"), 0);
	TEST_REQUIRE(expected.size() == 28, "The end of a tube has 28 corners");
	for (int k = 0; k < 4; k++)
	{
		const auto name = std::string(1, sides[k]);
		for (const auto &part :
		     {std::string(k % 2 ? "tube-ew" : "tube-ns"), "tube-arm-" + name, "tower-dock-" + name})
			TEST_REQUIRE(rim(*City3D::authored(part), k) == expected,
			             part + " does not meet the tube beside it");
	}
	// Nothing else may reach the border, or it would show in the neighbour's tube.
	for (const std::string part : {"tube-junction", "tube-cap", "tube-lift", "tube-sill-n",
	                               "tube-sill-e", "tube-sill-s", "tube-sill-w"})
		for (int k = 0; k < 4; k++)
			TEST_REQUIRE(rim(*City3D::authored(part), k).empty(), part + " leaves its tile");
	return true;
}

// The towers of the Space Port carry a dish or a wing in the tiles above and beside them.
static bool portTowers()
{
	const auto bounds = [](const std::string &name)
	{
		const auto part = City3D::authored(name);
		City3D::Point low(INFINITY), high(-INFINITY);
		for (const auto &q : part->quads)
			for (const auto &p : q.points)
			{
				low = glm::min(low, p);
				high = glm::max(high, p);
			}
		return std::make_pair(low, high);
	};
	TEST_REQUIRE(std::abs(bounds("port-tower").second.z - 112) < .001 &&
	                 std::abs(bounds("port-tower-low").second.z - 80) < .001,
	             "The dishes stand on the towers, seven and five levels up");
	TEST_REQUIRE(City3D::authored("port-tower")->quads.size() ==
	                 City3D::authored("port-tower-low")->quads.size() + 8,
	             "Only the tall towers have glass");
	for (const std::string wing : {"port-wing-498", "port-wing-509"})
	{
		const auto [low, high] = bounds(wing);
		TEST_REQUIRE(low.z == 0 && high.z <= 16 && low.y >= -16 && high.y <= 16,
		             wing + " leaves its tile");
		// The shaft of the tower is 26 wide in the next tile: from 19 to 45.
		const auto joint = wing == "port-wing-498" ? high.x : -low.x;
		const auto free = wing == "port-wing-498" ? -low.x : high.x;
		TEST_REQUIRE(joint > 19 && joint < 20 && free < 16, wing + " does not meet its tower");
	}
	return true;
}

// Both light maps find a street lamp by its shape alone, and hang its light at its tenth face.
static bool streetLamps()
{
	const City3D::Pictures picture{
	    {"tile", [](double u, double v) { return City3D::tileUV(14, u, v); }}};
	for (const std::string name : {"lamp-even", "lamp-odd"})
	{
		const auto lamp = City3D::authored(name, picture);
		double low = INFINITY, high = -INFINITY;
		for (const auto &q : lamp->quads)
			for (const auto &p : q.points)
			{
				low = std::min(low, p.z);
				high = std::max(high, p.z);
			}
		TEST_REQUIRE(lamp->quads.size() == 11 && low == 2 && std::abs(high - 15.6) <= .01,
		             "The lights no longer recognize " + name);
		const auto &head = lamp->quads[9].points;
		const auto middle = (head[0] + head[2]) * .5;
		const City3D::Point even{8.5, -14, high}, odd{-14, 8.5, high};
		TEST_REQUIRE(glm::length(middle - (name == "lamp-odd" ? odd : even)) < 1e-3,
		             "The light must hang at the head of " + name);
	}
	return true;
}

// A garden or grove belongs to one storey. Only its tall trees reach into the next, and they
// have a low form for under a road or a tube. All of its paint is on the sheet of the plants.
static bool gardensAndGroves()
{
	for (int t = 94; t < 110; t++)
	{
		const auto name = (t < 98 ? "park-" : "grove-") + std::to_string(t);
		TEST_REQUIRE(City3D::hasAuthored(name + "-tall") == City3D::hasAuthored(name + "-low"),
		             name + " needs a low form of its tall trees");
		for (const std::string form : {"", "-low", "-tall"})
		{
			if (!City3D::hasAuthored(name + form))
				continue;
			bool painted = true;
			const auto plants = City3D::authored(name + form, {{"plants", [&](double u, double v)
			                                                    {
				                                                    painted &= u >= 0 && u <= 160 &&
				                                                               v >= 0 && v <= 240;
				                                                    return City3D::UV{u, v};
			                                                    }}});
			double high = 0;
			for (const auto &q : plants->quads)
				for (const auto &p : q.points)
					high = std::max(high, p.z);
			TEST_REQUIRE(painted, name + form + " has paint outside its sheet");
			// The statue of the monument is taller than its storey, and nothing stands above it.
			TEST_REQUIRE(t == 97 || (form == "-tall") == (high > 15.001),
			             name + form + " has the wrong height");
		}
	}
	return true;
}

// No CD required. The optional stream comes from cityparts.test.mjs, before
// palette cladding packs its own sheets into each renderer's atlas.
// Every face of every part, as the web reads it from the same files.
static bool everyPart(std::istream &web)
{
	using namespace City3D;
	std::string name;
	size_t count, total = 0;
	while (web >> name >> count)
	{
		struct Face
		{
			int ink;
			std::string picture;
			double light;
			std::array<std::array<double, 5>, 4> corners;
		};
		std::vector<Face> faces(count);
		Pictures pictures;
		for (auto &face : faces)
		{
			web >> face.ink >> face.picture >> face.light;
			for (auto &corner : face.corners)
				for (auto &value : corner)
					web >> value;
			if (face.ink < 0)
				pictures[face.picture] = [](double u, double v) { return UV(u, v); };
		}
		TEST_REQUIRE(web, "Incomplete web part " + name);
		const auto part = authored(name, pictures);
		TEST_REQUIRE(part->quads.size() == count, "Wrong number of faces for " + name);
		for (size_t i = 0; i < count; i++)
		{
			const auto &q = part->quads[i];
			const auto &face = faces[i];
			bool same = q.index == face.ink && std::abs(q.light - face.light) < .0001;
			for (int k = 0; k < 4 && same; k++)
			{
				const auto &c = face.corners[k];
				same = glm::distance(q.points[k], Point(c[0], c[1], c[2])) < .0001 &&
				       (face.ink >= 0 ||
				        (std::abs(q.uv[k].x - c[3]) < .0003 && std::abs(q.uv[k].y - c[4]) < .0003));
			}
			TEST_REQUIRE(same, "Web and native differ on " + name + " face " + std::to_string(i));
		}
		total += count;
	}
	TEST_REQUIRE(total, "No web parts to compare");
	return true;
}

static bool wallCurtains()
{
	using namespace City3D;
	CityMesh mesh;
	mesh.tiles.resize(960);
	for (int i = 0; i < 4; i++)
	{
		int p = 10101 + i % 2 + 100 * (i / 2);
		mesh.layout[p] = mesh.layout[p + 10000] = 114 + i;
		mesh.layout[p + 4] = 110 + i;
	}
	mesh.layout[10109] = mesh.layout[20109] = 114;
	Builder builder(mesh);
	TEST_REQUIRE(mesh.scene.instances.size() == 14, "Expected two levels of tower and corner");
	for (const auto &item : mesh.scene.instances)
	{
		const bool tower = item.center.x < 96, inner = !tower && item.center.x < 256;
		const bool top = inner || item.center.z == 32;
		const std::string shape = tower   ? "round-tower"
		                          : inner ? "wall-bent-inner"
		                                  : "wall-bent-outer";
		const auto expected = authored(shape + (top ? "-top" : "-lower"),
		                               {{"steel", [](double u, double v) { return UV(u, v); }}});
		TEST_REQUIRE(item.model->quads.size() == expected->quads.size(), "Wrong mesh for " + shape);
		TEST_REQUIRE(item.emitsCurtain() == (top && !tower),
		             "Only the perimeter caps should emit a curtain");
	}
	const auto original = mesh.layout;
	mesh.layout[20101] = 0;
	Builder damaged(mesh, original);
	for (const auto &item : mesh.scene.instances)
		if (item.center.x < 96)
			TEST_REQUIRE(!item.emitsCurtain(), "A broken tower must not gain a shield");
	return true;
}

static bool fortressParts()
{
	using namespace City3D;
	CityMesh mesh;
	mesh.tiles.resize(960);
	constexpr int tiles[] = {197, 198, 199, 200, 203, 204, 208};
	std::copy(std::begin(tiles), std::end(tiles), mesh.layout.begin() + 10101);
	Builder builder(mesh);
	TEST_REQUIRE(mesh.scene.instances.size() == std::size(tiles), "Expected one fortress per cell");
	for (size_t i = 0; i < std::size(tiles); i++)
	{
		const int t = tiles[i];
		const auto name = "fortress-" + std::to_string(t);
		const auto raw =
		    authored(name, {{"tile", [t](double u, double v) { return tileUV(t, u, v); }}});
		const auto &item = mesh.scene.instances[i];
		TEST_REQUIRE(mesh.scene.parts[10101 + i] == Part::Rebuilt && !item.rotation &&
		                 item.center == Point(48 + 32 * i, 48, 16) &&
		                 item.model->quads.size() == raw->quads.size(),
		             "Wrong placement for " + name);
		Point low(100), high(-100);
		int projected = 0;
		for (size_t j = 0; j < raw->quads.size(); j++)
		{
			const auto &q = raw->quads[j];
			const auto &placed = item.model->quads[j];
			TEST_REQUIRE(q.points == placed.points && q.light == placed.light,
			             "Wrong mesh for " + name);
			for (int k = 0; k < 4; k++)
			{
				const auto p = q.points[k];
				low = glm::min(low, p);
				high = glm::max(high, p);
				const auto uv = q.uv[k];
				if (q.index < 0)
				{
					projected++;
					const auto local = UV(uv) - tileUV(t, 0, 0);
					TEST_REQUIRE(placed.index < 0 && placed.uv[k] == uv && local.x >= 0 &&
					                 local.x <= 64 && local.y >= 0 && local.y <= 48,
					             "Wrong facade paint for " + name);
				}
			}
		}
		TEST_REQUIRE(projected && low == Point(-16, -16, 0) && high == Point(16, 16, 16),
		             "Missing paint or incorrect bounds for " + name);
	}
	return true;
}

// The slum's shafts and the ground under its catwalks belong to the city, but the land behind them
// is as open as before.
static bool landForRuins()
{
	std::vector<int> layout(100000);
	const auto fill = [&](int left, int top, int right, int bottom, int id)
	{
		for (int y = top; y <= bottom; y++)
			std::fill(&layout[y * 100 + left], &layout[y * 100 + right] + 1, id);
	};
	std::fill_n(layout.begin(), 10000, 1);
	fill(0, 0, 20, 99, 169);
	fill(5, 5, 6, 6, 177);
	// Three yards, each joined to the land outside by one of these parts, and one by nothing.
	for (int id : {175, 176, 177})
	{
		const int y = 20 + (id - 175) * 10;
		fill(21, y, 21, y, id);
		fill(22, y - 2, 30, y + 2, 174);
	}
	fill(60, 60, 65, 65, 171);
	const auto open = Toronto::openLand(layout);
	TEST_REQUIRE(open.size() == 10000, "Expected a mark for each tile, not {0}", open.size());
	for (int i = 0; i < 10000; i++)
	{
		const int x = i % 100, y = i / 100;
		const bool expected = layout[i] >= 169 && layout[i] <= 174 && x < 60;
		TEST_REQUIRE(bool(open[i]) == expected, "Tile {0}, {1} with part {2} must {3} ruins", x, y,
		             layout[i], expected ? "allow" : "keep out");
	}
	return true;
}

int compareCityExplorer(bool frames);
int compareGroundExplorer(bool desktop);
int main(int argc, char **argv)
{
	if (argc == 2 && std::string(argv[1]) == "--compare-parts")
		return everyPart(std::cin) ? EXIT_SUCCESS : EXIT_FAILURE;
#ifdef GROUND_GLES
	if (argc == 2 && (std::string(argv[1]) == "--render-ground" ||
	                  std::string(argv[1]) == "--render-ground-desktop"))
		return compareGroundExplorer(std::string(argv[1]) == "--render-ground-desktop");
#endif
	if (argc == 2 &&
	    (std::string(argv[1]) == "--compare-js" || std::string(argv[1]) == "--render-js"))
		return compareCityExplorer(std::string(argv[1]) == "--render-js");
	if (config().parseOptions(argc, argv))
		return EXIT_FAILURE;
	return runTestSuite({{"Orbit and zoom", cameraProjection},
	                     {"Scenery damage and repair", sceneryChanges},
	                     {"Overspawn animation", overspawnPose},
	                     {"Blasts on a falling craft", fallingCraftBlasts},
#ifdef TEST_GROUND_LIGHTING
	                     {"Floodlight lens", floodlightLens},
	                     {"Lamp rooms", lampRoomsEndAtWalls},
#endif
	                     {"What hides a followed vehicle", followFade},
	                     {"Exposed faces", exposedFaces},
	                     {"Ground models fit the voxels", groundFitsVoxels},
#ifdef CITY_GLES
	                     {"City sprite camera and palettes", citySprites},
#endif
#ifdef CITY_FLIGHT
	                     {"Manual flight and paused encounters", manualFlight},
#endif
#ifdef GROUND_GLES
	                     {"Ground destination", groundDestination},
	                     {"Ground camera motion", groundMotion},
#endif
	                     {"Reconstructed road and raw collision geometry", rebuiltRamp},
	                     {"Closed ends of the city wall", wallEnds},
	                     {"City wall curtain emitters", wallCurtains},
	                     {"Joins of the people tubes", tubeRims},
	                     {"Towers and wings of the Space Port", portTowers},
	                     {"Street lamps carry their light", streetLamps},
	                     {"Gardens and groves", gardensAndGroves},
	                     {"Fortress parts and facade paint", fortressParts},
	                     {"Land for the ruins of Toronto", landForRuins},
	                     {"Two-tile sun bed", narrowSunBed},
	                     {"District rotunda and entrance", rotundaCourses},
	                     {"Twin plant fin joints", plantFinJoints},
	                     {"Sprite projection and depth", depthAndTexture}});
}
