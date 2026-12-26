#include "framework/configfile.h"
#include "framework/framework.h"
#include "game/state/city/base.h"
#include "game/state/city/building.h"
#include "game/state/city/city.h"
#include "game/state/city/vehicle.h"
#include "game/state/city/vehiclemission.h"
#include "game/state/gamestate.h"
#include "game/state/rules/city/vammotype.h"
#include "game/state/rules/city/vehicletype.h"
#include "game/state/shared/organisation.h"
#include "tests/test_helpers.h"

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

static sp<GameState> g_state;

static bool test_vehicle_ammo_settlement()
{
	auto &state = *g_state;
	auto player = state.getPlayer();
	TEST_REQUIRE(state.current_base && state.current_base->building, "missing player base");
	auto buyer = state.current_base->building;
	TEST_REQUIRE(buyer->owner == player, "base not owned by player");
	TEST_REQUIRE(!state.vehicle_ammo.empty(), "no vehicle ammunition in rules");
	StateRef<VAmmoType> ammo{&state, state.vehicle_ammo.begin()->first};
	state.economy[ammo.id].currentPrice = 100;
	state.economy[ammo.id].currentStock = 5;

	sp<Organisation> seller;
	for (auto &entry : state.organisations)
	{
		if (entry.first != player.id && entry.second->getPurchaseBuilding(state, buyer))
		{
			seller = entry.second;
			break;
		}
	}
	TEST_REQUIRE(seller, "no seller with a live building in the buyer's city");
	const int buyerBefore = player->balance;
	const int sellerBefore = seller->balance;
	seller->purchase(state, buyer, ammo, 3);
	TEST_REQUIRE(player->balance == buyerBefore - 300, "buyer must pay for all three units");
	// UFO2P.EXE file 0xF33E4: the purchase screen writes no organisation's balance but X-COM's
	TEST_CHECK(seller->balance == sellerBefore, "the maker was paid {0}",
	           seller->balance - sellerBefore);

	player->purchase(state, buyer, ammo, 2);
	TEST_REQUIRE(player->balance == buyerBefore - 500, "self-purchase must debit without credit");
	return true;
}

static bool test_npc_cargo_refund()
{
	GameState state;
	StateRef<Organisation> buyer{&state, "ORG_BUYER"};
	StateRef<Organisation> seller{&state, "ORG_SELLER"};
	state.organisations[buyer.id] = mksp<Organisation>();
	state.organisations[seller.id] = mksp<Organisation>();
	buyer->id = buyer.id;
	seller->id = seller.id;
	buyer->balance = 1000;
	seller->balance = 500;
	StateRef<Building> destination{&state, "BUILDING_BUYER"};
	state.buildings[destination.id] = mksp<Building>();
	destination->owner = buyer;

	Cargo cargo(state, Cargo::Type::Bio, "TEST_BIO", 4, 1, 1, 100, seller, destination);
	cargo.refund(state, {});
	TEST_REQUIRE(buyer->balance == 1400, "NPC buyer must receive the full refund");
	TEST_REQUIRE(seller->balance == 500, "refund must not debit the original seller");
	TEST_REQUIRE(cargo.count == 0, "refunded cargo must be cleared");
	return true;
}

static bool test_park_purchase_and_busy_surplus()
{
	auto &state = *g_state;
	// Isolate one fixed park target from the separate population-based spawn pool.
	state.vehicleParkSpawnTable.clear();
	StateRef<Organisation> org{&state, "ORG_TEST_PARK"};
	state.organisations[org.id] = mksp<Organisation>();
	org->id = org.id;
	StateRef<Building> garage{&state, "BUILDING_TEST_GARAGE"};
	state.buildings[garage.id] = mksp<Building>();
	garage->city = {&state, "CITYMAP_HUMAN"};
	garage->owner = org;
	org->buildings.push_back(garage);
	StateRef<VehicleType> car{&state, "VEHICLETYPE_CIVILIAN_CAR"};
	TEST_REQUIRE(car && car->type == VehicleType::Type::Road, "missing civilian road car");
	state.economy[car.id].currentPrice = 1000;
	org->vehiclePark[car] = 1;
	org->balance = 999;
	org->updateVehicleAgentPark(state);
	TEST_REQUIRE(garage->currentVehicles.empty() && org->balance == 999,
	             "one credit short must block the purchase without a debit");

	org->balance = 1000;
	org->updateVehicleAgentPark(state);
	TEST_REQUIRE(garage->currentVehicles.size() == 1 && org->balance == 0,
	             "the same purchase must succeed with exact funds");
	auto vehicle = *garage->currentVehicles.begin();
	vehicle->missions.push_back(VehicleMission::snooze(state, *vehicle, 10));
	org->vehiclePark[car] = 0;
	org->updateVehicleAgentPark(state);
	TEST_REQUIRE(!vehicle->isDead() && org->balance == 0, "busy surplus vehicle was sold");

	// Positive control: only the mission prevented this sale, at today's price.
	vehicle->missions.clear();
	state.economy[car.id].currentPrice = 750;
	org->updateVehicleAgentPark(state);
	TEST_REQUIRE(vehicle->isDead() && org->balance == 750, "idle vehicle not sold at market price");
	return true;
}

// UFO2P.EXE file 0xF69B9
static bool test_weekly_building_income()
{
	auto &state = *g_state;
	auto city = state.cities["CITYMAP_HUMAN"];
	auto player = state.getPlayer();
	StateRef<Organisation> marsec{&state, "ORG_MARSEC"};
	auto government = state.getGovernment();
	const auto net = [&](const StateRef<Organisation> &org)
	{
		int total = 0;
		for (auto &b : city->buildings)
		{
			total += b->owner == org ? b->calculateIncome() : 0;
		}
		return total;
	};
	const int fixed = marsec->income;
	for (int week = 0; week < 2; week++)
	{
		const int expected = marsec->balance + fixed + net(marsec);
		state.updateOrgFinances();
		TEST_CHECK(marsec->balance == expected && marsec->income == fixed,
		           "week {0}: Marsec has {1}, not {2}, and its income went from {3} to {4}", week,
		           marsec->balance, expected, fixed, marsec->income);
	}

	// A building sold to X-COM stops paying the Government, and its workers look for new places
	StateRef<Building> sold;
	for (auto &b : city->buildings)
	{
		if (b->owner == government && b->currentWorkforce > 0 && !b->base)
		{
			sold = b;
			break;
		}
	}
	TEST_REQUIRE((bool)sold, "no Government building with workers");
	const int workers = sold->currentWorkforce;
	const int unemployed = city->populationUnemployed;
	sold->owner = player;
	sold->updateWorkforce(state);
	TEST_CHECK(sold->currentWorkforce == 0 && city->populationUnemployed == unemployed + workers,
	           "{0} workers left, unemployed went from {1} to {2}", workers, unemployed,
	           city->populationUnemployed);
	int wages = 0;
	for (auto &b : city->buildings)
	{
		wages += b->owner == player ? 0 : b->currentWage * b->currentWorkforce;
	}
	const int expected = government->balance + net(government) + wages / 10;
	state.updateOrgFinances();
	TEST_CHECK(government->balance == expected, "the Government has {0}, not {1}",
	           government->balance, expected);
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
	Framework fw("OpenApoc", false);
	g_state = mksp<GameState>();
	if (!loadStartedGameState(*g_state, config().getString("common"),
	                          config().getString("gamestate")))
	{
		return EXIT_FAILURE;
	}
	const int rc = runTestSuite({
	    {"weekly_building_income", test_weekly_building_income},
	    {"vehicle_ammo_settlement", test_vehicle_ammo_settlement},
	    {"npc_cargo_refund", test_npc_cargo_refund},
	    {"park_purchase_and_busy_surplus", test_park_purchase_and_busy_surplus},
	});
	g_state.reset();
	return rc;
}
