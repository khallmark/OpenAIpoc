// Battle rules taken from the original's tactical executable (TACP.EXE v1.0, SHA-1
// af32ccc371c153c514fb8e3cc80e765de380aef9), each checked on a hand-built battle.
//
// - Worn armour loses D' x 3 / A on every hit it stops, not only on hits that get through
//   (damage routine FUN_0005F860, armour step at file 0xBA2E4..0xBA334; upstream #1741).
// - An alien building raid does not end while one of its objectives stands, even with every
//   alien down, and ends once the last one falls (evaluator FUN_00022f90, objective check
//   FUN_00025310; upstream #1756). Raids on human buildings keep the kill-all rule.
// - A stunned objective unit counts as neutralised, so the Queenspawn can be taken alive.
// - Aliens that fought at a building never return to any building, and the ones the unit limit
//   left behind all move to one neighbour (UFO2P FUN_000b32ac -> FUN_0006f738; upstream #1738).
// - Units created for a battle are scaled by difficulty (UFO2P FUN_000ad93c, TACP FUN_0001f830):
//   health, speed, stamina, reactions x(100+4D)%, inaccuracy x(100-4D)%, armour x(100+16D)%.

#include "framework/configfile.h"
#include "framework/filesystem.h"
#include "framework/framework.h"
#include "game/state/battle/ai/aidecision.h"
#include "game/state/battle/ai/unitaihelper.h"
#include "game/state/battle/battle.h"
#include "game/state/battle/battledoor.h"
#include "game/state/battle/battlemappart.h"
#include "game/state/battle/battlescanner.h"
#include "game/state/battle/battleunit.h"
#include "game/state/battle/battleunitmission.h"
#include "game/state/city/building.h"
#include "game/state/city/city.h"
#include "game/state/city/vehicle.h"
#include "game/state/gamestate.h"
#include "game/state/gamestateintrospect.h"
#include "game/state/rules/aequipmenttype.h"
#include "game/state/rules/agenttype.h"
#include "game/state/rules/battle/battlemap.h"
#include "game/state/rules/battle/battlemapparttype.h"
#include "game/state/rules/battle/battlemaptileset.h"
#include "game/state/rules/battle/damage.h"
#include "game/state/shared/aequipment.h"
#include "game/state/shared/agent.h"
#include "game/state/shared/organisation.h"
#include "library/strings_format.h"
#include "tests/test_helpers.h"
#include <algorithm>
#include <glm/glm.hpp>
#include <stdexcept>
#include <tuple>
#ifdef _WIN32
#include <process.h>
#else
#include <unistd.h>
#endif

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

static sp<GameState> g_state;

namespace
{

StateRef<AgentType> findSoldierType(GameState &state)
{
	for (auto &t : state.agent_types)
	{
		if (t.second && t.second->role == AgentType::Role::Soldier && t.second->playable &&
		    t.second->equipment_layout && t.second->bodyType)
		{
			return {&state, t.first};
		}
	}
	return {};
}

sp<BattleUnit> makeUnit(GameState &state, const sp<Battle> &battle, StateRef<Organisation> owner,
                        StateRef<AgentType> agentType)
{
	auto agent = state.agent_generator.createAgent(state, owner, agentType);
	auto unit = mksp<BattleUnit>();
	unit->id = BattleUnit::generateObjectID(state);
	unit->agent = agent;
	unit->owner = owner;
	battle->units[unit->id] = unit;
	return unit;
}

sp<Battle> makeBattle(GameState &state, Battle::MissionType type)
{
	auto battle = mksp<Battle>();
	battle->mode = Battle::Mode::RealTime;
	battle->mission_type = type;
	battle->currentActiveOrganisation = state.getPlayer();
	battle->locationOwner = state.getAliens();
	battle->participants = {state.getPlayer(), state.getAliens()};
	state.current_battle = battle;
	return battle;
}

sp<BattleMapPart> addObjectivePart(GameState &state, Battle &battle)
{
	static int counter = 0;
	auto type = mksp<BattleMapPartType>();
	type->missionObjective = true;
	UString id = format("BATTLEMAPPART_TEST_OBJECTIVE_{}", counter++);
	state.battleMapTiles[id] = type;
	auto part = mksp<BattleMapPart>();
	part->type = {&state, id};
	battle.map_parts.push_back(part);
	return part;
}

} // namespace

static bool test_armour_wears_on_hits_it_stops()
{
	auto &state = *g_state;
	auto soldierType = findSoldierType(state);
	TEST_REQUIRE((bool)soldierType, "no playable soldier agent type in gamestate");
	auto battle = makeBattle(state, Battle::MissionType::RaidHumans);
	auto unit = makeUnit(state, battle, state.getPlayer(), soldierType);

	sp<AEquipment> armour;
	for (auto &e : state.agent_equipment)
	{
		if (e.second && e.second->type == AEquipmentType::Type::Armor &&
		    e.second->body_part == BodyPart::Body)
		{
			armour = unit->agent->addEquipmentByType(state, {&state, e.first}, true);
			if (armour)
			{
				break;
			}
		}
	}
	TEST_REQUIRE((bool)armour, "could not put body armour on the test soldier");
	armour->armor = 45;

	// Gas block type skips the hit sound (no sample list here); identity modifiers for the armour
	// and its wearer, so D' is the raw roll.
	auto dt = mksp<DamageType>();
	dt->blockType = DamageType::BlockType::Gas;
	dt->effectType = DamageType::EffectType::None;
	dt->ignore_shield = true;
	dt->modifiers[armour->type->damage_modifier] = 100;
	dt->modifiers[unit->agent->type->damage_modifier] = 100;
	state.damage_types["DAMAGETYPE_TEST_ARMOUR_WEAR"] = dt;
	StateRef<DamageType> damageType{&state, "DAMAGETYPE_TEST_ARMOUR_WEAR"};

	// Power 30 rolls 15..45. Against A = 45 nothing gets through, so the old code never wore
	// the armour; the original takes D' x 3 / 45 >= 1 off it on every such hit.
	const int healthBefore = unit->agent->modified_stats.health;
	state.rng.seed(0xa53);
	unit->applyDamage(state, 30, damageType, BodyPart::Body, DamageSource::Impact, {});
	TEST_REQUIRE(unit->agent->modified_stats.health == healthBefore,
	             "a hit armour 45 stops changed health {0} -> {1}", healthBefore,
	             unit->agent->modified_stats.health);
	TEST_REQUIRE(armour->armor >= 42 && armour->armor <= 44,
	             "armour {0} after one stopped hit of 15..45, expected 45 - (D' x 3 / 45)",
	             armour->armor);
	TEST_REQUIRE(unit->remainingNaturalArmour.empty(), "worn hit also wore natural armour");

	// Stun does not wear armour.
	dt->effectType = DamageType::EffectType::Stun;
	const int armourBefore = armour->armor;
	unit->applyDamage(state, 30, damageType, BodyPart::Body, DamageSource::Impact, {});
	TEST_REQUIRE(armour->armor == armourBefore, "stun damage wore armour {0} -> {1}", armourBefore,
	             armour->armor);

	state.current_battle = nullptr;
	return true;
}

static bool test_natural_armour_wears()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidAliens);
	StateRef<AgentType> type{&state, "AGENTTYPE_SKELETOID"};
	auto unit = makeUnit(state, battle, state.getAliens(), type);
	unit->agent->applyBattleDifficulty(4);
	auto dt = mksp<DamageType>();
	dt->blockType = DamageType::BlockType::Gas;
	state.damage_types["DAMAGETYPE_TEST_NATURAL_WEAR"] = dt;
	StateRef<DamageType> damageType{&state, "DAMAGETYPE_TEST_NATURAL_WEAR"};
	auto hit = [&](const sp<BattleUnit> &target, int roll, int percent = 100)
	{
		// Find the roll on this platform's uniform_int_distribution without consuming it.
		for (unsigned seed = 0; seed < 1000; seed++)
		{
			state.rng.seed(seed);
			auto probe = state.rng;
			if (randDamage050150(probe, roll) == roll)
			{
				dt->modifiers[target->agent->type->damage_modifier] = percent;
				const int before = target->agent->modified_stats.health;
				target->applyDamage(state, roll, damageType, BodyPart::Body, DamageSource::Impact,
				                    {});
				return before - target->agent->modified_stats.health;
			}
		}
		throw std::runtime_error("could not produce fixed damage roll");
	};
	TEST_REQUIRE(hit(unit, 8) == 0 && unit->getNaturalArmour(BodyPart::Body) == 26,
	             "sub-threshold hit changed scaled Skeletoid armour or health");
	const int first = hit(unit, 30);
	const int remaining = unit->getNaturalArmour(BodyPart::Body);
	const int second = hit(unit, 30);
	TEST_REQUIRE(first == 4 && remaining == 23 && second == 7,
	             "health losses {0}, {1}; armour after first hit {2}", first, second, remaining);
	auto other = makeUnit(state, battle, state.getAliens(), type);
	other->agent->applyBattleDifficulty(4);
	TEST_REQUIRE(unit->getNaturalArmour(BodyPart::Body) == 20 &&
	                 unit->getNaturalArmour(BodyPart::Legs) == 22 &&
	                 other->getNaturalArmour(BodyPart::Body) == 26,
	             "wear should affect only the struck unit and part");

	auto mega = makeUnit(state, battle, state.getAliens(), {&state, "AGENTTYPE_MEGASPAWN"});
	mega->agent->applyBattleDifficulty(4);
	TEST_REQUIRE(hit(mega, 39, 50) == 0 && mega->getNaturalArmour(BodyPart::Body) == 60,
	             "modified hit of 19 wore armour 60");
	TEST_REQUIRE(hit(mega, 40, 50) == 0 && mega->getNaturalArmour(BodyPart::Body) == 59,
	             "modified hit of 20 should wear exactly one point");
	dt->effectType = DamageType::EffectType::Stun;
	hit(mega, 40);
	TEST_REQUIRE(mega->getNaturalArmour(BodyPart::Body) == 59, "stun wore natural armour");
	dt->effectType = DamageType::EffectType::None;

	for (int value : {3, 2})
	{
		other->remainingNaturalArmour[BodyPart::Body] = value;
		TEST_REQUIRE(hit(other, 3) == 3 - value && other->getNaturalArmour(BodyPart::Body) == 0,
		             "depletion from {0} did not protect against the current hit", value);
	}
	TEST_REQUIRE(hit(other, 6, 50) == 3, "depleted armour blocked modified damage");
	auto soldier = makeUnit(state, battle, state.getPlayer(), findSoldierType(state));
	TEST_REQUIRE(hit(soldier, 6) == 6, "unarmoured soldier did not take the full hit");

	const auto path = fs::temp_directory_path() / format("openapoc-armour-{0}", getpid());
	TEST_REQUIRE(state.saveGame(path.string()), "could not save battle armour");
	GameState loaded;
	const bool success = loaded.loadGame(path.string());
	fs::remove(path);
	auto restored = loaded.current_battle;
	loaded.current_battle = nullptr;
	TEST_REQUIRE(success && restored, "could not reload battle armour");
	TEST_REQUIRE(restored->units.at(unit->id)->getNaturalArmour(BodyPart::Body) == 20 &&
	                 restored->units.at(other->id)->getNaturalArmour(BodyPart::Body) == 0,
	             "save restored worn or depleted armour");
	state.current_battle = nullptr;
	return true;
}

static bool test_alien_raid_waits_for_objectives()
{
	auto &state = *g_state;
	auto soldierType = findSoldierType(state);
	TEST_REQUIRE((bool)soldierType, "no playable soldier agent type in gamestate");

	auto battle = makeBattle(state, Battle::MissionType::RaidAliens);
	makeUnit(state, battle, state.getPlayer(), soldierType);
	auto objective = addObjectivePart(state, *battle);
	battle->buildingCanBeDisabled = !battle->tryDisableBuilding();
	TEST_REQUIRE(battle->buildingCanBeDisabled, "an intact objective must keep the building up");

	// Every alien is down (there are none), the objective stands: the raid goes on.
	battle->checkMissionEnd(state, false, true);
	TEST_REQUIRE(battle->playerWon, "player with the field should still lead the battle");
	TEST_REQUIRE(battle->missionEndTimer == 0,
	             "alien raid ended with its objective intact (timer {0})", battle->missionEndTimer);

	// Destroying the last objective disables the building and ends the raid.
	objective->destroyed = true;
	battle->checkIfBuildingDisabled(state);
	TEST_REQUIRE(battle->buildingDisabled, "destroying the only objective did not disable it");
	TEST_REQUIRE(battle->missionEndTimer > 0, "the raid did not end once its last objective fell");

	// A raid on a human building keeps the kill-all rule.
	auto humanRaid = makeBattle(state, Battle::MissionType::RaidHumans);
	makeUnit(state, humanRaid, state.getPlayer(), soldierType);
	addObjectivePart(state, *humanRaid);
	humanRaid->buildingCanBeDisabled = true;
	humanRaid->checkMissionEnd(state, false, true);
	TEST_REQUIRE(humanRaid->missionEndTimer > 0,
	             "a human building raid with no hostiles left did not end");

	state.current_battle = nullptr;
	return true;
}

static bool test_gate_victory_requires_last_generator()
{
	auto &state = *g_state;
	BattleMapTileset tileset;
	TEST_REQUIRE(tileset.loadTileset(state, BattleMapTileset::getTilesetPath() + "/48gate"),
	             "Gate tileset missing");
	const UString generator = "BATTLEMAPPART_48gate_FT_138";
	for (bool destroyed : {false, true})
	{
		auto site = mksp<Building>();
		site->owner = state.getAliens();
		site->victory = true;
		state.buildings["BUILDING_TEST_GATE"] = site;
		auto battle = makeBattle(state, Battle::MissionType::RaidAliens);
		battle->mission_location_building = {&state, "BUILDING_TEST_GATE"};
		state.battleMapTiles[generator] = tileset.map_part_types.at(generator);
		auto part = mksp<BattleMapPart>();
		part->type = {&state, generator};
		battle->map_parts.push_back(part);
		battle->buildingCanBeDisabled = !battle->tryDisableBuilding();
		if (destroyed)
		{
			// The squad destroyed the last generator and evacuated.
			part->destroyed = true;
			battle->checkIfBuildingDisabled(state);
		}
		else
		{
			makeUnit(state, battle, state.getPlayer(), findSoldierType(state));
		}
		battle->checkMissionEnd(state, false, true);
		TEST_REQUIRE(battle->playerWon != destroyed, "expected opposite field control");
		state.eventFromBattle = GameEventType::None;
		Battle::finishBattle(state);
		Battle::exitBattle(state);
		TEST_REQUIRE((state.eventFromBattle == GameEventType::GameWon) == destroyed,
		             "Gate victory must depend on feature 138, not field control");
	}
	return true;
}

static bool test_spawn_objectives_can_recover()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidAliens);
	battle->battle_map = {&state, "BATTLEMAP_40spawn"};
	makeUnit(state, battle, state.getPlayer(), findSoldierType(state));
	auto queen = makeUnit(state, battle, state.getAliens(), {&state, "AGENTTYPE_QUEENSPAWN"});
	battle->buildingCanBeDisabled = !battle->tryDisableBuilding();
	queen->stunDamage = queen->agent->getHealth() + 1;
	battle->checkIfBuildingDisabled(state);
	queen->updateRegen(state, TICKS_PER_SECOND);
	TEST_REQUIRE(battle->buildingDisabled && battle->missionEndTimer > 0,
	             "stun equal to health should still neutralise the Queen");
	queen->updateRegen(state, TICKS_PER_SECOND);
	TEST_REQUIRE(!battle->buildingDisabled && battle->missionEndTimer == 0,
	             "recovery must reopen the raid and cancel the countdown");
	queen->current_body_state = queen->target_body_state = BodyState::Downed;
	TEST_REQUIRE(!battle->tryDisableBuilding(), "recovery need not wait for the rise animation");
	queen->stunDamage = queen->agent->getHealth();
	auto egg = makeUnit(state, battle, state.getAliens(), {&state, "AGENTTYPE_MULTIWORM_EGG"});
	TEST_REQUIRE(!battle->tryDisableBuilding(), "a live egg should hold the Spawning Chamber");
	battle->battle_map = {&state, "BATTLEMAP_39incub"};
	TEST_REQUIRE(battle->tryDisableBuilding(), "eggs should not block other raids");
	battle->battle_map = {&state, "BATTLEMAP_40spawn"};
	egg->stunDamage = egg->agent->getHealth();
	battle->checkIfBuildingDisabled(state);
	TEST_REQUIRE(battle->buildingDisabled && battle->missionEndTimer > 0,
	             "neutralising both objectives should restart the countdown");
	state.current_battle = nullptr;
	return true;
}

static bool test_stunned_objective_unit_is_neutralised()
{
	auto &state = *g_state;
	auto building = mksp<Building>();
	building->owner = state.getAliens();
	state.buildings["BUILDING_TEST_OBJECTIVE"] = building;

	for (bool stunned : {false, true})
	{
		auto battle = makeBattle(state, Battle::MissionType::RaidAliens);
		battle->mission_location_building = {&state, "BUILDING_TEST_OBJECTIVE"};
		battle->battle_map = {&state, "BATTLEMAP_40spawn"};
		auto queen = makeUnit(state, battle, state.getAliens(), {&state, "AGENTTYPE_QUEENSPAWN"});
		battle->buildingCanBeDisabled = !battle->tryDisableBuilding();
		TEST_REQUIRE(battle->buildingCanBeDisabled, "a conscious objective must hold the building");
		// Start with a stale flag either way, as an old save can carry a prior stun.
		battle->buildingDisabled = !stunned;
		if (stunned)
		{
			queen->stunDamage = queen->agent->getHealth();
		}

		// The squad evacuated. Removing enemies for debriefing must not complete the objective.
		state.eventFromBattle = GameEventType::None;
		Battle::finishBattle(state);
		const auto report = introspectGameState(state, "battle");
		TEST_REQUIRE(report.find(stunned ? "building_disabled=1" : "building_disabled=0") !=
		                 UString::npos,
		             "debriefing must report the objective before exit: {0}", report);
		Battle::exitBattle(state);
		TEST_REQUIRE(
		    state.eventFromBattle ==
		        (stunned ? GameEventType::MissionCompletedBuildingAlien : GameEventType::None),
		    "raid credit must reflect the objective before cleanup (stunned={0})", stunned);
	}
	return true;
}

// UFO2P.EXE file 0x115C06: a lost or abandoned recovery teaches nothing, and the wreck is gone
static bool test_only_a_won_recovery_unlocks()
{
	auto &state = *g_state;
	auto city = state.cities["CITYMAP_HUMAN"];
	StateRef<VehicleType> type;
	for (const auto &[id, candidate] : state.vehicle_types)
	{
		if (candidate->battle_map && !candidate->researchUnlock.empty())
		{
			type = {&state, id};
			break;
		}
	}
	TEST_REQUIRE((bool)type, "no UFO type with a battle map");
	const auto topic = type->researchUnlock.front();
	const bool known = topic->isComplete();
	TEST_REQUIRE(!known, "{0} is already unlocked", topic.id);
	for (bool won : {false, true})
	{
		auto wreck = city->createVehicle(state, type, state.getAliens());
		const auto id = Vehicle::getId(state, wreck);
		auto battle = makeBattle(state, Battle::MissionType::UfoRecovery);
		battle->mission_location_vehicle = {&state, id};
		makeUnit(state, battle, won ? state.getPlayer() : state.getAliens(),
		         won ? findSoldierType(state) : StateRef<AgentType>{&state, "AGENTTYPE_ANTHROPOD"});
		battle->playerWon = won;
		Battle::finishBattle(state);
		Battle::exitBattle(state);
		TEST_CHECK(topic->isComplete() == won, "recovery won={0}, {1} unlocked={2}", won, topic.id,
		           topic->isComplete());
		TEST_CHECK(state.vehicles.find(id) == state.vehicles.end(), "the wreck is still there");
	}
	return true;
}

// TACP.EXE file 0x10EA18: speed gains half of what stamina does, up to 5, and bravery needs kills
// worth six times its tens
static bool test_battle_experience()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::UfoRecovery);
	auto unit = makeUnit(state, battle, state.getPlayer(), {&state, "AGENTTYPE_X-COM_AGENT_HUMAN"});
	auto &stats = unit->agent->current_stats;
	const auto speedGain = [&](int staminaSpent)
	{
		stats.stamina = 500;
		stats.speed = 50;
		unit->experience.staminaSpent = staminaSpent;
		unit->processExperience(state);
		TEST_CHECK(stats.stamina == 500 + staminaSpent / 500 * 10, "{0} spent: stamina {1}",
		           staminaSpent, stats.stamina);
		return stats.speed - 50;
	};
	const std::vector<std::pair<int, int>> speeds = {{499, 0},  {500, 0},  {1000, 1}, {1500, 1},
	                                                 {2000, 2}, {5000, 5}, {9000, 5}};
	for (const auto &[spent, gain] : speeds)
	{
		const int got = speedGain(spent);
		TEST_CHECK(got == gain, "{0} stamina spent gives {1} speed, not {2}", spent, got, gain);
	}
	unit->experience.staminaSpent = 0;
	const auto braveryAfter = [&](int bravery, int killScore)
	{
		stats.bravery = bravery;
		unit->experience.killScore = killScore;
		unit->processExperience(state);
		return stats.bravery;
	};
	TEST_CHECK(braveryAfter(30, 17) == 30, "kills worth 17 raise bravery 30");
	TEST_CHECK(braveryAfter(30, 18) == 40, "kills worth 18 do not raise bravery 30");
	TEST_CHECK(braveryAfter(100, 90) == 100, "bravery passes 100");
	TEST_CHECK(braveryAfter(0, 90) == 0, "a unit without bravery finds some");
	state.current_battle = nullptr;
	return true;
}

// UFO2P.EXE file 0x11484C: only the craft sent to a crash carries loot away, but any craft docked
// at a mission building does
static bool test_only_the_craft_sent_salvages_a_ufo()
{
	auto &state = *g_state;
	StateRef<City> city{&state, "CITYMAP_HUMAN"};
	StateRef<VehicleType> carrier{&state, "VEHICLETYPE_VALKYRIE_INTERCEPTOR"};
	const auto craft = [&](StateRef<Organisation> owner)
	{
		auto v = city->createVehicle(state, carrier, owner);
		v->position = {50, 50, 5};
		return StateRef<Vehicle>{&state, Vehicle::getId(state, v)};
	};
	const auto sent = craft(state.getPlayer());
	const auto second = craft(state.getPlayer());
	auto battle = makeBattle(state, Battle::MissionType::UfoRecovery);
	battle->player_craft = sent;
	battle->mission_location_vehicle = craft(state.getAliens());
	auto salvagers = Battle::getPlayerVehicles(state);
	TEST_CHECK(salvagers.size() == 1 && salvagers.front() == sent,
	           "{0} craft salvage one crashed UFO", salvagers.size());

	auto site = mksp<Building>();
	site->owner = state.getAliens();
	site->currentVehicles.insert(sent);
	site->currentVehicles.insert(second);
	state.buildings["BUILDING_TEST_SALVAGE"] = site;
	battle->mission_type = Battle::MissionType::AlienExtermination;
	battle->mission_location_building = {&state, "BUILDING_TEST_SALVAGE"};
	salvagers = Battle::getPlayerVehicles(state);
	TEST_CHECK(salvagers.size() == 2, "{0} of 2 craft at the building take loot home",
	           salvagers.size());
	state.current_battle = nullptr;
	return true;
}

static bool test_building_battle_aliens_do_not_return()
{
	auto &state = *g_state;
	auto city = state.cities["CITYMAP_HUMAN"];
	StateRef<Building> building;
	for (auto &b : city->buildings)
	{
		if (b->owner != state.getPlayer() && b->owner != state.getAliens() && !b->base &&
		    b->function->detectionWeight > 0 && !b->hasAliens() &&
		    Building::pickNearbyIntact(state, *city, Building::boundsCenter(b->bounds)))
		{
			building = b;
			break;
		}
	}
	TEST_REQUIRE((bool)building, "no human building with a neighbour");
	std::map<UString, int> crewBefore;
	for (auto &b : city->buildings)
	{
		crewBefore[b.id] = b->current_crew.empty() ? 0 : 1;
	}
	const StateRef<AgentType> anthropod = {&state, "AGENTTYPE_ANTHROPOD"};

	// 40 Anthropods: the unit limit spawns 36 and the other 4 stay in the building.
	building->current_crew.clear();
	building->current_crew[anthropod] = MAX_UNITS_PER_SIDE + 4;
	std::list<StateRef<Agent>> noAgents;
	// Earlier tests left stand-in map parts behind, and loadTilesets skips any non-empty set.
	state.battleMapTiles.clear();
	Battle::beginBattle(state, false, state.getAliens(), noAgents, nullptr, nullptr, nullptr,
	                    nullptr, building);
	TEST_REQUIRE((bool)state.current_battle, "beginBattle made no battle");
	TEST_REQUIRE(building->current_crew[anthropod] == 4, "{0} Anthropods left in the building",
	             building->current_crew[anthropod]);
	state.current_battle = nullptr;

	// The player loses with 5 aliens standing and 1 retreated. None of them come back, and the 4
	// left behind all move to one neighbour.
	auto soldierType = findSoldierType(state);
	TEST_REQUIRE((bool)soldierType, "no playable soldier agent type in gamestate");
	auto battle = makeBattle(state, Battle::MissionType::RaidHumans);
	battle->mission_location_building = building;
	battle->playerWon = false;
	for (int i = 0; i < 6; i++)
	{
		auto unit = makeUnit(state, battle, state.getAliens(), anthropod);
		unit->retreated = i == 0;
	}
	Battle::finishBattle(state);
	state.current_battle = nullptr;

	TEST_REQUIRE(building->current_crew[anthropod] == 0, "{0} Anthropods back in the building",
	             building->current_crew[anthropod]);
	int neighbours = 0;
	int moved = 0;
	for (auto &b : city->buildings)
	{
		if (b == building || crewBefore[b.id])
		{
			continue;
		}
		const int count = b->current_crew[anthropod];
		if (count > 0)
		{
			neighbours++;
			moved += count;
			b->current_crew.erase(anthropod);
		}
	}
	TEST_REQUIRE(neighbours == 1 && moved == 4, "{0} Anthropods spread over {1} buildings", moved,
	             neighbours);
	return true;
}

static bool test_battle_units_scale_with_difficulty()
{
	auto &state = *g_state;
	const StateRef<AgentType> anthropod = {&state, "AGENTTYPE_ANTHROPOD"};
	TEST_REQUIRE(anthropod->min_stats.health == anthropod->max_stats.health &&
	                 anthropod->min_stats.accuracy == anthropod->max_stats.accuracy,
	             "Anthropod stats are expected to be fixed");
	const int health = anthropod->min_stats.health;
	const int accuracy = anthropod->min_stats.accuracy;
	TEST_REQUIRE(accuracy == 0, "Anthropod accuracy {0}, want 0", accuracy);

	auto novice = state.agent_generator.createAgent(state, state.getAliens(), anthropod);
	novice->applyBattleDifficulty(0);
	TEST_REQUIRE(novice->current_stats.health == health && novice->current_stats.accuracy == 0,
	             "difficulty 0 changed Anthropod stats");

	auto superhuman = state.agent_generator.createAgent(state, state.getAliens(), anthropod);
	superhuman->applyBattleDifficulty(4);
	TEST_REQUIRE(superhuman->current_stats.health == health * 116 / 100,
	             "superhuman health {0}, base {1}", superhuman->current_stats.health, health);
	// Inaccuracy 100 x 84% = 84, so shown accuracy rises to 16.
	TEST_REQUIRE(superhuman->current_stats.accuracy == 16, "superhuman accuracy {0}",
	             superhuman->current_stats.accuracy);

	StateRef<AgentType> armoured;
	for (auto &t : state.agent_types)
	{
		if (!t.second->playable && t.second->armor.count(BodyPart::Body) &&
		    t.second->armor.at(BodyPart::Body) > 0 && t.first != "AGENTTYPE_CORPORATE_BOSS")
		{
			armoured = {&state, t.first};
			break;
		}
	}
	TEST_REQUIRE((bool)armoured, "no type with natural armour");
	auto tough = state.agent_generator.createAgent(state, state.getAliens(), armoured);
	tough->applyBattleDifficulty(4);
	const int baseArmour = armoured->armor.at(BodyPart::Body);
	TEST_REQUIRE(tough->getNaturalArmour(BodyPart::Body) == baseArmour * 164 / 100,
	             "{0} superhuman armour {1}, base {2}", armoured.id,
	             tough->getNaturalArmour(BodyPart::Body), baseArmour);

	auto soldierType = findSoldierType(state);
	auto soldier = state.agent_generator.createAgent(state, state.getPlayer(), soldierType);
	const auto before = soldier->current_stats.health;
	soldier->applyBattleDifficulty(4);
	TEST_REQUIRE(soldier->current_stats.health == before, "X-COM soldier was scaled");
	return true;
}

namespace
{

// These are applied as blasts, which have no roll, so every expected value below is exact.
StateRef<DamageType> makeExactDamage(GameState &state, const UString &name,
                                     DamageType::EffectType effect)
{
	auto dt = mksp<DamageType>();
	dt->blockType = DamageType::BlockType::Gas; // no hit sound
	dt->effectType = effect;
	for (auto &m : state.damage_modifiers)
	{
		dt->modifiers[{&state, m.first}] = 100;
	}
	const UString id = "DAMAGETYPE_TEST_" + name;
	state.damage_types[id] = dt;
	return {&state, id};
}

int healthLost(GameState &state, BattleUnit &unit, int power, StateRef<DamageType> type,
               BodyPart part)
{
	const int before = unit.agent->modified_stats.health;
	unit.applyDamage(state, power, type, part, DamageSource::Blast, {});
	return before - unit.agent->modified_stats.health;
}

sp<BattleUnit> makeSturdyUnit(GameState &state, const sp<Battle> &battle,
                              StateRef<Organisation> owner, StateRef<AgentType> type, int health)
{
	auto unit = makeUnit(state, battle, owner, type);
	unit->agent->current_stats.health = health;
	unit->agent->modified_stats.health = health;
	for (auto part :
	     {BodyPart::Body, BodyPart::Legs, BodyPart::Helmet, BodyPart::LeftArm, BodyPart::RightArm})
	{
		unit->remainingNaturalArmour[part] = 0;
	}
	return unit;
}

} // namespace

// agent_type_data words 0x46..0x4E, UFO2P.EXE file 0x155574 + 106 x type
static bool test_natural_armour_is_on_the_right_part()
{
	auto &state = *g_state;
	const std::map<UString, std::array<int, 3>> expected = {{"AGENTTYPE_SKELETOID", {14, 16, 15}},
	                                                        {"AGENTTYPE_SPITTER", {7, 7, 6}},
	                                                        {"AGENTTYPE_MEGASPAWN", {28, 37, 34}},
	                                                        {"AGENTTYPE_MULTIWORM", {3, 8, 7}}};
	for (const auto &[id, armour] : expected)
	{
		StateRef<AgentType> type{&state, id};
		TEST_REQUIRE(type->armor.at(BodyPart::Legs) == armour[0] &&
		                 type->armor.at(BodyPart::Body) == armour[1] &&
		                 type->armor.at(BodyPart::Helmet) == armour[2],
		             "{0} legs {1} body {2} head {3}", id, type->armor.at(BodyPart::Legs),
		             type->armor.at(BodyPart::Body), type->armor.at(BodyPart::Helmet));
	}
	return true;
}

// 0x5FC40: arms and legs of human-shaped units lose at most a third of maximum health per hit.
static bool test_limb_hits_are_capped()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidAliens);
	auto damage = makeExactDamage(state, "LIMB_CAP", DamageType::EffectType::None);
	const std::vector<std::tuple<UString, BodyPart, int>> cases = {
	    {"AGENTTYPE_ANTHROPOD", BodyPart::Legs, 33},
	    {"AGENTTYPE_ANTHROPOD", BodyPart::LeftArm, 33},
	    {"AGENTTYPE_ANTHROPOD", BodyPart::RightArm, 33},
	    {"AGENTTYPE_ANTHROPOD", BodyPart::Helmet, 60},
	    {"AGENTTYPE_ANTHROPOD", BodyPart::Body, 60},
	    {"AGENTTYPE_X-COM_AGENT_HUMAN", BodyPart::Legs, 33},
	    {"AGENTTYPE_X-COM_AGENT_HUMAN", BodyPart::Helmet, 60},
	    {"AGENTTYPE_QUEENSPAWN", BodyPart::Legs, 60},
	    {"AGENTTYPE_QUEENSPAWN", BodyPart::LeftArm, 60}};
	for (const auto &[id, part, want] : cases)
	{
		auto unit = makeSturdyUnit(state, battle, state.getAliens(), {&state, id}, 101);
		const int lost = healthLost(state, *unit, 60, damage, part);
		TEST_REQUIRE(lost == want, "{0} part {1} lost {2}, want {3}", id, (int)part, lost, want);
	}
	auto unit =
	    makeSturdyUnit(state, battle, state.getAliens(), {&state, "AGENTTYPE_ANTHROPOD"}, 101);
	TEST_REQUIRE(healthLost(state, *unit, 33, damage, BodyPart::Legs) == 33, "33 was capped");
	state.current_battle = nullptr;
	return true;
}

// 0x5FA00..0x5FBBC and 0x605AD..0x606C0
static bool test_wearer_modifier_applies_behind_worn_armour()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidHumans);
	auto unit = makeSturdyUnit(state, battle, state.getPlayer(),
	                           {&state, "AGENTTYPE_X-COM_AGENT_HUMAN"}, 200);
	auto armour =
	    unit->agent->addEquipmentByType(state, {&state, "AEQUIPMENTTYPE_MEGAPOL_BODY_ARMOR"}, true);
	TEST_REQUIRE((bool)armour, "could not put body armour on the test soldier");
	auto damage = makeExactDamage(state, "WORN", DamageType::EffectType::None);
	damage->modifiers[armour->type->damage_modifier] = 150;
	damage->modifiers[unit->agent->type->damage_modifier] = 50;

	// (40 x 150% - 20) x 50%
	armour->armor = 20;
	const int lost = healthLost(state, *unit, 40, damage, BodyPart::Body);
	TEST_REQUIRE(lost == 20, "lost {0}, want 20", lost);
	TEST_REQUIRE(armour->armor == 11, "armour {0}, want 20 - 60 x 3 / 20", armour->armor);

	// Stun meets the armour's full rating, however worn it is.
	damage->effectType = DamageType::EffectType::Stun;
	const int rating = armour->type->armor;
	unit->applyDamage(state, 100, damage, BodyPart::Body, DamageSource::Blast, {});
	TEST_REQUIRE(unit->stunDamage == (150 - rating) / 2, "stun {0} against rating {1}",
	             unit->stunDamage, rating);

	// Stun is reduced by the unit's own modifier both before and after natural armour.
	auto alien =
	    makeSturdyUnit(state, battle, state.getAliens(), {&state, "AGENTTYPE_ANTHROPOD"}, 200);
	damage->modifiers[alien->agent->type->damage_modifier] = 50;
	alien->remainingNaturalArmour[BodyPart::Body] = 10;
	alien->applyDamage(state, 100, damage, BodyPart::Body, DamageSource::Blast, {});
	TEST_REQUIRE(alien->stunDamage == 20, "alien stun {0}, want (100/2 - 10)/2", alien->stunDamage);
	damage->modifiers[alien->agent->type->damage_modifier] = 100;
	alien->stunDamage = 250;
	alien->applyDamage(state, 100, damage, BodyPart::Body, DamageSource::Blast, {});
	TEST_REQUIRE(alien->stunDamage == 255, "stun {0} should stop at 255", alien->stunDamage);
	state.current_battle = nullptr;
	return true;
}

// 0x5F8AE..0x5F95F, 0x57A04, 0x64FFC, 0x6508C and 0x60569
static bool test_shields_add_up_and_break()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidAliens);
	const StateRef<AEquipmentType> shieldType{&state, "AEQUIPMENTTYPE_PERSONAL_DISRUPTOR_SHIELD"};
	const StateRef<AgentType> human{&state, "AGENTTYPE_X-COM_AGENT_HUMAN"};
	auto damage = makeExactDamage(state, "SHIELD", DamageType::EffectType::None);
	auto shielded = [&](std::vector<int> charges)
	{
		auto unit = makeSturdyUnit(state, battle, state.getAliens(), human, 1000);
		for (int charge : charges)
		{
			unit->agent->addEquipmentByType(state, shieldType, true)->ammo = charge;
		}
		unit->updateDisruptorShield(state, 0);
		return unit;
	};
	auto charges = [&](const BattleUnit &unit)
	{
		std::multiset<int> left;
		for (auto &e : unit.agent->equipment)
		{
			if (e->type == shieldType)
			{
				left.insert(e->ammo);
			}
		}
		return left;
	};

	auto unit = shielded({100, 100});
	TEST_REQUIRE(unit->disruptorShieldCurrent == 200, "two shields hold {0}",
	             unit->disruptorShieldCurrent);
	TEST_REQUIRE(healthLost(state, *unit, 130, damage, BodyPart::Body) == 0,
	             "130 got through two shields");
	unit->updateDisruptorShield(state, 0);
	TEST_REQUIRE(charges(*unit) == std::multiset<int>{70} && unit->disruptorShieldCurrent == 70,
	             "130 should destroy one shield and leave 70 in the other, buffer {0}",
	             unit->disruptorShieldCurrent);

	// The shield's own modifier applies, and stays applied to a hit that breaks it.
	damage->modifiers[shieldType->damage_modifier] = 50;
	TEST_REQUIRE(healthLost(state, *unit, 120, damage, BodyPart::Body) == 0,
	             "120 x 50% should not break 70 points");
	TEST_REQUIRE(charges(*unit) == std::multiset<int>{10}, "60 should leave 10 points");
	const int lost = healthLost(state, *unit, 120, damage, BodyPart::Body);
	TEST_REQUIRE(lost == 60 && charges(*unit).empty(), "broken shield let {0} through, want 60",
	             lost);

	// Stun only loses the shield's points.
	damage->effectType = DamageType::EffectType::Stun;
	unit = shielded({30});
	unit->applyDamage(state, 100, damage, BodyPart::Body, DamageSource::Blast, {});
	TEST_REQUIRE(unit->stunDamage == 20 && charges(*unit) == std::multiset<int>{30},
	             "stun {0}, want 100 x 50% - 30 with the shield untouched", unit->stunDamage);
	state.current_battle = nullptr;
	return true;
}

// 0x5FBDF..0x5FC3E
static bool test_a_part_is_wounded_once_by_the_whole_hit()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidHumans);
	auto damage = makeExactDamage(state, "WOUND", DamageType::EffectType::None);
	const StateRef<AgentType> human{&state, "AGENTTYPE_X-COM_AGENT_HUMAN"};
	int wounded = 0;
	for (int i = 0; i < 200; i++)
	{
		// 90 of 100 health wounds 9 times in 10. The capped 33 would only do so 1 time in 3.
		auto unit = makeSturdyUnit(state, battle, state.getAliens(), human, 100);
		unit->applyDamage(state, 90, damage, BodyPart::Legs, DamageSource::Blast, {});
		wounded += unit->fatalWounds[BodyPart::Legs];
	}
	TEST_REQUIRE(wounded > 150, "{0} of 200 hits for 90% of health wounded", wounded);

	auto unit = makeSturdyUnit(state, battle, state.getAliens(), human, 1000);
	for (int i = 0; i < 4; i++)
	{
		unit->agent->modified_stats.health = 1000;
		unit->applyDamage(state, 990, damage, BodyPart::Legs, DamageSource::Blast, {});
	}
	TEST_REQUIRE(unit->fatalWounds[BodyPart::Legs] == 1, "leg has {0} wounds",
	             unit->fatalWounds[BodyPart::Legs]);
	state.current_battle = nullptr;
	return true;
}

// FUN_0005B4DC in real time, FUN_000BB7AC in turn based mode
static bool test_weight_and_leg_wounds_slow_units()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidHumans);
	auto load = mksp<AEquipmentType>();
	load->id = "AEQUIPMENTTYPE_TEST_LOAD";
	state.agent_equipment[load->id] = load;
	struct Case
	{
		UString type;
		int weight, wounds, speed, timeUnits;
	};
	// Strength 10 and 66 time units, which is a speed of 8. The expected values come from the
	// original's formula: 66 x (1600 - L x L) / (1600 + L x L), and the same for 8.
	const std::vector<Case> cases = {{"AGENTTYPE_X-COM_AGENT_HUMAN", 0, 0, 8, 66},
	                                 {"AGENTTYPE_X-COM_AGENT_HUMAN", 0, 1, 7, 56},
	                                 {"AGENTTYPE_X-COM_AGENT_HUMAN", 0, 3, 7, 56},
	                                 {"AGENTTYPE_X-COM_AGENT_HUMAN", 20, 0, 5, 40},
	                                 {"AGENTTYPE_X-COM_AGENT_HUMAN", 30, 0, 2, 18},
	                                 {"AGENTTYPE_X-COM_AGENT_HUMAN", 30, 1, 1, 10},
	                                 {"AGENTTYPE_X-COM_AGENT_HUMAN", 36, 0, 1, 10},
	                                 {"AGENTTYPE_ANTHROPOD", 0, 1, 7, 56},
	                                 {"AGENTTYPE_MULTIWORM", 0, 1, 8, 66}};
	int index = 0;
	for (const auto &c : cases)
	{
		auto unit = makeUnit(state, battle, state.getAliens(), {&state, c.type});
		auto &agent = *unit->agent;
		agent.equipment.clear();
		agent.current_stats.strength = 10;
		agent.current_stats.speed = 66;
		load->weight = c.weight;
		auto item = mksp<AEquipment>();
		item->type = {&state, load->id};
		agent.equipment.push_back(item);
		agent.updateModifiedStats();
		unit->fatalWounds[BodyPart::Legs] = c.wounds;
		unit->fatalWounds[BodyPart::Body] = 1;
		unit->beginTurn(state);
		TEST_CHECK(unit->getMovementSpeed() == c.speed, "case {0}: speed {1}, want {2}", index,
		           unit->getMovementSpeed(), c.speed);
		TEST_CHECK(unit->initialTU == c.timeUnits, "case {0}: {1} time units, want {2}", index,
		           unit->initialTU, c.timeUnits);
		index++;
	}
	state.agent_equipment.erase(load->id);
	state.current_battle = nullptr;
	return true;
}

// 0x662A8 bleeds every 100 ticks. FUN_000A5498 closes a wound after 150 ticks of standing still.
static bool test_wounds_bleed_while_a_medikit_closes_them()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidHumans);
	auto unit = makeUnit(state, battle, state.getPlayer(), findSoldierType(state));
	auto &stats = unit->agent->modified_stats;
	unit->agent->current_stats.health = stats.health = 100;
	unit->fatalWounds[BodyPart::Legs] = 2;
	unit->fatalWounds[BodyPart::Body] = 1;
	TEST_REQUIRE((bool)unit->agent->addEquipmentByType(state, {&state, "AEQUIPMENTTYPE_MEDI-KIT"},
	                                                   EquipmentSlotType::RightHand, true),
	             "no medi-kit in hand");
	// Original ticks to health and leg wounds. The medi-kit starts at 300, a step at 500 restarts
	// it.
	const std::map<int, std::pair<int, int>> want = {
	    {99, {100, 2}}, {100, {97, 2}}, {300, {91, 2}}, {449, {88, 2}}, {450, {93, 1}},
	    {500, {91, 1}}, {649, {89, 1}}, {650, {94, 0}}, {700, {93, 0}}};
	for (int tick = 1; tick <= 700; tick++)
	{
		unit->current_movement_state = tick == 500 ? MovementState::Normal : MovementState::None;
		unit->updateStateAndStats(state, vanillaTicks(1));
		if (want.count(tick))
		{
			const auto [health, wounds] = want.at(tick);
			TEST_CHECK(stats.health == health && unit->fatalWounds[BodyPart::Legs] == wounds,
			           "tick {0}: health {1} and {2} leg wounds, want {3} and {4}", tick,
			           stats.health, unit->fatalWounds[BodyPart::Legs], health, wounds);
		}
		if (tick == 300)
		{
			unit->useMedikit(state, BodyPart::Legs);
		}
	}
	state.current_battle = nullptr;
	return true;
}

// FUN_000B2EC4 every 100 ticks in real time, FUN_000C1B08 when a side's turn starts.
static bool test_low_morale_brings_panic_and_recovery()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidHumans);
	// The player could not fire the gun before researching it
	auto unit = makeUnit(state, battle, state.getAliens(), findSoldierType(state));
	auto &morale = unit->agent->modified_stats.morale;
	auto &equipment = unit->agent->equipment;
	auto check = [&](bool turnBased)
	{
		if (turnBased)
		{
			unit->beginTurn(state);
		}
		else
		{
			unit->updateMorale(state, vanillaTicks(100));
		}
	};
	struct Case
	{
		bool turnBased;
		bool armed;
		int morale;
		// Out of 1000
		int freeze;
		int run;
		int berserk;
	};
	const std::vector<Case> cases = {
	    {false, true, 0, 400, 300, 300}, {false, false, 0, 700, 300, 0},
	    {false, true, 4, 0, 610, 261},   {false, true, 20, 0, 355, 0},
	    {false, true, 30, 0, 32, 0},     {false, true, 31, 0, 0, 0},
	    {true, true, 0, 400, 300, 300},  {true, true, 20, 0, 512, 0},
	    {true, true, 30, 0, 268, 0},     {true, true, 31, 0, 0, 0}};
	const int tries = 4000;
	state.rng.seed(1);
	for (const auto &c : cases)
	{
		battle->mode = c.turnBased ? Battle::Mode::TurnBased : Battle::Mode::RealTime;
		while (!equipment.empty())
		{
			unit->agent->removeEquipment(state, equipment.front());
		}
		if (c.armed)
		{
			auto gun =
			    unit->agent->addEquipmentByType(state, {&state, "AEQUIPMENTTYPE_DISRUPTOR_GUN"},
			                                    EquipmentSlotType::RightHand, true);
			TEST_REQUIRE(gun && gun->canFire(state), "no working gun in hand");
		}
		std::map<MoraleState, int> count;
		for (int i = 0; i < tries; i++)
		{
			unit->moraleState = MoraleState::Normal;
			unit->moraleTicksAccumulated = 0;
			morale = c.morale;
			check(c.turnBased);
			count[unit->moraleState]++;
			const int want = c.morale + (c.turnBased && c.morale <= 30 ? 10 : 0);
			TEST_REQUIRE(morale == want, "morale {0} became {1}, want {2}", c.morale, morale, want);
		}
		auto near = [&](MoraleState which, int want)
		{ return std::abs(count[which] * 1000 / tries - want) <= (want ? 35 : 0); };
		TEST_CHECK(near(MoraleState::PanicFreeze, c.freeze) && near(MoraleState::PanicRun, c.run) &&
		               near(MoraleState::Berserk, c.berserk),
		           "turn based {0}, armed {1}, morale {2}: froze {3}, ran {4}, berserk {5} of {6}",
		           c.turnBased, c.armed, c.morale, count[MoraleState::PanicFreeze],
		           count[MoraleState::PanicRun], count[MoraleState::Berserk], tries);
	}

	for (const bool turnBased : {false, true})
	{
		battle->mode = turnBased ? Battle::Mode::TurnBased : Battle::Mode::RealTime;
		unit->moraleState = MoraleState::PanicFreeze;
		morale = 0;
		unit->facing = {0, 1};
		unit->addMission(state,
		                 BattleUnitMission::turn(*unit, unit->position + Vec3<float>{1, 1, 0}));
		unit->beginTurning(state, {1, 1});
		const std::vector<int> want =
		    turnBased ? std::vector<int>{20, 60} : std::vector<int>{5, 10, 15, 20, 25, 30, 55};
		for (const int next : want)
		{
			TEST_CHECK(unit->moraleState != MoraleState::Normal, "panic ended before morale {0}",
			           next);
			check(turnBased);
			TEST_CHECK(morale == next, "turn based {0}: morale {1}, want {2}", turnBased, morale,
			           next);
		}
		TEST_CHECK(unit->moraleState == MoraleState::Normal, "panic did not end above 30");
		TEST_CHECK(unit->facing == unit->goalFacing || !unit->missions.empty(),
		           "turn based {0}: panic ended halfway through a turn and left the unit there",
		           turnBased);
	}
	state.current_battle = nullptr;
	return true;
}

// FUN_000B38DC: what a wound costs its victim, and what a death does to friend and foe.
static bool test_wounds_and_deaths_move_morale()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidHumans);
	const auto soldier = findSoldierType(state);
	auto recruit = [&](StateRef<Organisation> owner, int squad, Rank rank, int bravery)
	{
		auto unit = makeUnit(state, battle, owner, soldier);
		unit->squadNumber = squad;
		unit->agent->rank = rank;
		unit->agent->modified_stats.bravery = bravery;
		unit->agent->current_stats.health = unit->agent->modified_stats.health = 50;
		unit->agent->modified_stats.morale = 90;
		return unit;
	};
	auto player = state.getPlayer();
	auto victim = recruit(player, 0, Rank::Sergeant, 50);
	auto mate = recruit(player, 0, Rank::Rookie, 50);
	auto brave = recruit(player, 0, Rank::Rookie, 100);
	auto captain = recruit(player, 1, Rank::Captain, 50);
	auto led = recruit(player, 1, Rank::Rookie, 10);
	auto android = recruit(player, 0, Rank::Rookie, 0);
	auto enemy = recruit(state.getAliens(), 0, Rank::Rookie, 50);
	auto morale = [](const sp<BattleUnit> &u) { return u->agent->modified_stats.morale; };

	victim->applyDamageDirect(state, 10, false, BodyPart::Body, 0);
	TEST_CHECK(morale(victim) == 80, "a wound of 10 out of 50 left morale {0}, want 80",
	           morale(victim));

	victim->agent->modified_stats.health = 0;
	victim->spreadMoraleForLoss(state);
	// Rank 3 + 4 = 7 against 7 + 5 left: 58 before bravery
	const std::vector<std::tuple<UString, sp<BattleUnit>, int>> want = {
	    {"squad mate", mate, 90 - 69}, {"brave squad mate", brave, 90 - 34},
	    {"captain", captain, 90 - 46}, {"led by a captain", led, 90 - 64},
	    {"android", android, 90},      {"enemy", enemy, 90 + 7}};
	for (const auto &[who, unit, left] : want)
	{
		TEST_CHECK(morale(unit) == left, "{0}: morale {1}, want {2}", who, morale(unit), left);
	}
	state.current_battle = nullptr;
	return true;
}

// 0xB8F9B: a side's turn starts by turning the time units it left over into stamina.
static bool test_unspent_time_units_give_stamina_back()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidHumans);
	battle->mode = Battle::Mode::TurnBased;
	auto unit = makeUnit(state, battle, state.getPlayer(), findSoldierType(state));
	auto &agent = *unit->agent;
	struct Case
	{
		int most;
		int left;
		int stamina;
		int want;
	};
	// Stamina is ten times the original's. Out of 40 time units.
	const std::vector<Case> cases = {
	    {1000, 40, 200, 310},  {1000, 20, 200, 250},  {1000, 4, 200, 210},  {1000, 3, 200, 200},
	    {1000, 0, 200, 200},   {1270, 40, 200, 310},  {1280, 40, 200, 420}, {1920, 20, 200, 350},
	    {1000, 40, 950, 1000}, {2550, 40, 1000, 1330}};
	for (const auto &c : cases)
	{
		agent.current_stats.stamina = c.most;
		agent.modified_stats.stamina = c.stamina;
		unit->initialTU = 40;
		agent.modified_stats.time_units = c.left;
		unit->updateTB(state);
		TEST_CHECK(agent.modified_stats.stamina == c.stamina, "the round itself gave {0} stamina",
		           agent.modified_stats.stamina - c.stamina);
		agent.modified_stats.stamina = c.stamina;
		unit->beginTurn(state);
		TEST_CHECK(agent.modified_stats.stamina == c.want,
		           "{0} of {1} stamina and {2} of 40 time units: {3}, want {4}", c.stamina, c.most,
		           c.left, agent.modified_stats.stamina, c.want);
	}
	state.current_battle = nullptr;
	return true;
}

// FUN_000B8C50 runs 400 ticks for every unit when the last side has had its turn. 0x3FE15: a
// medi-kit gives no health back in this mode.
static bool test_turn_based_rounds_run_400_ticks()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidHumans);
	battle->mode = Battle::Mode::TurnBased;
	auto unit = makeUnit(state, battle, state.getPlayer(), findSoldierType(state));
	auto &agent = *unit->agent;
	agent.current_stats.health = agent.modified_stats.health = 100;
	unit->fatalWounds[BodyPart::Body] = 2;
	unit->stunDamage = 20;
	agent.equipment.clear();
	auto carry = [&](const UString &id, int ammo)
	{
		auto item = mksp<AEquipment>();
		item->type = {&state, id};
		item->ammo = ammo;
		agent.equipment.push_back(item);
		return item;
	};
	auto shield = carry("AEQUIPMENTTYPE_PERSONAL_DISRUPTOR_SHIELD", 40);
	auto gun = carry("AEQUIPMENTTYPE_DISRUPTOR_GUN", 5);
	unit->updateDisruptorShield(state, 0);

	battle->endTurn(state);
	TEST_CHECK(agent.modified_stats.health == 100 && unit->stunDamage == 20 && shield->ammo == 40 &&
	               gun->ammo == 5,
	           "something changed before the last side had its turn");
	battle->endTurn(state);
	TEST_CHECK(agent.modified_stats.health == 92, "health {0}, want 100 - 4 x 2",
	           agent.modified_stats.health);
	TEST_CHECK(unit->stunDamage == 9, "stun {0}, want 20 - 11", unit->stunDamage);
	TEST_CHECK(shield->ammo == 51, "shield {0}, want 40 + 11", shield->ammo);
	TEST_CHECK(gun->ammo == 16, "gun {0}, want 5 + 11", gun->ammo);

	const int timeUnits = agent.modified_stats.time_units;
	TEST_REQUIRE(unit->useMedikit(state, BodyPart::Body), "could not use the medi-kit");
	TEST_CHECK(agent.modified_stats.health == 92 && unit->fatalWounds[BodyPart::Body] == 1 &&
	               agent.modified_stats.time_units == timeUnits - timeUnits * 150 / 400,
	           "health {0}, {1} wounds, {2} of {3} time units", agent.modified_stats.health,
	           unit->fatalWounds[BodyPart::Body], agent.modified_stats.time_units, timeUnits);
	state.current_battle = nullptr;
	return true;
}

// 0x5DE8F and FUN_000220AC
static bool test_enzyme_eats_armour_then_items()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidHumans);
	auto enzyme = makeExactDamage(state, "ENZYME", DamageType::EffectType::Enzyme);
	auto step = [&](const sp<BattleUnit> &unit, int ticks)
	{ unit->updateStateAndStats(state, vanillaTicks(ticks)); };

	auto soldier = makeSturdyUnit(state, battle, state.getPlayer(), findSoldierType(state), 1000);
	soldier->agent->equipment.clear();
	auto armour = soldier->agent->addEquipmentByType(
	    state, {&state, "AEQUIPMENTTYPE_MEGAPOL_BODY_ARMOR"}, true);
	TEST_REQUIRE((bool)armour, "no body armour on the soldier");
	armour->armor = 100;
	auto carry = [&](const UString &name, StateRef<Organisation> maker)
	{
		auto type = mksp<AEquipmentType>();
		type->id = "AEQUIPMENTTYPE_TEST_" + name;
		type->equipscreen_size = {1, 2};
		type->manufacturer = maker;
		state.agent_equipment[type->id] = type;
		auto item = mksp<AEquipment>();
		item->type = {&state, type->id};
		item->armor = 1000;
		soldier->agent->equipment.push_back(item);
		return item;
	};
	auto item = carry("HUMAN_ITEM", state.getPlayer());
	auto alienItem = carry("ALIEN_ITEM", state.getAliens());
	soldier->applyDamage(state, 18, enzyme, BodyPart::Body, DamageSource::Blast, {});
	step(soldier, 5);
	TEST_CHECK(armour->armor == 100, "armour {0} before the first step", armour->armor);
	step(soldier, 1);
	TEST_CHECK(armour->armor == 82, "armour {0}, want 100 - 18", armour->armor);
	step(soldier, 30);
	TEST_CHECK(armour->armor == 7 && item->armor == 1000,
	           "armour {0} and item {1}, want 7 and 1000", armour->armor, item->armor);
	// 12 against 7 leaves 5: 2 for each of the item's 2 squares
	step(soldier, 6);
	TEST_CHECK(!soldier->agent->getArmor(BodyPart::Body) && item->armor == 996,
	           "item {0}, want 996 and no armour left", item->armor);
	step(soldier, 6);
	TEST_CHECK(item->armor == 986 && alienItem->armor == 1000,
	           "items {0} and {1}, want 986 and an untouched alien item", item->armor,
	           alienItem->armor);

	auto alien =
	    makeSturdyUnit(state, battle, state.getAliens(), {&state, "AGENTTYPE_ANTHROPOD"}, 1000);
	for (auto &part : alien->remainingNaturalArmour)
	{
		part.second = 50;
	}
	alien->applyDamage(state, 18, enzyme, BodyPart::Body, DamageSource::Blast, {});
	step(alien, 6);
	// The hit itself wears 18 x 3 / 50 = 1 off the body.
	const std::map<BodyPart, int> want = {{BodyPart::Legs, 47},
	                                      {BodyPart::Body, 46},
	                                      {BodyPart::LeftArm, 46},
	                                      {BodyPart::RightArm, 44},
	                                      {BodyPart::Helmet, 41}};
	for (const auto &[part, value] : want)
	{
		TEST_CHECK(alien->getNaturalArmour(part) == value, "part {0}: {1}, want {2}", (int)part,
		           alien->getNaturalArmour(part), value);
	}

	// The shield meets the hit and then the enzyme, 18 points each.
	const std::map<int, std::pair<int, int>> shields = {{50, {14, 0}}, {36, {0, 0}}, {30, {0, 6}}};
	for (const auto &[charge, result] : shields)
	{
		auto unit = makeSturdyUnit(state, battle, state.getPlayer(), findSoldierType(state), 1000);
		unit->agent->equipment.clear();
		auto shield = mksp<AEquipment>();
		shield->type = {&state, "AEQUIPMENTTYPE_PERSONAL_DISRUPTOR_SHIELD"};
		shield->ammo = charge;
		unit->agent->equipment.push_back(shield);
		unit->updateDisruptorShield(state, 0);
		unit->applyDamage(state, 18, enzyme, BodyPart::Body, DamageSource::Blast, {});
		TEST_CHECK(unit->disruptorShieldCurrent == result.first &&
		               unit->enzymeDebuffIntensity == result.second,
		           "shield {0}: {1} left and {2} enzyme, want {3} and {4}", charge,
		           unit->disruptorShieldCurrent, unit->enzymeDebuffIntensity, result.first,
		           result.second);
	}
	state.agent_equipment.erase(item->type.id);
	state.agent_equipment.erase(alienItem->type.id);
	state.current_battle = nullptr;
	return true;
}

// FUN_00063B34
static bool test_hit_location()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidAliens);
	auto partHit = [&](const UString &type, BodyState posture, Vec2<int> facing, float x, float y,
	                   float heightShare)
	{
		auto unit = makeUnit(state, battle, state.getAliens(), {&state, type});
		unit->position = {5.5f, 5.5f, 1.0f};
		unit->facing = facing;
		unit->current_body_state = posture;
		return unit->determineBodyPartHit(
		    state,
		    unit->position + Vec3<float>{x, y, heightShare * unit->getCurrentHeight() / 40.0f});
	};
	const Vec2<int> north{0, -1}, southEast{1, 1};
	const auto standing = BodyState::Standing, kneeling = BodyState::Kneeling,
	           prone = BodyState::Prone;
	const UString human = "AGENTTYPE_X-COM_AGENT_HUMAN", worm = "AGENTTYPE_MULTIWORM";
	struct Case
	{
		UString type;
		BodyState posture;
		Vec2<int> facing;
		float x, y, height;
		BodyPart want;
	};
	const std::vector<Case> cases = {
	    {human, standing, north, 0.0f, -0.2f, 0.45f, BodyPart::Legs},
	    {human, standing, north, 0.0f, -0.2f, 0.55f, BodyPart::Body},
	    {human, standing, north, 0.0f, -0.2f, 0.77f, BodyPart::Body},
	    {human, standing, north, 0.0f, -0.2f, 0.85f, BodyPart::Helmet},
	    {human, standing, north, 0.0f, 0.2f, 0.6f, BodyPart::Body},
	    {human, standing, north, 0.2f, 0.05f, 0.6f, BodyPart::RightArm},
	    {human, standing, north, -0.2f, 0.05f, 0.6f, BodyPart::LeftArm},
	    // Facing south-east, the south-west is on the right.
	    {human, standing, southEast, -0.2f, 0.1f, 0.6f, BodyPart::RightArm},
	    {human, standing, southEast, 0.1f, -0.2f, 0.6f, BodyPart::LeftArm},
	    {human, kneeling, north, 0.0f, -0.2f, 0.37f, BodyPart::Legs},
	    {human, kneeling, north, 0.0f, -0.2f, 0.45f, BodyPart::Body},
	    {human, kneeling, north, 0.0f, -0.2f, 0.78f, BodyPart::Helmet},
	    {human, prone, north, 0.0f, 0.2f, 0.9f, BodyPart::Legs},
	    {human, prone, north, 0.2f, 0.0f, 0.9f, BodyPart::Body},
	    // A Multiworm's front (armour 3) is stored as its legs, its sides and back (8) as body and
	    // arms, and its top (7) as its head.
	    {worm, kneeling, north, 0.0f, -0.2f, 0.6f, BodyPart::Legs},
	    {worm, kneeling, north, 0.2f, 0.0f, 0.6f, BodyPart::Body},
	    {worm, kneeling, north, 0.0f, 0.2f, 0.6f, BodyPart::LeftArm},
	    {worm, kneeling, north, -0.2f, 0.0f, 0.2f, BodyPart::RightArm},
	    {worm, kneeling, north, 0.0f, 0.2f, 1.0f, BodyPart::Helmet},
	    {worm, kneeling, north, 0.0f, 0.2f, 0.0f, BodyPart::Legs}};
	int index = 0;
	for (const auto &c : cases)
	{
		const auto part = partHit(c.type, c.posture, c.facing, c.x, c.y, c.height);
		TEST_REQUIRE(part == c.want, "case {0}: part {1}, want {2}", index, (int)part, (int)c.want);
		index++;
	}
	std::map<BodyPart, int> front;
	for (int i = 0; i < 300; i++)
	{
		front[partHit(human, prone, north, 0.0f, -0.2f, 0.1f)]++;
	}
	TEST_REQUIRE(front.size() == 3 && front[BodyPart::Helmet] > 60 &&
	                 front[BodyPart::LeftArm] > 60 && front[BodyPart::RightArm] > 60,
	             "a prone unit hit from the front should share hits between head and arms");
	state.current_battle = nullptr;
	return true;
}

// 0x7E2CD..0x7E376 and 0x7BF65
static bool test_blasts()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidAliens);
	const StateRef<AgentType> human{&state, "AGENTTYPE_X-COM_AGENT_HUMAN"};
	auto damage = makeExactDamage(state, "BLAST", DamageType::EffectType::None);
	StateRef<DamageType> stun{&state, "DAMAGETYPE_STUN"};
	const int stunModifier = stun->modifiers.at(human->damage_modifier);
	const auto stunBlockType = stun->blockType;
	stun->blockType = DamageType::BlockType::Gas; // no hit sound
	for (int i = 0; i < 20; i++)
	{
		auto unit = makeSturdyUnit(state, battle, state.getAliens(), human, 1000);
		unit->applyBlast(state, 80, damage, {});
		TEST_REQUIRE(unit->agent->modified_stats.health == 920 &&
		                 unit->stunDamage == 10 * stunModifier / 100,
		             "a blast of 80 left {0} of 1000 health and {1} stun",
		             unit->agent->modified_stats.health, unit->stunDamage);
	}
	auto weak = makeSturdyUnit(state, battle, state.getAliens(), human, 1000);
	weak->applyBlast(state, 8, damage, {});
	TEST_REQUIRE(weak->stunDamage == 0, "a blast of 8 stunned");
	stun->blockType = stunBlockType;

	auto parts = [&](const UString &type, const DamageType &damageType)
	{
		auto unit = makeUnit(state, battle, state.getAliens(), {&state, type});
		std::map<BodyPart, int> hits;
		for (int i = 0; i < 600; i++)
		{
			hits[unit->pickBlastBodyPart(state, damageType)]++;
		}
		return hits;
	};
	auto hits = parts(human.id, *damage);
	TEST_REQUIRE(hits.size() == 5 && hits[BodyPart::Legs] < 170, "human blast parts");
	hits = parts("AGENTTYPE_QUEENSPAWN", *damage);
	TEST_REQUIRE(hits.size() == 5 && hits[BodyPart::Legs] > 160,
	             "a creature's front and underside should take a third of blasts, got {0}",
	             hits[BodyPart::Legs]);
	const auto &smoke = *state.damage_types.at("DAMAGETYPE_SMOKE");
	hits = parts(human.id, smoke);
	TEST_REQUIRE(hits[BodyPart::Helmet] == 600, "people should breathe smoke");
	hits = parts("AGENTTYPE_ANTHROPOD", smoke);
	TEST_REQUIRE(hits.size() == 5, "smoke should reach any part of an Anthropod");
	state.current_battle = nullptr;
	return true;
}

// A real UFO recovery against one alien, with the map and everything else a save holds
static sp<BattleUnit> startUfoBattle(GameState &state, StateRef<AgentType> alien)
{
	const auto craft = std::find_if(state.vehicle_types.begin(), state.vehicle_types.end(),
	                                [](const auto &t) { return (bool)t.second->battle_map; });
	if (craft == state.vehicle_types.end())
	{
		return nullptr;
	}
	auto ufo = mksp<Vehicle>();
	const auto id = Vehicle::generateObjectID(state);
	ufo->type = {&state, craft->first};
	ufo->owner = state.getAliens();
	state.vehicles[id] = ufo;
	const std::map<StateRef<AgentType>, int> aliens = {{alien, 1}};
	std::list<StateRef<Agent>> noAgents;
	// Earlier tests left stand-in map parts behind, and loadTilesets skips any non-empty set.
	state.battleMapTiles.clear();
	Battle::beginBattle(state, false, state.getAliens(), noAgents, &aliens, {},
	                    StateRef<Vehicle>{&state, id});
	if (!state.current_battle)
	{
		return nullptr;
	}
	Battle::enterBattle(state);
	return state.current_battle->units.begin()->second;
}

// Saves carry their own agent types, and those made before hitLayout had head and legs swapped
static bool test_older_saves_get_the_right_parts()
{
	auto &state = *g_state;
	const auto path = fs::temp_directory_path() / format("openapoc-old-layout-{0}", getpid());
	auto alien = startUfoBattle(state, {&state, "AGENTTYPE_MEGASPAWN"});
	TEST_REQUIRE((bool)alien, "no battle to save");
	// An old build kept wear to the head under the legs' key
	alien->remainingNaturalArmour = {{BodyPart::Legs, 5}};
	std::map<UString, std::pair<HitLayout, std::map<BodyPart, int>>> want;
	for (auto &[id, type] : state.agent_types)
	{
		want[id] = {type->hitLayout, type->armor};
		if (type->hitLayout != HitLayout::Person)
		{
			type->hitLayout = HitLayout::Person;
			std::swap(type->armor[BodyPart::Helmet], type->armor[BodyPart::Legs]);
		}
	}
	const bool saved = state.saveGame(path.string(), true);
	for (auto &[id, type] : state.agent_types)
	{
		std::tie(type->hitLayout, type->armor) = want[id];
	}
	const auto alienId = alien->id;
	state.current_battle = nullptr;
	TEST_REQUIRE(saved, "could not write the old save");

	// Repairing twice must not swap the parts back
	for (int pass = 0; pass < 2; pass++)
	{
		auto loaded = mksp<GameState>();
		TEST_REQUIRE(loaded->loadGame(path.string()), "could not load the old save");
		loaded->initState();
		const std::map<BodyPart, int> worn = {{BodyPart::Helmet, 5}};
		const bool moved =
		    loaded->current_battle->units.at(alienId)->remainingNaturalArmour == worn;
		const bool savedAgain = loaded->saveGame(path.string(), true);
		loaded->current_battle = nullptr;
		TEST_CHECK(moved, "pass {0}: wear is on the wrong part", pass);
		TEST_REQUIRE(savedAgain, "could not save again");
		for (auto &[id, type] : loaded->agent_types)
		{
			TEST_CHECK(type->hitLayout == want[id].first, "pass {0}: {1} has layout {2}, want {3}",
			           pass, id, (int)type->hitLayout, (int)want[id].first);
			TEST_CHECK(type->armor == want[id].second, "pass {0}: {1} has head {2} legs {3}", pass,
			           id, type->armor[BodyPart::Helmet], type->armor[BodyPart::Legs]);
		}
	}
	fs::remove(path);
	return true;
}

namespace
{

// TACP 0x24110: 500 health and 35 armour everywhere, scaled like any other unit, holding a Megapol
// Plasma Gun with two pods or a Disruptor Gun.
bool checkTurret(GameState &state, const UString &typeId, const UString &gunId, int spares)
{
	auto turret = state.agent_generator.createAgent(state, state.getPlayer(), {&state, typeId});
	turret->applyBattleDifficulty(4);
	TEST_CHECK(turret->current_stats.health == 580, "{0} health {1}, want 580", typeId,
	           turret->current_stats.health);
	for (auto part :
	     {BodyPart::Helmet, BodyPart::Body, BodyPart::LeftArm, BodyPart::RightArm, BodyPart::Legs})
	{
		TEST_CHECK(turret->getNaturalArmour(part) == 57, "{0} armour {1} on part {2}, want 57",
		           typeId, turret->getNaturalArmour(part), (int)part);
	}
	auto gun = turret->getFirstItemInSlot(EquipmentSlotType::RightHand);
	TEST_REQUIRE(gun && gun->type.id == gunId, "{0} holds {1}, want {2}", typeId,
	             gun ? gun->type.id : UString("nothing"), gunId);
	const int load = gun->getPayloadType()->max_ammo;
	TEST_CHECK(gun->canFire(state), "{0} cannot fire its gun", typeId);
	TEST_CHECK(load > 0 && gun->ammo == load, "{0} starts with {1} shots of {2}", typeId, gun->ammo,
	           load);
	for (int spare = 0; spare < spares; spare++)
	{
		gun->ammo = 0;
		gun->loadAmmo(state);
		TEST_CHECK(gun->ammo == load, "{0} could not load spare {1}", typeId, spare + 1);
	}
	TEST_CHECK(turret->equipment.size() == 1, "{0} still carries {1} items", typeId,
	           turret->equipment.size());
	return true;
}

bool checkTurrets(GameState &state)
{
	return checkTurret(state, "AGENTTYPE_X-COM_BASE_TURRET_LASER",
	                   "AEQUIPMENTTYPE_MEGAPOL_PLASMA_GUN", 1) &&
	       checkTurret(state, "AGENTTYPE_X-COM_BASE_TURRET_DISRUPTOR",
	                   "AEQUIPMENTTYPE_DISRUPTOR_GUN", 0);
}

} // namespace

static bool test_base_turrets_carry_real_guns() { return checkTurrets(*g_state); }

static bool test_older_saves_get_real_turrets()
{
	auto &state = *g_state;
	const auto path = fs::temp_directory_path() / format("openapoc-old-turret-{0}", getpid());
	std::map<UString, std::tuple<StateRef<AEquipmentType>, StateRef<AgentEquipmentLayout>,
	                             std::map<BodyPart, int>>>
	    current;
	for (const UString name : {"X-COM_BASE_TURRET_LASER", "X-COM_BASE_TURRET_DISRUPTOR"})
	{
		auto &type = *state.agent_types.at("AGENTTYPE_" + name);
		current[type.id] = {type.built_in_weapon_right, type.equipment_layout, type.armor};
		auto gun = mksp<AEquipmentType>();
		gun->id = "AEQUIPMENTTYPE_" + name;
		gun->type = AEquipmentType::Type::Weapon;
		state.agent_equipment[gun->id] = gun;
		type.built_in_weapon_right = {&state, gun->id};
		type.equipment_layout = {&state, "AGENTEQUIPMENTLAYOUT_BUILTIN"};
		for (auto &part : type.armor)
		{
			part.second = 0;
		}
	}
	const bool saved = state.saveGame(path.string(), true);
	for (auto &[id, original] : current)
	{
		auto &type = *state.agent_types.at(id);
		state.agent_equipment.erase(type.built_in_weapon_right.id);
		std::tie(type.built_in_weapon_right, type.equipment_layout, type.armor) = original;
	}
	TEST_REQUIRE(saved, "could not write the old save");
	auto loaded = mksp<GameState>();
	TEST_REQUIRE(loaded->loadGame(path.string()), "could not load the old save");
	fs::remove(path);
	loaded->initState();
	return checkTurrets(*loaded);
}

// Reinforcements roll their equipment on arrival. Drawing a held item whose images are not
// loaded crashed alien building raids, so every item has to be ready before any arrive.
static bool test_reinforcement_items_can_be_drawn()
{
	auto &state = *g_state;
	TEST_REQUIRE(!state.getAliens()->guard_types_reinforcements.empty(),
	             "aliens have no reinforcement types");
	auto battle = makeBattle(state, Battle::MissionType::RaidAliens);
	battle->battle_map = {&state, "BATTLEMAP_40spawn"};
	battle->size = {20, 20, 2};
	battle->initBattle(state, true);
	int drawable = 0;
	for (auto &e : state.agent_equipment)
	{
		for (auto &pack : {e.second->held_image_pack, e.second->body_image_pack})
		{
			if (!pack.id.empty())
			{
				TEST_REQUIRE(state.battle_unit_image_packs.count(pack.id), "{0} needs {1}", e.first,
				             pack.id);
				drawable++;
			}
		}
	}
	TEST_REQUIRE(drawable > 0, "no item has battle images");
	// The rolled items include pods that hatch a brainsucker during the battle.
	const StateRef<AgentType> brainsucker = {&state, "AGENTTYPE_BRAINSUCKER"};
	TEST_REQUIRE(state.battle_unit_image_packs.count(brainsucker->shadow_pack.id),
	             "a hatched brainsucker needs {0}", brainsucker->shadow_pack.id);
	for (auto &appearance : brainsucker->image_packs)
	{
		for (auto &part : appearance)
		{
			TEST_REQUIRE(state.battle_unit_image_packs.count(part.second.id),
			             "a hatched brainsucker needs {0}", part.second.id);
		}
	}
	for (auto &pack : brainsucker->animation_packs)
	{
		TEST_REQUIRE(state.battle_unit_animation_packs.count(pack.id),
		             "a hatched brainsucker needs {0}", pack.id);
	}
	state.current_battle = nullptr;
	return true;
}

// An AI decision keeps the grenade it was made for. Acting on it again after the throw crashed.
static bool test_ai_does_not_reuse_a_thrown_grenade()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidAliens);
	auto alien = makeUnit(state, battle, state.getAliens(), {&state, "AGENTTYPE_ANTHROPOD"});
	AIAction action;
	action.type = AIAction::Type::AttackGrenade;
	action.item = mksp<AEquipment>();
	const auto held = alien->agent->equipment.size();
	alien->executeAIAction(state, action);
	TEST_REQUIRE(alien->missions.empty() && alien->agent->equipment.size() == held,
	             "alien acted on a grenade it no longer holds");
	state.current_battle = nullptr;
	return true;
}

// TACP 0x64698, in hundredths: the unit's own miss (45 here) x0.8 when still, x1.25 on foot, x0.6
// prone; half the weapon's (20); health lost as a share of the best; 150 for each wound in the arm;
// 200 when berserk; 1000 with a brainsucker on the head. The root of their squares comes off 100.
static bool test_what_spoils_a_shot()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidHumans);
	auto gun = mksp<AEquipmentType>();
	gun->id = "AEQUIPMENTTYPE_TEST_GUN";
	gun->type = AEquipmentType::Type::Weapon;
	gun->accuracy = 80;
	state.agent_equipment[gun->id] = gun;
	auto unit = makeSturdyUnit(state, battle, state.getPlayer(), findSoldierType(state), 80);
	unit->agent->unit = {&state, unit->id};
	unit->agent->modified_stats.accuracy = 55;
	auto weapon = mksp<AEquipment>();
	weapon->type = {&state, gun->id};
	weapon->ownerAgent = unit->agent;
	weapon->equippedSlotType = EquipmentSlotType::RightHand;
	auto check = [&](const UString &name, BodyState body, MovementState movement, int want)
	{
		const int got = weapon->getAccuracy(body, movement, WeaponAimingMode::Snap);
		TEST_CHECK(got == want, "{0}: accuracy {1}, want {2}", name, got, want);
	};
	const auto standing = BodyState::Standing;
	const auto still = MovementState::None;
	check("still", standing, still, 62);
	check("walking", standing, MovementState::Normal, 42);
	check("running", standing, MovementState::Running, 42);
	check("crawling", BodyState::Prone, MovementState::Normal, 71);
	unit->agent->modified_stats.health = 20;
	check("hurt", standing, still, 16);
	unit->agent->modified_stats.health = 80;
	unit->fatalWounds[BodyPart::RightArm] = 1;
	check("arm wound", standing, still, -54);
	unit->fatalWounds[BodyPart::RightArm] = 0;
	unit->moraleState = MoraleState::Berserk;
	check("berserk", standing, still, -103);
	unit->moraleState = MoraleState::Normal;
	auto sucker = makeUnit(state, battle, state.getAliens(), {&state, "AGENTTYPE_BRAINSUCKER"});
	unit->brainSucker = {&state, sucker->id};
	check("brainsucker", standing, still, -900);

	// 0x8100C: throws have twice the unit's own miss, a tenth more from the left hand, no weapon
	// part, and suffer both arms' wounds from the pack
	unit->brainSucker.clear();
	auto checkThrow = [&](const UString &name, EquipmentSlotType slot, int want)
	{
		weapon->equippedSlotType = slot;
		const int got =
		    weapon->getAccuracy(BodyState::Throwing, still, WeaponAimingMode::Aimed, true);
		TEST_CHECK(got == want, "throw from {0}: accuracy {1}, want {2}", name, got, want);
	};
	checkThrow("the right hand", EquipmentSlotType::RightHand, 28);
	checkThrow("the left hand", EquipmentSlotType::LeftHand, 20);
	unit->fatalWounds[BodyPart::LeftArm] = 1;
	checkThrow("the right hand, left arm wounded", EquipmentSlotType::RightHand, 28);
	checkThrow("the left hand, left arm wounded", EquipmentSlotType::LeftHand, -69);
	checkThrow("the pack, left arm wounded", EquipmentSlotType::General, -66);
	state.agent_equipment.erase(gun->id);
	state.current_battle = nullptr;
	return true;
}

// TACP 0x76EC8: a cloaking field works in either hand, whatever the unit does. 0x64960: it adds
// 2000 / (2 x tiles + 3) to the spread of shots at the unit, 87 thousandths at 10 tiles.
static bool test_cloaking_field()
{
	auto &state = *g_state;
	auto battle = makeBattle(state, Battle::MissionType::RaidHumans);
	const StateRef<AEquipmentType> field = {&state, "AEQUIPMENTTYPE_PERSONAL_CLOAKING_FIELD"};
	for (auto slot :
	     {EquipmentSlotType::LeftHand, EquipmentSlotType::RightHand, EquipmentSlotType::General})
	{
		auto unit = makeSturdyUnit(state, battle, state.getAliens(), findSoldierType(state), 80);
		unit->agent->equipment.clear();
		unit->updateCloak(state);
		TEST_REQUIRE(!unit->isCloaked(), "cloaked by nothing");
		TEST_REQUIRE((bool)unit->agent->addEquipmentByType(state, field, slot, false),
		             "no room for the field");
		unit->updateCloak(state);
		TEST_REQUIRE(unit->isCloaked() == (slot != EquipmentSlotType::General),
		             "slot {0}: cloaked is {1}", (int)slot, unit->isCloaked());
	}
	const auto from = Vec3<float>{5.5f, 5.5f, 1.5f} * VELOCITY_SCALE_BATTLE;
	const auto aim = Vec3<float>{15.5f, 5.5f, 1.5f} * VELOCITY_SCALE_BATTLE;
	const int shots = 4000;
	double sum = 0;
	for (int i = 0; i < shots; i++)
	{
		auto target = aim;
		Battle::accuracyAlgorithmBattle(state, from, target, 100, true);
		const double aside = (target.y - aim.y) / VELOCITY_SCALE_BATTLE.y;
		sum += aside * aside;
	}
	const double spread = std::sqrt(sum / shots);
	TEST_CHECK(spread > 0.82 && spread < 0.92, "shots stray {0} tiles, want 0.87", spread);
	state.current_battle = nullptr;
	return true;
}

// TACP 0x64A84: a shot strays by its length times its spread, level and upright, and upright counts
// a third. Steps are 24 to a tile and 40 to a level.
static bool test_shots_stray_both_ways()
{
	auto &state = *g_state;
	struct Case
	{
		Vec3<float> line, stray;
	};
	const std::vector<Case> cases = {{{10, 0, 0}, {0, 1.0f, 0.2f}}, {{0, 0, 3}, {0.5f, 0.5f, 0}}};
	for (const auto &c : cases)
	{
		const auto from = Vec3<float>{20, 20, 5} * VELOCITY_SCALE_BATTLE;
		const auto aim = from + c.line * VELOCITY_SCALE_BATTLE;
		const int shots = 4000;
		Vec3<float> sum = {0, 0, 0};
		for (int i = 0; i < shots; i++)
		{
			auto target = aim;
			Battle::accuracyAlgorithmBattle(state, from, target, 0, false);
			const auto miss = (target - aim) / VELOCITY_SCALE_BATTLE;
			sum += miss * miss;
		}
		const auto stray = glm::sqrt(sum / (float)shots);
		TEST_CHECK(glm::length(stray - c.stray) < 0.06f, "shot along {0} strays {1}, want {2}",
		           c.line, stray, c.stray);
	}
	return true;
}

// TACP 0x9BF90: a squad that is all but beaten makes for an exit, though never in a raid on the
// aliens' own buildings. 0x224AC: a unit under psionic control does not leave.
static bool test_beaten_squads_withdraw()
{
	auto &state = *g_state;
	for (const auto type : {Battle::MissionType::UfoRecovery, Battle::MissionType::RaidAliens})
	{
		auto alien = startUfoBattle(state, {&state, "AGENTTYPE_ANTHROPOD"});
		TEST_REQUIRE((bool)alien, "no battle");
		auto &battle = *state.current_battle;
		battle.mode = Battle::Mode::RealTime;
		battle.mission_type = type;
		TEST_REQUIRE(!battle.exits.empty(), "no exits");
		auto soldier =
		    battle.spawnUnit(state, state.getPlayer(), {&state, "AGENTTYPE_X-COM_AGENT_HUMAN"},
		                     *battle.exits.rbegin(), {1, 0}, BodyState::Standing);
		TEST_REQUIRE((bool)soldier, "no soldier");
		alien->agent->current_stats.health = 200;
		alien->agent->modified_stats.health = 1;
		alien->agent->modified_stats.morale = 100;
		bool ordered = false;
		// Two minutes: an order comes after 19 seconds on average
		for (int i = 0; i < 120 * 4 && !ordered; i++)
		{
			for (auto &unit : {alien, soldier})
			{
				unit->agent->equipment.clear();
				unit->fatalWounds.clear();
			}
			state.update(TICKS_PER_SECOND / 4);
			TEST_REQUIRE(state.current_battle && alien->isConscious(), "battle over");
			ordered = alien->isWithdrawing();
		}
		TEST_CHECK(ordered == (type == Battle::MissionType::UfoRecovery),
		           "mission type {0}: withdrawal ordered {1}", (int)type, ordered);
		state.current_battle = nullptr;
	}

	struct Case
	{
		bool turnBased, controlled;
	};
	for (const auto &[turnBased, controlled] :
	     std::vector<Case>{{false, false}, {false, true}, {true, false}})
	{
		auto alien = startUfoBattle(state, {&state, "AGENTTYPE_ANTHROPOD"});
		TEST_REQUIRE((bool)alien, "no battle");
		auto &battle = *state.current_battle;
		battle.mode = turnBased ? Battle::Mode::TurnBased : Battle::Mode::RealTime;
		battle.currentActiveOrganisation = state.getAliens();
		auto soldier =
		    battle.spawnUnit(state, state.getPlayer(), {&state, "AGENTTYPE_X-COM_AGENT_HUMAN"},
		                     *battle.exits.rbegin(), {1, 0}, BodyState::Standing);
		TEST_REQUIRE((bool)soldier, "no soldier");
		alien->agent->equipment.clear();
		soldier->agent->equipment.clear();
		// The battle began without a soldier, so it was about to end
		battle.missionEndTimer = 0;
		if (controlled)
		{
			alien->psiAttackers["BATTLEUNIT_NOBODY"] = PsiStatus::Control;
		}
		const auto movement =
		    UnitAIHelper::getRetreatMovement(state, {StateRef<BattleUnit>(&state, alien->id)});
		TEST_REQUIRE((bool)movement, "no way out");
		alien->executeAIMovement(state, *movement);
		TEST_REQUIRE(alien->isWithdrawing(), "order refused");
		int turns = 0;
		// A turn based battle counts updates, not ticks, to see that a side has finished
		const int step = turnBased ? 4 : TICKS_PER_SECOND / 4;
		for (int i = 0;
		     i < 180 * (int)TICKS_PER_SECOND / step && alien->isWithdrawing() && !alien->retreated;
		     i++)
		{
			state.update(step);
			if (turnBased && battle.currentActiveOrganisation == state.getPlayer())
			{
				battle.endTurn(state);
				turns++;
			}
		}
		TEST_CHECK(!turnBased || turns > 1, "left within {0} turns", turns);
		TEST_CHECK(alien->retreated == !controlled,
		           "turn based {0}, controlled {1}, turns {2}: left {3}, at {4}, exit {5}",
		           turnBased, controlled, turns, alien->retreated, alien->position,
		           movement->targetLocation);
		alien->psiAttackers.clear();
		state.current_battle = nullptr;
	}
	return true;
}

// Attack table at 0x1C6F20 (Probe, Control, Stun, Panic: 8 32 16 10 to begin, 3 4 5 3 to go on).
// Real time 0x8879C: a check every 19 ticks, the first at once, takes 8. Turn based 0x89B8C: a
// tenth of the time units, then steps from 17 to 400 by 18 that take 4. 0xB8D85 adds 21 checks in a
// round.
static bool test_psionic_attacks()
{
	auto &state = *g_state;
	auto target = startUfoBattle(state, {&state, "AGENTTYPE_ANTHROPOD"});
	TEST_REQUIRE((bool)target, "no battle");
	auto &battle = *state.current_battle;
	auto attacker =
	    battle.spawnUnit(state, state.getPlayer(), {&state, "AGENTTYPE_X-COM_AGENT_HUMAN"},
	                     target->position, {1, 0}, BodyState::Standing);
	TEST_REQUIRE((bool)attacker, "no soldier");
	const StateRef<BattleUnit> victim = {&state, target->id};
	const StateRef<AEquipmentType> bender = {&state, "AEQUIPMENTTYPE_MIND_BENDER"};
	attacker->agent->equipment.clear();
	TEST_REQUIRE((bool)attacker->agent->addEquipmentByType(state, bender,
	                                                       EquipmentSlotType::RightHand, true),
	             "no mind bender in hand");
	auto &energy = attacker->agent->modified_stats.psi_energy;
	auto &morale = target->agent->modified_stats.morale;
	auto reset = [&](bool turnBased)
	{
		attacker->stopAttackPsi(state);
		battle.mode = turnBased ? Battle::Mode::TurnBased : Battle::Mode::RealTime;
		battle.participants = {state.getPlayer(), state.getAliens()};
		battle.currentActiveOrganisation = state.getPlayer();
		attacker->agent->current_stats.psi_energy = energy = 100;
		attacker->agent->modified_stats.psi_attack = 100;
		attacker->restoreTU();
		target->agent->modified_stats.psi_defence = 0;
		target->agent->current_stats.health = target->agent->modified_stats.health = 200;
		target->stunDamage = 0;
		morale = 100;
		attacker->visibleUnits = {victim};
	};
	auto now = [&](int wantEnergy, int wantStun, int wantMorale, const char *when)
	{
		TEST_CHECK(energy == wantEnergy && target->stunDamage == wantStun && morale == wantMorale,
		           "{0}: energy {1}, stun {2}, morale {3}; want {4}, {5}, {6}", when, energy,
		           target->stunDamage, morale, wantEnergy, wantStun, wantMorale);
		return true;
	};

	reset(false);
	TEST_REQUIRE(attacker->startAttackPsi(state, victim, PsiStatus::Stun, bender), "missed");
	now(79, 8, 100, "stun begins");
	attacker->updatePsi(state, vanillaTicks(19) - 1);
	now(79, 8, 100, "stun, too early");
	attacker->updatePsi(state, 1);
	now(74, 16, 100, "stun goes on");

	reset(false);
	TEST_REQUIRE(attacker->startAttackPsi(state, victim, PsiStatus::Panic, bender), "missed");
	now(87, 0, 92, "panic begins");
	morale = 7;
	attacker->updatePsi(state, vanillaTicks(19));
	now(87, 0, 7, "panic with little morale left");

	reset(false);
	TEST_REQUIRE(attacker->startAttackPsi(state, victim, PsiStatus::Control, bender), "missed");
	TEST_CHECK(target->owner == state.getPlayer(), "not controlled");
	attacker->updatePsi(state, vanillaTicks(19) * 16);
	TEST_CHECK(energy == 0 && target->owner == state.getPlayer(), "energy {0}, owner {1}", energy,
	           target->owner.id);
	attacker->updatePsi(state, vanillaTicks(19));
	TEST_CHECK(target->owner == state.getAliens() && attacker->psiStatus == PsiStatus::NotEngaged,
	           "controlled without energy");

	// A failure costs as much, and ends the attack before it
	reset(false);
	TEST_REQUIRE(attacker->startAttackPsi(state, victim, PsiStatus::Probe, bender), "missed");
	target->agent->modified_stats.psi_defence = 100;
	TEST_CHECK(!attacker->startAttackPsi(state, victim, PsiStatus::Panic, bender) &&
	               attacker->psiStatus == PsiStatus::NotEngaged && energy == 79,
	           "against defence 100: energy {0}", energy);
	attacker->visibleUnits.clear();
	target->agent->modified_stats.psi_defence = 0;
	TEST_CHECK(attacker->getPsiChanceForEquipment(victim, PsiStatus::Panic, bender) == 0,
	           "attacked a unit it does not see");

	reset(true);
	const int timeUnits = attacker->agent->modified_stats.time_units;
	TEST_REQUIRE(attacker->startAttackPsi(state, victim, PsiStatus::Stun, bender), "missed");
	now(4, 64, 100, "turn based stun");
	TEST_CHECK(attacker->agent->modified_stats.time_units == timeUnits - timeUnits / 10 &&
	               attacker->psiStatus == PsiStatus::NotEngaged,
	           "{0} of {1} time units left", attacker->agent->modified_stats.time_units, timeUnits);

	reset(true);
	TEST_REQUIRE(attacker->startAttackPsi(state, victim, PsiStatus::Panic, bender), "missed");
	now(24, 0, 12, "turn based panic");

	for (const auto &[left, spent] : std::map<int, int>{{100, 323}, {32, 17}})
	{
		reset(true);
		energy = left;
		TEST_REQUIRE(attacker->startAttackPsi(state, victim, PsiStatus::Control, bender), "missed");
		TEST_CHECK(target->agent->modified_stats.time_units == target->initialTU * spent / 400,
		           "energy {0} gave {1} of {2} time units", left,
		           target->agent->modified_stats.time_units, target->initialTU);
		battle.endTurn(state);
		TEST_CHECK(target->owner == state.getPlayer(), "control ended before the round did");
		battle.endTurn(state);
		TEST_CHECK(target->owner == state.getAliens(), "control outlived the round");
	}
	state.current_battle = nullptr;
	return true;
}

// 0x88F50, 0x66598
static bool test_psionic_defence()
{
	auto &state = *g_state;
	const auto chance = BattleUnit::getPsiAttackChance;
	TEST_CHECK(chance(50, 100, PsiStatus::Panic, true) == 0, "defence 100 is not immune");
	TEST_CHECK(chance(50, 60, PsiStatus::Panic, true) == 57, "chance {0}, want 57",
	           chance(50, 60, PsiStatus::Panic, true));
	TEST_CHECK(chance(0, 60, PsiStatus::Probe, true) == 20, "a probe has {0}%, want 20",
	           chance(0, 60, PsiStatus::Probe, true));
	auto battle = makeBattle(state, Battle::MissionType::RaidHumans);
	auto unit = makeUnit(state, battle, state.getPlayer(), findSoldierType(state));
	unit->agent->current_stats.psi_defence = unit->agent->modified_stats.psi_defence = 40;
	unit->agent->equipment.clear();
	auto shield = unit->agent->addEquipmentByType(state, {&state, "AEQUIPMENTTYPE_MIND_SHIELD"},
	                                              EquipmentSlotType::RightHand, true);
	TEST_REQUIRE((bool)shield, "no mind shield in hand");
	unit->updateRegen(state, TICKS_PER_SECOND);
	TEST_CHECK(unit->getEffectivePsiDefence() == 70, "defence {0} behind the shield, want 70",
	           unit->getEffectivePsiDefence());
	unit->agent->removeEquipment(state, shield);
	unit->updateRegen(state, 10 * TICKS_PER_SECOND);
	TEST_CHECK(unit->getEffectivePsiDefence() == 60, "defence {0} ten seconds later, want 60",
	           unit->getEffectivePsiDefence());
	state.current_battle = nullptr;
	return true;
}

int main(int argc, char **argv)
{
	config().addPositionalArgument("common", "Common gamestate to load");
	config().addPositionalArgument("gamestate", "Gamestate to load");
	if (config().parseOptions(argc, argv))
	{
		return EXIT_FAILURE;
	}
	applyDeterministicTestConfig();

	const auto common = config().getString("common");
	const auto gamestate = config().getString("gamestate");
	if (common.empty() || gamestate.empty())
	{
		LogError("Must provide common and gamestate paths");
		return EXIT_FAILURE;
	}

	Framework fw("OpenApoc", false);
	g_state = mksp<GameState>();
	if (!loadStartedGameState(*g_state, common, gamestate))
	{
		return EXIT_FAILURE;
	}

	const int rc = runTestSuite({
	    {"armour_wears_on_hits_it_stops", test_armour_wears_on_hits_it_stops},
	    {"natural_armour_wears", test_natural_armour_wears},
	    {"alien_raid_waits_for_objectives", test_alien_raid_waits_for_objectives},
	    {"gate_victory_requires_last_generator", test_gate_victory_requires_last_generator},
	    {"spawn_objectives_can_recover", test_spawn_objectives_can_recover},
	    {"stunned_objective_unit_is_neutralised", test_stunned_objective_unit_is_neutralised},
	    {"battle_experience", test_battle_experience},
	    {"only_a_won_recovery_unlocks", test_only_a_won_recovery_unlocks},
	    {"only_the_craft_sent_salvages_a_ufo", test_only_the_craft_sent_salvages_a_ufo},
	    {"building_battle_aliens_do_not_return", test_building_battle_aliens_do_not_return},
	    {"battle_units_scale_with_difficulty", test_battle_units_scale_with_difficulty},
	    {"natural_armour_is_on_the_right_part", test_natural_armour_is_on_the_right_part},
	    {"limb_hits_are_capped", test_limb_hits_are_capped},
	    {"wearer_modifier_applies_behind_worn_armour",
	     test_wearer_modifier_applies_behind_worn_armour},
	    {"shields_add_up_and_break", test_shields_add_up_and_break},
	    {"a_part_is_wounded_once_by_the_whole_hit", test_a_part_is_wounded_once_by_the_whole_hit},
	    {"weight_and_leg_wounds_slow_units", test_weight_and_leg_wounds_slow_units},
	    {"wounds_bleed_while_a_medikit_closes_them", test_wounds_bleed_while_a_medikit_closes_them},
	    {"low_morale_brings_panic_and_recovery", test_low_morale_brings_panic_and_recovery},
	    {"wounds_and_deaths_move_morale", test_wounds_and_deaths_move_morale},
	    {"unspent_time_units_give_stamina_back", test_unspent_time_units_give_stamina_back},
	    {"turn_based_rounds_run_400_ticks", test_turn_based_rounds_run_400_ticks},
	    {"enzyme_eats_armour_then_items", test_enzyme_eats_armour_then_items},
	    {"hit_location", test_hit_location},
	    {"blasts", test_blasts},
	    {"older_saves_get_the_right_parts", test_older_saves_get_the_right_parts},
	    {"base_turrets_carry_real_guns", test_base_turrets_carry_real_guns},
	    {"older_saves_get_real_turrets", test_older_saves_get_real_turrets},
	    {"reinforcement_items_can_be_drawn", test_reinforcement_items_can_be_drawn},
	    {"ai_does_not_reuse_a_thrown_grenade", test_ai_does_not_reuse_a_thrown_grenade},
	    {"what_spoils_a_shot", test_what_spoils_a_shot},
	    {"cloaking_field", test_cloaking_field},
	    {"shots_stray_both_ways", test_shots_stray_both_ways},
	    {"beaten_squads_withdraw", test_beaten_squads_withdraw},
	    {"psionic_attacks", test_psionic_attacks},
	    {"psionic_defence", test_psionic_defence},
	});
	// The synthetic battles carry no mission location; ~GameState() would exit them.
	g_state->current_battle = nullptr;
	g_state.reset();
	return rc;
}
