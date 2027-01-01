#include "game/state/battle/ai/tacticalaivanilla.h"

#include "game/state/battle/ai/aitype.h"
#include "game/state/battle/ai/unitaihelper.h"
#include "game/state/battle/battle.h"
#include "game/state/battle/battleunit.h"
#include "game/state/gamestate.h"
#include <algorithm>
#include <cmath>
#include <glm/glm.hpp>
#include <map>

namespace OpenApoc
{

TacticalAIVanilla::TacticalAIVanilla() { type = Type::Vanilla; }

namespace
{
// The original's planner looks at one squad at a time and needs at least 12 frames for each
constexpr int PLANNER_FRAMES_PER_SQUAD = 12;
// What the squad's best order is expected to bring: 0 bad, 1 even, 2 good. The original asks its
// learned model, which no live battle calls here (see docs/original-game/subsystems/battle-ai.md).
constexpr float EXPECTED_OUTCOME = 1.0f;

using Squad = std::list<StateRef<BattleUnit>>;

// Units the AI can order about, by squad. A unit without a squad stands alone.
std::map<std::pair<int, UString>, Squad> getSquads(GameState &state, const Organisation &org)
{
	std::map<std::pair<int, UString>, Squad> squads;
	for (auto &[id, u] : state.current_battle->units)
	{
		if (u->owner->id != org.id || !u->isConscious() || u->getAIType() == AIType::None ||
		    u->moraleState != MoraleState::Normal)
		{
			continue;
		}
		squads[{u->squadNumber, u->squadNumber < 0 ? id : ""}].emplace_back(&state, id);
	}
	return squads;
}
} // namespace

float TacticalAIVanilla::withdrawChance(int sideTotal, int sideActive, int squadMaxHealth,
                                        int squadHealth, int squadMorale, int aiSquads, float ticks)
{
	if (sideTotal <= 0 || squadMaxHealth <= 0 || aiSquads <= 0)
	{
		return 0.0f;
	}
	const float strength =
	    (float)sideActive / sideTotal * squadHealth / squadMaxHealth * squadMorale / 100.0f;
	const float exponent =
	    (2.0f - EXPECTED_OUTCOME) * ticks / 300.0f / (PLANNER_FRAMES_PER_SQUAD * aiSquads);
	return 1.0f - std::pow(strength, exponent);
}

void TacticalAIVanilla::beginTurnRoutine(GameState &state, StateRef<Organisation> o)
{
	for (auto &u : state.current_battle->units)
	{
		if (u.second->owner != o || !u.second->isConscious())
		{
			continue;
		}
		// A unit on its way out ran short of time units and goes on to the same exit
		sp<AIMovement> withdrawal;
		if (u.second->isWithdrawing())
		{
			withdrawal = mksp<AIMovement>();
			withdrawal->type = AIMovement::Type::Retreat;
			withdrawal->movementMode = MovementMode::Running;
			for (auto &m : u.second->missions)
			{
				if (m->allowRunningAway)
				{
					withdrawal->targetLocation = m->targetLocation;
				}
			}
		}
		u.second->cancelMissions(state);
		u.second->aiList.beginTurnRoutine(state, *u.second);
		if (withdrawal)
		{
			u.second->executeAIMovement(state, *withdrawal);
		}
	}
}

std::list<std::pair<std::list<StateRef<BattleUnit>>, AIDecision>>
TacticalAIVanilla::think(GameState &state, StateRef<Organisation> o)
{
	std::list<std::pair<std::list<StateRef<BattleUnit>>, AIDecision>> result = {};
	int countOrdersGiven = 0;

	// If turn based allow turn end when we're finished
	if (state.current_battle->mode == Battle::Mode::TurnBased &&
	    state.current_battle->ticksWithoutAction >= TICKS_END_TURN)
	{
		state.current_battle->turnEndAllowed = true;
	}

	// Nobody withdraws from a raid on the aliens' own buildings
	if (state.current_battle->mission_type != Battle::MissionType::RaidAliens)
	{
		int aiSquads = 0;
		for (auto &ai : state.current_battle->aiBlock.aiList)
		{
			aiSquads += getSquads(state, *ai.first).size();
		}
		int total = 0;
		int active = 0;
		for (auto &u : state.current_battle->units)
		{
			total += u.second->owner == o;
			active += u.second->owner == o && u.second->isConscious();
		}
		for (auto &[id, units] : getSquads(state, *o))
		{
			int maxHealth = 0;
			int health = 0;
			int morale = 0;
			bool withdrawing = false;
			for (auto &u : units)
			{
				maxHealth += u->agent->current_stats.health;
				health += u->agent->getHealth();
				morale += u->agent->modified_stats.morale;
				withdrawing |= u->isWithdrawing();
			}
			const int size = units.size();
			const float chance =
			    withdrawChance(total, active, maxHealth / size, health / size, morale / size,
			                   aiSquads, (float)TACTICAL_AI_THINK_INTERVAL / TICKS_MULTIPLIER);
			if (withdrawing || randBoundsExclusive(state.rng, 0, 1000000) >= chance * 1000000)
			{
				continue;
			}
			units.remove_if([](const StateRef<BattleUnit> &u) { return !u->canMove(); });
			if (units.empty())
			{
				continue;
			}
			if (auto movement = UnitAIHelper::getRetreatMovement(state, units))
			{
				result.emplace_back(units, AIDecision{nullptr, movement});
			}
		}
		if (!result.empty())
		{
			return result;
		}
	}

	// Find an idle unit that needs orders
	for (auto &u : state.current_battle->units)
	{
		// Skip: if wrong owner, unconscious, busy or immobile
		if (u.second->owner != o || !u.second->isConscious() || u.second->isBusy() ||
		    !u.second->canMove())
		{
			continue;
		}

		switch (u.second->getAIType())
		{
			case AIType::None:
				// Do nothing
				continue;
			case AIType::PanicFreeze:
			case AIType::PanicRun:
			case AIType::Berserk:
				// Do nothing
				continue;
			case AIType::Civilian:
			case AIType::Loner:
			case AIType::Group:
				// Go on below
				break;
		}

		// If unit found, try to get orders for him
		auto decisions = getPatrolMovement(state, *u.second);

		auto units = std::get<0>(decisions);
		if (units.empty())
		{
			continue;
		}
		AIDecision decision = {nullptr, std::get<1>(decisions)};

		// Randomize civ movement kind
		if (u.second->getAIType() == AIType::Civilian && decision.movement)
		{
			if (randBoundsExclusive(state.rng, 0, 100) < 50)
			{
				decision.movement->movementMode = MovementMode::Walking;
			}
			else
			{
				decision.movement->movementMode = MovementMode::Running;
			}
		}

		result.emplace_back(units, decision);
		countOrdersGiven++;

		// For now, stop after giving orders to three group of units
		if (countOrdersGiven >= 3)
		{
			return result;
		}
	}

	return result;
}

// FIXME: Allow for patrol to a point other than block's center
std::tuple<std::list<StateRef<BattleUnit>>, sp<AIMovement>>
TacticalAIVanilla::getPatrolMovement(GameState &state, BattleUnit &u)
{
	static float SQUAD_RANGE = 10.0f;

	auto result = mksp<AIMovement>();
	std::list<StateRef<BattleUnit>> units = {};
	units.emplace_back(&state, u.id);

	// If we have group AI - collect other units within range
	if (u.getAIType() == AIType::Group && u.agent->type->allowsDirectControl)
	{
		// Collect all units within squad range
		auto sft = u.shared_from_this();
		for (auto &unit : state.current_battle->forces[u.owner].squads[u.squadNumber].units)
		{
			if (unit != sft && !unit->scripted && unit->isConscious() && unit->getAIType() == AIType::Group &&
			    unit->agent->type->allowsDirectControl && unit->canMove() &&
			    unit->visibleEnemies.empty() &&
			    glm::distance(unit->position, u.position) < SQUAD_RANGE)
			{
				// If unit is busy and moving to a point within range - wait for him
				if (unit->isBusy())
				{
					if (!unit->missions.empty())
					{
						auto &m = unit->missions.front();
						if (m->type == BattleUnitMission::Type::GotoLocation &&
						    glm::distance((Vec3<float>)m->targetLocation, u.position) < SQUAD_RANGE)
						{
							units.clear();
							return std::make_tuple(units, result);
						}
					}
				}
				else
				{
					units.emplace_back(&state, unit->id);
				}
			}
		}
	}

	int maxIterations = 50;
	int iterationCount = 0;

	while (iterationCount++ < maxIterations)
	{
		auto lbID = pickRandom(state.rng, state.current_battle->losBlockRandomizer);

		// Make sure every unit can go there
		bool unavailable = false;
		for (auto &unit : units)
		{
			if (!state.current_battle->blockAvailable[unit->getType()][lbID])
			{
				unavailable = true;
				break;
			}
		}
		if (unavailable)
		{
			continue;
		}

		// Go there actually
		// auto &lb = *state.current_battle->losBlocks.at(lbID); // <-- not needed yet?
		result->type = AIMovement::Type::Patrol;
		result->targetLocation = state.current_battle->blockCenterPos[u.getType()][lbID];
		bool canRun = true;
		for (auto &unit : units)
		{
			if (!unit->agent->isMovementStateAllowed(MovementState::Running))
			{
				canRun = false;
				break;
			}
		}
		result->movementMode = canRun ? MovementMode::Running : MovementMode::Walking;
		break;
	}

	return std::make_tuple(units, result);
}
} // namespace OpenApoc
