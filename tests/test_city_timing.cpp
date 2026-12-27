// The City's countdowns: when the aliens come and when space liners fly.
#include "framework/configfile.h"
#include "framework/framework.h"
#include "game/state/city/city.h"
#include "game/state/city/vehicle.h"
#include "game/state/gamestate.h"
#include "game/state/shared/organisation.h"
#include "tests/test_helpers.h"
#include <algorithm>
#include <vector>

using namespace OpenApoc;

static bool checkCountdowns(GameState &state)
{
	const auto human = state.current_city;
	auto &missions = state.organisations.at("ORG_TRANSTELLAR")->recurring_missions[human];
	std::vector<uint64_t *> liners;
	for (auto &m : missions)
		if (m.usesSpaceLinerSchedule())
			liners.push_back(&m.time);
	TEST_REQUIRE(liners.size() == 2, "expected inbound and outbound timers");
	auto linerCount = [&]()
	{
		return std::count_if(state.vehicles.begin(), state.vehicles.end(), [](const auto &v)
		                     { return v.second->type.id == "VEHICLETYPE_SPACE_LINER"; });
	};
	auto now = [&]() { return state.gameTime.getTicks(); };
	auto beforeBoundary = [&](unsigned ticks)
	{
		state.gameTime = GameTime((now() / TURBO_TICKS + 1) * TURBO_TICKS - ticks);
		state.nextInvasion = now() + vanillaTicks(50000);
		*liners[0] = now() + vanillaTicks(12000);
		*liners[1] = now() + vanillaTicks(14000);
	};
	// A partial turbo jump still charges a full five minutes.
	beforeBoundary(16);
	state.updateTurbo();
	TEST_REQUIRE(state.nextInvasion == now() + vanillaTicks(39200), "partial turbo debit");
	for (auto timer : liners)
		TEST_REQUIRE(*timer >= now() && *timer <= now() + vanillaTicks(10000), "turbo liner reset");
	beforeBoundary(16);
	state.current_city = {&state, "CITYMAP_ALIEN"};
	state.update(16);
	TEST_REQUIRE(state.nextInvasion == now() + vanillaTicks(50000) &&
	                 *liners[0] == now() + vanillaTicks(12000) &&
	                 *liners[1] == now() + vanillaTicks(14000),
	             "alien dimension changed timers");
	state.current_city = human;
	beforeBoundary(16);
	state.update(16);
	TEST_REQUIRE(state.nextInvasion == now() + vanillaTicks(39196), "missing normal debit");
	for (auto timer : liners)
		TEST_REQUIRE(*timer >= now() && *timer <= now() + vanillaTicks(10000),
		             "normal liner reset");
	beforeBoundary(16);
	state.nextInvasion = now() + TURBO_TICKS + 16;
	state.update(16);
	TEST_REQUIRE(state.nextInvasion == now(), "normal calendar fired on equality");
	state.nextInvasion = now() + TURBO_TICKS;
	*liners[0] = *liners[1] = now();
	state.updateTurbo();
	TEST_REQUIRE(state.nextInvasion == now(), "turbo fired on equality");
	TEST_REQUIRE(linerCount() == 0, "turbo launched an expired liner");
	// An unsuccessful attempt must still reload the timer.
	state.ufo_incursions.clear();
	state.update(4);
	TEST_REQUIRE(state.nextInvasion >= now() + TICKS_PER_DAY &&
	                 state.nextInvasion <= now() + 3 * TICKS_PER_DAY,
	             "normal step did not reset an expired timer");
	beforeBoundary(16);
	state.nextInvasion = now() + 16;
	state.update(16);
	const auto reset = state.nextInvasion + TURBO_TICKS - now();
	TEST_REQUIRE(reset >= TICKS_PER_DAY && reset <= 3 * TICKS_PER_DAY &&
	                 reset % TICKS_PER_SECOND == 0,
	             "early expiry did not reset on a whole second before calendar debit");
	beforeBoundary(TURBO_TICKS);
	state.update(TURBO_TICKS);
	TEST_REQUIRE(state.nextInvasion == now() + vanillaTicks(28400), "five normal minutes");
	*liners[0] = now() + 4;
	*liners[1] = now() + 8;
	state.update(4);
	TEST_REQUIRE(*liners[0] >= now() + vanillaTicks(7500) &&
	                 *liners[0] <= now() + vanillaTicks(12500) && *liners[1] == now() + 4,
	             "liner deadlines did not expire independently");
	TEST_REQUIRE(linerCount() == 1, "the expired liner did not fly");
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
	Framework framework("OpenApoc", false);
	auto state = mksp<GameState>();
	state->rng.seed(12345);
	if (!TestHelpers::loadStartedGameState(*state, config().getString("common"),
	                                       config().getString("gamestate")))
	{
		return EXIT_FAILURE;
	}
	return checkCountdowns(*state) ? EXIT_SUCCESS : EXIT_FAILURE;
}
