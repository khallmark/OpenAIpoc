// native_view TILES_SO TORONTO_BIN LAYOUTS OUT_PREFIX MAP HOUR X,Y,Z,YAW,PITCH,SCALE[...]  (draws 1280x720 PPMs)
// The real module and ruins around a city of plain blocks. Prints build time, frame time and the time of 40 hits.
#define main test_main
#include "tests/test_tile_renderer.cpp"
#undef main
#include <algorithm>
#include <iostream>
#include <sstream>
int main(int n, char **a)
{
	using clock = std::chrono::steady_clock;
	const auto ms = [](clock::time_point t) { return std::chrono::duration<double, std::milli>(clock::now() - t).count(); };
	auto lib = SDL_LoadObject(a[1]);
	auto entry = lib ? reinterpret_cast<decltype(&openapoc_tile_renderer_v2)>(SDL_LoadFunction(lib, "openapoc_tile_renderer_v2")) : nullptr;
	if (!entry) { std::cerr << SDL_GetError() << '\n'; return 1; }
	auto api = entry();
	std::ifstream in(a[3], std::ios::binary);
	std::vector<uint16_t> all(500000);
	in.read(reinterpret_cast<char *>(all.data()), 1000000);
	const int map = std::atoi(a[5]);
	std::vector<int32_t> layout(all.begin() + (map - 1) * 100000, all.begin() + map * 100000);
	std::vector<OACityTile> tiles(960);
	for (int i = 1; i < 960; i++)
	{
		std::memset(tiles[i].sprite, 1, sizeof tiles[i].sprite);
		if (i < 169 || i > 177) std::memset(tiles[i].solid, 1, sizeof tiles[i].solid);
	}
	uint8_t palette[1024] = {0, 0, 0, 0, 120, 120, 120, 255};
	OASceneFrame f{};
	f.city = {tiles.data(), layout.data(), nullptr, 0, palette, 0, 1280, 720, 0, 0};
	f.dynamic = 1; f.hour = std::atof(a[6]); f.dayPalette = f.duskPalette = palette; f.untouched = layout.data();
	f.yaw = 45; f.pitch = 30; f.scale = 1; f.center[0] = f.center[1] = 1600;
	const Folder own; writeModels(own.path);
	std::filesystem::copy_file(a[2], own.path / "toronto.bin");
	auto view = api->create(own.path.string().c_str());
	OATileImage image{};
	auto t = clock::now();
	while (!api->scene(view, &f, &image)) { if (ms(t) > 300000) { std::cerr << "no scene\n"; return 1; } std::this_thread::sleep_for(std::chrono::milliseconds(20)); }
	std::cout << "build " << ms(t) << " ms\n";
	for (int k = 7; k < n; k++)
	{
		std::string s = a[k]; std::replace(s.begin(), s.end(), ',', ' '); std::istringstream v(s);
		v >> f.center[0] >> f.center[1] >> f.center[2] >> f.yaw >> f.pitch >> f.scale;
		std::vector<double> times;
		for (int i = 0; i < 5; i++) { f.seconds += .1; f.yaw += 1e-4; t = clock::now(); api->scene(view, &f, &image); times.push_back(ms(t)); }
		std::sort(times.begin(), times.end());
		std::cout << a[k] << " median frame " << times[2] << " ms (software GL)\n";
		std::ofstream out(std::string(a[4]) + "-" + std::to_string(k - 6) + ".ppm", std::ios::binary);
		out << "P6\n" << image.width << ' ' << image.height << "\n255\n";
		for (int i = 0; i < image.width * image.height; i++) out.write(reinterpret_cast<const char *>(image.rgba + i * 4), 3);
	}
	std::vector<double> hits;
	for (int i = 0; i < 40; i++)
	{
		const float x = 300 + 60 * i; float from[3] = {x, 3250, 300}, to[3] = {x, 3700, 0}, at[3];
		t = clock::now(); api->strike(view, from, to, 60, at); hits.push_back(ms(t));
	}
	std::sort(hits.begin(), hits.end());
	std::cout << "hit median " << hits[20] << " ms, worst " << hits[39] << " ms\n";
	api->destroy(view);
}
