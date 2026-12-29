#include "game/ui/tileview/battleplugin.h"
#include "framework/image.h"
#include "framework/logger.h"
#include "framework/palette.h"
#include "framework/renderer.h"
#include "game/state/battle/battle.h"
#include "game/state/battle/battledoor.h"
#include "game/state/battle/battleexplosion.h"
#include "game/state/battle/battlehazard.h"
#include "game/state/battle/battleitem.h"
#include "game/state/battle/battlemappart.h"
#include "game/state/battle/battleunit.h"
#include "game/state/gamestate.h"
#include "game/state/rules/aequipmenttype.h"
#include "game/state/rules/battle/battleunitanimationpack.h"
#include "game/state/rules/battle/battleunitimagepack.h"
#include "game/state/rules/battle/damage.h"
#include "game/state/rules/doodadtype.h"
#include "game/state/shared/aequipment.h"
#include "game/state/shared/agent.h"
#include "game/state/shared/doodad.h"
#include "game/state/shared/projectile.h"
#include "game/state/tilemap/tilemap.h"
#include "game/state/tilemap/tileobject_battleunit.h"
#include "game/state/tilemap/tileobject_shadow.h"
#include "game/ui/tileview/burning.h"
#include "game/ui/tileview/citymesh.h"
#include "game/ui/tileview/shotvisibility.h"
#include "game/ui/tileview/tileplugin.h"
#include <SDL_loadso.h>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <functional>
#include <glm/common.hpp>
#include <glm/geometric.hpp>
#include <list>
#include <map>
#include <tuple>

namespace OpenApoc
{
namespace
{
const Vec3<float> TEXELS{24, 24, 20};
constexpr float PI = 3.14159265f;

static_assert(int(BodyState::Dead) == OA_DEAD && int(BodyState::Prone) == OA_PRONE);
static_assert(int(HandState::Firing) == OA_FIRING);
static_assert(int(MovementState::Brainsuck) == OA_BRAINSUCK &&
              int(MovementState::Strafing) == OA_STRAFE);

void put(float *to, Vec3<float> v)
{
	to[0] = v.x;
	to[1] = v.y;
	to[2] = v.z;
}

// How far an animation is that counts down from a number of frames.
float progress(unsigned ticks, int frames, int ticksPerFrame)
{
	return frames > 0 ? std::clamp(1.f - float(ticks) / float(frames * ticksPerFrame), 0.f, 1.f)
	                  : 1.f;
}

// The pieces of a suit of armour, in the order of OABattleUnit::armour.
constexpr std::array<BodyPart, 5> SUIT{BodyPart::Body, BodyPart::Helmet, BodyPart::LeftArm,
                                       BodyPart::RightArm, BodyPart::Legs};

// What OABattleItem::piece is for a thing: its place in a suit from 1, or 0 for no armour.
int pieceOf(const AEquipmentType &type)
{
	if (type.type != AEquipmentType::Type::Armor)
		return 0;
	const auto found = std::find(SUIT.begin(), SUIT.end(), type.body_part);
	return found == SUIT.end() ? 0 : int(found - SUIT.begin()) + 1;
}

// The entry for a pose, or null. The pack's own lookups add an empty entry when it has none.
template <typename Map, typename Key>
const BattleUnitAnimationPack::AnimationEntry *entry(const Map &map, const Key &key,
                                                     Vec2<int> facing)
{
	auto pose = map.find(key);
	if (pose == map.end())
		return nullptr;
	auto way = pose->second.find(facing);
	return way == pose->second.end() ? nullptr : way->second.get();
}

// What it takes to cut a tracer, kept between shots and frames.
struct Tracer
{
	std::vector<Vec3<float>> points, colors, sum;
	std::vector<float> squares, best;
	std::vector<int> cut, ends;
};

// Cuts the colours of a tracer into at most four stretches so that each holds colours that are
// alike. Leaves the place after the end of each stretch in `ends`.
void stretches(Tracer &t)
{
	const auto &colors = t.colors;
	const int count = int(colors.size()), most = std::min(4, count), row = count + 1;
	// How far the colours from first to last stray from their mean.
	t.sum.assign(row, Vec3<float>{0, 0, 0});
	t.squares.assign(row, 0);
	for (int i = 0; i < count; i++)
	{
		t.sum[i + 1] = t.sum[i] + colors[i];
		t.squares[i + 1] = t.squares[i] + glm::dot(colors[i], colors[i]);
	}
	auto spread = [&](int first, int last)
	{
		const auto total = t.sum[last + 1] - t.sum[first];
		return t.squares[last + 1] - t.squares[first] - glm::dot(total, total) / (last + 1 - first);
	};
	// best[k * row + i]: the least spread of the first i colours in k + 1 stretches.
	t.best.assign(size_t(most) * row, 0);
	t.cut.assign(size_t(most) * row, 0);
	auto best = [&](int k, int i) -> float & { return t.best[size_t(k) * row + i]; };
	auto cut = [&](int k, int i) -> int & { return t.cut[size_t(k) * row + i]; };
	for (int i = 1; i <= count; i++)
		best(0, i) = spread(0, i - 1);
	for (int k = 1; k < most; k++)
		for (int i = k + 1; i <= count; i++)
		{
			best(k, i) = best(k - 1, i - 1);
			cut(k, i) = i - 1;
			for (int j = k; j < i - 1; j++)
				if (const float cost = best(k - 1, j) + spread(j, i - 1); cost < best(k, i))
				{
					best(k, i) = cost;
					cut(k, i) = j;
				}
		}
	// No more stretches than it takes: a tracer of one colour stays whole.
	int used = 0;
	while (used + 1 < most && best(used, count) > .02f * count)
		used++;
	t.ends.assign(used + 1, 0);
	for (int k = used, end = count; k >= 0; end = cut(k, end), k--)
		t.ends[k] = end;
}

// The picture of a doodad of this type at an age, as Doodad::getSprite() picks it.
sp<Image> frameAt(const DoodadType &type, int age)
{
	int time = 0;
	sp<Image> frame;
	for (const auto &f : type.frames)
	{
		frame = f.image;
		time += f.time * TICKS_MULTIPLIER;
		if (time > age)
			break;
	}
	return frame;
}

bool isGas(const UString &id)
{
	return id == "DOODAD_18_SMOKE" || id == "DOODAD_19_ALIEN_GAS" || id == "DOODAD_20_STUN_GAS";
}

// Explosive payloads share a centre picture. Only infer a weapon when both the
// explosion on this tile and its equipment definition are unambiguous.
OABlastLook blastLook(const GameState &state, const Battle &battle, const Doodad &centre)
{
	const auto &spread = *centre.explosionSpread;
	if (isGas(spread))
		return OA_GAS;
	const BattleExplosion *match = nullptr;
	for (const auto &e : battle.explosions)
		if (e->position == Vec3<int>(centre.position) &&
		    e->damageType->explosionDoodad.id == spread)
		{
			if (match)
				return OA_LAUNCHER;
			match = e.get();
		}
	if (!match)
		return OA_LAUNCHER;
	if (match->damageType->effectType == DamageType::EffectType::Fire)
		return OA_INCENDIARY;
	const UString *payload = nullptr;
	for (const auto &[id, item] : state.agent_equipment)
		if (item->damage_type.id == match->damageType.id && item->damage == match->power &&
		    item->explosion_depletion_rate == match->depletionRate)
		{
			if (payload)
				return OA_LAUNCHER;
			payload = &id;
		}
	if (payload && *payload == "AEQUIPMENTTYPE_VORTEX_MINE")
		return OA_VORTEX;
	if (payload && *payload == "AEQUIPMENTTYPE_DIMENSION_MISSILE")
		return OA_DIMENSION;
	return OA_LAUNCHER;
}
} // namespace

up<BattlePlugin> BattlePlugin::load()
{
	UString path;
	auto library = TilePlugin::open(path);
	if (!library)
		return nullptr;
	auto entry = reinterpret_cast<decltype(&openapoc_battle_renderer_v4)>(
	    SDL_LoadFunction(library, "openapoc_battle_renderer_v4"));
	// A module that draws only the city is fine.
	if (!entry && (SDL_LoadFunction(library, "openapoc_battle_renderer_v1") ||
	               SDL_LoadFunction(library, "openapoc_battle_renderer_v2") ||
	               SDL_LoadFunction(library, "openapoc_battle_renderer_v3")))
		LogWarning("The battle renderer in {0} is older than the game, using classic", path);
	auto plugin = entry ? with(entry(), path) : nullptr;
	if (!plugin)
	{
		SDL_UnloadObject(library);
		return nullptr;
	}
	plugin->library = library;
	plugin->setMetalFrame = reinterpret_cast<decltype(&openapoc_metal_frame_v1)>(
	    SDL_LoadFunction(library, "openapoc_metal_frame_v1"));
	return plugin;
}

up<BattlePlugin> BattlePlugin::with(const OABattleRendererV4 *api, const UString &directory)
{
	auto plugin = mkup<BattlePlugin>();
	// The sizes catch a module built from another version of the header.
	if (!api || api->frameSize != sizeof(OABattleFrame) || api->unitSize != sizeof(OABattleUnit) ||
	    api->blastSize != sizeof(OABlast) || api->cloudSize != sizeof(OACloud) ||
	    api->shotSize != sizeof(OAShot) || !api->create || !api->destroy || !api->scene ||
	    !(plugin->instance = api->create(directory.c_str())))
	{
		LogWarning("Cannot initialize battle renderer in {0}, using classic", directory);
		return nullptr;
	}
	plugin->api = api;
	return plugin;
}

BattlePlugin::~BattlePlugin()
{
	if (instance)
		api->destroy(instance);
	if (library)
		SDL_UnloadObject(library);
}

bool BattlePlugin::shows(const Battle &battle, const BattleUnit &unit, bool reveal)
{
	if (reveal || !unit.isConscious() || unit.owner == battle.currentPlayer)
		return true;
	auto units = battle.visibleUnits.find(battle.currentPlayer);
	return units != battle.visibleUnits.end() &&
	       std::any_of(units->second.begin(), units->second.end(),
	                   [&](const StateRef<BattleUnit> &u) { return u.id == unit.id; });
}

const BattlePlugin::Part &BattlePlugin::identify(const BattleMapPartType &type, const UString &id)
{
	auto [found, fresh] = types.emplace(&type, Part{-1, -1, -1});
	if (!fresh)
		return found->second;
	// BATTLEMAPPART_54ufo4_GD_12
	const auto name = split(id, "_");
	static const std::array<UString, 4> kinds{"GD", "LW", "RW", "FT"};
	const auto kind =
	    name.size() == 4 ? std::find(kinds.begin(), kinds.end(), name[2]) : kinds.end();
	if (kind == kinds.end())
	{
		LogWarning("Live 3D battle does not know the map part {0}", id);
		return found->second;
	}
	auto set = std::find(tilesets.begin(), tilesets.end(), name[1]);
	if (set == tilesets.end())
		set = tilesets.insert(set, name[1]);
	found->second = {int(set - tilesets.begin()), int(kind - kinds.begin()),
	                 int(Strings::toInteger(name[3]))};
	return found->second;
}

BattlePlugin::Hue BattlePlugin::hue(const sp<Image> &image, const Palette &palette)
{
	if (!image)
		return {};
	auto [found, fresh] = hues.emplace(image, Hue{});
	auto &hue = found->second;
	if (!fresh)
		return hue;
	sp<Image> real = image;
	if (auto lazy = std::dynamic_pointer_cast<LazyImage>(real))
		real = lazy->getRealImage();
	auto rgb = std::dynamic_pointer_cast<RGBImage>(real);
	if (auto indexed = std::dynamic_pointer_cast<PaletteImage>(real))
		rgb = indexed->toRGBImage(mksp<Palette>(palette));
	if (!rgb)
		return hue;
	RGBImageLock lock(rgb, ImageLockUse::Read);
	auto pixel = static_cast<const uint8_t *>(lock.getData());
	// The strong colours count most, or a white core would hide the orange around it.
	Vec3<float> sum{0, 0, 0};
	float light = 0;
	int count = 0;
	for (size_t i = 0; i < size_t(rgb->size.x) * rgb->size.y; i++, pixel += 4)
	{
		if (!pixel[3])
			continue;
		const Vec3<float> c{pixel[0], pixel[1], pixel[2]};
		const float most = std::max({c.x, c.y, c.z}), least = std::min({c.x, c.y, c.z});
		sum += c * (most - least + 1);
		light += most / 255;
		count++;
	}
	if (const float peak = std::max({sum.x, sum.y, sum.z}); peak > 0)
		hue.color = sum / peak;
	if (count)
	{
		hue.light = light / count;
		hue.radius = std::sqrt(count / PI);
	}
	return hue;
}

bool BattlePlugin::scene(Renderer &r, GameState &state, Vec2<int> size, const CityCamera &camera,
                         const Look &look, const Palette &palette, Count &count)
{
	count = {};
	if (failed || !state.current_battle || size.x <= 0 || size.y <= 0)
		return false;
	auto &battle = *state.current_battle;
	const auto map = battle.size;

	// Discovered tiles. The classic view paints the others black.
	const auto found = battle.visibleTiles.find(battle.currentPlayer);
	const auto *known = found == battle.visibleTiles.end() ? nullptr : &found->second;
	const auto visible = [&](Vec3<float> at, bool requireDiscovery = false)
	{
		const Vec3<int> t{int(std::floor(at.x)), int(std::floor(at.y)), int(std::floor(at.z))};
		if (t.x < 0 || t.y < 0 || t.z < 0 || t.x >= map.x || t.y >= map.y || t.z >= map.z)
			return false;
		const auto i = (size_t(t.z) * map.y + t.y) * map.x + t.x;
		return (!requireDiscovery && look.reveal) || (known && i < known->size() && (*known)[i]);
	};
	auto shown = [&](float z) { return z >= look.bottom && z < look.top; };
	// Shots also show one storey higher, as in the classic view. Large aliens fire from there.
	auto shotShown = [&](float z) { return z >= look.bottom && z < look.top + 1; };

	std::vector<OABattlePart> resting;
	resting.reserve(parts.size() + 64);
	std::vector<OAMovingPart> moving;
	for (const auto &p : battle.map_parts)
	{
		if (p->destroyed || !p->tileObject || !visible(p->position))
			continue;
		// While a door moves or stands open its type is the gap, so ask for the leaf.
		const bool ajar = p->door && (p->door->open || p->door->animationTicksRemaining > 0);
		const auto &type = ajar && p->alternative_type ? p->alternative_type : p->type;
		const auto &part = identify(*type, type.id);
		if (part.kind < 0)
			continue;
		const Vec3<float> corner = p->position - Vec3<float>{.5f, .5f, 0};
		if (!p->falling && !ajar)
		{
			resting.push_back({uint16_t(corner.x), uint16_t(corner.y), uint16_t(corner.z),
			                   uint8_t(part.kind), uint8_t(part.number)});
			continue;
		}
		if (!shown(corner.z))
			continue;
		float open = 0;
		if (ajar && !p->falling)
		{
			const float left = 1 - progress(p->door->animationTicksRemaining,
			                                p->door->animationFrameCount, TICKS_PER_FRAME_MAP_PART);
			open = p->door->open ? (p->door->animationTicksRemaining > 0 ? left : 1) : 1 - left;
		}
		moving.push_back({{}, part.kind, part.number, open});
		put(moving.back().position, corner * TEXELS);
	}
	if (resting.empty())
		return false;
	if (tilesets.size() != 1)
	{
		LogWarning("Live 3D battle needs one tileset, this map has {0}", tilesets.size());
		failed = true;
		return false;
	}
	if (resting.size() != parts.size() ||
	    (!parts.empty() &&
	     std::memcmp(resting.data(), parts.data(), parts.size() * sizeof(OABattlePart))))
	{
		parts = std::move(resting);
		++partsRevision;
	}

	std::vector<OABreak> breaks;
	for (const auto &b : battle.breaks)
	{
		// Longer than any frame takes. The renderer knows which ones it has seen.
		if (b.tick + 5 * TICKS_PER_SECOND < state.gameTime.getTicks() || !visible(b.position))
			continue;
		const StateRef<BattleMapPartType> type{&state, b.type};
		const auto &part = identify(*type, type.id);
		if (part.kind < 0)
			continue;
		OABreak o{b.id, part.kind, part.number, {}, {}, b.blast && visible(*b.blast, true)};
		put(o.position, (b.position - Vec3<float>{.5f, .5f, 0}) * TEXELS);
		if (o.blasted)
			put(o.blast, (Vec3<float>(*b.blast) + .5f) * TEXELS);
		breaks.push_back(o);
	}

	std::vector<OACloud> clouds;
	const double seconds = state.gameTime.getTicks() / double(TICKS_PER_SECOND);
	// The centre picture can outlive the simulation explosion, and the last puff
	// can outlive both. Keep only presentation data, on the same game clock.
	if (seconds < lastFrame || viewer != battle.currentPlayer.id || revealed != look.reveal)
	{
		bursts.clear();
		scorches.clear();
	}
	revealed = look.reveal;
	lastFrame = seconds;
	viewer = battle.currentPlayer.id;
	bursts.erase(std::remove_if(bursts.begin(), bursts.end(),
	                            [&](const Burst &b) { return seconds - b.start > 5.37; }),
	             bursts.end());
	// The ground shader holds 48 marks. Each reaches past its tile, so that neighbours run
	// together into one patch; walls stop them there. Only stationary fire leaves soot. A
	// burning unit must not paint a trail as it moves.
	auto scorch = [&](Vec3<float> at, float radius, bool centre = false)
	{
		const Vec3<int> tile(glm::floor(at));
		for (auto &mark : scorches)
			if (mark.tile == tile)
			{
				mark.radius = std::max(mark.radius, radius);
				mark.centre |= centre;
				return;
			}
		if (scorches.size() == 48)
		{
			// A single blast can spread far enough to evict its own centre.
			const auto spread = std::find_if(scorches.begin(), scorches.end(),
			                                 [](const Scorch &m) { return !m.centre; });
			scorches.erase(spread == scorches.end() ? scorches.begin() : spread);
		}
		scorches.push_back({tile, radius, centre});
	};
	struct Lamp
	{
		OALight light;
		float pulse;
	};
	std::vector<Lamp> lamps;
	std::vector<OAShot> shots;
	struct PendingTip
	{
		Vec3<float> &tip;
		bool &known;
		int unit;
	};
	std::vector<PendingTip> launches;
	auto shine =
	    [&](Vec3<float> from, Vec3<float> to, Vec3<float> color, float radius, float pulse = 1)
	{
		OALight light{};
		put(light.position, from * TEXELS);
		put(light.tail, (to - from) * TEXELS);
		put(light.color, color);
		light.radius = radius;
		lamps.push_back({light, pulse});
	};
	const Vec3<float> flame{1, .5f, .16f};

	std::vector<OABattleUnit> units;
	std::vector<const BattleUnit *> shownUnits;
	std::map<UString, int> firers;
	// Units without an inventory hold no item, so their newest shot tells the weapon.
	std::map<UString, sp<Projectile>> attacks;
	for (const auto &shot : battle.projectiles)
		if (shot->firerUnit && !shot->firerUnit->agent->type->inventory)
			if (auto &last = attacks[shot->firerUnit.id]; !last || shot->age < last->age)
				last = shot;
	std::list<UString> looks;
	for (const auto &[id, unit] : battle.units)
	{
		const auto &u = *unit;
		if (!u.tileObject || u.retreated || u.destroyed || !shown(u.position.z) ||
		    !shows(battle, u, look.reveal))
			continue;
		OABattleUnit unitShown{};
		auto &o = unitShown;
		o.type = u.agent->type.id.c_str();
		// Its own pictures, whatever it wears. Androids differ only in the head.
		auto &own = looks.emplace_back();
		const auto &packs = u.agent->type->image_packs;
		if (size_t(u.agent->appearance) < packs.size())
			for (auto part : {BodyPart::Body, BodyPart::Helmet})
				if (auto pack = packs[u.agent->appearance].find(part);
				    pack != packs[u.agent->appearance].end())
					own += pack->second.id + " ";
		const auto &animations = u.agent->type->animation_packs;
		if (u.agent->type.id == "AGENTTYPE_MULTIWORM_EGG" &&
		    size_t(u.agent->appearance) < animations.size())
			own += animations[u.agent->appearance].id;
		o.look = own.c_str();
		for (size_t i = 0; i < SUIT.size(); i++)
			if (auto worn = u.agent->getFirstItemInSlot(AgentType::getArmorSlotType(SUIT[i])))
				o.armour[i] = worn->type.id.c_str();
		const auto &held = u.displayedItem;
		if (held)
		{
			o.item = held.id.c_str();
			o.itemPiece = pieceOf(*held);
		}
		else if (auto attack = attacks.find(id); attack != attacks.end())
		{
			const auto &weapon = attack->second->firingWeapon;
			o.item = weapon.c_str();
			const auto left = u.agent->getFirstItemInSlot(EquipmentSlotType::LeftHand);
			o.leftHand = left && left->type.id == weapon;
		}
		put(o.position, u.position * TEXELS);
		put(o.drawCenter, u.tileObject->getVoxelCentrePosition() * TEXELS);
		shownUnits.push_back(&u);
		o.facing = std::atan2(float(u.facing.x), float(-u.facing.y));
		o.body = int(u.current_body_state);
		o.nextBody = int(u.target_body_state);
		o.hand = int(u.current_hand_state);
		o.nextHand = int(u.target_hand_state);
		o.bodyDone = u.body_animation_ticks_total > 0
		                 ? 1 - std::min(1.f, float(u.body_animation_ticks_remaining) /
		                                         float(u.body_animation_ticks_total))
		                 : 1;
		const auto movement = u.usingLift ? MovementState::None : u.current_movement_state;
		o.gait = int(movement);
		// The game has one state for a step to either side. With the north ahead, the east is
		// to the right.
		if (const auto way = u.goalPosition - u.position;
		    movement == MovementState::Strafing && way.y * u.facing.x - way.x * u.facing.y > 0)
			o.gait = OA_STRAFE_RIGHT;
		using Pack = BattleUnitAnimationPack;
		const auto wield = !held              ? ItemWieldMode::None
		                   : held->two_handed ? ItemWieldMode::TwoHanded
		                                      : ItemWieldMode::OneHanded;
		if (auto pack = u.agent->getAnimationPack())
		{
			// The same place in the cycle as the frame of the classic picture.
			if (auto *walk = entry(
			        pack->standart_animations,
			        Pack::AnimationKey{wield, HandState::AtEase, movement, u.current_body_state},
			        u.facing);
			    walk && walk->units_per_100_frames > 0 && walk->frame_count > 0)
			{
				const float frames =
				    u.movement_ticks_passed * 100.f /
				    float(TICKS_PER_UNIT_TRAVELLED_BATTLEUNIT * walk->units_per_100_frames);
				o.stride = std::fmod(frames, float(walk->frame_count)) / walk->frame_count;
			}
			const bool firing = u.firing_animation_ticks_remaining > 0;
			const auto *hands = firing ? entry(pack->standart_animations,
			                                   Pack::AnimationKey{wield, HandState::Firing,
			                                                      movement, u.current_body_state},
			                                   u.facing)
			                           : entry(pack->hand_state_animations,
			                                   Pack::ChangingHandAnimationKey{
			                                       wield, u.current_hand_state, u.target_hand_state,
			                                       movement, u.current_body_state},
			                                   u.facing);
			o.handDone = progress(firing ? u.firing_animation_ticks_remaining
			                             : u.hand_animation_ticks_remaining,
			                      hands ? hands->frame_count : 0, TICKS_PER_FRAME_UNIT);
		}
		if (u.current_hand_state != HandState::AtEase || u.target_hand_state != HandState::AtEase)
		{
			// A large unit aims from its upper tile, as in Classic.
			const Vec3<float> to =
			    u.targetTile - Vec3<int>(u.position) - Vec3<int>{0, 0, u.isLarge() ? 1 : 0};
			o.aim = std::atan2(to.z * OA_AIM_RISE, std::hypot(to.x, to.y));
		}
		o.phase = float(std::hash<std::string>{}(id) % 1000) / 100;
		// A shadow that found nothing below the unit lies on the bottom of the map.
		const float ground = u.shadowObject ? u.shadowObject->getPosition().z : 0;
		// The shadow's own height is that of the tile, below the surface of its floor.
		const float below = u.position.z - ground;
		o.ground = ground <= 0 || !shown(ground) ? -1
		           : below < .15f                ? o.position[2]
		                                         : (ground + .075f) * TEXELS.z;
		o.large = u.isLarge();
		o.cloaked = u.isCloaked();
		o.lift = u.tileObject->getOwningTile()->hasLift;
		units.push_back(o);
		if (o.item)
			firers.emplace(id, int(units.size()));
		if (u.fireIntensity > 0)
		{
			const float left = std::min(1.f, u.fireIntensity / 75.f);
			OACloud cloud{OA_FIRE, {},       10,          {flame.x, flame.y, flame.z},
			              .8f,     1 - left, o.phase / 10};
			put(cloud.position, u.position * TEXELS);
			clouds.push_back(cloud);
			shine(u.position, u.position, flame * (.3f + .7f * left), 60,
			      Burning::draft(seconds, cloud.seed));
		}
	}

	auto release = [&](OARelease &out, const UString &owner, const UString &weapon,
	                   Vec3<float> origin, Vec3<float> &tip, bool &knownTip)
	{
		if (weapon.empty() || !visible(origin) || !shotShown(origin.z))
			return;
		put(out.launch, origin * TEXELS);
		if (knownTip && visible(tip) && shotShown(tip.z))
		{
			out.tipKnown = true;
			put(out.tip, tip * TEXELS);
		}
		if (auto it = firers.find(owner);
		    it != firers.end() && weapon == units[it->second - 1].item)
		{
			out.firer = it->second;
			if (!knownTip)
				launches.push_back({tip, knownTip, out.firer - 1});
		}
	};
	std::vector<OABattleItem> items;
	for (const auto &item : battle.items)
	{
		if (!item->tileObject || !item->item || !shown(item->position.z) ||
		    !visible(item->position))
			continue;
		OABattleItem o{};
		o.type = item->item->type.id.c_str();
		o.piece = pieceOf(*item->item->type);
		put(o.position, item->position * TEXELS);
		if (item->falling && !item->bounced && item->ownerInvulnerableTicks)
			release(o.release, item->item->ownerUnit.id, item->launcher, item->launchPosition,
			        item->launchTip, item->tipKnown);
		// Any angle will do, as long as it stays.
		o.facing = std::fmod(item->position.x * 1.7f + item->position.y * 2.9f, 2 * PI);
		items.push_back(o);
	}

	// Tiles whose smoke or gas has settled, with the kind of puff that brings it. That puff
	// has done its work there; one of another gas has not.
	std::vector<std::tuple<int, int, int, UString>> settled;
	auto tile = [](Vec3<float> at, const UString &puff)
	{
		return std::make_tuple(int(std::floor(at.x)), int(std::floor(at.y)), int(std::floor(at.z)),
		                       puff);
	};
	for (const auto &h : battle.hazards)
	{
		if (!h->tileObject || h->ticksUntilVisible > 0 || !shown(h->position.z) ||
		    !visible(h->position))
			continue;
		const bool fire = h->hazardType->fire;
		if (!fire)
			settled.push_back(tile(h->position, h->hazardType->doodadType.id));
		const float strength =
		    fire ? h->getFirePower(state) / 75.f : float(h->value) / BattleHazard::MAX_VALUE;
		OACloud cloud{};
		if (fire)
			scorch(h->position, 28);
		cloud.kind = fire ? OA_FIRE : OA_SMOKE;
		put(cloud.position, h->position * TEXELS);
		cloud.radius = fire ? 11 + 5 * strength : 15;
		const auto shade = fire ? Hue{} : hue(h->sprite, palette);
		const auto color = fire ? flame : shade.color * shade.light;
		put(cloud.color, color);
		cloud.alpha = fire ? .6f + .4f * strength : strength;
		cloud.age = 1 - strength;
		cloud.seed = fire ? Burning::source(cloud.position)
		                  : std::fmod(h->position.x * .37f + h->position.y * .71f, 1.f);
		clouds.push_back(cloud);
		if (fire)
			shine(h->position + Vec3<float>{0, 0, .3f}, h->position + Vec3<float>{0, 0, .3f},
			      flame * (.16f + .84f * strength), 70, Burning::draft(seconds, cloud.seed));
	}
	// A puff of smoke or gas: it does not burn and gives no light. It grows with its picture
	// into the cloud that the hazard leaves on the tile, which takes over a moment before the
	// puff ends.
	auto puff =
	    [&](Vec3<float> at, const UString &type, const sp<Image> &picture, float alpha, float seed)
	{
		if (std::find(settled.begin(), settled.end(), tile(at, type)) != settled.end())
			return;
		const auto [color, light, radius] = hue(picture, palette);
		if (radius <= 0)
			return;
		OACloud cloud{};
		cloud.kind = OA_SMOKE;
		put(cloud.position, at * TEXELS);
		cloud.radius = std::clamp(radius / 1.41f, 8.f, 15.f);
		put(cloud.color, color * light);
		cloud.alpha = alpha;
		cloud.seed = seed;
		clouds.push_back(cloud);
	};
	for (const auto &d : battle.doodads)
	{
		auto picture = d->tileObject ? d->getSprite() : nullptr;
		if (!picture || !shown(d->position.z) || !visible(d->position))
			continue;
		const float seed = std::fmod(d->position.x * .37f + d->position.y * .71f, 1.f),
		            left = float(d->lifetime - d->age);
		const auto &id = d->type.id;
		const auto &spread = d->explosionSpread;
		if (spread && !visible(d->position, true))
			continue;
		if (spread && std::none_of(bursts.begin(), bursts.end(),
		                           [&](const Burst &b) { return b.centre.lock() == d; }))
		{
			OABlast blast{};
			blast.id = nextBlast++;
			blast.look = blastLook(state, battle, *d);
			put(blast.position, (d->position + .5f) * TEXELS);
			blast.radius = blast.look == OA_DIMENSION ? 84 : blast.look == OA_VORTEX ? 72 : 62;
			put(blast.color, blast.look == OA_DIMENSION ? Vec3<float>{.85f, .35f, 1} : flame);
			if (blast.look != OA_GAS)
				scorch(d->position, 38, true);
			bursts.push_back({d, blast, seconds - d->age / double(TICKS_PER_SECOND)});
		}
		if (spread && isGas(*spread))
		{
			// A grenade of smoke or gas: no fire here, but the first puff of what it spreads,
			// in the middle of the tile like those that follow.
			const StateRef<DoodadType> gas{&state, *spread};
			puff(d->position + Vec3<float>{.5f, .5f, .5f}, *spread, frameAt(*gas, int(d->age)),
			     std::clamp(left / TICKS_MULTIPLIER, 0.f, 1.f), seed);
			continue;
		}
		if (isGas(id))
		{
			puff(d->position, id, picture, std::clamp(left / (4 * TICKS_MULTIPLIER), 0.f, 1.f),
			     seed);
			continue;
		}
		const auto [color, light, radius] = hue(picture, palette);
		// An empty picture shows nothing and lights nothing.
		if (radius <= 0)
			continue;
		if (spread)
		{
			shine(d->position + .5f, d->position + .5f, color * light, 112);
			continue;
		}
		OACloud cloud{};
		// The tiles of an explosion are one fireball, a hit stands alone.
		cloud.kind = id.rfind("DOODAD_BATTLE_EXPLOSION_", 0) == 0 ? OA_FIREBALL
		             : id == "DOODAD_26_STUN"                     ? OA_STUN
		             : id == "DOODAD_28_ENZYME"                   ? OA_ENZYME
		             : id == "DOODAD_25_DEVASTATOR"               ? OA_DEVASTATOR
		             : id == "DOODAD_29_EXPLODING_TERRAIN"        ? OA_DUST
		             : id == "DOODAD_27_SHIELD"                   ? OA_SHIELD
		             : id == "DOODAD_30_EXPLODING_PAYLOAD"        ? OA_BLAST
		                                                          : OA_IMPACT;
		put(cloud.position, d->position * TEXELS);
		// The classic view shows a texel along the ground as 1.41 pixels.
		cloud.radius = radius / 1.41f;
		put(cloud.color, color);
		cloud.age = d->lifetime > 0 ? std::min(1.f, float(d->age) / d->lifetime) : 0;
		cloud.alpha = light;
		cloud.seed = seed;
		clouds.push_back(cloud);
		if (cloud.kind == OA_DUST)
			continue;
		const bool blast = cloud.kind == OA_FIREBALL || cloud.kind == OA_BLAST;
		// Every second tile, like the black fields of a chessboard, is enough for a closed patch.
		if (blast && (int(d->position.x) + int(d->position.y)) % 2 == 0)
			scorch(d->position, 38);
		shine(d->position, d->position, color * light * (1 - cloud.age),
		      blast ? 30 + cloud.radius * 4 : 12 + cloud.radius * 2);
	}
	// What the player may see of a shot: discovered, and on the floors on show.
	auto seen = [&](Vec3<float> at) { return visible(at) && shotShown(at.z); };
	static thread_local Tracer tracer;
	int tracers = 0;
	for (const auto &shot : battle.projectiles)
	{
		if (!shot->tileObject || shot->delay_ticks_remaining > 0 ||
		    shot->projectile_sprites.empty() || shot->spritePositions.empty())
			continue;
		// The pictures trail the projectile itself by up to a step. Neither may be out of sight.
		const auto head = shot->position;
		if (!seen(head) || !seen(shot->spritePositions.front()))
			continue;
		auto launch = [&](OAShot &o)
		{
			release(o.release, shot->firerUnit.id, shot->firingWeapon, shot->launchPosition,
			        shot->launch.tip, shot->launch.tipKnown);
			// The aim of a guided shot follows its target, which may be out of sight by now.
			if (!shot->trackedUnit && !shot->trackedVehicle &&
			    (o.release.firer || o.release.tipKnown))
				o.aimDistance = glm::length((shot->targetPosition - shot->launchPosition) * TEXELS);
			// Projectile age is distance in velocity units, not game ticks.
			if (const float speed = glm::length(shot->velocity); speed > 0)
				o.seconds = shot->age / speed * TICK_SCALE / TICKS_PER_SECOND;
		};
		// The simulation calls all unguided projectiles beams, including solid rounds.
		// Width and maximum tracer length follow ground/battle.js.
		static const struct Round
		{
			const char *clip;
			Vec3<float> color;
			float width, tracer;
		} rounds[] = {{"AEQUIPMENTTYPE_MEGAPOL_LAWPISTOL_CLIP", {1, .8f, .4f}, 1.1f, 4},
		              {"AEQUIPMENTTYPE_MARSEC_M4000_GUN_CLIP", {1, .62f, .2f}, 1.5f, 6},
		              {"AEQUIPMENTTYPE_AUTO_CANNON_AP_CLIP", {.8f, .9f, 1}, 2.4f, 8},
		              {"AEQUIPMENTTYPE_AUTO_CANNON_HE_CLIP", {1, .7f, .3f}, 2.4f, 8},
		              {"AEQUIPMENTTYPE_AUTO_CANNON_IN_CLIP", {1, .32f, .08f}, 2.4f, 8}};
		const auto round = std::find_if(std::begin(rounds), std::end(rounds), [&](const Round &r)
		                                { return shot->firingPayload == r.clip; });
		if (round != std::end(rounds))
		{
			auto tail = head;
			bool clipped = false;
			for (const auto &point : shot->spritePositions)
			{
				if (!seen(point) || !clearShot(head, point, seen))
				{
					clipped = true;
					break;
				}
				tail = point;
			}
			OAShot o{};
			put(o.color, round->color);
			o.width = round->width;
			o.tracer = round->tracer;
			if (!clipped)
				launch(o);
			put(o.from, tail * TEXELS);
			put(o.to, head * TEXELS);
			shots.push_back(o);
			tracers++;
			continue;
		}
		// Only the stretch in view, each point with its picture as the classic view pairs them.
		auto &points = tracer.points, &colors = tracer.colors;
		points.clear();
		colors.clear();
		bool clipped = false;
		auto sprite = shot->projectile_sprites.begin();
		for (const auto &point : shot->spritePositions)
		{
			if (!seen(point))
			{
				clipped = true;
				break;
			}
			if (sprite == shot->projectile_sprites.end())
			{
				// A beam repeats its pictures along a longer tail, a missile ends.
				if (shot->type == Projectile::Type::Missile)
					break;
				sprite = shot->projectile_sprites.begin();
			}
			// A gap in the pictures takes the colour before it.
			if (*sprite)
				colors.resize(points.size() + 1, hue(*sprite, palette).color);
			else if (!colors.empty())
				colors.push_back(colors.back());
			points.push_back(point);
			sprite++;
		}
		if (colors.empty())
			continue;
		colors.resize(points.size(), colors.back());
		// From the head, a stretch for each colour along the tail. Two colours meet halfway
		// between their pictures, so that a colour with one picture has a length too.
		const float width = shot->type == Projectile::Type::Missile ? 1.6f : .8f;
		Vec3<float> glow{0, 0, 0}, start = head;
		int first = 0, parts = 0;
		stretches(tracer);
		for (const int end : tracer.ends)
		{
			const auto finish =
			    end < int(points.size()) ? (points[end - 1] + points[end]) * .5f : points.back();
			// A bent tail may cut a corner that nobody has seen. End the tracer before it.
			if (!clearShot(start, finish, seen))
			{
				clipped = true;
				break;
			}
			Vec3<float> color{0, 0, 0};
			for (int i = first; i < end; i++)
				color += colors[i] / float(end - first);
			OAShot o{};
			put(o.to, start * TEXELS);
			put(o.from, finish * TEXELS);
			put(o.color, color);
			o.width = parts ? -width * .5f : width;
			shots.push_back(o);
			glow += color;
			parts++;
			first = end;
			start = finish;
		}
		if (!parts)
		{
			// Its head at least is in sight.
			OAShot o{};
			put(o.to, head * TEXELS);
			put(o.from, head * TEXELS);
			put(o.color, colors.front());
			o.width = width;
			shots.push_back(o);
			glow = colors.front();
			parts = 1;
		}
		auto &firstPart = shots[shots.size() - parts];
		// Unguided launcher ammunition also uses the beam simulation.
		const auto &payload = shot->firingPayload;
		// Map reveal omits the discovery mask, so keep just the glow and trail there.
		if (!look.reveal && payload.size() >= 8 &&
		    payload.compare(payload.size() - 8, 8, "_MISSILE") == 0)
			firstPart.missile = payload.c_str();
		if (!clipped)
		{
			// Give adjoining stretches the same displacement at their shared endpoint.
			launch(firstPart);
			for (int i = 1; i < parts; i++)
			{
				auto &part = shots[shots.size() - parts + i];
				part.release = firstPart.release;
				part.aimDistance = firstPart.aimDistance;
			}
		}
		tracers++;
		// One light spans all colours. Its straight path can cut across a bend in the shot.
		shine(head, parts > 1 && !clearShot(head, start, seen) ? head : start, glow / float(parts),
		      70);
	}

	// The brightest lights near the middle of the view, as many as the shaders take.
	const Vec3<float> middle(camera.center);
	auto strength = [&](const OALight &light)
	{
		const float x = light.position[0] - middle.x, y = light.position[1] - middle.y;
		return std::max({light.color[0], light.color[1], light.color[2]}) * light.radius /
		       (100 + std::hypot(x, y));
	};
	// Rank the steady light first so a flicker cannot evict the next tile's lamp.
	std::stable_sort(lamps.begin(), lamps.end(), [&](const Lamp &a, const Lamp &b)
	                 { return strength(a.light) > strength(b.light); });
	std::vector<OALight> lights;
	for (auto &[light, pulse] : lamps)
	{
		for (auto &c : light.color)
			c *= pulse;
		lights.push_back(light);
		if (lights.size() == 8)
			break;
	}

	OABattleFrame frame{};
	frame.tileset = tilesets.front().c_str();
	frame.size[0] = map.x;
	frame.size[1] = map.y;
	frame.size[2] = map.z;
	frame.parts = parts.data();
	frame.partCount = int(parts.size());
	frame.revision = partsRevision;
	frame.moving = moving.data();
	frame.movingCount = int(moving.size());
	frame.units = units.data();
	frame.unitCount = int(units.size());
	frame.items = items.data();
	frame.itemCount = int(items.size());
	std::vector<OABlast> blasts;
	for (auto &b : bursts)
	{
		const auto &p = b.blast.position;
		Vec3<float> at = Vec3<float>{p[0], p[1], p[2]} / TEXELS;
		if (!shown(at.z) || !visible(at, true))
			continue;
		b.blast.seconds = float(seconds - b.start);
		blasts.push_back(b.blast);
	}
	std::vector<OAScorch> marks;
	for (const auto &mark : scorches)
	{
		if (!visible(mark.tile, true) || !shown(mark.tile.z))
			continue;
		// Keep the usual clearance on a low slab, but never bury soot under a raised surface.
		auto p = battle.map->getTile(mark.tile)->getRestingPosition() * TEXELS;
		p.z = std::max(p.z, mark.tile.z * TEXELS.z + 3);
		marks.push_back({{p.x, p.y, p.z}, mark.radius});
	}
	frame.scorches = marks.data();
	frame.scorchCount = int(marks.size());
	frame.blasts = blasts.data();
	frame.blastCount = int(blasts.size());
	frame.clouds = clouds.data();
	frame.cloudCount = int(clouds.size());
	frame.shots = shots.data();
	frame.shotCount = int(shots.size());
	// Missile bodies, displaced shots and drifting clouds can reach beyond their samples.
	std::vector<uint8_t> discovered;
	if (!look.reveal && known &&
	    (!blasts.empty() || !clouds.empty() ||
	     std::any_of(shots.begin(), shots.end(), [](const OAShot &s)
	                 { return s.missile || s.release.firer || s.release.tipKnown; })))
	{
		discovered.assign(known->begin(), known->end());
		discovered.resize(size_t(map.x) * map.y * map.z);
		frame.discovered = discovered.data();
	}
	frame.lights = lights.data();
	frame.lightCount = int(lights.size());
	frame.yaw = camera.yaw;
	frame.pitch = camera.pitch;
	frame.scale = camera.scale;
	frame.center[0] = camera.center.x;
	frame.center[1] = camera.center.y;
	frame.center[2] = camera.center.z;
	frame.level = look.top;
	frame.solo = look.bottom > 0;
	frame.walls = look.walls;
	frame.width = size.x;
	frame.height = size.y;
	frame.seconds = seconds;
	frame.breaks = breaks.data();
	frame.breakCount = int(breaks.size());
	OATileImage result{};
	const auto queue = setMetalFrame ? r.beginMetalFrame() : nullptr;
	OAMetalFrame metal{queue, nullptr};
	if (queue)
		setMetalFrame(&metal);
	const int drawn = api->scene(instance, &frame, &result);
	if (queue)
		setMetalFrame(nullptr);
	auto sceneFailed = [&]()
	{
		LogWarning("The live 3D battle cannot be drawn, using the classic view");
		failed = !retry.again();
		return false;
	};
	if (!drawn || (!metal.texture && !result.rgba) || result.width != size.x ||
	    result.height != size.y)
		return sceneFailed();
	count = {int(parts.size()),
	         int(moving.size()),
	         int(units.size()),
	         int(items.size()),
	         0,
	         int(clouds.size()),
	         tracers,
	         int(lights.size()),
	         frame.outdated != 0};
	// What is missing from the picture could still shoot, be shot at or be picked up.
	auto whole = [&](const auto &things)
	{
		for (const auto &thing : things)
			if (thing.drawn != OA_DRAWN_MODEL)
			{
				LogWarning("The live 3D battle cannot draw {0}, using the classic view",
				           thing.type);
				failed = true;
			}
		return !failed;
	};
	if (!whole(units) || !whole(items))
		return false;
	const bool onGPU = metal.texture && r.drawMetalFrame(metal.texture, size);
	if (!onGPU && !result.rgba)
		return sceneFailed();
	retry.success();
	for (const auto &[tip, knownTip, index] : launches)
	{
		const auto &unit = units[index];
		if (unit.hasMuzzle)
		{
			tip = Vec3<float>{unit.muzzle[0], unit.muzzle[1], unit.muzzle[2]} / TEXELS;
			knownTip = true;
		}
	}
	centers.clear();
	for (size_t i = 0; i < units.size(); i++)
	{
		const auto *p = units[i].drawCenter;
		centers.emplace(shownUnits[i], Vec3<float>{p[0], p[1], p[2]} / TEXELS);
	}
	count.models = int(units.size());
	if (onGPU)
		return true;
	auto image = mksp<RGBImage>(Vec2<unsigned>(size));
	{
		RGBImageLock lock(image);
		std::memcpy(lock.getData(), result.rgba, size_t(size.x) * size.y * 4);
	}
	r.draw(image, {0, 0});
	return true;
}
} // namespace OpenApoc
