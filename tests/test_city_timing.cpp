#include "framework/configfile.h"
#include "framework/framework.h"
#include "game/state/city/city.h"
#include "game/state/city/vehicle.h"
#include "game/state/city/vequipment.h"
#include "game/state/gamestate.h"
#include "game/state/rules/city/vehicletype.h"

using namespace OpenApoc;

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
	return 0;
}
