#pragma once

#include "game/state/battle/ai/tacticalai.h"

namespace OpenApoc
{

// Vanilla AI that tries to replicate how aliens/civilians/security moved around the map
class TacticalAIVanilla : public TacticalAI
{
  public:
	TacticalAIVanilla();

	void beginTurnRoutine(GameState &state, StateRef<Organisation> o) override;
	std::list<std::pair<std::list<StateRef<BattleUnit>>, AIDecision>>
	think(GameState &state, StateRef<Organisation> o) override;

	// Chance that a squad gives up and heads for an exit during the given original ticks, TACP
	// 0x9BF90. It grows as the side loses units and the squad loses health and morale.
	static float withdrawChance(int sideTotal, int sideActive, int squadMaxHealth, int squadHealth,
	                            int squadMorale, int aiSquads, float ticks);

	std::tuple<std::list<StateRef<BattleUnit>>, sp<AIMovement>> getPatrolMovement(GameState &state,
	                                                                              BattleUnit &u);
};
} // namespace OpenApoc