// effects_probe MODULE MODDIR OUTPREFIX: draw one craft with each effect through the module.
#include "game/ui/tileview/tilerenderer.h"
#include <chrono>
#include <cstring>
#include <cstdio>
#include <dlfcn.h>
#include <string>
#include <thread>
#include <vector>
int main(int, char **v)
{
	void *lib = dlopen(v[1], RTLD_NOW);
	if (!lib) { puts(dlerror()); return 1; }
	auto api = reinterpret_cast<decltype(&openapoc_tile_renderer_v2)>(dlsym(lib, "openapoc_tile_renderer_v2"))();
	std::vector<OACityTile> tiles(960);
	memset(tiles[1].sprite, 1, sizeof(tiles[1].sprite)); memset(tiles[1].solid, 1, sizeof(tiles[1].solid));
	std::vector<int32_t> layout(100000);
	for (int y = 30; y < 70; y++) std::fill_n(layout.begin() + y * 100 + 30, 40, 1);
	uint8_t pal[1024] = {0, 0, 0, 0, 60, 70, 60, 255};
	OASceneObject o{}; o.health = 1; o.id = "VEHICLE_1"; o.type = "VEHICLETYPE_VALKYRIE_INTERCEPTOR";
	o.position[0] = o.position[1] = 1600; o.position[2] = 60; o.shadow = 16; o.facing = 2.2f;
	std::fill_n(o.tint, 4, 255);
	OASceneFrame f{}; f.city = {tiles.data(), layout.data(), nullptr, 0, pal, 0, 800, 600, 0, 0};
	f.yaw = 45; f.pitch = 30; f.scale = 9; f.center[0] = f.center[1] = 1600; f.center[2] = 60; f.cut = 2000;
	f.objects = &o; f.objectCount = 1; f.dynamic = 1; f.hour = 21; f.dayPalette = f.duskPalette = pal; f.seconds = .5;
	void *view = api->create(v[2]); OATileImage im{};
	auto save = [&](const char *name) {
		for (int i = 0; i < 600 && !api->scene(view, &f, &im); i++) std::this_thread::sleep_for(std::chrono::milliseconds(50));
		if (o.drawn != OA_DRAWN_MODEL) { printf("%s not a model %d\n", name, o.drawn); return; }
		FILE *out = fopen((std::string(v[3]) + name + ".ppm").c_str(), "wb"); fprintf(out, "P6\n%d %d\n255\n", im.width, im.height);
		for (int i = 0; i < im.width * im.height; i++) fwrite(im.rgba + i * 4, 1, 3, out);
		fclose(out); printf("%s ok\n", name);
	};
	save("0-plain");
	OAMount engine[] = {{"VEQUIPMENTTYPE_SD_TURBO", 0, -1}}; o.mounts = engine; o.mountCount = 1;
	for (int slot = 0; slot < 30; slot++) { engine[0].slot = slot; if (api->scene(view, &f, &im) && o.drawn == OA_DRAWN_MODEL) { printf("engine slot %d\n", slot); break; } }
	o.facing = 5.5f; o.thrust = o.burner = 1; save("1-flame"); o.thrust = o.burner = 0; o.mountCount = 0; o.facing = 2.2f;
	o.shield = 1; save("2-shield"); o.hit = 1; save("3-shield-hit");
	o.shield = o.hit = 0;
	OAMount gun[] = {{"VEQUIPMENTTYPE_RUMBLE_CANNON", 0, .02f}};
	o.mounts = gun; o.mountCount = 1;
	for (int s = 0; s < 30; s++) { gun[0].slot = s; f.seconds = .5; if (api->scene(view, &f, &im) && o.drawn == OA_DRAWN_MODEL) { printf("slot %d\n", s); save("4-flash"); break; } }
	api->destroy(view);
}
