#include "framework/configfile.h"
#include "framework/framework.h"
#include "game/state/city/building.h"
#include "game/state/city/city.h"
#include "game/state/city/vehicle.h"
#include "game/state/city/vehiclemission.h"
#include "game/state/gamestate.h"
#include "game/state/gametime.h"
#include "game/state/rules/city/vehicletype.h"
#include "tests/test_helpers.h"

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

namespace
{
bool test_blocked_approach()
{
	auto state = mksp<GameState>();
	state->difficulty = 1;
	TEST_REQUIRE(
	    loadStartedGameState(*state, config().getString("common"), config().getString("gamestate")),
	    "could not load city fixture");
	StateRef<Building> target{state.get(), "BUILDING_RECYCLOTORIUM_ONE"};
	TEST_REQUIRE(target, "missing Recyclotorium One");
	auto taxi = state->current_city->placeVehicle(*state, {state.get(), "VEHICLETYPE_AIRTAXI"},
	                                              target->owner);
	TEST_REQUIRE(taxi, "could not create airtaxi");
	// The nearest pad is intact, but scenery forces a normal flight target up to z=5.
	TEST_REQUIRE(target->landingPadLocations.count({97, 65, 2}) &&
	                 VehicleTargetHelper::isReachableTarget(*taxi, {97, 65, 3}) ==
	                     VehicleTargetHelper::Reachability::BlockedByScenery,
	             "expected a covered landing pad");
	taxi->leaveBuilding(*state, {97.5f, 65.5f, 5.5f});
	TEST_REQUIRE(
	    taxi->setMission(*state, VehicleMission::gotoBuilding(*state, *taxi, target, false)),
	    "could not start landing trip");
	for (int ticks = 0; ticks < 30 * TICKS_PER_SECOND && !taxi->currentBuilding; ticks += 6)
	{
		taxi->update(*state, 6);
	}
	TEST_REQUIRE(taxi->currentBuilding == target, "airtaxi failed to land at an alternate pad");
	return true;
}
} // namespace

int main(int argc, char **argv)
{
	config().addPositionalArgument("common", "Common gamestate to load");
	config().addPositionalArgument("gamestate", "Gamestate to load");
	if (config().parseOptions(argc, argv))
	{
		return EXIT_FAILURE;
	}
	applyDeterministicTestConfig();
	Framework fw("OpenApoc", false);
	return runTestSuite({{"blocked_approach", test_blocked_approach}});
}
