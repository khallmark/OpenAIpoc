// Standalone CPU checks run by test_native_scenes.py.
#include "game/ui/tileview/cityfade.h"
#include "game/ui/tileview/cityinput.h"
#include "game/ui/tileview/citylight.h"
#include <algorithm>
#include <cassert>
#include <cstring>

using namespace OpenApoc;

static void repair()
{
	CityInput input;
	input.tiles.resize(2);
	input.tiles[1].building = 1;
	std::memset(input.tiles[1].solid, 1, sizeof(input.tiles[1].solid));
	input.mass.resize(10000);
	input.walls.resize(2);
	input.closed.resize(2);
	input.layout.resize(100000);
	CityCamera camera;
	camera.pitch = 90;
	CityFade fade;
	const Vec3<double> subject{1616, 1616, 16};
	fade.update(input, camera, &subject, {});
	assert(!fade.where());
	input.layout[35050] = 1;
	fade.update(input, camera, &subject, {});
	assert(fade.where() && fade.where()[35050]);
}

static void lamps()
{
	CityMesh mesh;
	std::vector<Colour> palette(256);
	const CityLightMap empty(mesh, palette, palette);
	auto lamp = mksp<City3D::Model>();
	lamp->quads.resize(11);
	for (auto &face : lamp->quads)
		face.points.fill({0, 0, 2});
	lamp->quads[9].points.fill({0, 0, 15.6});
	mesh.scene.instances.push_back({lamp, {1616, 1616, 16}, 0, 24});
	CityLightMap map(mesh, palette, palette);
	const auto lit = map.lamps;
	assert(lit != empty.lamps && map.radiance != empty.radiance);
	std::vector<uint8_t> gone(100000, 1);
	gone[15050] = 2;
	map.updateLamps(gone);
	assert(map.lamps == empty.lamps && map.radiance == empty.radiance);
	map.updateLamps(gone);
	assert(map.lampRevision == 1);
	gone[15050] = 1;
	map.updateLamps(gone);
	assert(map.lamps == lit);
}

int main()
{
	repair();
	lamps();
}
