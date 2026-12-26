// dump_blocks TORONTO_BIN OPEN_MAPS OUT_DIR: blocks-1.bin..5.bin for tools/city-explorer/toronto-bake.mjs.
// OPEN_MAPS is 5 x 10000 bytes. Each block: x y radius height (f64), walls (5 i32), count (u32), vertices, level left top (i32).
#define private public
#include "game/ui/tileview/live3d/toronto.h"
#undef private
#include <cstdio>
#include <fstream>
#include <iterator>
using namespace OpenApoc;
int main(int, char **a)
{
	std::ifstream in(a[2], std::ios::binary);
	std::vector<uint8_t> all{std::istreambuf_iterator<char>(in), {}};
	for (int m = 0; m < 5; m++)
	{
		std::vector<uint8_t> open(all.begin() + m * 10000, all.begin() + (m + 1) * 10000);
		Toronto t(a[1], open);
		std::ofstream out(std::string(a[3]) + "/blocks-" + std::to_string(m + 1) + ".bin", std::ios::binary);
		const auto put = [&](const auto &v) { out.write(reinterpret_cast<const char *>(&v), sizeof v); };
		put(uint32_t(t.blocks.size()));
		size_t n = 0;
		for (const auto &b : t.blocks)
		{
			put(b.x); put(b.y); put(b.radius); put(b.height);
			for (int w : b.walls) put(int32_t(w));
			put(uint32_t(b.vertices.size()));
			out.write(reinterpret_cast<const char *>(b.vertices.data()), b.vertices.size() * 12);
			n += b.vertices.size();
			if (a[4]) { put(int32_t(b.level)); put(int32_t(b.left)); put(int32_t(b.top)); }
		}
		std::printf("map %d: %zu blocks, %zu surfaces\n", m + 1, t.blocks.size(), n / 4);
	}
}
