#pragma once

#include "game/ui/tileview/mapframe_api.h"
#include "library/sp.h"
#include "library/strings.h"
#include "library/vec.h"
#include <deque>
#include <functional>
#include <map>
#include <memory>
#include <unordered_map>
#include <vector>

namespace OpenApoc
{
class Doodad;
class GameState;
class Image;
class Palette;
class Projectile;
class TileObject;
class VoxelMap;

// Describes one view's map for a native renderer. Reads the game and never changes it. The
// frame points into this object until the next call.
class MapScene
{
  public:
	// Where this draw shows the middle of an object, between two simulation steps.
	using DrawCenter = std::function<Vec3<float>(const sp<TileObject> &)>;

	void city(OAMapFrame &frame, const GameState &state, const Palette &palette, const Palette &day,
	          const Palette &dusk, const Palette &night, const DrawCenter &center);
	// `reveal` is the debug option that shows the whole map.
	void battle(OAMapFrame &frame, const GameState &state, const Palette &palette, bool reveal,
	            const DrawCenter &center);

  private:
	std::map<sp<Image>, OASprite> sprites;
	std::unordered_map<const void *, uint32_t> typeNumbers;
	std::vector<OAPartType> types;
	// Deques keep their elements in place, so the types can point at them.
	std::deque<UString> typeNames;
	std::deque<std::vector<uint8_t>> shapes;
	std::vector<OAMapPart> parts, nextParts, original, moving;
	uint64_t revision = 0;
	std::vector<OALot> lots;
	std::vector<OAVehicle> vehicles;
	std::deque<std::vector<OAMount>> mounts;
	std::vector<OAUnit> units;
	std::vector<OAItem> items;
	std::vector<OAEffect> effects;
	// Weak keys, so that a number never passes to another shot at the same address.
	std::map<std::weak_ptr<Projectile>, int, std::owner_less<>> shots;
	int lastShot = 0;

	void begin();
	void finish(OAMapFrame &frame, const Palette &palette);
	OASprite sprite(const sp<Image> &image, Vec2<float> origin);
	uint32_t addType(const void *type, const UString &id, int kind, int flags,
	                 const OASprite &picture, const OASprite &overlay, const sp<VoxelMap> &shape);
	void addEffect(int kind, const sp<Doodad> &doodad, int group);
	void addShot(const sp<Projectile> &shot, const char *firer, const DrawCenter &center,
	             const std::function<bool(Vec3<float>)> &visible);
};

void put(float (&to)[3], Vec3<float> from);
void put(int32_t (&to)[3], Vec3<int> from);
const uint8_t *bytes(const Palette &palette);
} // namespace OpenApoc
