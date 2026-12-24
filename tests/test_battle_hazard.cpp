#include "framework/configfile.h"
#include "game/state/battle/battle.h"
#include "game/state/battle/battledoor.h"
#include "game/state/battle/battlehazard.h"
#include "game/state/battle/battlemappart.h"
#include "game/state/battle/battlescanner.h"
#include "game/state/battle/battleunit.h"
#include "game/state/gamestate.h"
#include "game/state/rules/aequipmenttype.h"
#include "game/state/tilemap/tilemap.h"
#include "tests/test_helpers.h"

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

static bool test_fire_hazard_item_resist()
{
	// TACP FUN_0007c110: factor=(dl+19)/20; overlay 1 is power 10 → factor 1.
	TEST_REQUIRE(AEquipmentType::fireHazardDamage(10, 0) == 1, "Megapol resist 0 takes 1");
	TEST_REQUIRE(AEquipmentType::fireHazardDamage(10, 50) == 1, "Marsec resist 50 still takes 1");
	TEST_REQUIRE(AEquipmentType::fireHazardDamage(10, 100) == 0, "X-COM resist 100 takes 0");
	TEST_REQUIRE(AEquipmentType::fireHazardDamage(10, 200) == -1, "resist 200 delta is -1");
	return true;
}

static bool test_fire_overlay_boundaries()
{
	BattleHazard hazard;
	TEST_REQUIRE(hazard.fireOverlay == 0, "a new hazard must have no active fire overlay");
	for (int stage = 0; stage < 64; stage++)
	{
		const auto encoded = BattleHazard::encodeFireOverlay(stage);
		TEST_REQUIRE(encoded == 0x80 + stage && BattleHazard::fireOverlayStage(encoded) == stage,
		             "fire overlay did not round-trip stage {0}", stage);
	}
	TEST_REQUIRE(BattleHazard::encodeFireOverlay(64) == 0x80, "stage overflow must wrap");
	TEST_REQUIRE(BattleHazard::fireOverlayStage(0xff) == -1, "all bits set is not fire");

	// An explicit zero in the table must stop progression even if a live stage follows it.
	const std::vector<int> power = {5, 0, 15};
	TEST_REQUIRE(BattleHazard::fireOverlayPower({}, 0x80) == 0, "empty fire power table");
	TEST_REQUIRE(BattleHazard::fireOverlayPower(power, 0x83) == 0, "past the last stage");
	for (uint8_t initial : {0x40, 0x80, 0x81})
	{
		uint8_t overlay = initial;
		TEST_REQUIRE(!BattleHazard::advanceFireOverlay(power, overlay) && overlay == 0,
		             "overlay {0} must extinguish and clear", initial);
	}
	return true;
}

static bool test_fire_overlay_terrain_threshold()
{
	// FUN_0007b3dc compares the six-bit stage directly against fire_burn_time.
	TEST_REQUIRE(!BattleMapPart::fireStageBurns(4, 5), "stage below burn time");
	TEST_REQUIRE(BattleMapPart::fireStageBurns(5, 5), "stage at burn time");
	TEST_REQUIRE(BattleMapPart::fireStageBurns(26, 5), "late stage burns");
	TEST_REQUIRE(!BattleMapPart::fireStageBurns(26, 255), "255 remains immune");
	TEST_REQUIRE(!BattleMapPart::fireStageBurns(-1, 0), "non-fire overlay cannot burn");
	return true;
}

static bool test_fire_scheduler_state_machine()
{
	unsigned accumulatedTicks = 0;
	TEST_REQUIRE(Battle::consumeVanillaFireTicks(accumulatedTicks, 3) == 0 && accumulatedTicks == 3,
	             "partial vanilla fire tick");
	TEST_REQUIRE(Battle::consumeVanillaFireTicks(accumulatedTicks, 1) == 1 && accumulatedTicks == 0,
	             "one vanilla fire tick");
	TEST_REQUIRE(Battle::consumeVanillaFireTicks(accumulatedTicks, 7) == 1 && accumulatedTicks == 3,
	             "batched vanilla fire ticks");

	TEST_REQUIRE(Battle::fireRowsPerVanillaTick(100, 10) == 13, "100x10 row batch");
	TEST_REQUIRE(Battle::fireRowsPerVanillaTick(8, 8) == 0, "8x8 preserves zero row batch");
	TEST_REQUIRE(Battle::fireRowsPerVanillaTick(8, 9) == 1, "8x9 one row batch");
	TEST_REQUIRE(Battle::fireRowsPerVanillaTick(17, 17) == 4, "17x17 four row batch");
	TEST_REQUIRE(Battle::fireRowsPerVanillaTick(0, 10) == 0, "empty map row batch");

	struct FireEvent
	{
		bool contact;
		int y;
		int z;
	};
	std::vector<FireEvent> events;
	int scheduledY = 11;
	int scheduledZ = 11;
	unsigned scheduledCounter = 36;
	Battle::runFireSchedulerTicks(
	    1, 12, 12, scheduledY, scheduledZ, scheduledCounter, [&](int y, int z)
	    { events.push_back({false, y, z}); }, [&]() { events.push_back({true, -1, -1}); });
	TEST_REQUIRE(events.size() == 3, "two rows then contact");
	TEST_REQUIRE(!events[0].contact && events[0].y == 11 && events[0].z == 11,
	             "first scheduled row");
	TEST_REQUIRE(!events[1].contact && events[1].y == 0 && events[1].z == 0,
	             "wrapped scheduled row");
	TEST_REQUIRE(events[2].contact, "contact follows row progression");
	TEST_REQUIRE(scheduledY == 1 && scheduledZ == 0, "scheduled cursor persists");
	TEST_REQUIRE(scheduledCounter == 1, "scheduled contact resets then increments");

	events.clear();
	scheduledY = 12;
	scheduledZ = 12;
	scheduledCounter = 0;
	Battle::runFireSchedulerTicks(
	    1, 12, 12, scheduledY, scheduledZ, scheduledCounter,
	    [&](int y, int z) { events.push_back({false, y, z}); }, []() {});
	TEST_REQUIRE(!events.empty() && events[0].y == 0 && events[0].z == 0,
	             "stale cursors normalize before processing");

	events.clear();
	scheduledCounter = 36;
	Battle::runFireSchedulerTicks(
	    1, 8, 8, scheduledY, scheduledZ, scheduledCounter, [&](int y, int z)
	    { events.push_back({false, y, z}); }, [&]() { events.push_back({true, -1, -1}); });
	TEST_REQUIRE(events.size() == 1 && events[0].contact,
	             "zero-row map still performs contact pass");

	int turnBasedContacts = 0;
	scheduledCounter = 0;
	Battle::runFireSchedulerTicks(
	    400, 8, 8, scheduledY, scheduledZ, scheduledCounter, [](int, int) {},
	    [&]() { turnBasedContacts++; });
	TEST_REQUIRE(turnBasedContacts == 11, "400-iteration TB contact count {0}", turnBasedContacts);
	TEST_REQUIRE(scheduledCounter == 4, "400-iteration TB counter phase {0}", scheduledCounter);

	int rowY = 0;
	int rowZ = 0;
	Battle::advanceFireRowCursor(3, 2, rowY, rowZ);
	TEST_REQUIRE(rowY == 1 && rowZ == 0, "cursor first row");
	Battle::advanceFireRowCursor(3, 2, rowY, rowZ);
	Battle::advanceFireRowCursor(3, 2, rowY, rowZ);
	TEST_REQUIRE(rowY == 0 && rowZ == 1, "cursor wraps Y");
	Battle::advanceFireRowCursor(3, 2, rowY, rowZ);
	Battle::advanceFireRowCursor(3, 2, rowY, rowZ);
	Battle::advanceFireRowCursor(3, 2, rowY, rowZ);
	TEST_REQUIRE(rowY == 0 && rowZ == 0, "cursor wraps Z");

	unsigned counter = 0;
	for (int tick = 0; tick < 36; tick++)
	{
		TEST_REQUIRE(!Battle::advanceFireContactCounter(counter), "early contact pass at tick {0}",
		             tick);
	}
	TEST_REQUIRE(counter == 36, "contact counter before threshold {0}", counter);
	TEST_REQUIRE(Battle::advanceFireContactCounter(counter), "counter 0x24 contact pass");
	TEST_REQUIRE(counter == 1, "counter resets then increments");
	return true;
}

static bool test_fire_scheduler_in_battle()
{
	GameState state;
	Battle battle;
	battle.map.reset(
	    new TileMap({1, 12, 6}, VELOCITY_SCALE_BATTLE, {24, 24, 20}, {{TileObject::Type::Hazard}}));
	state.fireHazardPowerTable = {5, 10};
	auto fire = mksp<BattleHazard>();
	fire->position = {0.5f, 1.5f, 0.5f};
	fire->fireOverlay = BattleHazard::encodeFireOverlay(0);
	battle.hazards.insert(fire);
	battle.map->addObjectToMap(fire);
	battle.updateFireScheduler(state, 7);
	TEST_REQUIRE(fire->tileObject && battle.fireSchedulerRowY == 1, "row one visited too soon");
	battle.updateFireScheduler(state, 1);
	TEST_REQUIRE(!fire->tileObject && battle.hazards.empty(), "unsupported fire did not go out");
	battle.mode = Battle::Mode::TurnBased;
	battle.updateFireScheduler(state, 144);
	TEST_REQUIRE(battle.fireSchedulerRowY == 2 && battle.fireSchedulerContactCounter == 2,
	             "real-time scheduler ran during a turn");
	return true;
}

int main(int argc, char **argv)
{
	if (config().parseOptions(argc, argv))
		return EXIT_FAILURE;
	return runTestSuite({
	    {"fire_hazard_item_resist", test_fire_hazard_item_resist},
	    {"fire_overlay_boundaries", test_fire_overlay_boundaries},
	    {"fire_overlay_terrain_threshold", test_fire_overlay_terrain_threshold},
	    {"fire_scheduler_state_machine", test_fire_scheduler_state_machine},
	    {"fire_scheduler_in_battle", test_fire_scheduler_in_battle},
	});
}
