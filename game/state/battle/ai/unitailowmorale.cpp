#include "game/state/battle/ai/unitailowmorale.h"
#include "game/state/battle/ai/aidecision.h"
#include "game/state/battle/ai/aitype.h"
#include "game/state/battle/battleunit.h"
#include "game/state/gamestate.h"
#include "game/state/shared/aequipment.h"
#include "game/state/tilemap/tileobject_battleunit.h"
#include <glm/glm.hpp>

namespace OpenApoc
{

namespace
{
static const std::tuple<AIDecision, bool> NULLTUPLE2 = std::make_tuple(AIDecision(), false);
}

static const uint64_t LOWMORALE_AI_INTERVAL = TICKS_PER_SECOND * 2;

UnitAILowMorale::UnitAILowMorale() { type = Type::LowMorale; }

void UnitAILowMorale::reset(GameState &, BattleUnit &) { ticksActionAvailable = 0; }

bool UnitAILowMorale::isFartherFromEnemy(const Vec3<float> &candidate, const Vec3<float> &current,
                                         const Vec3<float> &enemy)
{
	return glm::distance(candidate, enemy) > glm::distance(current, enemy);
}

std::tuple<AIDecision, bool> UnitAILowMorale::think(GameState &state, BattleUnit &u, bool interrupt)
{
	std::ignore = interrupt;
	switch (u.getAIType())
	{
		case AIType::PanicFreeze:
		case AIType::PanicRun:
		case AIType::Berserk:
			active = true;
			break;
		case AIType::None:
		case AIType::Civilian:
		case AIType::Loner:
		case AIType::Group:
			active = false;
			break;
	}

	if (!active)
	{
		return NULLTUPLE2;
	}

	if (u.agent->modified_stats.time_units == 0)
	{
		return std::make_tuple(AIDecision(), true);
	}

	if (ticksActionAvailable <= state.gameTime.getTicks())
	{
		ticksActionAvailable = state.gameTime.getTicks() + LOWMORALE_AI_INTERVAL;
		auto decision = AIDecision();
		switch (u.getAIType())
		{
			case AIType::PanicFreeze:
				// Stay and do nothing
				return std::make_tuple(decision, true);
			case AIType::PanicRun:
			{
				// Do not overwrite if already running somewhere
				if (!u.isMoving())
				{
					// Move to adjacent LOS block's random tile
					// Find all adjacent LOS blocks
					auto &linkCost = state.current_battle->linkCost;
					auto type = u.getType();
					int lbCount = state.current_battle->losBlocks.size();
					auto curLB = state.current_battle->getLosBlockID(u.position.x, u.position.y,
					                                                 u.position.z);
					std::list<int> adjacentBlocks;
					for (int i = 0; i < lbCount; i++)
					{
						if (i != curLB && linkCost[type][curLB + i * lbCount] != -1)
						{
							adjacentBlocks.push_back(i);
						}
					}
					if (!adjacentBlocks.empty())
					{
						Vec3<float> closestEnemy;
						bool haveEnemy = false;
						float closestDist = 0.0f;
						for (auto &enemy : state.current_battle->visibleEnemies[u.owner])
						{
							if (!enemy)
							{
								continue;
							}
							const float dist = glm::distance(enemy->position, u.position);
							if (!haveEnemy || dist < closestDist)
							{
								haveEnemy = true;
								closestDist = dist;
								closestEnemy = enemy->position;
							}
						}
						std::list<int> fartherBlocks;
						if (haveEnemy)
						{
							for (int block : adjacentBlocks)
							{
								const Vec3<float> center =
								    state.current_battle->blockCenterPos[type][block];
								if (isFartherFromEnemy(center, u.position, closestEnemy))
								{
									fartherBlocks.push_back(block);
								}
							}
						}
						auto &candidates = fartherBlocks.empty() ? adjacentBlocks : fartherBlocks;
						auto targetLB = pickRandom(state.rng, candidates);
						auto targetPos = state.current_battle->blockCenterPos[type][targetLB];
						// Try 10 times to pick a valid position in that block, otherwise run to
						// it's center
						auto lb = state.current_battle->losBlocks[targetLB];
						auto &map = u.tileObject->map;
						auto helper = BattleUnitTileHelper(map, u);
						for (int i = 0; i < 10; i++)
						{
							auto randPos =
							    Vec3<int>{randBoundsExclusive(state.rng, lb->start.x, lb->end.x),
							              randBoundsExclusive(state.rng, lb->start.y, lb->end.y),
							              randBoundsExclusive(state.rng, lb->start.z, lb->end.z)};
							if (helper.canEnterTile(nullptr, map.getTile(randPos)))
							{
								targetPos = randPos;
								break;
							}
						}
						decision.movement = mksp<AIMovement>();
						decision.movement->type = AIMovement::Type::Patrol;
						decision.movement->targetLocation = targetPos;
						decision.movement->kneelingMode = u.kneeling_mode;
						// ai.txt: "run to a random LOS block"
						decision.movement->movementMode = MovementMode::Running;
					}
				}
				return std::make_tuple(decision, true);
			}
			case AIType::Berserk:
			{
				// TACP 0xB3134: fire at the usual target, or anywhere near when there is none
				sp<BattleUnit> target;
				for (auto &enemy : u.visibleEnemies)
				{
					if (u.canAttackUnit(state, enemy) != WeaponStatus::NotFiring &&
					    (!target || glm::distance(enemy->position, u.position) <
					                    glm::distance(target->position, u.position)))
					{
						target = enemy;
					}
				}
				decision.action = mksp<AIAction>();
				decision.action->weaponStatus = WeaponStatus::FiringBothHands;
				if (target)
				{
					decision.action->type = AIAction::Type::AttackWeaponUnit;
					decision.action->targetUnit = {&state, target};
				}
				else
				{
					const auto size = u.tileObject->map.size;
					const Vec3<int> tile =
					    Vec3<int>(u.position) + Vec3<int>{randBoundsInclusive(state.rng, -10, 10),
					                                      randBoundsInclusive(state.rng, -10, 10),
					                                      randBoundsInclusive(state.rng, -1, 1)};
					decision.action->type = AIAction::Type::AttackWeaponTile;
					decision.action->targetLocation =
					    glm::clamp(tile, Vec3<int>{0, 0, 0}, size - Vec3<int>{1, 1, 1});
				}
				return std::make_tuple(decision, true);
			}
			default:
				LogError("Unsupported LowMorale AI type {0}", (int)u.getAIType());
				break;
		}
	}
	return std::make_tuple(AIDecision(), true);
}
} // namespace OpenApoc