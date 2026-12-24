#include "framework/configfile.h"
#include "framework/framework.h"
#include "game/state/city/city.h"
#include "game/state/city/vehicle.h"
#include "game/state/city/vehiclemission.h"
#include "game/state/city/vequipment.h"
#include "game/state/gamestate.h"
#include "game/state/rules/city/vehicletype.h"
#include "game/state/shared/organisation.h"
#include "tests/test_helpers.h"
#include <algorithm>
#include <cmath>
#include <glm/glm.hpp>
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
	auto now = [&]() { return state.gameTime.getTicks(); };
	auto beforeBoundary = [&](unsigned ticks)
	{
		state.gameTime = GameTime((now() / TURBO_TICKS + 1) * TURBO_TICKS - ticks);
		state.nextInvasion = now() + vanillaTicks(50000);
		*liners[0] = now() + vanillaTicks(12000);
		*liners[1] = now() + vanillaTicks(14000);
	};
	// A partial turbo jump skips ordinary dispatch but still charges a full five minutes.
	beforeBoundary(16);
	state.updateTurbo();
	TEST_REQUIRE(state.nextInvasion == now() + vanillaTicks(39200), "partial turbo debit");
	for (auto timer : liners)
		TEST_REQUIRE(*timer >= now() && *timer <= now() + vanillaTicks(10000), "turbo liner reset");
	TEST_REQUIRE(std::none_of(state.vehicles.begin(), state.vehicles.end(),
	                          [](const auto &v) { return v.second->ambientTraffic; }),
	             "turbo dispatched ordinary traffic");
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
	TEST_REQUIRE(state.ambientTrafficTicks == 16, "traffic ran outside normal human play");
	beforeBoundary(16);
	state.nextInvasion = now() + TURBO_TICKS + 16;
	state.update(16);
	TEST_REQUIRE(state.nextInvasion == now(), "normal calendar fired on equality");
	state.nextInvasion = now() + TURBO_TICKS;
	*liners[0] = *liners[1] = now();
	state.updateTurbo();
	TEST_REQUIRE(state.nextInvasion == now(), "turbo fired on equality");
	TEST_REQUIRE(state.ambientTrafficTicks == 32, "turbo changed traffic phase");
	TEST_REQUIRE(std::none_of(state.vehicles.begin(), state.vehicles.end(),
	                          [](const auto &v) { return v.second->ambientTraffic; }),
	             "turbo launched an expired liner");
	state.update(0);
	TEST_REQUIRE(state.nextInvasion == now(), "pause fired an invasion");
	// An unsuccessful attempt must still reload the timer. Keep UFOs out of the traffic test.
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
	TEST_REQUIRE(std::any_of(state.vehicles.begin(), state.vehicles.end(),
	                         [](const auto &v) { return v.second->ambientTraffic; }),
	             "normal play did not launch traffic");
	*liners[0] = now() + 4;
	*liners[1] = now() + 8;
	state.update(4);
	TEST_REQUIRE(*liners[0] >= now() + vanillaTicks(7500) &&
	                 *liners[0] <= now() + vanillaTicks(12500) && *liners[1] == now() + 4,
	             "liner deadlines did not expire independently");
	return true;
}

static bool checkLiners(GameState &state)
{
	state.fillOrgStartingProperty();
	auto city = state.current_city;
	StateRef<Organisation> company{&state, "ORG_TRANSTELLAR"};
	const auto now = state.gameTime.getTicks();
	int flights = 0;
	for (auto &m : company->recurring_missions[city])
	{
		if (!m.usesSpaceLinerSchedule())
			continue;
		TEST_REQUIRE(m.time >= now && m.time <= now + 40000 && (m.time - now) % 4 == 0,
		             "wrong initial liner timer");
		const auto before = state.vehicles.size();
		m.execute(state, city, company);
		TEST_REQUIRE(state.vehicles.size() == before + 1, "each direction needs a fresh liner");
		TEST_REQUIRE(m.time >= now + 30000 && m.time <= now + 50000 && (m.time - now) % 4 == 0,
		             "wrong repeat timer");
		auto ports = city->spaceports;
		city->spaceports.clear();
		m.time = now;
		m.execute(state, city, company);
		TEST_REQUIRE(state.vehicles.size() == before + 1 && m.time >= now + 30000 &&
		                 m.time <= now + 50000,
		             "missing port must consume the timer without allocating");
		city->spaceports = ports;
		flights++;
	}
	return flights == 2;
}

static bool checkFlight(GameState &state)
{
	auto city = state.current_city;
	StateRef<VehicleType> type{&state, "VEHICLETYPE_AIRTRANS"};
	StateRef<Organisation> owner{&state, "ORG_TRANSTELLAR"};
	auto fleet = city->placeVehicle(state, type, owner, {60.5f, 55.5f, 9.5f}, 0.0f);
	TEST_REQUIRE(fleet->setMission(state, VehicleMission::gotoLocation(state, *fleet, {60, 54, 9})),
	             "could not start fleet flight");
	fleet->update(state, 1);
	TEST_REQUIRE(glm::length(fleet->velocity) == fleet->getSpeed(),
	             "fleet did not start at cruise");
	for (int diagonal : {0, 1})
	{
		const Vec3<int> start{60, 60 + diagonal * 5, 9};
		auto v = city->placeVehicle(state, type, owner, Vec3<float>(start) + Vec3<float>(0.5f));
		v->ambientTraffic = true;
		TEST_REQUIRE(v->setMission(state, VehicleMission::gotoLocation(
		                                      state, *v, start + Vec3<int>{1, diagonal, 0})),
		             "could not start cruise leg");
		v->update(state, 1);
		// Airtrans requests speed 8: 384 / (8 * 3) straight or 384 / (8 * 2) diagonal.
		const float distance = diagonal ? std::sqrt(2.0f) * 32 : 32;
		const float duration = distance * TICK_SCALE / v->requestedFlightSpeed;
		TEST_REQUIRE(std::abs(duration - (diagonal ? 96 : 64)) < 0.01f,
		             "unexpected cruise duration {0}", duration);
	}
	return true;
}

int main(int argc, char **argv)
{
	if (config().parseOptions(argc, argv))
		return 1;
	Framework framework("OpenApoc", false);
	framework.setupModDataPaths();
	auto state = mksp<GameState>();
	state->difficulty = 0;
	state->rng.seed(12345);
	state->loadMods();
	state->startGame();
	state->initState();
	if (!state->fillPlayerStartingProperty())
		return 1;
	auto &city = *state->current_city;

	const auto firstDelay = state->nextInvasion - state->gameTime.getTicks();
	if (firstDelay < 10 * TICKS_PER_HOUR || firstDelay > 12 * TICKS_PER_HOUR || firstDelay % 144 ||
	    vanillaInvasionDelayTicks(0, 0) != TICKS_PER_DAY ||
	    vanillaInvasionDelayTicks(INVASION_DELAY_MINUTE_MAX, INVASION_DELAY_SECOND_MAX) !=
	        3 * TICKS_PER_DAY)
		return 5;
	auto craft = city.placeVehicle(*state, {state.get(), "VEHICLETYPE_VALKYRIE_INTERCEPTOR"},
	                               state->getPlayer(), {20, 20, 2}, 0.0f);
	auto engine = craft->getEngine();
	if (!engine || engine->ammo < 5)
		return 2;
	const auto fuel = engine->ammo;
	// Base fuel consumption uses strict >. At exactly 80,000 the second unit is still pending.
	craft->fuelSpentTicks = 36800;
	const auto before = state->gameTime.getTicks();
	state->gameTime.addTicks(17);
	state->updateTurbo();
	if (state->gameTime.getTicks() != (before / 43200 + 1) * 43200)
		return 3;
	if (craft->fuelSpentTicks != 40000 || engine->ammo != fuel - 1)
		return 4;
	craft->updateEachSecond(*state);
	if (craft->fuelSpentTicks != 144 || engine->ammo != fuel - 2)
		return 7;
	if (!checkCountdowns(*state))
		return 6;
	if (!checkFlight(*state) || !checkLiners(*state))
		return 8;
	return 0;
}
