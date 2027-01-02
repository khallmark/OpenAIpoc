#include "game/ui/tileview/citypatchcache.h"
#include <cassert>
#include <fstream>

int main(int argc, char **argv)
{
	using namespace OpenApoc;
	using namespace CityPatches;
	assert(argc == 2);
	std::vector<CityMesh::Tile> tiles(3);
	tiles[1].solid.set(12);
	const auto key = fingerprint(tiles);
	const Table original{{{1, 0, -1}, {{1, 2, 3, 4, 5}}}, {{1, 4, 2}, {}}};
	save(argv[1], key, original);
	tiles[1].paint[0] = 21;
	auto found = load(argv[1], fingerprint(tiles), tiles.size());
	assert(found.size() == 2);
	assert(found.at({1, 0, -1}).at(0).height == 5);
	assert(found.at({1, 4, 2}).empty());
	tiles[2].solid.flip(5);
	assert(load(argv[1], fingerprint(tiles), tiles.size()).empty());
	auto changed = key;
	changed[0] ^= 1;
	assert(load(argv[1], changed, tiles.size()).empty());
	std::ofstream(argv[1], std::ios::app).put('X');
	assert(load(argv[1], key, tiles.size()).empty());
	save(argv[1], key, {{{1, 4, 2}, {{31, 0, 0, 1, 1}}}});
	assert(load(argv[1], key, tiles.size()).empty());
}
