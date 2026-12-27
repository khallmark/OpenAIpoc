#include "game/state/battle/battleexplosion.h"
#include "framework/configfile.h"
#include "framework/framework.h"
#include "game/state/battle/battle.h"
#include "game/state/battle/battlehazard.h"
#include "game/state/battle/battleitem.h"
#include "game/state/battle/battlemappart.h"
#include "game/state/battle/battleunit.h"
#include "game/state/gamestate.h"
#include "game/state/rules/battle/battlemapparttype.h"
#include "game/state/rules/battle/damage.h"
#include "game/state/rules/doodadtype.h"
#include "game/state/tilemap/tilemap.h"
#include "game/state/tilemap/tileobject_battleitem.h"
#include "game/state/tilemap/tileobject_battlemappart.h"
#include "game/state/tilemap/tileobject_battleunit.h"
#include "library/strings_format.h"
#include <cmath>

namespace OpenApoc
{
BattleExplosion::BattleExplosion(Vec3<int> position, StateRef<DamageType> damageType, int power,
                                 int depletionRate, bool damageInTheEnd,
                                 StateRef<Organisation> ownerOrg, StateRef<BattleUnit> ownerUnit)
    : position(position), power(power), ticksUntilExpansion(TICKS_MULTIPLIER * 2),
      locationsToExpand({{{position, {power, power}}}, {}, {}}), damageInTheEnd(damageInTheEnd),
      locationsVisited({position}), damageType(damageType), depletionRate(depletionRate),
      ownerUnit(ownerUnit), ownerOrganisation(ownerOrg)
{
}

void BattleExplosion::die(GameState &state)
{
	auto this_shared = shared_from_this();
	state.current_battle->explosions.erase(this_shared);
	// Deal damage
	if (damageInTheEnd)
	{
		auto &map = *state.current_battle->map;
		for (auto &pos : locationsToDamage)
		{
			damage(state, map, pos.first, pos.second);
		}
	}
}

void BattleExplosion::update(GameState &state, unsigned int ticks)
{
	ticksUntilExpansion -= ticks;
	while (ticksUntilExpansion <= 0)
	{
		ticksUntilExpansion += TICKS_MULTIPLIER * 2;
		grow(state);
		if (locationsToExpand[0].empty() && locationsToExpand[1].empty() &&
		    locationsToExpand[2].empty())
		{
			die(state);
			return;
		}
	}
}

void BattleExplosion::damage(GameState &state, const TileMap &map, Vec3<int> pos, int damage)
{
	auto tile = map.getTile(pos);
	// Gas does no direct damage
	if (damageType->doesImpactDamage())
	{
		auto set = tile->ownedObjects;
		for (auto &obj : set)
		{
			if (tile->ownedObjects.find(obj) == tile->ownedObjects.end())
			{
				continue;
			}
			if (obj->getType() == TileObject::Type::Ground ||
			    obj->getType() == TileObject::Type::Feature ||
			    obj->getType() == TileObject::Type::LeftWall ||
			    obj->getType() == TileObject::Type::RightWall)
			{
				auto mp = std::static_pointer_cast<TileObjectBattleMapPart>(obj)->getOwner();
				const bool fire = damageType->effectType == DamageType::EffectType::Fire;
				if (fire && damage < BattleHazard::MIN_BLAST_POWER)
				{
					continue;
				}
				// 0x7DF1A..0x7DF4A: every part an explosive destroys adds to the smoke
				if (mp->applyDamage(state, fire ? damage / 2 : damage, damageType) && !fire)
				{
					const int smoke = state.current_battle->getSmoke(pos);
					state.current_battle->placeHazard(
					    state, {&state, "DAMAGETYPE_SMOKE"}, pos,
					    smoke < 15 ? smoke + 15 : BattleHazard::MAX_VALUE, false);
				}
			}
			else if (obj->getType() == TileObject::Type::Unit)
			{
				StateRef<BattleUnit> u = {
				    &state, std::static_pointer_cast<TileObjectBattleUnit>(obj)->getUnit()->id};
				if (affectedUnits.find(u) != affectedUnits.end())
				{
					continue;
				}
				affectedUnits.insert(u);
				u->applyBlast(state, damage, damageType, ownerUnit);
			}
			else if (obj->getType() == TileObject::Type::Item)
			{
				// Special effects do not damage items, fire damages items differently and not on
				// explosion impact
				if (damageType->effectType == DamageType::EffectType::None)
				{
					auto i = std::static_pointer_cast<TileObjectBattleItem>(obj)->getItem();
					i->applyDamage(state, damage, damageType);
				}
			}
		}
	}
	if (damageType->effectType == DamageType::EffectType::Fire &&
	    damage >= BattleHazard::MIN_BLAST_POWER)
	{
		// 0x7DD91: only a tile with a floor or a feature left catches fire
		for (auto &obj : tile->ownedObjects)
		{
			if (obj->getType() == TileObject::Type::Ground ||
			    obj->getType() == TileObject::Type::Feature)
			{
				state.current_battle->placeHazard(state, damageType, pos,
				                                  1 + randBoundsInclusive(state.rng, 0, 4), false);
				break;
			}
		}
	}
}

void BattleExplosion::expand(GameState &state, const TileMap &map, const Vec3<int> &from,
                             const Vec3<int> &to, int nextPower)
{
	// list of coordinates to check
	static const std::map<Vec3<int>, std::list<std::pair<Vec3<int>, std::set<TileObject::Type>>>>
	    searchPattern = {
	        // Vertical
	        {{0, 0, 1}, {{{0, 0, 1}, {TileObject::Type::Ground, TileObject::Type::Feature}}}},
	        {{0, 0, -1},
	         {{{0, 0, 0}, {TileObject::Type::Ground}}, {{0, 0, -1}, {TileObject::Type::Feature}}}},
	        // Horizontal direct
	        {{0, -1, 0},
	         {{{0, 0, 0}, {TileObject::Type::RightWall}},
	          {{0, -1, 0}, {TileObject::Type::Feature}}}},
	        {{0, 1, 0},
	         {{{0, 1, 0}, {TileObject::Type::RightWall}},
	          {{0, 1, 0}, {TileObject::Type::Feature}}}},
	        {{-1, 0, 0},
	         {{{0, 0, 0}, {TileObject::Type::LeftWall}},
	          {{-1, 0, 0}, {TileObject::Type::Feature}}}},
	        {{1, 0, 0},
	         {{{1, 0, 0}, {TileObject::Type::LeftWall}}, {{1, 0, 0}, {TileObject::Type::Feature}}}},
	        // Horizontal top-left
	        {{-1, -1, 0},
	         {
	             {{-1, -1, 0}, {TileObject::Type::Feature}},
	             {{-1, 0, 0}, {TileObject::Type::Feature}},
	             {{0, -1, 0}, {TileObject::Type::Feature}},
	             {{-1, 0, 0}, {TileObject::Type::RightWall}},
	             {{0, -1, 0}, {TileObject::Type::LeftWall}},
	             {{0, 0, 0}, {TileObject::Type::RightWall}},
	             {{0, 0, 0}, {TileObject::Type::LeftWall}},
	         }},
	        // Horizontal bottom-right
	        {{1, 1, 0},
	         {
	             {{1, 1, 0}, {TileObject::Type::Feature}},
	             {{0, 1, 0}, {TileObject::Type::Feature}},
	             {{1, 0, 0}, {TileObject::Type::Feature}},
	             {{0, 1, 0}, {TileObject::Type::RightWall}},
	             {{1, 0, 0}, {TileObject::Type::LeftWall}},
	             {{1, 1, 0}, {TileObject::Type::RightWall}},
	             {{1, 1, 0}, {TileObject::Type::LeftWall}},
	         }},
	        // Horizontal top-right
	        {{1, -1, 0},
	         {
	             {{1, -1, 0}, {TileObject::Type::Feature}},
	             {{1, 0, 0}, {TileObject::Type::Feature}},
	             {{0, -1, 0}, {TileObject::Type::Feature}},
	             {{0, 0, 0}, {TileObject::Type::RightWall}},
	             {{1, -1, 0}, {TileObject::Type::LeftWall}},
	             {{1, 0, 0}, {TileObject::Type::RightWall}},
	             {{1, 0, 0}, {TileObject::Type::LeftWall}},
	         }},
	        // Horizontal bottom-left
	        {{-1, 1, 0},
	         {
	             {{-1, 1, 0}, {TileObject::Type::Feature}},
	             {{-1, 0, 0}, {TileObject::Type::Feature}},
	             {{0, 1, 0}, {TileObject::Type::Feature}},
	             {{-1, 1, 0}, {TileObject::Type::RightWall}},
	             {{0, 0, 0}, {TileObject::Type::LeftWall}},
	             {{0, 1, 0}, {TileObject::Type::RightWall}},
	             {{0, 1, 0}, {TileObject::Type::LeftWall}},
	         }},
	    };

	if (to.x < 0 || to.x >= map.size.x || to.y < 0 || to.y >= map.size.y || to.z < 0 ||
	    to.z >= map.size.z || nextPower < 2 * depletionRate ||
	    locationsVisited.find(to) != locationsVisited.end())
	{
		return;
	}
	locationsVisited.insert(to);
	auto dir = to - from;
	int depletionThis = 0;
	int depletionNext = 0;

	// Deplete explosion according to map parts encountered
	for (auto &pair : searchPattern.at(dir))
	{
		auto pos = pair.first + from;
		auto tile = map.getTile(pos);
		if (!tile)
		{
			continue;
		}
		for (auto &obj : tile->ownedObjects)
		{
			if (pair.second.find(obj->getType()) != pair.second.end())
			{
				auto mp = std::static_pointer_cast<TileObjectBattleMapPart>(obj)->getOwner();

				int depletion = 2 * mp->type->block[damageType->blockType];

				depletionNext = std::max(depletionNext, depletion);
				// Feature in target tile does not block damage to the tile
				if (!(pos == to && obj->getType() == TileObject::Type::Feature))
				{
					depletionThis = std::max(depletionThis, depletion);
				}
			}
		}
	}
	// FIXME: Actually read this option
	int distance = (1 + (dir.x != 0 ? 1 : 0) + (dir.y != 0 ? 1 : 0) + (dir.z != 0 ? 2 : 0));
	nextPower -= depletionRate * distance / 2;

	int thisPower = nextPower - depletionThis;
	nextPower -= depletionNext;

	// Add this tile to those which will be visited in the future
	if (thisPower > 0)
	{
		// Queue damage application
		locationsToExpand[distance].emplace(to, Vec2<int>{thisPower, nextPower});
		// Spawn doodad
		auto doodadType = damageType->explosionDoodad;
		if (!doodadType)
		{
			auto velocity = to - position;
			auto absx = std::abs(velocity.x);
			velocity.x /= std::max(1, absx);
			auto absy = std::abs(velocity.y);
			velocity.y /= std::max(1, absy);
			if (velocity.x != 0 && velocity.y != 0)
			{
				// Determine sprite direction
				// If within +-22.5 degrees of an axis, which has a tan of ~0.414,
				// we use four-directional sprite, else diagonal sprite
				if ((float)std::min(absx, absy) / std::max(absx, absy) < 0.414)
				{
					if (absx > absy)
						velocity.y = 0;
					else
						velocity.x = 0;
				}
			}
			doodadType = {&state,
			              format("DOODAD_BATTLE_EXPLOSION_{0}{1}", velocity.x + 1, velocity.y + 1)};
		}
		Vec3<float> doodadPos = to;
		doodadPos += Vec3<float>{0.5f, 0.5f, 0.5f};
		state.current_battle->placeDoodad(doodadType, doodadPos);
	}
}

void BattleExplosion::grow(GameState &state)
{
	auto &map = *state.current_battle->map;

	state.current_battle->notifyAction(position);

	for (int i = 0; i < 2; i++)
	{
		locationsToExpand.emplace_back();
		// Deal damage and expand in four straight directions
		for (auto &pos : locationsToExpand[0])
		{
			// 0x7D7C2: gas fills the tile with as much as got there
			if (damageType->hazardType && !damageType->hazardType->fire &&
			    pos.second.x >= BattleHazard::MIN_BLAST_POWER)
			{
				state.current_battle->placeHazard(state, damageType, pos.first, pos.second.x);
			}
			if (damageInTheEnd)
			{
				locationsToDamage.emplace(pos.first, pos.second.x);
			}
			else
			{
				damage(state, map, pos.first, pos.second.x);
			}
			auto dir = pos.first - position;
			int minX = dir.x <= 0 ? -1 : 0;
			int maxX = dir.x >= 0 ? 1 : 0;
			int minY = dir.y <= 0 ? -1 : 0;
			int maxY = dir.y >= 0 ? 1 : 0;

			for (int x = minX; x <= maxX; x++)
			{
				expand(state, map, pos.first, {pos.first.x + x, pos.first.y, pos.first.z},
				       pos.second.y);
			}
			for (int y = minY; y <= maxY; y++)
			{
				expand(state, map, pos.first, {pos.first.x, pos.first.y + y, pos.first.z},
				       pos.second.y);
			}
		}
		// Expand in diagonal directions that were left, as well as vertically
		for (auto &pos : locationsToExpand[0])
		{
			auto dir = pos.first - position;
			int minX = dir.x <= 0 ? -1 : 0;
			int maxX = dir.x >= 0 ? 1 : 0;
			int minY = dir.y <= 0 ? -1 : 0;
			int maxY = dir.y >= 0 ? 1 : 0;

			for (int z = -1; z <= 1; z += 2)
			{
				expand(state, map, pos.first, {pos.first.x, pos.first.y, pos.first.z + z},
				       pos.second.y);
			}
			for (int x = minX; x <= maxX; x++)
			{
				for (int y = minY; y <= maxY; y++)
				{
					expand(state, map, pos.first, {pos.first.x + x, pos.first.y + y, pos.first.z},
					       pos.second.y);
				}
			}
		}
		// Current entry is processed now
		locationsToExpand.erase(locationsToExpand.begin());
	}
}

} // namespace OpenApoc
