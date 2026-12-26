#include "game/state/battle/battle.h"
#include "game/state/battle/battledoor.h"
#include "game/state/battle/battlehazard.h"
#include "game/state/battle/battleitem.h"
#include "game/state/battle/battlemappart.h"
#include "game/state/battle/battleunit.h"
#include "game/state/gamestate.h"
#include "game/state/rules/aequipmenttype.h"
#include "game/state/rules/battle/battlemapparttype.h"
#include "game/state/rules/battle/battleunitanimationpack.h"
#include "game/state/rules/battle/battleunitimagepack.h"
#include "game/state/rules/battle/damage.h"
#include "game/state/rules/doodadtype.h"
#include "game/state/shared/aequipment.h"
#include "game/state/shared/doodad.h"
#include "game/state/shared/organisation.h"
#include "game/state/shared/projectile.h"
#include "game/state/tilemap/tile.h"
#include "game/state/tilemap/tileobject_battlehazard.h"
#include "game/state/tilemap/tileobject_battleitem.h"
#include "game/state/tilemap/tileobject_battlemappart.h"
#include "game/state/tilemap/tileobject_battleunit.h"
#include "game/state/tilemap/tileobject_projectile.h"
#include "game/state/tilemap/tileobject_shadow.h"
#include "game/ui/tileview/mapscene.h"
#include <algorithm>
#include <cmath>

namespace OpenApoc
{
namespace
{
static_assert(int(BodyState::Prone) == OA_BODY_PRONE && int(BodyState::Dead) == OA_BODY_DEAD);
static_assert(int(HandState::Firing) == OA_HAND_FIRING);
static_assert(int(MovementState::Strafing) == OA_GAIT_STRAFE &&
              int(MovementState::Brainsuck) == OA_GAIT_BRAINSUCK);
static_assert(OA_BATTLE_GROUND + int(BattleMapPartType::Type::Feature) == OA_BATTLE_FEATURE);

// How far an animation is that counts down from a number of frames.
float progress(int ticks, int frames, int ticksPerFrame)
{
	return frames > 0 ? std::clamp(1.0f - float(ticks) / float(frames * ticksPerFrame), 0.0f, 1.0f)
	                  : 1.0f;
}

// The pack's own lookups add an empty entry when it has none.
template <typename Map, typename Key>
const BattleUnitAnimationPack::AnimationEntry *entry(const Map &map, const Key &key,
                                                     Vec2<int> facing)
{
	const auto pose = map.find(key);
	if (pose == map.end())
		return nullptr;
	const auto way = pose->second.find(facing);
	return way == pose->second.end() ? nullptr : way->second.get();
}
} // namespace

void MapScene::battle(OAMapFrame &frame, const GameState &state, const Palette &palette,
                      bool reveal)
{
	begin();
	const auto &battle = *state.current_battle;
	const auto player = battle.currentPlayer;
	const auto tiles = battle.visibleTiles.find(player);
	const auto seen = battle.visibleUnits.find(player);

	// The Classic view hides the tiles that this side has not discovered.
	const std::function<bool(Vec3<float>)> visible = [&](Vec3<float> at)
	{
		const Vec3<int> t{std::floor(at.x), std::floor(at.y), std::floor(at.z)};
		if (t.x < 0 || t.y < 0 || t.z < 0 || t.x >= battle.size.x || t.y >= battle.size.y ||
		    t.z >= battle.size.z)
			return false;
		const auto i = (size_t(t.z) * battle.size.y + t.y) * battle.size.x + t.x;
		return reveal ||
		       (tiles != battle.visibleTiles.end() && i < tiles->second.size() && tiles->second[i]);
	};
	const auto unitVisible = [&](const BattleUnit &u)
	{
		return reveal || !u.isConscious() || u.owner == player ||
		       (seen != battle.visibleUnits.end() &&
		        std::any_of(seen->second.begin(), seen->second.end(),
		                    [&](const StateRef<BattleUnit> &other) { return other.id == u.id; }));
	};

	for (const auto &p : battle.map_parts)
	{
		if (p->destroyed || !p->tileObject || !visible(p->position))
			continue;
		// While a door moves or stands open its type is the gap, so take the leaf.
		const bool ajar = p->door && (p->door->open || p->door->animationTicksRemaining > 0);
		const auto &type = ajar && p->alternative_type ? p->alternative_type : p->type;
		const auto known = typeNumbers.find(&*type);
		OAMapPart shown{};
		shown.type =
		    known != typeNumbers.end()
		        ? known->second
		        : addType(&*type, type.id, OA_BATTLE_GROUND + int(type->type),
		                  (type->door ? OA_PART_DOOR : 0) | (type->gravlift ? OA_PART_LIFT : 0),
		                  sprite(type->sprite, type->imageOffset), {}, type->voxelMapLOF);
		shown.state = p->falling          ? OA_PART_FALLS
		              : p->willCollapse() ? OA_PART_WILL_FALL
		                                  : OA_PART_RESTS;
		const auto corner = p->position - Vec3<float>{0.5f, 0.5f, 0.0f};
		put(shown.cell, Vec3<int>(corner));
		put(shown.position, corner);
		if (ajar)
		{
			const int left = p->door->animationTicksRemaining;
			const float done =
			    progress(left, p->door->animationFrameCount, TICKS_PER_FRAME_MAP_PART);
			shown.open = left <= 0 ? 1 : p->door->open ? done : 1 - done;
		}
		(p->falling || ajar ? moving : nextParts).push_back(shown);
	}

	for (const auto &[id, unit] : battle.units)
	{
		const auto &u = *unit;
		if (!u.tileObject || u.retreated || u.destroyed || !unitVisible(u))
			continue;
		OAUnit shown{};
		shown.id = id.c_str();
		shown.type = u.agent->type.id.c_str();
		const auto &packs = u.agent->type->image_packs;
		static constexpr BodyPart order[]{BodyPart::Body, BodyPart::Helmet, BodyPart::LeftArm,
		                                  BodyPart::RightArm, BodyPart::Legs};
		for (int i = 0; i < 5; i++)
		{
			if (size_t(u.agent->appearance) < packs.size())
				if (const auto own = packs[u.agent->appearance].find(order[i]);
				    own != packs[u.agent->appearance].end())
					shown.look[i] = own->second.id.c_str();
			if (const auto worn =
			        u.agent->getFirstItemInSlot(AgentType::getArmorSlotType(order[i])))
				shown.armour[i] = worn->type.id.c_str();
		}
		const auto &held = u.displayedItem;
		if (held)
			shown.item = held.id.c_str();
		shown.flags = (u.owner == player ? OA_UNIT_OWNED : 0) | (u.isLarge() ? OA_UNIT_LARGE : 0) |
		              (u.isCloaked() ? OA_UNIT_CLOAKED : 0) |
		              (u.tileObject->getOwningTile()->hasLift ? OA_UNIT_ON_LIFT : 0) |
		              (u.fireDebuffTicksRemaining > 0 ? OA_UNIT_BURNING : 0);
		put(shown.position, u.position + u.tileObject->getDrawCenter() - u.tileObject->getCenter());
		shown.facing = std::atan2(float(u.facing.x), float(-u.facing.y));
		const float ground = u.shadowObject ? u.shadowObject->getPosition().z : 0;
		shown.ground = ground > 0 ? ground : -1;
		shown.body = int(u.current_body_state);
		shown.nextBody = int(u.target_body_state);
		shown.bodyDone = u.body_animation_ticks_total > 0
		                     ? 1 - std::min(1.0f, float(u.body_animation_ticks_remaining) /
		                                              float(u.body_animation_ticks_total))
		                     : 1;
		shown.hand = int(u.current_hand_state);
		shown.nextHand = int(u.target_hand_state);
		if (shown.hand != OA_HAND_AT_EASE || shown.nextHand != OA_HAND_AT_EASE)
			put(shown.target, Vec3<float>(u.targetTile));
		const auto movement = u.usingLift ? MovementState::None : u.current_movement_state;
		shown.gait = int(movement);
		using Pack = BattleUnitAnimationPack;
		const auto wield = !held              ? ItemWieldMode::None
		                   : held->two_handed ? ItemWieldMode::TwoHanded
		                                      : ItemWieldMode::OneHanded;
		if (const auto pack = u.agent->getAnimationPack())
		{
			const auto body = u.current_body_state;
			// The same place in the cycle as the Classic picture.
			if (const auto *walk =
			        entry(pack->standart_animations,
			              Pack::AnimationKey{wield, HandState::AtEase, movement, body}, u.facing);
			    walk && walk->units_per_100_frames > 0 && walk->frame_count > 0)
			{
				const float frames =
				    u.movement_ticks_passed * 100.0f /
				    float(TICKS_PER_UNIT_TRAVELLED_BATTLEUNIT * walk->units_per_100_frames);
				shown.stride = std::fmod(frames, float(walk->frame_count)) / walk->frame_count;
			}
			const bool firing = u.firing_animation_ticks_remaining > 0;
			const auto *hands =
			    firing
			        ? entry(pack->standart_animations,
			                Pack::AnimationKey{wield, HandState::Firing, movement, body}, u.facing)
			        : entry(pack->hand_state_animations,
			                Pack::ChangingHandAnimationKey{wield, u.current_hand_state,
			                                               u.target_hand_state, movement, body},
			                u.facing);
			shown.handDone = progress(firing ? u.firing_animation_ticks_remaining
			                                 : u.hand_animation_ticks_remaining,
			                          hands ? hands->frame_count : 0, TICKS_PER_FRAME_UNIT);
		}
		units.push_back(shown);
	}

	for (const auto &item : battle.items)
	{
		if (!item->tileObject || !item->item || !visible(item->position))
			continue;
		OAItem shown{};
		shown.type = item->item->type.id.c_str();
		put(shown.position, item->position);
		shown.falling = item->falling;
		items.push_back(shown);
	}

	for (const auto &doodad : battle.doodads)
		if (visible(doodad->position))
			addEffect(OA_EFFECT, doodad, 0);
	for (const auto &shot : battle.projectiles)
	{
		const auto &firer = shot->firerUnit;
		addShot(shot, firer && unitVisible(*firer) ? firer.id.c_str() : nullptr, visible);
	}
	for (const auto &h : battle.hazards)
	{
		if (!h->tileObject || h->ticksUntilVisible > 0 || !visible(h->position))
			continue;
		OAEffect shown{};
		shown.kind = h->hazardType->fire ? OA_EFFECT_FIRE : OA_EFFECT_GAS;
		shown.type = h->hazardType.id.c_str();
		put(shown.position, h->position);
		// Fire counts its stage in `age`. Other hazards live for `lifetime`.
		shown.age = h->hazardType->fire ? float(h->age)
		                                : std::min(1.0f, float(h->age) / std::max(1u, h->lifetime));
		shown.sprite = sprite(h->hazardType->getFrame(h->age, h->frame),
		                      Vec2<float>(h->hazardType->doodadType->imageOffset));
		effects.push_back(shown);
	}
	finish(frame, palette);
}
} // namespace OpenApoc
