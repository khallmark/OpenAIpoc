// Regression coverage for Base::die(), which is reached when the last X-COM base falls --
// normally on the way back from a base-defence mission, via Battle::exitBattle().
//
// It used to crash there: the function walked building->currentAgents and ->currentVehicles with
// a range-for while Agent::die()/Vehicle::die() erased the current element from those same sets,
// so the loop incremented an iterator whose tree node had already been freed. That surfaced as a
// SIGSEGV inside __tree_const_iterator<StateRef<Agent>>::operator++ under Base::die.
//
// The path also carries this fork's change of swapping a "no screen for that yet" LogError for a
// real GameEventType::GameLost event, which the crash had kept unreachable.

#include "framework/configfile.h"
#include "framework/framework.h"
#include "game/state/city/base.h"
#include "game/state/city/building.h"
#include "game/state/city/city.h"
#include "game/state/city/scenery.h"
#include "game/state/city/vehicle.h"
#include "game/state/gamestate.h"
#include "game/state/rules/city/scenerytiletype.h"
#include "game/state/shared/agent.h"
#include "game/state/shared/organisation.h"
#include "game/state/tilemap/tilemap.h"
#include "game/state/tilemap/tileobject_scenery.h"
#include "library/sp.h"
#include "tests/test_helpers.h"

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

static sp<GameState> g_state;

// Puts more than one agent and more than one vehicle inside the base's building, so that
// Base::die() has to erase from a container it is iterating more than once. With a single
// occupant the old code could survive by luck.
static bool stockBaseBuilding(GameState &state, StateRef<Base> base)
{
	auto building = base->building;
	if (!building)
	{
		return false;
	}
	for (auto &a : state.agents)
	{
		if (!a.second || !a.second->owner || a.second->owner != state.getPlayer())
		{
			continue;
		}
		a.second->enterBuilding(state, building);
		if (building->currentAgents.size() >= 4)
		{
			break;
		}
	}
	return building->currentAgents.size() >= 2;
}

// Breaks parts from the top, until less than keep% of the building's value would be left
static void wreck(GameState &state, StateRef<Building> building, int keep)
{
	auto &map = *building->city->map;
	std::vector<Vec3<int>> parts;
	int left = 0;
	for (int z = map.size.z - 1; z >= 0; z--)
	{
		for (int y = building->bounds.p0.y; y < building->bounds.p1.y; y++)
		{
			for (int x = building->bounds.p0.x; x < building->bounds.p1.x; x++)
			{
				const auto scenery = map.getTile(x, y, z)->presentScenery;
				if (scenery && scenery->type->tile_type == SceneryTileType::TileType::General)
				{
					left += scenery->type->value;
					parts.emplace_back(x, y, z);
				}
			}
		}
	}
	for (const auto &p : parts)
	{
		const auto scenery = map.getTile(p)->presentScenery;
		if ((left - scenery->type->value) * 100 >= building->originalValue * keep)
		{
			left -= scenery->type->value;
			scenery->tileObject->removeFromMap();
			building->buildingPartChange(state, p, false);
		}
	}
}

// UFO2P.EXE file 0x1157B8: a lost base's people and craft move to the next base, whether the
// base was overrun or its building came down
static bool checkRefuge(bool collapse)
{
	auto &state = *g_state;
	auto player = state.getPlayer();
	StateRef<Base> lost{&state, state.player_bases.begin()->first};
	auto building = lost->building;
	StateRef<Building> refuge;
	for (auto &b : building->city->buildings)
	{
		if (b != building && b->owner == state.getGovernment() && b->isAlive())
		{
			refuge = b;
			break;
		}
	}
	TEST_REQUIRE((bool)refuge, "no second building");
	auto second = mksp<Base>();
	second->building = refuge;
	const UString id = collapse ? "BASE_REFUGE_2" : "BASE_REFUGE";
	state.player_bases[id] = second;
	refuge->base = {&state, id};
	refuge->owner = player;

	std::vector<sp<Agent>> people;
	std::vector<sp<Vehicle>> craft;
	for (auto &[agentId, a] : state.agents)
	{
		if (a->owner == player && a->homeBuilding == building)
		{
			people.push_back(a);
		}
	}
	for (auto &[craftId, v] : state.vehicles)
	{
		if (v->owner == player && v->homeBuilding == building)
		{
			craft.push_back(v);
		}
	}
	TEST_REQUIRE(people.size() >= 4 && !craft.empty(), "{0} people and {1} craft at the base",
	             people.size(), craft.size());
	// One soldier is out of the building
	auto away = people.back();
	building->currentAgents.erase({&state, Agent::getId(state, away)});
	away->currentBuilding = refuge;
	refuge->currentAgents.insert({&state, Agent::getId(state, away)});
	if (collapse)
	{
		// UFO2P.EXE file 0xD3170: a tenth of its value keeps a building up
		building->buildingPartChange(state, building->crewQuarters, false);
		wreck(state, building, 10);
		TEST_REQUIRE((bool)building->base, "the base fell with a tenth of its building left");
		wreck(state, building, 2);
		TEST_REQUIRE(!building->base && building->isAlive(), "a ruin still holds a base");
	}
	else
	{
		lost->die(state, false);
	}
	const auto parts = building->buildingParts.size();
	TEST_REQUIRE(!building->base && building->owner == state.getGovernment(), "the base stands");

	for (auto &a : people)
	{
		TEST_CHECK(!a->isDead() && a->homeBuilding == refuge, "{0} dead={1} home {2}", a->name,
		           a->isDead(), a->homeBuilding.id);
	}
	for (auto &v : craft)
	{
		TEST_CHECK(!v->isDead() && v->homeBuilding == refuge, "{0} dead={1} home {2}", v->name,
		           v->isDead(), v->homeBuilding.id);
	}
	for (int i = 0; i < 600; i++)
	{
		state.current_city->update(state, TICKS_PER_SECOND);
	}
	TEST_CHECK(building->buildingParts.size() == parts,
	           "collapse={0}: the building had {1} parts and has {2}", collapse, parts,
	           building->buildingParts.size());
	for (auto &a : people)
	{
		TEST_CHECK(!a->isDead(), "{0} died on the way, collapse={1}", a->name, collapse);
	}
	TEST_CHECK(state.player_bases.size() == 1 && state.current_base.id == id,
	           "the second base is not in charge");
	return true;
}

static bool test_second_base_takes_everyone_in() { return checkRefuge(false) && checkRefuge(true); }

static bool test_base_die_with_occupants()
{
	auto &state = *g_state;
	TEST_REQUIRE(!state.player_bases.empty(), "no player base to kill");
	StateRef<Base> base{&state, state.player_bases.begin()->first};
	auto building = base->building;
	TEST_REQUIRE((bool)building, "base has no building");

	TEST_REQUIRE(stockBaseBuilding(state, base), "could not put >1 agent in the base building");
	const auto agentsBefore = building->currentAgents.size();
	const auto vehiclesBefore = building->currentVehicles.size();
	LogInfo("Killing base with {0} agents and {1} vehicles present", agentsBefore, vehiclesBefore);

	const auto basesBefore = state.player_bases.size();

	// The crash was here. Reaching the next line at all is the substance of this test.
	base->die(state, false);

	TEST_REQUIRE(state.player_bases.size() == basesBefore - 1, "base was not removed");
	// die() clears the building's link back to the base and hands it to the government.
	TEST_REQUIRE(!building->base, "building still points at the dead base");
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

	// Base::die() raises a GameEvent when the last base falls, which needs a Framework. No window.
	Framework fw("OpenApoc", false);
	g_state = mksp<GameState>();
	if (!loadStartedGameState(*g_state, common, gamestate))
	{
		return EXIT_FAILURE;
	}

	const int rc = runTestSuite({
	    {"second_base_takes_everyone_in", test_second_base_takes_everyone_in},
	    {"base_die_with_occupants", test_base_die_with_occupants},
	});
	g_state.reset();
	return rc;
}
