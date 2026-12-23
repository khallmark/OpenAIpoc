#include "game/ui/tileview/battleplugin.h"
#include "framework/image.h"
#include "framework/logger.h"
#include "framework/palette.h"
#include "framework/renderer.h"
#include "game/state/battle/battle.h"
#include "game/state/battle/battledoor.h"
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
#include "game/ui/tileview/tileplugin.h"
#include <SDL_loadso.h>
#include <algorithm>
#include <cmath>
#include <cstring>
#include <list>

namespace OpenApoc
{
namespace
{
const Vec3<float> TEXELS{24, 24, 20};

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
} // namespace

up<BattlePlugin> BattlePlugin::load()
{
	UString path;
	auto plugin = mkup<BattlePlugin>();
	plugin->library = TilePlugin::open(path);
	if (!plugin->library)
		return nullptr;
	auto entry = reinterpret_cast<decltype(&openapoc_battle_renderer_v3)>(
	    SDL_LoadFunction(plugin->library, "openapoc_battle_renderer_v3"));
	// A module that draws only the city is fine.
	if (!entry)
		return nullptr;
	auto api = entry();
	// The sizes catch a module built from another version of the header.
	if (!api || api->frameSize != sizeof(OABattleFrame) || api->unitSize != sizeof(OABattleUnit) ||
	    !api->view.project || !api->view.unproject || !api->view.scroll || !api->create ||
	    !api->destroy || !api->scene || !(plugin->instance = api->create(path.c_str())))
	{
		LogWarning("Cannot initialize battle renderer in {0}, using classic", path);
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

bool BattlePlugin::scene(Renderer &r, GameState &state, Vec2<int> size, Vec3<float> center,
                         const Look &look, const Palette &palette)
{
	if (!state.current_battle || size.x <= 0 || size.y <= 0)
		return false;
	auto &battle = *state.current_battle;
	const auto map = battle.size;

	// Discovered tiles. The classic view paints the others black.
	const auto found = battle.visibleTiles.find(battle.currentPlayer);
	const auto *known = found == battle.visibleTiles.end() ? nullptr : &found->second;
	const auto visible = [&](Vec3<float> at)
	{
		const Vec3<int> t{int(std::floor(at.x)), int(std::floor(at.y)), int(std::floor(at.z))};
		if (t.x < 0 || t.y < 0 || t.z < 0 || t.x >= map.x || t.y >= map.y || t.z >= map.z)
			return false;
		const auto i = (size_t(t.z) * map.y + t.y) * map.x + t.x;
		return look.reveal || (known && i < known->size() && (*known)[i]);
	};
	auto shown = [&](float z) { return z >= look.bottom && z < look.top; };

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
		const Vec3<float> corner = p->position - Vec3<float>{.5f, .5f, 0};
		if (!p->falling && !ajar)
		{
			const auto id = partTypes.insert(type.id).first->c_str();
			resting.push_back({uint16_t(corner.x), uint16_t(corner.y), uint16_t(corner.z), id});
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
		moving.push_back({{}, type.id.c_str(), open});
		put(moving.back().position, corner * TEXELS);
	}
	if (!std::equal(resting.begin(), resting.end(), parts.begin(), parts.end(),
	                [](const auto &a, const auto &b)
	                { return a.x == b.x && a.y == b.y && a.z == b.z && a.type == b.type; }))
	{
		parts = std::move(resting);
		++partsRevision;
	}

	std::vector<OABattleEffect> effects;
	std::vector<OAShot> shots;
	std::vector<OABattleUnit> units;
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
		o.look = own.c_str();
		static const std::array<BodyPart, 5> order{BodyPart::Body, BodyPart::Helmet,
		                                           BodyPart::LeftArm, BodyPart::RightArm,
		                                           BodyPart::Legs};
		for (size_t i = 0; i < order.size(); i++)
			if (auto worn = u.agent->getFirstItemInSlot(AgentType::getArmorSlotType(order[i])))
				o.armour[i] = worn->type.id.c_str();
		const auto &held = u.displayedItem;
		if (held)
			o.item = held.id.c_str();
		put(o.position, u.position * TEXELS);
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
			put(o.targetDelta, u.targetTile - Vec3<int>(u.position));
		}
		o.id = id.c_str();
		// A shadow that found nothing below the unit lies on the bottom of the map.
		const float ground = u.shadowObject ? u.shadowObject->getPosition().z : 0;
		o.ground = ground <= 0 || !shown(ground) ? -1 : ground * TEXELS.z;
		o.burning = u.fireDebuffTicksRemaining > 0;
		o.large = u.isLarge();
		o.cloaked = u.isCloaked();
		o.lift = u.tileObject->getOwningTile()->hasLift;
		units.push_back(o);
	}

	std::vector<OABattleItem> items;
	for (const auto &item : battle.items)
	{
		if (!item->tileObject || !item->item || !shown(item->position.z) ||
		    !visible(item->position))
			continue;
		OABattleItem o{};
		o.type = item->item->type.id.c_str();
		put(o.position, item->position * TEXELS);
		items.push_back(o);
	}

	for (const auto &h : battle.hazards)
	{
		if (!h->tileObject || h->ticksUntilVisible > 0 || !shown(h->position.z) ||
		    !visible(h->position))
			continue;
		auto &effect = effects.emplace_back();
		effect.kind = h->hazardType->fire ? OA_FIRE : OA_SMOKE;
		effect.age = h->age;
		effect.lifetime = h->lifetime;
		put(effect.position, h->position * TEXELS);
		effect.sprite = sprites.picture(h->hazardType->getFrame(h->age, h->frame), {0, 0}, palette);
	}
	for (const auto &d : battle.doodads)
	{
		auto picture = d->tileObject ? d->getSprite() : nullptr;
		if (!picture || !shown(d->position.z) || !visible(d->position))
			continue;
		auto &effect = effects.emplace_back();
		effect.kind = OA_DOODAD;
		effect.age = d->age;
		effect.lifetime = d->lifetime;
		put(effect.position, d->position * TEXELS);
		effect.sprite = sprites.picture(picture, {0, 0}, palette);
	}
	for (const auto &shot : battle.projectiles)
	{
		if (!shot->tileObject || shot->delay_ticks_remaining > 0 ||
		    shot->projectile_sprites.empty() || shot->spritePositions.empty())
			continue;
		const auto head = shot->spritePositions.front();
		// Only the stretch in view.
		auto tail = head;
		for (const auto &point : shot->spritePositions)
		{
			if (!visible(point))
				break;
			tail = point;
		}
		if (!visible(head) || !shown(head.z))
			continue;
		sp<Image> picture;
		for (const auto &sprite : shot->projectile_sprites)
			if (sprite && !picture)
				picture = sprite;
		OAShot o{};
		put(o.from, tail * TEXELS);
		put(o.to, head * TEXELS);
		o.sprite = sprites.picture(picture, {0, 0}, palette);
		o.missile = shot->type == Projectile::Type::Missile;
		shots.push_back(o);
	}

	OABattleFrame frame{};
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
	frame.effects = effects.data();
	frame.effectCount = int(effects.size());
	frame.shots = shots.data();
	frame.shotCount = int(shots.size());
	frame.center = {center.x, center.y, center.z};
	frame.level = look.top;
	frame.solo = look.bottom > 0;
	frame.width = size.x;
	frame.height = size.y;
	frame.seconds = state.gameTime.getTicks() / double(TICKS_PER_SECOND);
	OATileImage result{};
	if (!api->scene(instance, &frame, &result) || !result.rgba || result.width != size.x ||
	    result.height != size.y)
		return false;
	wallsShown = !result.hideWalls;
	if (!image || image->size != Vec2<unsigned>(size))
	{
		LogInfo("Battle renderer returned {0}x{1}: {2} parts, {3} units", size.x, size.y,
		        parts.size(), units.size());
		image = mksp<RGBImage>(Vec2<unsigned>(size));
	}
	{
		RGBImageLock lock(image);
		std::memcpy(lock.getData(), result.rgba, size_t(size.x) * size.y * 4);
		image->rendererPrivateData = nullptr;
	}
	r.draw(image, {0, 0});
	return true;
}
} // namespace OpenApoc
