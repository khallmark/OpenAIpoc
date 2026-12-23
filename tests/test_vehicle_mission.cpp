#include "framework/configfile.h"
#include "game/state/city/base.h"
#include "game/state/city/building.h"
#include "game/state/city/city.h"
#include "game/state/city/vehicle.h"
#include "game/state/city/vehiclemission.h"
#include "game/state/gamestate.h"
#include "game/state/rules/city/citycommonimagelist.h"
#include "game/state/rules/doodadtype.h"
#include "game/state/shared/organisation.h"
#include "game/state/shared/projectile.h"
#include "tests/test_helpers.h"
#include <algorithm>
#include <array>

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

static bool test_factories()
{
	GameState state;
	Vehicle v;

	auto infiltrate = VehicleMission::infiltrateOrSubvertBuilding(state, v, false);
	TEST_REQUIRE(infiltrate.type == VehicleMission::MissionType::InfiltrateSubvert,
	             "infiltrate type");
	TEST_REQUIRE(infiltrate.subvert == false, "infiltrate subvert flag");

	auto subvert = VehicleMission::infiltrateOrSubvertBuilding(state, v, true);
	TEST_REQUIRE(subvert.type == VehicleMission::MissionType::InfiltrateSubvert, "subvert type");
	TEST_REQUIRE(subvert.subvert == true, "subvert flag");

	auto recover = VehicleMission::recoverVehicle(state, v, {});
	TEST_REQUIRE(recover.type == VehicleMission::MissionType::RecoverVehicle, "recover type");

	auto teleport = VehicleMission::teleport(state, v, {1, 2, 3});
	TEST_REQUIRE(teleport.type == VehicleMission::MissionType::Teleport, "teleport type");
	TEST_REQUIRE(teleport.targetLocation == Vec3<int>(1, 2, 3), "teleport target");

	auto snooze = VehicleMission::snooze(state, v, 50);
	TEST_REQUIRE(snooze.type == VehicleMission::MissionType::Snooze, "snooze type");
	TEST_REQUIRE(snooze.timeToSnooze == 50, "snooze ticks");

	auto attackB = VehicleMission::attackBuilding(state, v, {});
	TEST_REQUIRE(attackB.type == VehicleMission::MissionType::AttackBuilding,
	             "attackBuilding type");
	// Starting at zero means unlimited, unlike decrementing from one to zero.
	TEST_REQUIRE(attackB.advanceMissionCounterOnArrival(state, v),
	             "arrival with the default counter must not retarget or leave");
	TEST_REQUIRE(attackB.missionCounter == 0 && !attackB.cancelled && v.missions.empty(),
	             "an unlimited mission must not underflow, cancel or queue a new mission");
	return true;
}

static bool test_incursion_threshold_and_scatter()
{
	TEST_REQUIRE(VehicleMission::incursionTypeThreshold(33, 10) == 3,
	             "fractional constitution threshold must truncate");
	TEST_REQUIRE(VehicleMission::incursionTypeThreshold(0, 90) == 0,
	             "zero constitution must give a zero threshold");

	GameState state;
	state.rng.seed(1);
	for (int i = 0; i < 50; i++)
	{
		const auto xy = VehicleMission::computeIncursionSpawnXY(state, 50, 50, 0, 15);
		TEST_REQUIRE(xy.x >= 0 && xy.x <= 100 && xy.y >= 0 && xy.y <= 100,
		             "zone 0 spawn out of bounds: {0},{1}", xy.x, xy.y);
		TEST_REQUIRE(xy.x <= 10 || xy.x >= 90 || xy.y <= 10 || xy.y >= 90,
		             "zone 0 spawn in the urban core: {0},{1}", xy.x, xy.y);
	}
	return true;
}

static bool test_subversion_completion_exposes_base_without_takeover()
{
	GameState state;
	auto victim = mksp<Organisation>();
	victim->infiltrationValue = 37;
	state.organisations["ORG_TEST_VICTIM"] = victim;

	auto target = mksp<Building>();
	target->owner = {&state, "ORG_TEST_VICTIM"};
	state.buildings["BUILDING_TEST_TARGET"] = target;
	auto base = mksp<Base>();
	base->building = {&state, "BUILDING_TEST_TARGET"};
	state.player_bases["BASE_TEST_TARGET"] = base;
	target->base = {&state, "BASE_TEST_TARGET"};

	auto vehicleType = mksp<VehicleType>();
	state.vehicle_types["VEHICLETYPE_TEST_SUBVERSION"] = vehicleType;
	Vehicle vehicle;
	vehicle.type = {&state, "VEHICLETYPE_TEST_SUBVERSION"};

	auto mission = VehicleMission::infiltrateOrSubvertBuilding(state, vehicle, true,
	                                                           {&state, "BUILDING_TEST_TARGET"});
	mission.missionCounter = 1;
	mission.start(state, vehicle);

	TEST_REQUIRE(base->knownToAliens, "subversion completion did not expose target base");
	TEST_REQUIRE(!victim->takenOver && !victim->militarized && victim->infiltrationValue == 37,
	             "subversion completion changed organisation takeover state");
	return true;
}

static bool test_ground_footprint_tiles()
{
	auto one = GroundVehicleTileHelper::footprintTiles({5, 6, 1}, {1, 1});
	TEST_REQUIRE(one.size() == 1, "1x1 count");
	TEST_REQUIRE(one[0] == Vec3<int>(5, 6, 1), "1x1 origin");

	auto wide = GroundVehicleTileHelper::footprintTiles({10, 20, 2}, {2, 1});
	TEST_REQUIRE(wide.size() == 2, "2x1 count");
	TEST_REQUIRE(wide[0] == Vec3<int>(10, 20, 2), "2x1 first");
	TEST_REQUIRE(wide[1] == Vec3<int>(11, 20, 2), "2x1 second");

	auto zero = GroundVehicleTileHelper::footprintTiles({0, 0, 0}, {0, 0});
	TEST_REQUIRE(zero.size() == 1, "zero size still occupies origin");
	return true;
}

static bool test_boxed_in_flyer_releases_tow()
{
	GameState state;
	state.city_common_image_list = mksp<CityCommonImageList>();
	state.doodad_types["DOODAD_13_SMOKE_FUME"] = mksp<DoodadType>();
	auto city = mksp<City>();
	city->id = "CITYMAP_TEST";
	state.cities[city->id] = city;
	// Flyers cannot enter z=0, so the only way out is along the x axis.
	city->size = {5, 1, 2};
	city->initCity(state);
	auto type = mksp<VehicleType>();
	type->type = VehicleType::Type::Flying;
	type->size[0.0f] = {1, 1, 1};
	type->health = 100;
	type->top_speed = 10;
	state.vehicle_types["VEHICLETYPE_FLYER"] = type;
	StateRef<VehicleType> flyer{&state, "VEHICLETYPE_FLYER"};
	const Vec3<int> origin{0, 0, 1};
	const Vec3<int> target{4, 0, 1};
	auto carrier = city->placeVehicle(state, flyer, {}, {0.5f, 0.5f, 1.5f}, 0.0f);
	auto tow = city->placeVehicle(state, flyer, {}, carrier->position, 0.0f);
	tow->crashed = true;
	carrier->carriedVehicle = {&state, tow};
	tow->carriedByVehicle = {&state, carrier};
	auto blocker = city->placeVehicle(state, flyer, {}, {2.5f, 0.5f, 1.5f}, 0.0f);

	VehicleMission partial;
	partial.setPathTo(state, *carrier, target, 50);
	TEST_REQUIRE(!partial.currentPlannedPath.empty() &&
	                 partial.currentPlannedPath.back() == Vec3<int>(1, 0, 1),
	             "carrier should have one usable step before the blocker");
	partial.setPathTo(state, *carrier, target, 50, true, true);
	TEST_REQUIRE(partial.cancelled && !carrier->crashed, "partial route crashed a mobile flyer");
	VehicleMission limited;
	limited.setPathTo(state, *carrier, target, 1, true, true);
	TEST_REQUIRE(limited.cancelled && !carrier->crashed, "short search crashed a mobile flyer");

	blocker->setPosition({1.5f, 0.5f, 1.5f});
	const auto path = city->map->findShortestPath(origin, target, 50,
	                                              FlyingVehicleTileHelper{*city->map, *carrier});
	TEST_REQUIRE(path.size() == 1 && path.front() == origin, "expected an origin-only path");
	VehicleMission here;
	here.setPathTo(state, *carrier, origin, 50, true, true);
	TEST_REQUIRE(!here.cancelled && !carrier->crashed, "zero-distance order failed");
	for (bool checkValidity : {true, false})
	{
		VehicleMission occupied;
		occupied.setPathTo(state, *carrier, {1, 0, 1}, 50, checkValidity, true);
		TEST_REQUIRE(occupied.cancelled && !carrier->crashed, "occupied target crashed the flyer");
	}
	type->type = VehicleType::Type::UFO;
	VehicleMission ufo;
	ufo.setPathTo(state, *carrier, target, 50, true, true);
	TEST_REQUIRE(ufo.cancelled && !carrier->crashed, "boxed-in UFO became a recovery site");
	type->type = VehicleType::Type::Flying;

	carrier->addMission(state,
	                    VehicleMission::gotoLocation(state, *carrier, target, false, false, 1));
	TEST_REQUIRE(!carrier->missions.empty() && !carrier->missions.front().cancelled &&
	                 carrier->missions.front().reRouteAttempts == 0 && !carrier->crashed,
	             "boxed-in flyer must spend the last retry before giving up");
	TEST_REQUIRE(carrier->carriedVehicle == tow && tow->carriedByVehicle == carrier &&
	                 tow->crashed && !tow->falling,
	             "tow released before giving up");
	int turboTiles = 0;
	carrier->getNewGoal(state, turboTiles);
	carrier->getNewGoal(state, turboTiles);
	TEST_REQUIRE(carrier->missions.empty(), "boxed-in flyer did not give up");
	TEST_CHECK(carrier->crashed && carrier->smokeDoodad && !carrier->isDead(),
	           "boxed-in carrier did not become recoverable on give-up");
	TEST_CHECK(!carrier->carriedVehicle && !tow->carriedByVehicle, "tow still linked on give-up");
	TEST_CHECK(!tow->crashed && tow->falling && !tow->isDead(), "released vehicle did not fall");
	return true;
}

// Where an idle flyer dodges to when these shots threaten it, fired in the given order.
static Vec3<float> dodgeFrom(const std::vector<int> &shots, bool firstHasLowerAddress)
{
	GameState state;
	state.city_common_image_list = mksp<CityCommonImageList>();
	auto city = mksp<City>();
	city->id = "CITYMAP_TEST";
	state.cities[city->id] = city;
	state.current_city = {&state, city->id};
	city->size = {9, 9, 9};
	city->initCity(state);
	auto type = mksp<VehicleType>();
	type->type = VehicleType::Type::Flying;
	type->size[0.0f] = {1, 1, 1};
	type->health = 100;
	type->top_speed = 10;
	type->weight = 1;
	type->aggressiveness = 1;
	state.vehicle_types["VEHICLETYPE_FLYER"] = type;
	StateRef<VehicleType> flyer{&state, "VEHICLETYPE_FLYER"};
	auto firer = city->placeVehicle(state, flyer, {}, {0.5f, 0.5f, 2.5f}, 0.0f);
	auto target = city->placeVehicle(state, flyer, {}, {4.5f, 4.5f, 6.5f}, 0.0f);
	target->attackMode = Vehicle::AttackMode::Evasive;

	// Shot 0 comes from the west, shot 1 from the east.
	std::vector<sp<Projectile>> made;
	for (size_t i = 0; i < shots.size(); i++)
	{
		made.push_back(mksp<Projectile>());
	}
	std::sort(made.begin(), made.end());
	if (!firstHasLowerAddress)
	{
		std::reverse(made.begin(), made.end());
	}
	for (size_t i = 0; i < shots.size(); i++)
	{
		auto &shot = *made[i];
		shot.firerVehicle = {&state, firer};
		const float heading = shots[i] == 0 ? 1.0f : -1.0f;
		shot.position = target->position + Vec3<float>{-2 * heading, 0, 0.1f};
		shot.velocity = {100 * heading, 0, 0};
		shot.lifetime = 1000;
		city->projectiles.insert(city->projectiles.end(), made[i]);
	}
	target->update(state, 1);
	return target->missions.empty() ? target->position
	                                : Vec3<float>(target->missions.front().targetLocation);
}

static bool test_dodges_first_fired_shot()
{
	const auto west = dodgeFrom({0}, true), east = dodgeFrom({1}, true);
	TEST_REQUIRE(west != east, "the two shots must call for different dodges");
	for (bool lower : {true, false})
	{
		TEST_CHECK(dodgeFrom({0, 1}, lower) == west,
		           "western shot was fired first, but the craft dodged the later one");
		TEST_CHECK(dodgeFrom({1, 0}, lower) == east,
		           "eastern shot was fired first, but the craft dodged the later one");
	}
	return true;
}

static bool test_alien_exposure_threshold()
{
	// UFO2P uses inclusive rand16(100) < moved_count * 5.
	TEST_REQUIRE(Base::alienExposureRollSucceeds(4, 1), "one alien roll 4");
	TEST_REQUIRE(!Base::alienExposureRollSucceeds(5, 1), "one alien roll 5");
	TEST_REQUIRE(Base::alienExposureRollSucceeds(99, 20), "twenty aliens roll 99");
	TEST_REQUIRE(!Base::alienExposureRollSucceeds(100, 20), "twenty aliens roll 100");
	TEST_REQUIRE(!Base::alienExposureRollSucceeds(0, 0), "zero aliens never exposes");
	return true;
}

static bool test_known_base_slot_selection()
{
	std::array<bool, GameState::UFO2P_BASE_SLOT_COUNT> active{};
	std::array<bool, GameState::UFO2P_BASE_SLOT_COUNT> known{};
	active[2] = true;
	known[2] = true;
	active[14] = true;
	known[14] = true;
	known[1] = true; // Inactive slots must be ignored.

	TEST_REQUIRE(GameState::selectKnownBaseSlot(active, known, 3) == 14, "cyclic scan from slot 3");
	TEST_REQUIRE(GameState::selectKnownBaseSlot(active, known, 15) == 2,
	             "cyclic scan wraps at slot 15");
	TEST_REQUIRE(GameState::selectKnownBaseSlot(active, known, 14) == 14,
	             "start slot is considered first");
	active[2] = false;
	active[14] = false;
	TEST_REQUIRE(GameState::selectKnownBaseSlot(active, known, 0) == -1, "no active known base");
	return true;
}

static bool test_ufo2p_base_slot_allocation()
{
	GameState state;
	auto slot0 = mksp<Base>();
	slot0->ufo2pSlot = 0;
	state.player_bases["BASE_1"] = slot0;
	auto slot2 = mksp<Base>();
	slot2->ufo2pSlot = 2;
	state.player_bases["BASE_3"] = slot2;
	TEST_REQUIRE(state.allocateUfo2pBaseSlot() == 1, "first unused slot should be 1");
	state.player_bases.erase("BASE_1");
	TEST_REQUIRE(state.allocateUfo2pBaseSlot() == 0, "destroyed base slot should be reusable");
	return true;
}

static bool test_select_dimension_exit_portal()
{
	TEST_REQUIRE(Vehicle::selectDimensionExitPortal(0, 3) == 0, "index 0 of 3");
	TEST_REQUIRE(Vehicle::selectDimensionExitPortal(2, 3) == 2, "index 2 of 3");
	TEST_REQUIRE(Vehicle::selectDimensionExitPortal(3, 3) == -1, "index 3 of 3 is out of range");
	TEST_REQUIRE(Vehicle::selectDimensionExitPortal(-1, 3) == -1, "unset index");
	TEST_REQUIRE(Vehicle::selectDimensionExitPortal(0, 0) == -1, "empty portal list");
	TEST_REQUIRE(Vehicle::selectDimensionExitPortal(1, 1) == -1, "index 1 of 1 is out of range");
	return true;
}

static bool test_noop_get_next_destination()
{
	GameState state;
	Vehicle v;
	Vec3<float> dest{9, 9, 9};
	float facing = 7.0f;
	int turbo = 11;

	VehicleMission teleport;
	teleport.type = VehicleMission::MissionType::Teleport;
	TEST_REQUIRE(!teleport.getNextDestination(state, v, dest, facing, turbo),
	             "Teleport getNextDestination should return false");
	TEST_REQUIRE(dest == Vec3<float>(9, 9, 9), "Teleport wrote dest");
	TEST_REQUIRE(facing == 7.0f, "Teleport wrote facing");
	TEST_REQUIRE(turbo == 11, "Teleport wrote turbo");

	VehicleMission recover;
	recover.type = VehicleMission::MissionType::RecoverVehicle;
	TEST_REQUIRE(!recover.getNextDestination(state, v, dest, facing, turbo),
	             "RecoverVehicle getNextDestination should return false");
	TEST_REQUIRE(dest == Vec3<float>(9, 9, 9), "RecoverVehicle wrote dest");
	return true;
}

int main(int argc, char **argv)
{
	if (config().parseOptions(argc, argv))
	{
		return EXIT_FAILURE;
	}
	applyDeterministicTestConfig();
	return runTestSuite({
	    {"factories", test_factories},
	    {"incursion_threshold_and_scatter", test_incursion_threshold_and_scatter},
	    {"subversion_completion_exposes_base_without_takeover",
	     test_subversion_completion_exposes_base_without_takeover},
	    {"ground_footprint_tiles", test_ground_footprint_tiles},
	    {"boxed_in_flyer_releases_tow", test_boxed_in_flyer_releases_tow},
	    {"dodges_first_fired_shot", test_dodges_first_fired_shot},
	    {"alien_exposure_threshold", test_alien_exposure_threshold},
	    {"known_base_slot_selection", test_known_base_slot_selection},
	    {"ufo2p_base_slot_allocation", test_ufo2p_base_slot_allocation},
	    {"select_dimension_exit_portal", test_select_dimension_exit_portal},
	    {"noop_get_next_destination", test_noop_get_next_destination},
	});
}
