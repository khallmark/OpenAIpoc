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

using namespace OpenApoc;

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
	if (state->fireHazardPowerTable.size() != 27 || !state->fireHazardPowerTable[25])
		return 6;

	auto craft = city.placeVehicle(*state, {state.get(), "VEHICLETYPE_VALKYRIE_INTERCEPTOR"},
	                               state->getPlayer(), {20, 20, 2}, 0.0f);
	auto engine = craft->getEngine();
	if (!engine || engine->ammo < 5)
		return 2;
	const auto fuel = engine->ammo;
	// 36,800 carried + 300 seconds at 144 ticks/s = exactly two fuel units.
	craft->fuelSpentTicks = 36800;
	const auto before = state->gameTime.getTicks();
	state->gameTime.addTicks(17);
	state->updateTurbo();
	if (state->gameTime.getTicks() != (before / 43200 + 1) * 43200)
		return 3;
	if (craft->fuelSpentTicks != 0 || engine->ammo != fuel - 2)
		return 4;
	if (std::none_of(state->vehicles.begin(), state->vehicles.end(),
	                 [](const auto &v) { return v.second->ambientTraffic; }))
		return 7;
	if (!checkFlight(*state) || !checkLiners(*state))
		return 8;
	return 0;
}
