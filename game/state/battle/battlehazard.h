#pragma once

#include "game/state/rules/battle/damage.h"
#include "game/state/stateobject.h"
#include "library/sp.h"
#include "library/vec.h"

namespace OpenApoc
{

class TileObjectBattleHazard;
class GameState;
class TileMap;

// Smoke, gas or fire on one tile.
//
// TACP.EXE v1.0 keeps one byte per tile at 0x1D3738: a type in the top two bits and a value from 0
// to 63 in the rest. A tile holds one hazard at a time. Battle::processFireSchedulerIterations
// visits every tile about once in two seconds and every unit and item once a second.
//
// - Smoke and gas have a density. Each visit moves half of it to one random neighbour, so a cloud
//   thins out as it spreads (0x7AE78).
// - Fire has a stage, an index into GameState::fireHazardPowerTable. Its power climbs to 75 and
//   falls back to nothing over 27 visits, unless it burns through what feeds it first (0x7B3DC).
class BattleHazard : public std::enable_shared_from_this<BattleHazard>
{
  public:
	static constexpr int MAX_VALUE = 63;
	// Explosions weaker than this leave no gas and start no fire (0x7D7C2, 0x7DD91)
	static constexpr int MIN_BLAST_POWER = 25;

	Vec3<float> position;
	StateRef<DamageType> damageType;
	StateRef<HazardType> hazardType;
	// Density of smoke and gas, stage of fire
	int value = 0;
	unsigned int frame = 0;
	unsigned ticksUntilVisible = 0;
	unsigned frameChangeTicksAccumulated = 0;

	Vec3<float> getPosition() const { return this->position; }
	bool isFire() const { return hazardType->fire; }
	bool isSmoke() const { return damageType->effectType == DamageType::EffectType::Smoke; }
	// Strength of a fire, 0 for anything else
	int getFirePower(const GameState &state) const;

	// Animation only
	void update(GameState &state, unsigned int ticks);
	// Call after changing the value
	void updateTileVisionBlock(GameState &state);

	// What walls and floors between two neighbouring tiles hold back
	static int getSpreadResistance(const TileMap &map, Vec3<int> from, Vec3<int> to,
	                               DamageType::BlockType blockType);

	BattleHazard() = default;
	BattleHazard(GameState &state, StateRef<DamageType> damageType, bool delayVisibility = true);
	~BattleHazard() = default;

	// Following members are not serialized, but rather are set up in the initBattle method

	sp<TileObjectBattleHazard> tileObject;
	sp<Image> sprite;

  private:
	void updateSprite(const GameState &state);
};
} // namespace OpenApoc
