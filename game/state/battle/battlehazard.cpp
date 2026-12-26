#include "game/state/battle/battlehazard.h"
#include "game/state/battle/battle.h"
#include "game/state/battle/battlemappart.h"
#include "game/state/gamestate.h"
#include "game/state/gametime.h"
#include "game/state/rules/battle/battlemapparttype.h"
#include "game/state/rules/doodadtype.h"
#include "game/state/tilemap/tilemap.h"
#include "game/state/tilemap/tileobject_battlehazard.h"
#include "game/state/tilemap/tileobject_battlemappart.h"

namespace OpenApoc
{

namespace
{
constexpr unsigned TICKS_PER_HAZARD_FRAME = TICKS_PER_TURN / 2;
constexpr unsigned HAZARD_FRAME_COUNT = 2;
} // namespace

BattleHazard::BattleHazard(GameState &state, StateRef<DamageType> damageType, bool delayVisibility)
    : damageType(damageType), hazardType(damageType->hazardType)
{
	frame = randBoundsExclusive(state.rng, 0u, HAZARD_FRAME_COUNT);
	if (delayVisibility)
	{
		ticksUntilVisible = std::max(0, hazardType->doodadType->lifetime - 4) * TICKS_MULTIPLIER;
	}
	frameChangeTicksAccumulated = randBoundsExclusive(state.rng, 0u, TICKS_PER_HAZARD_FRAME);
}

int BattleHazard::getFirePower(const GameState &state) const
{
	if (!isFire() || value < 0 || value >= static_cast<int>(state.fireHazardPowerTable.size()))
	{
		return 0;
	}
	return state.fireHazardPowerTable[value];
}

void BattleHazard::updateSprite(const GameState &state)
{
	// TACP.EXE v1.0 0x7B918: the thickest cloud and the fiercest fire are at the start of the set
	const int frames = hazardType->doodadType->frames.size();
	const int strength = std::min(frames - 1, (isFire() ? getFirePower(state) : value) / 8);
	const int flicker = frame % HAZARD_FRAME_COUNT;
	sprite = hazardType->doodadType->frames[std::max(0, frames - 1 - strength - flicker)].image;
}

void BattleHazard::update(GameState &state, unsigned int ticks)
{
	ticksUntilVisible -= std::min(ticksUntilVisible, ticks);
	frameChangeTicksAccumulated += ticks;
	frame = (frame + frameChangeTicksAccumulated / TICKS_PER_HAZARD_FRAME) % HAZARD_FRAME_COUNT;
	frameChangeTicksAccumulated %= TICKS_PER_HAZARD_FRAME;
	updateSprite(state);
}

void BattleHazard::updateTileVisionBlock(GameState &state)
{
	updateSprite(state);
	// TACP.EXE v1.0 0x75F4A..0x75F94: a tile of sight costs 48. Smoke adds 8 times its density and
	// gas 4 times. Tile::VISION_BLOCK_PER_TILE scales both down by 4.
	const int visionBlock = isFire() ? 0 : isSmoke() ? 2 * value : value;
	if (tileObject->getOwningTile()->updateVisionBlockage(visionBlock))
	{
		state.current_battle->queueVisionRefresh(position);
	}
}

int BattleHazard::getSpreadResistance(const TileMap &map, Vec3<int> from, Vec3<int> to,
                                      DamageType::BlockType blockType)
{
	// TACP.EXE v1.0 0x7AA8C and 0x7AA20. Walls stand on the low side of their tile, and a floor
	// separates its tile from the one below.
	const auto delta = to - from;
	const auto type = delta.x != 0   ? TileObject::Type::LeftWall
	                  : delta.y != 0 ? TileObject::Type::RightWall
	                                 : TileObject::Type::Ground;
	const auto tile = map.getTile(delta.x + delta.y + delta.z > 0 ? to : from);
	for (auto &obj : tile->ownedObjects)
	{
		if (obj->getType() == type)
		{
			auto part = std::static_pointer_cast<TileObjectBattleMapPart>(obj)->getOwner();
			auto block = part->type->block.find(blockType);
			return block == part->type->block.end() ? 0 : block->second;
		}
	}
	return 0;
}

} // namespace OpenApoc
