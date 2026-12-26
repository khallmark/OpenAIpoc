// Shots at the ruins around the human city, with a stand-in for the 3D view that knows them.
#include "framework/configfile.h"
#include "framework/framework.h"
#include "game/state/city/city.h"
#include "game/state/city/vehicle.h"
#include "game/state/gamestate.h"
#include "game/state/rules/city/citycommonimagelist.h"
#include "game/state/shared/organisation.h"
#include "game/state/shared/projectile.h"
#include "game/state/tilemap/tilemap.h"
#include "tests/test_helpers.h"
#include <cmath>
#include <filesystem>
#include <glm/geometric.hpp>
#include <random>

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

namespace
{
sp<GameState> g_state;
constexpr int POWER = 80;
// Above the edges of the map, where the city has nothing.
const Vec3<float> start{137.5f, 70.5f, 11.5f}, west{2.5f, 70.5f, 11.5f};

// Fires from the edge of the city outwards. Returns how far the shot came.
float fire(City &city, int power = POWER, Vec3<float> from = start)
{
	const Vec3<float> way{from.x < 70 ? -1 : 1, 0, 0};
	auto &state = *g_state;
	StateRef<Vehicle> firer;
	for (auto &[id, vehicle] : state.vehicles)
	{
		if (vehicle->owner == state.getPlayer())
			firer = {&state, id};
	}
	auto shot = mksp<Projectile>(Projectile::Type::Beam, firer, StateRef<Vehicle>{},
	                             from + way * 40.0f, from, way * 600.0f, 0, 100000.0f, power, 0, 0,
	                             4, std::list<sp<Image>>{}, nullptr, StateRef<DoodadType>{},
	                             state.city_common_image_list->projectileVoxelMap, 0,
	                             std::list<StateRef<VEquipmentType>>{}, true);
	city.map->addObjectToMap(shot);
	city.projectiles.push_back(shot);
	for (int tick = 0; tick < 2000 && !city.projectiles.empty(); tick++)
		city.update(state, 1);
	TEST_CHECK(city.projectiles.empty(), "The shot never ended");
	city.projectiles.clear();
	return shot->position.x;
}

// A wall across the way, some tiles past the end of the map.
auto wall(float x, City::Struck struck)
{
	return [x, struck](Vec3<float> from, Vec3<float> to, int, Vec3<float> &at)
	{
		if ((from.x - x) * (to.x - x) > 0)
			return City::Struck::Nothing;
		at = from + (to - from) * ((x - from.x) / (to.x - from.x));
		return struck;
	};
}

bool test_ruins_cost_nothing()
{
	auto &state = *g_state;
	auto &city = *state.cities["CITYMAP_HUMAN"];
	const float edge = float(city.size.x), ruin = edge + 3.6f;
	TEST_REQUIRE(fire(city) < edge && city.ruinHits.empty(),
	             "Without ruins a shot must end with the map");

	const auto total = [&]
	{
		std::vector<float> all{
		    float(state.weekScore.getTotal()), float(state.totalScore.getTotal()),
		    float(state.weekScore.cityDamage), float(state.getPlayer()->balance)};
		for (auto &[id, org] : state.organisations)
			for (auto &[other, relation] : org->current_relations)
				all.push_back(relation);
		return all;
	};
	const auto before = total();
	city.outside = wall(ruin, City::Struck::Ground);
	TEST_CHECK(std::abs(fire(city) - ruin) < .01f && city.ruinHits.empty(),
	           "The ground must stop a shot and keep no record");
	city.outside = wall(ruin, City::Struck::Ruin);
	TEST_CHECK(std::abs(fire(city, 0) - ruin) < .01f && city.ruinHits.empty(),
	           "A shot that does no damage must keep no record");
	city.outside = wall(-3.6f, City::Struck::Ground);
	TEST_CHECK(std::abs(fire(city, POWER, west) + 3.6f) < .01f,
	           "A shot must also leave the map to the west");
	for (auto struck : {City::Struck::Ruin, City::Struck::Collapse})
	{
		city.outside = wall(ruin, struck);
		fire(city);
	}
	city.outside = nullptr;
	TEST_REQUIRE(city.ruinHits.size() == 2, "Expected two hits, got {0}", city.ruinHits.size());
	for (const auto &hit : city.ruinHits)
		TEST_CHECK(glm::length(hit.position - Vec3<float>{ruin, start.y, start.z}) < .01f &&
		               hit.power == POWER,
		           "Wrong hit: {0} with {1}", hit.position, hit.power);
	TEST_CHECK(total() == before, "A hit on the ruins changed the score, money or relations");
	return true;
}

bool test_ruins_stay_broken()
{
	auto &state = *g_state;
	auto &hits = state.cities["CITYMAP_HUMAN"]->ruinHits;
	hits = {{{143.25f, 70.5f, 2.75f}, 80}, {{-6.5f, 12.125f, 1.5f}, 25}};
	const auto path = std::filesystem::temp_directory_path() /
	                  ("openapoc-ruins-" + std::to_string(std::random_device{}()));
	TEST_REQUIRE(state.saveGame(path.string()), "Could not save");
	GameState loaded;
	const bool success = loaded.loadGame(path.string());
	std::filesystem::remove(path);
	TEST_REQUIRE(success, "Could not load");
	const auto &kept = loaded.cities["CITYMAP_HUMAN"]->ruinHits;
	TEST_REQUIRE(kept.size() == hits.size(), "{0} of {1} hits are left", kept.size(), hits.size());
	for (size_t i = 0; i < hits.size(); i++)
		TEST_CHECK(kept[i].position == hits[i].position && kept[i].power == hits[i].power,
		           "Hit {0} came back as {1} with {2}", i, kept[i].position, kept[i].power);
	return true;
}
} // namespace

int main(int argc, char **argv)
{
	config().addPositionalArgument("common", "Common gamestate to load");
	config().addPositionalArgument("gamestate", "Gamestate to load");
	if (config().parseOptions(argc, argv))
		return EXIT_FAILURE;
	applyDeterministicTestConfig();

	Framework fw("OpenApoc", false);
	g_state = mksp<GameState>();
	if (!loadStartedGameState(*g_state, config().getString("common"),
	                          config().getString("gamestate")))
		return EXIT_FAILURE;
	const int rc = runTestSuite({
	    {"ruins_cost_nothing", test_ruins_cost_nothing},
	    {"ruins_stay_broken", test_ruins_stay_broken},
	});
	g_state.reset();
	return rc;
}
