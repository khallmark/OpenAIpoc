// Craft gunnery in the city: scatter, reload, speed, reach, range and lead.
//
// Every expected figure comes from UFO2P.EXE (ISO, not the Pentium "4" pair). The scatter, speed
// and reach figures were read back from the original routines run in an emulator (0x5C284,
// 0x5444C and 0x54A28), not from this engine.
#include "framework/framework.h"
#include "game/state/city/city.h"
#include "game/state/city/vehicle.h"
#include "game/state/city/vequipment.h"
#include "game/state/gamestate.h"
#include "game/state/rules/city/vehicletype.h"
#include "game/state/rules/city/vequipmenttype.h"
#include "game/state/shared/organisation.h"
#include "game/state/shared/projectile.h"
#include "game/state/tilemap/tilemap.h"
#include "test_helpers.h"
#include <algorithm>
#include <cmath>
#include <glm/glm.hpp>
#include <map>

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

namespace
{

constexpr int RELOAD_UNIT = TICKS_PER_SECOND / 18;

StateRef<VEquipmentType> findWeapon(GameState &state, int speed, int damage, int range)
{
	for (auto &[id, type] : state.vehicle_equipment)
	{
		if (type->type == EquipmentSlotType::VehicleWeapon && type->speed == speed &&
		    type->damage == damage && type->range == range)
			return {&state, id};
	}
	return {};
}

StateRef<VEquipmentType> findModule(GameState &state, int modifier)
{
	for (auto &[id, type] : state.vehicle_equipment)
	{
		if (type->type == EquipmentSlotType::VehicleGeneral && type->accuracy_modifier == modifier)
			return {&state, id};
	}
	return {};
}

sp<VEquipment> addEquipment(GameState &state, sp<Vehicle> craft, StateRef<VEquipmentType> type)
{
	auto item = mksp<VEquipment>();
	item->type = type;
	item->owner = {&state, craft};
	item->ammo = type->max_ammo;
	craft->equipment.push_back(item);
	return item;
}

sp<Vehicle> spawn(GameState &state, const UString &name, Vec3<float> position)
{
	const UString id = "VEHICLETYPE_TEST_" + name;
	auto type = mksp<VehicleType>();
	type->type = VehicleType::Type::UFO;
	type->health = 100;
	type->top_speed = 100;
	type->size[0.0f] = {1, 1, 1};
	state.vehicle_types[id] = type;
	auto craft = state.current_city->createVehicle(state, {&state, id}, state.getAliens());
	craft->leaveBuilding(state, position);
	craft->velocity = {0, 0, 0};
	return craft;
}

// High over the city, so nothing is in the way
Vec3<float> firingPoint(GameState &state)
{
	auto size = state.current_city->map->size;
	return {size.x / 2 + 0.5f, size.y / 2 + 0.5f, size.z - 1.5f};
}

sp<Projectile> shoot(GameState &state, sp<VEquipment> weapon, Vec3<float> offsetVoxels,
                     StateRef<Vehicle> target = {})
{
	state.current_city->projectiles.clear();
	weapon->weaponState = VEquipment::WeaponState::Ready;
	weapon->ammo = weapon->type->max_ammo;
	weapon->fire(state, weapon->owner->getMuzzleLocation() + offsetVoxels / VELOCITY_SCALE_CITY,
	             target);
	return state.current_city->projectiles.empty() ? nullptr
	                                               : state.current_city->projectiles.back();
}

// Sideways spread of shots at a point straight ahead, in thousandths of the distance
float spread(GameState &state, sp<VEquipment> weapon, StateRef<Vehicle> target = {})
{
	constexpr int SHOTS = 4000;
	double total = 0;
	for (int i = 0; i < SHOTS; i++)
	{
		auto shot = shoot(state, weapon, {500, 0, 0}, target);
		const double side = shot->velocity.y / shot->velocity.x;
		total += side * side;
	}
	return float(std::sqrt(total / SHOTS) * 1000);
}

bool test_scatter(GameState &state)
{
	auto craft = spawn(state, "SCATTER", firingPoint(state));
	auto cloaked = spawn(state, "CLOAKED", firingPoint(state) + Vec3<float>{10, 0, 0});
	auto weapon = addEquipment(state, craft, findWeapon(state, 30, 40, 600));
	auto near = [](float actual, float expected)
	{ return std::abs(actual - expected) <= expected * 0.06f + 0.01f; };

	// UFO2P 0x5C1B0 turns "no control module" into no scatter at all, cloaked target or not
	TEST_CHECK(near(spread(state, weapon), 0), "bare craft spread {0}", spread(state, weapon));
	cloaked->cloakTicksAccumulated = CLOAK_TICKS_REQUIRED_VEHICLE;
	TEST_CHECK(near(spread(state, weapon, {&state, cloaked}), 0), "bare craft, cloaked target");

	addEquipment(state, craft, findModule(state, 50));
	const std::pair<float, float> bySpeed[] = {{0, 15},  {30, 17}, {59, 17}, {60, 20},
	                                           {66, 20}, {67, 23}, {80, 23}};
	for (auto [speed, expected] : bySpeed)
	{
		craft->velocity = {speed, 0, 0};
		const float actual = spread(state, weapon);
		TEST_CHECK(near(actual, expected), "speed {0}: spread {1}, original {2}", speed, actual,
		           expected);
	}
	craft->velocity = {0, 0, 0};
	const float hidden = spread(state, weapon, {&state, cloaked});
	TEST_CHECK(near(hidden, 105), "cloaked target: spread {0}, original 105", hidden);

	// 30%, 20% and 10% modules count for 30/1 + 20/2 + 10/3
	craft->equipment.pop_back();
	for (int modifier : {90, 80, 70})
		addEquipment(state, craft, findModule(state, modifier));
	TEST_CHECK(craft->getAccuracy() == 43, "stacked modules {0}, original 43",
	           craft->getAccuracy());
	const float stacked = spread(state, weapon);
	TEST_CHECK(near(stacked, 12), "stacked modules: spread {0}, original 12", stacked);
	cloaked->removeFromMap(state);
	craft->removeFromMap(state);
	return true;
}

bool test_reload(GameState &state)
{
	auto craft = spawn(state, "RELOAD", firingPoint(state));
	auto weapon = addEquipment(state, craft, findWeapon(state, 30, 40, 600));
	// fire_delay 17: half of it, 8, plus an even roll of 0 to 17
	std::map<int, int> seen;
	double total = 0;
	for (int i = 0; i < 4000; i++)
	{
		shoot(state, weapon, {500, 0, 0});
		seen[weapon->reloadTime]++;
		total += weapon->reloadTime;
	}
	TEST_CHECK(seen.begin()->first == 8 * RELOAD_UNIT, "shortest {0}", seen.begin()->first);
	TEST_CHECK(seen.rbegin()->first == 25 * RELOAD_UNIT, "longest {0}", seen.rbegin()->first);
	TEST_CHECK(seen.size() == 18, "{0} different waits, original 18", seen.size());
	TEST_CHECK(std::abs(total / 4000 / RELOAD_UNIT - 16.5) < 0.4, "mean {0}",
	           total / 4000 / RELOAD_UNIT);
	craft->removeFromMap(state);
	return true;
}

bool test_flight(GameState &state)
{
	auto craft = spawn(state, "FLIGHT", firingPoint(state));
	// The laser defence: speed 38, life 280
	auto weapon = addEquipment(state, craft, findWeapon(state, 38, 8, 128));
	// Aim, and the longest-axis distance at which that life runs out. The original charges 2 for a
	// voxel along the longest axis, and more for one that also moves along the others.
	const std::pair<Vec3<float>, float> flights[] = {
	    {{-100, 0, 0}, 280 / 2.f},    {{-100, 100, 0}, 280 / 3.f},    {{-100, 50, 0}, 280 / 2.5f},
	    {{-100, 0, -50}, 280 / 3.5f}, {{-100, 100, -50}, 280 / 4.5f}, {{-50, 0, -100}, 280 / 3.5f},
	    {{-20, 60, -100}, 280 / 4.f}};
	for (auto &[aim, reach] : flights)
	{
		auto shot = shoot(state, weapon, aim);
		const auto start = shot->position;
		auto longest = [&]
		{
			auto moved = glm::abs((shot->position - start) * VELOCITY_SCALE_CITY);
			return std::max({moved.x, moved.y, moved.z});
		};
		int ticks = 0;
		float early = 0;
		while (shot->tileObject && ticks < 10000)
		{
			shot->update(state, 1);
			if (++ticks == 6)
				early = longest();
		}
		// 38 x 18 voxels a second
		TEST_CHECK(std::abs(early - 28.5f) < 0.2f,
		           "aim {0},{1},{2}: {3} voxels in 6 ticks, original 28.5", aim.x, aim.y, aim.z,
		           early);
		TEST_CHECK(std::abs(longest() - reach) < 5, "aim {0},{1},{2}: reach {3}, original {4}",
		           aim.x, aim.y, aim.z, longest(), reach);
	}
	craft->removeFromMap(state);
	return true;
}

bool test_range_and_lead(GameState &state)
{
	auto craft = spawn(state, "RANGE", firingPoint(state));
	addEquipment(state, craft, findWeapon(state, 28, 20, 300));
	const auto muzzle = craft->getMuzzleLocation();
	auto aim = [&](Vec3<float> voxels, Vec3<float> velocity = {0, 0, 0})
	{
		auto target = muzzle + voxels / VELOCITY_SCALE_CITY;
		auto weapon = craft->getFirstFiringWeapon(state, target, true, velocity);
		return std::pair{bool(weapon), (target - muzzle) * VELOCITY_SCALE_CITY};
	};
	// The range check looks at the longest axis alone, and stops one voxel short
	TEST_CHECK(aim({290, 290, 0}).first, "290,290 is within a range of 300");
	TEST_CHECK(!aim({301, 0, 0}).first, "301 is out of a range of 300");
	TEST_CHECK(!aim({300, 0, 0}).first, "300 is out of a range of 300");

	// 200 voxels at speed 28 is 7 whole reload units, 7/18 of a second. A target doing 36 a
	// quarter second covers 56 voxels in that time.
	const auto led = aim({200, 0, 0}, {0, 36, 0});
	TEST_CHECK(led.first && glm::length(led.second - Vec3<float>{200, 56, 0}) < 0.5f,
	           "lead {0},{1},{2}, original 200,56,0", led.second.x, led.second.y, led.second.z);
	return true;
}

sp<GameState> g_state;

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
	g_state = mksp<GameState>();
	if (!loadStartedGameState(*g_state, config().getString("common"),
	                          config().getString("gamestate")))
	{
		return EXIT_FAILURE;
	}
	const int rc = runTestSuite({
	    {"scatter", [] { return test_scatter(*g_state); }},
	    {"reload", [] { return test_reload(*g_state); }},
	    {"flight", [] { return test_flight(*g_state); }},
	    {"range_and_lead", [] { return test_range_and_lead(*g_state); }},
	});
	g_state.reset();
	return rc;
}
