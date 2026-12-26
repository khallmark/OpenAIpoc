#include "game/ui/tileview/mapscene.h"
#include "framework/image.h"
#include "framework/palette.h"
#include "game/state/rules/doodadtype.h"
#include "game/state/shared/doodad.h"
#include "game/state/shared/projectile.h"
#include "game/state/tilemap/tileobject.h"
#include "game/state/tilemap/tileobject_doodad.h"
#include "game/state/tilemap/tileobject_projectile.h"
#include "library/voxel.h"
#include <algorithm>
#include <cstring>

namespace OpenApoc
{
void MapScene::put(float (&to)[3], Vec3<float> from)
{
	for (int i = 0; i < 3; i++)
		to[i] = from[i];
}

void MapScene::put(int32_t (&to)[3], Vec3<int> from)
{
	for (int i = 0; i < 3; i++)
		to[i] = from[i];
}

const uint8_t *MapScene::bytes(const Palette &palette)
{
	static_assert(sizeof(Colour) == 4);
	return reinterpret_cast<const uint8_t *>(palette.colours.data());
}

void MapScene::begin()
{
	nextParts.clear();
	moving.clear();
	vehicles.clear();
	mounts.clear();
	units.clear();
	items.clear();
	effects.clear();
	for (auto shot = shots.begin(); shot != shots.end();)
		shot = shot->first.expired() ? shots.erase(shot) : std::next(shot);
}

void MapScene::finish(OAMapFrame &frame, const Palette &palette)
{
	// The records have no padding, so equal bytes mean equal parts.
	static_assert(sizeof(OAMapPart) == 9 * 4);
	if (!revision || nextParts.size() != parts.size() ||
	    (!parts.empty() &&
	     std::memcmp(nextParts.data(), parts.data(), parts.size() * sizeof(OAMapPart))))
	{
		std::swap(parts, nextParts);
		revision++;
	}
	const auto list = [](const auto &from, auto &to, uint32_t &count)
	{
		to = from.data();
		count = static_cast<uint32_t>(from.size());
	};
	frame.palette = bytes(palette);
	frame.partsRevision = revision;
	list(types, frame.partTypes, frame.partTypeCount);
	list(parts, frame.parts, frame.partCount);
	list(original, frame.originalParts, frame.originalPartCount);
	list(moving, frame.movingParts, frame.movingPartCount);
	list(lots, frame.lots, frame.lotCount);
	list(vehicles, frame.vehicles, frame.vehicleCount);
	list(units, frame.units, frame.unitCount);
	list(items, frame.items, frame.itemCount);
	list(effects, frame.effects, frame.effectCount);
}

OAMapSprite MapScene::sprite(const sp<Image> &image, Vec2<float> origin)
{
	if (!image)
		return {};
	auto [found, fresh] = sprites.emplace(image, OAMapSprite{});
	auto &stored = found->second;
	if (fresh)
	{
		auto real = image;
		if (auto lazy = std::dynamic_pointer_cast<LazyImage>(real))
			real = lazy->getRealImage();
		if (auto indexed = std::dynamic_pointer_cast<PaletteImage>(real))
		{
			PaletteImageLock lock(indexed, ImageLockUse::Read);
			stored.pixels = static_cast<const uint8_t *>(lock.getData());
			stored.bytes = 1;
		}
		else if (auto rgb = std::dynamic_pointer_cast<RGBImage>(real))
		{
			RGBImageLock lock(rgb, ImageLockUse::Read);
			stored.pixels = static_cast<const uint8_t *>(lock.getData());
			stored.bytes = 4;
		}
		if (stored.pixels)
		{
			stored.width = real->size.x;
			stored.height = real->size.y;
			stored.key = sprites.size();
		}
	}
	auto result = stored;
	result.x = -origin.x;
	result.y = -origin.y;
	return result;
}

uint32_t MapScene::addType(const void *type, const UString &id, int kind, int flags,
                           const OAMapSprite &picture, const OAMapSprite &overlay,
                           const sp<VoxelMap> &shape)
{
	OAPartType result{};
	result.id = typeNames.emplace_back(id).c_str();
	result.kind = kind;
	result.flags = flags;
	result.sprite = picture;
	result.overlay = overlay;
	if (shape)
	{
		const auto size = shape->getSize();
		put(result.voxelSize, size);
		auto &bits = shapes.emplace_back((size_t(size.x) * size.y * size.z + 7) / 8);
		size_t bit = 0;
		for (int z = 0; z < size.z; z++)
			for (int y = 0; y < size.y; y++)
				for (int x = 0; x < size.x; x++, bit++)
					if (shape->getBit({x, y, z}))
						bits[bit / 8] |= 1 << bit % 8;
		result.voxels = bits.data();
	}
	const auto number = static_cast<uint32_t>(types.size());
	types.push_back(result);
	typeNumbers.emplace(type, number);
	return number;
}

void MapScene::addEffect(int kind, const sp<Doodad> &doodad, int group)
{
	if (!doodad || !doodad->tileObject)
		return;
	const auto image = doodad->getSprite();
	if (!image)
		return;
	OAEffect effect{};
	effect.kind = kind;
	effect.type = doodad->type ? doodad->type.id.c_str() : nullptr;
	effect.group = group;
	put(effect.position, doodad->getPosition());
	if (doodad->lifetime > 0)
		effect.age = std::clamp(float(doodad->age) / doodad->lifetime, 0.0f, 1.0f);
	effect.sprite = sprite(image, Vec2<float>(doodad->getImageOffset()));
	effects.push_back(effect);
}

void MapScene::addShot(const sp<Projectile> &fired, const char *firer,
                       const std::function<bool(Vec3<float>)> &visible)
{
	const auto &shot = *fired;
	if (!shot.tileObject || shot.delay_ticks_remaining > 0 || shot.projectile_sprites.empty())
		return;
	const auto [number, fresh] = shots.emplace(fired, lastShot + 1);
	lastShot += fresh;
	const bool missile = shot.type == Projectile::Type::Missile;
	const auto shift = shot.tileObject->getDrawCenter() - shot.tileObject->getCenter();
	auto image = shot.projectile_sprites.begin();
	for (const auto &point : shot.spritePositions)
	{
		// Beams repeat their pictures and missiles do not, as in the Classic view.
		if (image == shot.projectile_sprites.end())
		{
			if (missile)
				break;
			image = shot.projectile_sprites.begin();
		}
		if (*image && visible(point))
		{
			OAEffect effect{};
			effect.kind = missile ? OA_EFFECT_MISSILE : OA_EFFECT_BEAM;
			effect.group = number->second;
			effect.firer = firer;
			effect.originKnown = visible(shot.firerPosition);
			if (effect.originKnown)
				put(effect.origin, shot.firerPosition);
			put(effect.position, point + shift);
			effect.sprite = sprite(*image, {0, 0});
			effects.push_back(effect);
		}
		++image;
	}
}
} // namespace OpenApoc
