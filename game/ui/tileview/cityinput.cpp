#include "game/ui/tileview/cityinput.h"
#include "framework/image.h"
#include "game/state/city/building.h"
#include "game/state/city/city.h"
#include "game/state/city/scenery.h"
#include "game/state/gamestate.h"
#include "game/state/rules/city/scenerytiletype.h"
#include "library/voxel.h"
#include <algorithm>
#include <cmath>

namespace OpenApoc
{
namespace
{
void stamp(OACityTile &tile, sp<Image> image)
{
	if (auto lazy = std::dynamic_pointer_cast<LazyImage>(image))
		image = lazy->getRealImage();
	auto sprite = std::dynamic_pointer_cast<PaletteImage>(image);
	if (!sprite)
		return;
	PaletteImageLock lock(sprite, ImageLockUse::Read);
	for (unsigned y = 0; y < std::min(49u, sprite->size.y); y++)
	{
		for (unsigned x = 0; x < std::min(65u, sprite->size.x); x++)
		{
			if (auto index = lock.get({x, y}))
				tile.sprite[y * 65 + x] = index;
		}
	}
}

int tileId(UStringView name)
{
	constexpr UStringView prefix = "CITYTILE_CITYMAP_";
	if (name.substr(0, prefix.size()) != prefix)
		return 0;
	// Every part of the city asks on every frame, and std::from_chars is slow at that.
	int id = 0;
	for (const char digit : name.substr(prefix.size()))
	{
		if (digit < '0' || digit > '9')
			return 0;
		id = id * 10 + digit - '0';
		if (id >= 960)
			return 0;
	}
	return id;
}
} // namespace

bool CityInput::update(const GameState &state)
{
	const auto &city = *state.current_city;
	bool supported = true;
	layout.assign(100000, 0);
	for (auto &part : city.scenery)
	{
		auto p = Vec3<int>(part->currentPosition) - Vec3<int>{20, 20, 1};
		if (part->destroyed || p.x < 0 || p.y < 0 || p.z < 0 || p.x >= 100 || p.y >= 100 ||
		    p.z >= 10)
			continue;
		int id = tileId(part->type.id);
		if (!id)
			supported = false;
		if (part->falling)
		{
			continue;
		}
		layout[p.x + p.y * 100 + p.z * 10000] = id;
	}
	if (!tiles.empty())
		return supported;
	// Read the entire catalogue: reconstructed facades also sample tiles that
	// may have disappeared from this particular city.
	tiles.resize(960);
	for (auto &[name, type] : state.scenery_tile_types)
	{
		int id = tileId(name);
		if (!id || !type || !type->voxelMap)
			continue;
		auto &tile = tiles[id];
		tile.general = type->tile_type == SceneryTileType::TileType::General;
		tile.building = tile.general && type->value;
		stamp(tile, type->sprite);
		stamp(tile, type->overlaySprite);
		for (int i = 0; i < 16384; i++)
			tile.solid[i] = type->voxelMap->getBit({i % 32, i / 32 % 32, i / 1024});
	}
	for (auto &building : city.buildings)
	{
		auto bounds = building->bounds;
		lots.insert(lots.end(),
		            {bounds.p0.x - 20, bounds.p0.y - 20, bounds.p1.x - 20, bounds.p1.y - 20});
	}
	return supported;
}

float CityInput::surface(Vec3<float> point) const
{
	const int x = std::floor(point.x), y = std::floor(point.y), base = std::floor(point.z);
	if (x < 0 || y < 0 || x >= 3200 || y >= 3200)
		return -1;
	bool open = false;
	// Less than a storey up, or a bridge overhead would count.
	for (int z = std::min(base + 12, 159); z >= std::max(base - 12, 0); z--)
	{
		const int id = layout[x / 32 + y / 32 * 100 + z / 16 * 10000];
		const bool solid = id && tiles[id].solid[x % 32 + y % 32 * 32 + z % 16 * 1024];
		if (solid && open)
			return float(z + 1);
		open |= !solid;
	}
	return -1;
}
} // namespace OpenApoc
