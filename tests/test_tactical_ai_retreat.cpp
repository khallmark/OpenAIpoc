#include "framework/configfile.h"
#include "game/state/battle/ai/tacticalaivanilla.h"
#include "game/state/battle/ai/unitailowmorale.h"
#include "tests/test_helpers.h"
#include <cmath>
#include <vector>

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

// TACP 0x9BF90: 1 - (side standing x squad health x squad morale) ^ x, with x = 1 after 3,600
// original ticks for every AI squad when the squad expects an even fight
static bool test_withdraw_chance()
{
	struct Case
	{
		int total, active, maxHealth, health, morale, squads;
		float ticks, want;
	};
	const std::vector<Case> cases = {
	    {10, 10, 80, 80, 100, 1, 3600, 0.0f},  {10, 5, 80, 80, 100, 1, 3600, 0.5f},
	    {10, 10, 80, 20, 100, 1, 3600, 0.75f}, {10, 10, 80, 80, 60, 1, 3600, 0.4f},
	    {4, 2, 100, 50, 50, 2, 7200, 0.875f},  {4, 1, 100, 100, 100, 3, 5400, 0.5f},
	    {4, 1, 100, 100, 100, 1, 1800, 0.5f},  {4, 4, 100, 100, 0, 1, 1, 1.0f},
	    {0, 0, 0, 0, 0, 0, 3600, 0.0f},
	};
	for (const auto &c : cases)
	{
		const float got = TacticalAIVanilla::withdrawChance(c.total, c.active, c.maxHealth,
		                                                    c.health, c.morale, c.squads, c.ticks);
		TEST_CHECK(std::abs(got - c.want) < 0.0001f,
		           "{0}/{1} standing, health {2}/{3}, morale {4}, {5} squads: {6}, want {7}",
		           c.active, c.total, c.health, c.maxHealth, c.morale, c.squads, got, c.want);
	}
	return true;
}

static bool test_panic_run_farther_from_enemy()
{
	const Vec3<float> enemy{0.0f, 0.0f, 0.0f};
	const Vec3<float> current{4.0f, 0.0f, 0.0f};
	TEST_REQUIRE(UnitAILowMorale::isFartherFromEnemy({8.0f, 0.0f, 0.0f}, current, enemy),
	             "farther block rejected");
	TEST_REQUIRE(!UnitAILowMorale::isFartherFromEnemy({2.0f, 0.0f, 0.0f}, current, enemy),
	             "closer block accepted");
	TEST_REQUIRE(!UnitAILowMorale::isFartherFromEnemy(current, current, enemy),
	             "same-distance block accepted");
	TEST_REQUIRE(!UnitAILowMorale::isFartherFromEnemy({0.0f, 4.0f, 0.0f}, current, enemy),
	             "moving sideways to an equidistant block is not retreating");

	// The higher block is closer in XY, but farther in 3D. Distances are relative to the
	// enemy, not the origin.
	const Vec3<float> threat{2.0f, -3.0f, 1.0f};
	const Vec3<float> low{5.0f, -7.0f, 1.0f};
	const Vec3<float> high{2.0f, -3.0f, 7.0f};
	TEST_REQUIRE(UnitAILowMorale::isFartherFromEnemy(high, low, threat),
	             "vertical separation should make the higher block farther away");
	TEST_REQUIRE(!UnitAILowMorale::isFartherFromEnemy(low, high, threat),
	             "the return move should approach the enemy");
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
	    {"withdraw_chance", test_withdraw_chance},
	    {"panic_run_farther_from_enemy", test_panic_run_farther_from_enemy},
	});
}
