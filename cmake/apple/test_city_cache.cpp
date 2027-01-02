#include "game/ui/tileview/citypaintcache.h"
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

	// The same facade may borrow distinct colours in two different layouts.
	const std::string path = std::string(argv[1]) + ".paint";
	auto &tile = tiles[1];
	auto &below = tiles[0];
	auto &above = tiles[2];
	int calls = 0;
	auto fill =
	    [&](CityMesh::Tile &target, const CityMesh::Tile &lower, const CityMesh::Tile &upper)
	{
		++calls;
		target.paint[0] = target.sprite[0] + lower.sprite[0] + upper.sprite[0];
	};
	tile.sprite[0] = 3;
	CityPaintCache first;
	first.apply(tile, below, above, fill);
	above.sprite[0] = 4;
	first.apply(tile, below, above, fill);
	first.save(path);
	assert(calls == 2);
	CityPaintCache next;
	next.load(path);
	tile.paint.fill(0);
	tile.solid.flip(2);
	next.apply(tile, below, above, fill);
	assert(calls == 2 && tile.paint[0] == 7);
	above.sprite[0] = 0;
	next.apply(tile, below, above, fill);
	assert(calls == 2 && tile.paint[0] == 3);
	below.sprite[0] = 5;
	next.apply(tile, below, above, fill);
	assert(calls == 3 && tile.paint[0] == 8);
	tile.sprite[0] = 1;
	next.apply(tile, below, above, fill);
	assert(calls == 4 && tile.paint[0] == 6);
	next.save(path);

	// Corrupt a pixel while preserving the file length.
	std::fstream damage(path, std::ios::in | std::ios::out | std::ios::binary);
	damage.seekp(-1, std::ios::end);
	damage.put('X');
	damage.close();
	CityPaintCache repaired;
	repaired.load(path);
	repaired.apply(tile, below, above, fill);
	assert(calls == 5 && tile.paint[0] == 6);
}
