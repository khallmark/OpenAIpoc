#include "framework/configfile.h"
#include "framework/framework.h"
#include "framework/logger.h"
#include "game/state/city/building.h"
#include "game/state/city/city.h"
#include "game/state/city/vehicle.h"
#include "game/state/city/vehiclemission.h"
#include "game/state/gamestate.h"
#include "game/state/rules/city/ufoincursion.h"
#include "game/state/rules/city/ufomissionpreference.h"
#include "game/state/rules/city/vehicletype.h"
#include "game/state/shared/organisation.h"
#include "test_helpers.h"
#include <list>
#include <map>
#include <vector>

// Launches real incursions from the extracted packages and checks what the craft do.
// The expected values come from running or reading UFO2P.EXE (ISO, non-4); each test names the
// routine.

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

static UString g_common;
static UString g_gamestate;

// A started game whose only alien craft are the ones named here, all still in the dimension.
static sp<GameState> gameWithFleet(const std::map<UString, int> &fleet,
                                   UFOIncursion::PrimaryMission mission)
{
	auto state = mksp<GameState>();
	if (!loadStartedGameState(*state, g_common, g_gamestate))
	{
		return nullptr;
	}
	std::vector<UString> old;
	for (auto &v : state->vehicles)
	{
		if (v.second->owner == state->getAliens())
		{
			old.push_back(v.first);
		}
	}
	for (auto &id : old)
	{
		state->vehicles[id]->die(*state, true);
	}
	state->cleanUpDeathNote();
	for (auto &pref : state->ufo_mission_preference)
	{
		pref.second->missionList = {mission};
	}
	auto alienCity = state->cities["CITYMAP_ALIEN"];
	for (auto &entry : fleet)
	{
		for (int i = 0; i < entry.second; i++)
		{
			alienCity->placeVehicle(*state, {state.get(), entry.first}, state->getAliens(),
			                        {40.0f, 40.0f, static_cast<float>(alienCity->size.z - 1)},
			                        0.0f);
		}
	}
	return state;
}

static std::list<sp<Vehicle>> launched(GameState &state, const UString &type)
{
	std::list<sp<Vehicle>> found;
	for (auto &v : state.vehicles)
	{
		if (v.second->owner == state.getAliens() && v.second->city.id == "CITYMAP_HUMAN" &&
		    v.second->type.id == type)
		{
			found.push_back(v.second);
		}
	}
	return found;
}

// Updates the craft alone until it is out of the gate. Craft come through one after another.
static bool arrive(GameState &state, Vehicle &v)
{
	for (int i = 0; i < 1000 && !v.tileObject; i++)
	{
		v.update(state, TICKS_PER_SECOND);
	}
	return (bool)v.tileObject;
}

// Heading for a gate, or already back in the dimension: a craft on its gate leaves at once.
static bool isLeaving(const Vehicle &v)
{
	return v.city.id == "CITYMAP_ALIEN" ||
	       (!v.missions.empty() &&
	        v.missions.front().type == VehicleMission::MissionType::GotoPortal);
}

// FUN_0006da88 at 0x6dbb8 sets the threshold to constitution * package percent / 100.
// FUN_000588f8, run in an emulator, sends any craft in [crash health, threshold) to a gate,
// and that includes an escort whose leader is still flying.
static bool test_damaged_craft_leave_at_package_percent()
{
	// Attack package 28: three Fast Attack Ships at 30% escorted by two Scouts at 40%.
	auto state =
	    gameWithFleet({{"VEHICLETYPE_ALIEN_FAST_ATTACK_SHIP", 3}, {"VEHICLETYPE_ALIEN_SCOUT", 2}},
	                  UFOIncursion::PrimaryMission::Attack);
	TEST_REQUIRE(state, "no game");
	state->invasion();
	auto leaders = launched(*state, "VEHICLETYPE_ALIEN_FAST_ATTACK_SHIP");
	auto escorts = launched(*state, "VEHICLETYPE_ALIEN_SCOUT");
	TEST_REQUIRE(leaders.size() == 3 && escorts.size() == 2, "launched {0} leaders, {1} escorts",
	             leaders.size(), escorts.size());

	auto escort = escorts.front();
	TEST_REQUIRE(arrive(*state, *escort), "escort did not come through the gate");
	// Scout constitution 120, so the threshold is 48. Its crash health is 35.
	escort->health = 48;
	escort->update(*state, 1);
	TEST_CHECK(!isLeaving(*escort), "escort left at the threshold");
	escort->health = 47;
	escort->update(*state, 1);
	TEST_CHECK(isLeaving(*escort), "escort at 47 of 120 stayed");

	// Subversion package 39: three Probes at 40%. Constitution 80, so the threshold is 32.
	state =
	    gameWithFleet({{"VEHICLETYPE_ALIEN_PROBE", 3}}, UFOIncursion::PrimaryMission::Subversion);
	TEST_REQUIRE(state, "no game");
	state->invasion();
	auto probes = launched(*state, "VEHICLETYPE_ALIEN_PROBE");
	TEST_REQUIRE(probes.size() == 3, "launched {0} probes", probes.size());
	auto probe = probes.front();
	TEST_REQUIRE(arrive(*state, *probe), "probe did not come through the gate");
	probe->health = 32;
	probe->update(*state, 1);
	TEST_CHECK(!isLeaving(*probe), "probe left at the threshold");
	probe->health = 31;
	probe->update(*state, 1);
	TEST_CHECK(isLeaving(*probe), "probe at 31 of 80 stayed");
	return true;
}

static bool hasShield(const Vehicle &v) { return v.getMaxShield() > 0; }

// FUN_0006da88 builds every craft through FUN_0005d6e4, which filters its gear against the
// score for UFOs shot down so far. The Escort's first gated module is its shield.
static bool test_escorts_launch_with_gear_for_the_score()
{
	for (const bool highScore : {false, true})
	{
		// Infiltration package 2: a Battleship and two Escorts.
		auto state =
		    gameWithFleet({{"VEHICLETYPE_ALIEN_BATTLESHIP", 1}, {"VEHICLETYPE_ALIEN_ESCORT", 2}},
		                  UFOIncursion::PrimaryMission::Infiltration);
		TEST_REQUIRE(state, "no game");
		state->totalScore.craftShotDownUFO = highScore ? 1000000 : 0;
		state->invasion();
		auto escorts = launched(*state, "VEHICLETYPE_ALIEN_ESCORT");
		TEST_REQUIRE(escorts.size() == 2, "launched {0} escorts", escorts.size());
		for (auto &escort : escorts)
		{
			TEST_CHECK(hasShield(*escort) == highScore, "high score {0}, shield {1}", highScore,
			           hasShield(*escort));
		}
	}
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
	g_common = config().getString("common");
	g_gamestate = config().getString("gamestate");
	if (g_common.empty() || g_gamestate.empty())
	{
		LogError("Must provide common and gamestate paths");
		return EXIT_FAILURE;
	}
	Framework fw("OpenApoc", false);
	return runTestSuite({
	    {"damaged_craft_leave_at_package_percent", test_damaged_craft_leave_at_package_percent},
	    {"escorts_launch_with_gear_for_the_score", test_escorts_launch_with_gear_for_the_score},
	});
}
