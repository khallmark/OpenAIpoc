#include "framework/configfile.h"
#include "framework/framework.h"
#include "game/state/battle/battle.h"
#include "game/state/battle/battledoor.h"
#include "game/state/battle/battleexplosion.h"
#include "game/state/battle/battlehazard.h"
#include "game/state/battle/battlemappart.h"
#include "game/state/battle/battlescanner.h"
#include "game/state/battle/battleunit.h"
#include "game/state/city/vehicle.h"
#include "game/state/gamestate.h"
#include "game/state/gametime.h"
#include "game/state/rules/aequipmenttype.h"
#include "game/state/rules/agenttype.h"
#include "game/state/rules/battle/battlemapparttype.h"
#include "game/state/rules/battle/battleunitimagepack.h"
#include "game/state/rules/battle/damage.h"
#include "game/state/shared/aequipment.h"
#include "game/state/shared/agent.h"
#include "game/state/tilemap/tilemap.h"
#include "library/strings_format.h"
#include "tests/test_helpers.h"
#include <algorithm>
#include <map>
#include <tuple>

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

static sp<GameState> g_state;

namespace
{

using Type = BattleMapPartType::Type;

const Vec3<int> CENTRE{2, 2, 1};
const std::vector<Vec3<int>> NEIGHBOURS = {{3, 2, 1}, {1, 2, 1}, {2, 3, 1},
                                           {2, 1, 1}, {2, 2, 2}, {2, 2, 0}};

// An empty space
sp<Battle> makeRoom(GameState &state, int width = 5, int levels = 4)
{
	auto battle = mksp<Battle>();
	battle->mode = Battle::Mode::RealTime;
	battle->mission_type = Battle::MissionType::RaidHumans;
	battle->currentActiveOrganisation = battle->currentPlayer = state.getPlayer();
	battle->locationOwner = state.getAliens();
	battle->participants = {state.getPlayer(), state.getAliens()};
	battle->size = {width, width, levels};
	battle->tileToLosBlock.assign(width * width * levels, 0);
	battle->blockNeedsUpdate.assign(1, false);
	state.current_battle = battle;
	battle->initMap();
	return battle;
}

void addPart(GameState &state, Battle &battle, Type type, Vec3<int> tile, int fireResist,
             int burnTime, int block)
{
	const auto id =
	    format("BATTLEMAPPART_TEST_HAZARD_{0}_{1}_{2}_{3}", (int)type, fireResist, burnTime, block);
	auto &entry = state.battleMapTiles[id];
	if (!entry)
	{
		entry = mksp<BattleMapPartType>();
		entry->type = type;
		entry->constitution = 255;
		entry->fire_resist = fireResist;
		entry->fire_burn_time = burnTime;
		entry->floor = type == Type::Ground;
		entry->block = {{DamageType::BlockType::Gas, block}, {DamageType::BlockType::Fire, block}};
		entry->damageModifier = {&state, state.damage_modifiers.begin()->first};
	}
	auto part = mksp<BattleMapPart>();
	part->owner = state.getAliens();
	part->type = {&state, id};
	part->position = {tile.x + 0.5f, tile.y + 0.5f, static_cast<float>(tile.z)};
	battle.map_parts.push_back(part);
	battle.map->addObjectToMap(part);
}

// A person with 1000 health and no armour in the middle of the room
sp<BattleUnit> addUnit(GameState &state, Battle &battle,
                       const UString &typeId = "AGENTTYPE_X-COM_AGENT_HUMAN")
{
	const StateRef<AgentType> type = {&state, typeId};
	auto unit = mksp<BattleUnit>();
	unit->id = BattleUnit::generateObjectID(state);
	unit->agent = state.agent_generator.createAgent(state, state.getPlayer(), type);
	unit->agent->unit = {&state, unit->id};
	unit->owner = state.getPlayer();
	unit->agent->current_stats.health = 1000;
	unit->agent->modified_stats.health = 1000;
	for (const auto &part : type->armor)
	{
		unit->remainingNaturalArmour[part.first] = 0;
	}
	unit->position = Vec3<float>{CENTRE} + Vec3<float>{0.5f, 0.5f, 0.0f};
	battle.units[unit->id] = unit;
	battle.map->addObjectToMap(unit);
	return unit;
}

// Damage at face value and without sound, which the test framework has no player for
class QuietDamage
{
	std::vector<
	    std::tuple<sp<DamageType>, DamageType::BlockType, std::map<StateRef<DamageModifier>, int>>>
	    saved;

  public:
	explicit QuietDamage(GameState &state)
	{
		for (const UString id : {"DAMAGETYPE_INCENDIARY", "DAMAGETYPE_STUN", "DAMAGETYPE_SMOKE",
		                         "DAMAGETYPE_STUN_GAS"})
		{
			auto type = state.damage_types.at(id);
			saved.emplace_back(type, type->blockType, type->modifiers);
			for (auto &m : type->modifiers)
			{
				m.second = 100;
			}
			type->blockType = DamageType::BlockType::Gas;
		}
	}
	~QuietDamage()
	{
		for (auto &[type, block, modifiers] : saved)
		{
			type->blockType = block;
			type->modifiers = modifiers;
		}
	}
};

} // namespace

static bool test_tick_derived_constants()
{
	TEST_REQUIRE(TICKS_PER_TURN == TICKS_PER_SECOND * 4, "TICKS_PER_TURN {0} != 4*TPS",
	             TICKS_PER_TURN);
	TEST_REQUIRE(TICKS_PER_WOUND_EFFECT == vanillaTicks(100), "TICKS_PER_WOUND_EFFECT {0}",
	             TICKS_PER_WOUND_EFFECT);
	TEST_REQUIRE(TICKS_PER_ENZYME_EFFECT == vanillaTicks(6), "TICKS_PER_ENZYME_EFFECT {0}",
	             TICKS_PER_ENZYME_EFFECT);
	TEST_REQUIRE(FUEL_TICKS_PER_SECOND == static_cast<int>(TICKS_PER_SECOND),
	             "FUEL_TICKS_PER_SECOND {0} drifted from TICKS_PER_SECOND {1}",
	             FUEL_TICKS_PER_SECOND, TICKS_PER_SECOND);
	return true;
}

static bool test_fire_hazard_item_resist()
{
	// TACP FUN_0007c110: factor=(dl+19)/20; overlay 1 is power 10 → factor 1.
	TEST_REQUIRE(AEquipmentType::fireHazardDamage(10, 0) == 1, "Megapol resist 0 takes 1");
	TEST_REQUIRE(AEquipmentType::fireHazardDamage(10, 50) == 1, "Marsec resist 50 still takes 1");
	TEST_REQUIRE(AEquipmentType::fireHazardDamage(10, 100) == 0, "X-COM resist 100 takes 0");
	TEST_REQUIRE(AEquipmentType::fireHazardDamage(10, 200) == -1, "resist 200 delta is -1");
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

// FUN_0007ae78: half of a cloud moves to one neighbour. Only smoke counts what is there already.
static bool test_gas_thins_out_as_it_spreads()
{
	auto &state = *g_state;
	struct Case
	{
		UString type;
		UString around;
		int density;
		int there;
		int left;
		int moved;
	};
	const std::vector<Case> cases = {
	    {"DAMAGETYPE_SMOKE", "DAMAGETYPE_SMOKE", 41, 10, 25, 25},
	    {"DAMAGETYPE_SMOKE", "DAMAGETYPE_SMOKE", 41, 0, 20, 20},
	    {"DAMAGETYPE_ANTI-ALIEN_GAS", "DAMAGETYPE_ANTI-ALIEN_GAS", 41, 10, 20, 20},
	    {"DAMAGETYPE_STUN_GAS", "DAMAGETYPE_STUN_GAS", 40, 30, 20, 20},
	    {"DAMAGETYPE_SMOKE", "DAMAGETYPE_INCENDIARY", 41, 10, 41, 10},
	    {"DAMAGETYPE_STUN_GAS", "DAMAGETYPE_SMOKE", 41, 10, 41, 10},
	    {"DAMAGETYPE_SMOKE", "DAMAGETYPE_SMOKE", 1, 0, 0, 0}};
	for (const auto &c : cases)
	{
		auto battle = makeRoom(state);
		battle->placeHazard(state, {&state, c.type}, CENTRE, c.density);
		for (const auto &tile : NEIGHBOURS)
		{
			battle->placeHazard(state, {&state, c.around}, tile, c.there);
		}
		battle->updateHazard(state, CENTRE);
		int moved = 0;
		int same = 0;
		for (const auto &tile : NEIGHBOURS)
		{
			auto hazard = battle->getHazard(tile);
			const int value = hazard ? hazard->value : 0;
			moved += value == c.moved;
			same += value == c.there;
		}
		auto centre = battle->getHazard(CENTRE);
		const bool changed = c.moved != c.there;
		TEST_CHECK((centre ? centre->value : 0) == c.left && moved == (changed ? 1 : 6) &&
		               same == (changed ? 5 : 6),
		           "{0} {1} among {2} {3}: {4} left, {5} neighbours at {6}", c.type, c.density,
		           c.around, c.there, centre ? centre->value : 0, moved, c.moved);
	}
	return true;
}

// 0x7AA20 and 0x7AA8C: a wall or floor stops any cloud that is not denser than its resistance.
static bool test_walls_and_floors_hold_gas()
{
	auto &state = *g_state;
	for (int density : {30, 31})
	{
		// Every way out has a barrier of 30.
		auto battle = makeRoom(state);
		for (int x = 0; x < battle->size.x; x++)
		{
			for (int y = 0; y < battle->size.y; y++)
			{
				for (int z = 0; z < battle->size.z; z++)
				{
					for (auto type : {Type::Ground, Type::LeftWall, Type::RightWall})
					{
						addPart(state, *battle, type, {x, y, z}, 255, 255, 30);
					}
				}
			}
		}
		battle->placeHazard(state, {&state, "DAMAGETYPE_SMOKE"}, CENTRE, density);
		int escaped = 0;
		for (int i = 0; i < 50; i++)
		{
			battle->placeHazard(state, {&state, "DAMAGETYPE_SMOKE"}, CENTRE, density);
			battle->updateHazard(state, CENTRE);
			escaped += battle->getSmoke(CENTRE) != density;
		}
		TEST_CHECK(escaped == (density > 30 ? 50 : 0),
		           "smoke {0} got past a barrier of 30 {1} times", density, escaped);
	}
	return true;
}

// FUN_0007b3dc: a fire lives for 27 stages, on something that is there to burn.
static bool test_fire_burns_out()
{
	auto &state = *g_state;
	auto battle = makeRoom(state);
	const StateRef<DamageType> fire = {&state, "DAMAGETYPE_INCENDIARY"};
	battle->placeHazard(state, fire, CENTRE, 1);
	battle->updateHazard(state, CENTRE);
	auto countSmoke = [&]()
	{
		int smoke = 0;
		for (const auto &tile : NEIGHBOURS)
		{
			smoke += battle->getSmoke(tile);
		}
		return smoke;
	};
	// Half of 32 goes to one neighbour before the fire goes out
	TEST_CHECK(!battle->getHazard(CENTRE) && countSmoke() == 16,
	           "a fire on nothing left {0} smoke, want 16 and no fire", countSmoke());

	addPart(state, *battle, Type::Ground, CENTRE, 255, 255, 0);
	battle->placeHazard(state, fire, CENTRE, 1);
	int visits = 0;
	int peak = 0;
	while (battle->getHazard(CENTRE) && visits < 100)
	{
		peak = std::max(peak, battle->getHazard(CENTRE)->getFirePower(state));
		battle->updateHazard(state, CENTRE);
		visits++;
	}
	TEST_CHECK(visits == 26 && peak == 75 && countSmoke() > 48,
	           "a fire lasted {0} visits, peaked at {1} and left {2} smoke", visits, peak,
	           countSmoke());
	return true;
}

// FUN_0007b0d0: power plus 0 to 10 has to beat the scenery, and a wall in between.
static bool test_fire_spreads_to_what_burns()
{
	auto &state = *g_state;
	struct Case
	{
		int power;
		int resist;
		int wall;
		int least;
		int most;
	};
	// Out of 1100 tries. Up is one of five ways and has no wall.
	const std::vector<Case> cases = {{10, 9, 0, 1100, 1100}, {10, 15, 0, 420, 580},
	                                 {10, 20, 0, 0, 0},      {75, 255, 0, 0, 0},
	                                 {75, 254, 0, 0, 0},     {10, 5, 20, 160, 280}};
	for (const auto &c : cases)
	{
		int lit = 0;
		auto battle = makeRoom(state);
		for (const auto &tile : NEIGHBOURS)
		{
			addPart(state, *battle, Type::Ground, tile, c.resist, 255, 0);
		}
		for (const auto &tile : {CENTRE, Vec3<int>{3, 2, 1}})
		{
			addPart(state, *battle, Type::LeftWall, tile, 255, 255, c.wall);
		}
		for (const auto &tile : {CENTRE, Vec3<int>{2, 3, 1}})
		{
			addPart(state, *battle, Type::RightWall, tile, 255, 255, c.wall);
		}
		for (int i = 0; i < 1100; i++)
		{
			battle->spreadFire(state, CENTRE, c.power);
			for (const auto &tile : NEIGHBOURS)
			{
				if (auto hazard = battle->getHazard(tile))
				{
					TEST_REQUIRE(hazard->value == 1 && tile.z >= CENTRE.z, "wrong new fire");
					battle->removeHazard(state, hazard);
					lit++;
				}
			}
		}
		TEST_CHECK(lit >= c.least && lit <= c.most, "power {0} resist {1} wall {2}: {3} of 1100",
		           c.power, c.resist, c.wall, lit);
	}
	return true;
}

// FUN_0007bd8c and FUN_0007bcb8
static bool test_units_burn_and_choke()
{
	auto &state = *g_state;
	auto battle = makeRoom(state);
	const StateRef<DamageType> fire = {&state, "DAMAGETYPE_INCENDIARY"};
	QuietDamage quiet(state);

	// On fire with nothing burning around it: 61 costs 4 health and fades by 4.
	auto unit = addUnit(state, *battle);
	unit->fireIntensity = 61;
	unit->applyHazardContact(state);
	TEST_CHECK(unit->agent->modified_stats.health == 1000 - 4 && unit->fireIntensity == 57,
	           "burning: health {0}, intensity {1}", unit->agent->modified_stats.health,
	           unit->fireIntensity);
	unit->fireIntensity = 4;
	unit->applyHazardContact(state);
	TEST_CHECK(unit->fireIntensity == 0, "intensity {0}, want 0", unit->fireIntensity);

	// Stage 8 is a fire of 45: 3 points, and the unit catches it.
	unit->agent->modified_stats.health = 1000;
	battle->placeHazard(state, fire, CENTRE, 8);
	unit->applyHazardContact(state);
	TEST_CHECK(unit->agent->modified_stats.health == 997 && unit->fireIntensity == 45,
	           "fire of 45: health {0}, intensity {1}", unit->agent->modified_stats.health,
	           unit->fireIntensity);
	// Armour that stops the flames keeps the unit from catching fire.
	unit->fireIntensity = 0;
	for (auto &part : unit->remainingNaturalArmour)
	{
		part.second = 50;
	}
	unit->applyHazardContact(state);
	TEST_CHECK(unit->agent->modified_stats.health == 997 && unit->fireIntensity == 0,
	           "armoured in a fire: health {0}, intensity {1}", unit->agent->modified_stats.health,
	           unit->fireIntensity);

	struct Case
	{
		UString type;
		int density;
		int stun;
		int fireLeft;
	};
	// Smoke stuns by 1 for every 16. Stun gas adds 32 to its density.
	for (const auto &c : {Case{"DAMAGETYPE_SMOKE", 47, 3, 0}, Case{"DAMAGETYPE_SMOKE", 48, 4, 0},
	                      Case{"DAMAGETYPE_STUN_GAS", 10, 42, 0}})
	{
		auto victim = addUnit(state, *battle);
		battle->placeHazard(state, {&state, c.type}, CENTRE, c.density);
		victim->applyHazardContact(state);
		TEST_CHECK(victim->stunDamage == c.stun, "{0} {1}: stun {2}, want {3}", c.type, c.density,
		           victim->stunDamage, c.stun);
		// Not counted if it would reach 255
		victim->stunDamage = 254;
		victim->applyHazardContact(state);
		TEST_CHECK(victim->stunDamage == 254, "stun {0}, want 254", victim->stunDamage);
	}
	return true;
}

// 0xBCC97: time units decide how long a unit stands in a hazard, 25 contacts for a whole turn.
static bool test_turn_based_contact_follows_time_units()
{
	auto &state = *g_state;
	auto battle = makeRoom(state);
	battle->mode = Battle::Mode::TurnBased;
	QuietDamage quiet(state);
	battle->placeHazard(state, {&state, "DAMAGETYPE_INCENDIARY"}, CENTRE, 15); // 70: 4 points
	for (const auto &[spent, contacts] : std::map<int, int>{{60, 25}, {30, 12}, {3, 1}, {2, 0}})
	{
		auto unit = addUnit(state, *battle);
		unit->initialTU = 60;
		unit->agent->modified_stats.time_units = 60;
		// The first contact sets the unit alight, and from then on it burns twice.
		const int before = unit->agent->modified_stats.health;
		int own = 0;
		int intensity = 0;
		for (int i = 0; i < contacts; i++)
		{
			own += intensity > 0 ? (intensity + 19) / 20 : 0;
			intensity = std::max(std::max(0, intensity - 4), 70);
		}
		unit->spendTU(state, spent, true, true);
		const int lost = before - unit->agent->modified_stats.health;
		TEST_CHECK(lost == 4 * contacts + own, "{0} of 60 time units cost {1} health, want {2}",
		           spent, lost, 4 * contacts + own);
	}
	return true;
}

// 0x7D7C2, 0x7DD91, 0x7E2A0: what a blast leaves behind
static bool test_blasts_leave_hazards()
{
	auto &state = *g_state;
	QuietDamage quiet(state);
	struct Case
	{
		UString type;
		int power;
		int least;
		int most;
	};
	for (const auto &c :
	     {Case{"DAMAGETYPE_SMOKE", 24, 0, 0}, Case{"DAMAGETYPE_SMOKE", 25, 25, 25},
	      Case{"DAMAGETYPE_STUN_GAS", 100, 63, 63}, Case{"DAMAGETYPE_INCENDIARY", 24, 0, 0},
	      Case{"DAMAGETYPE_INCENDIARY", 30, 1, 5}})
	{
		auto battle = makeRoom(state);
		addPart(state, *battle, Type::Ground, CENTRE, 100, 255, 0);
		auto blast = mksp<BattleExplosion>(CENTRE, StateRef<DamageType>{&state, c.type}, c.power,
		                                   100, false, state.getAliens(), StateRef<BattleUnit>{});
		battle->explosions.insert(blast);
		blast->grow(state);
		auto hazard = battle->getHazard(CENTRE);
		const int value = hazard ? hazard->value : 0;
		TEST_CHECK(value >= c.least && value <= c.most &&
		               (!hazard || hazard->damageType.id == c.type),
		           "{0} {1} left {2}", c.type, c.power, value);
	}
	auto battle = makeRoom(state);
	auto unit = addUnit(state, *battle);
	unit->applyBlast(state, 24, {&state, "DAMAGETYPE_INCENDIARY"}, {});
	TEST_CHECK(unit->fireIntensity == 0 && unit->agent->modified_stats.health == 1000,
	           "a fire blast of 24 lit a unit");
	unit->applyBlast(state, 60, {&state, "DAMAGETYPE_INCENDIARY"}, {});
	TEST_CHECK(unit->fireIntensity == 60 && unit->agent->modified_stats.health == 1000 - 3 &&
	               unit->stunDamage == 60 / 8,
	           "a fire blast of 60: intensity {0}, health {1}, stun {2}", unit->fireIntensity,
	           unit->agent->modified_stats.health, unit->stunDamage);
	return true;
}

// 0x46028: a Popper smokes only while the player sees it, by 3 times its pace plus 0 to 10
static bool test_popper_trail()
{
	auto &state = *g_state;
	struct Case
	{
		bool seen;
		MovementState movement;
		int least;
		int most;
	};
	for (const auto &c :
	     {Case{false, MovementState::Running, 0, 0}, Case{true, MovementState::Running, 30, 40},
	      Case{true, MovementState::Normal, 15, 25}})
	{
		for (int seed = 1; seed <= 50; seed++)
		{
			state.rng.seed(seed);
			auto battle = makeRoom(state);
			auto popper = addUnit(state, *battle, "AGENTTYPE_POPPER");
			popper->owner = state.getAliens();
			popper->agent->current_stats.speed = 80;
			popper->agent->current_stats.strength = 100;
			popper->current_movement_state = c.movement;
			if (c.seen)
			{
				battle->visibleUnits[state.getPlayer()].insert({&state, popper->id});
			}
			popper->setPosition(state, popper->position + Vec3<float>{1, 0, 0});
			const int smoke = battle->getSmoke(CENTRE);
			TEST_CHECK(smoke >= c.least && smoke <= c.most, "seen {0}, running {1}: smoke {2}",
			           c.seen, c.movement == MovementState::Running, smoke);
		}
	}
	return true;
}

// 0x75F4A: a tile of sight costs 48, smoke adds 8 times its density and gas 4 times.
static bool test_smoke_shortens_sight()
{
	auto &state = *g_state;
	const std::map<UString, int> tiles = {
	    {"DAMAGETYPE_SMOKE", 6}, {"DAMAGETYPE_STUN_GAS", 12}, {"DAMAGETYPE_INCENDIARY", 0}};
	for (const auto &[type, perTile] : tiles)
	{
		auto battle = makeRoom(state);
		battle->placeHazard(state, {&state, type}, CENTRE, 24);
		const int block = battle->map->getTile(CENTRE)->battleView().visionBlockValue;
		const int want = perTile ? 24 * Tile::VISION_BLOCK_PER_TILE / perTile : 0;
		TEST_CHECK(block == want, "{0}: {1}, want {2}", type, block, want);
		if (auto hazard = battle->getHazard(CENTRE))
		{
			battle->removeHazard(state, hazard);
		}
		TEST_CHECK(battle->map->getTile(CENTRE)->battleView().visionBlockValue == 0,
		           "{0} still blocks sight after it has gone", type);
	}
	return true;
}

// TACP 0x73224: sight costs 48 a tile, half as much again on the diagonal, out of 1200, or 1800 for
// a Psimorph. Cloaking takes 600 of it. 0x63A44 lets everyone see 3 of 16 bearings to either side.
// 0x733D0: a Spitter senses anyone in front of it within 16 tiles, past walls and cloaks.
static bool test_sight_range_and_width()
{
	auto &state = *g_state;
	const Vec3<int> middle{40, 40, 1};
	const UString human = "AGENTTYPE_X-COM_AGENT_HUMAN";
	const UString psimorph = "AGENTTYPE_PSIMORPH";
	const UString egg = "AGENTTYPE_MULTIWORM_EGG";
	const UString spitter = "AGENTTYPE_SPITTER";
	struct Case
	{
		UString viewer;
		Vec2<int> facing;
		Vec2<int> offset;
		bool cloaked;
		bool seen;
	};
	const std::vector<Case> cases = {// How far
	                                 {human, {1, 0}, {25, 0}, false, true},
	                                 {human, {1, 0}, {26, 0}, false, false},
	                                 {human, {1, 1}, {16, 16}, false, true},
	                                 {human, {1, 1}, {17, 17}, false, false},
	                                 {human, {1, 0}, {20, 10}, false, true},
	                                 {human, {1, 0}, {21, 10}, false, false},
	                                 {human, {1, 0}, {12, 0}, true, true},
	                                 {human, {1, 0}, {13, 0}, true, false},
	                                 // It is taller than its target, which costs a little
	                                 {psimorph, {1, 0}, {35, 0}, false, true},
	                                 {psimorph, {1, 0}, {38, 0}, false, false},
	                                 {spitter, {1, 0}, {16, 0}, true, true},
	                                 {spitter, {1, 0}, {17, 0}, true, false},
	                                 {spitter, {1, 1}, {10, 10}, true, true},
	                                 {spitter, {1, 1}, {11, 11}, true, false},
	                                 {spitter, {1, 0}, {25, 0}, false, true},
	                                 {spitter, {1, 0}, {-3, 0}, false, false},
	                                 // How wide
	                                 {human, {1, 0}, {2, 7}, false, true},
	                                 {human, {1, 0}, {2, -9}, false, false},
	                                 {human, {0, -1}, {-7, -2}, false, true},
	                                 {human, {0, -1}, {0, 3}, false, false},
	                                 {human, {1, 1}, {8, -5}, false, true},
	                                 {human, {1, 1}, {8, -6}, false, false},
	                                 {human, {-1, 1}, {5, 8}, false, true},
	                                 {human, {-1, 1}, {5, -8}, false, false},
	                                 {egg, {0, 1}, {3, 5}, false, true},
	                                 {egg, {0, 1}, {3, -5}, false, false}};
	// The images of these shadows are only loaded for a real battle
	for (const auto &type : {psimorph, spitter})
	{
		state.battle_unit_image_packs[state.agent_types.at(type)->shadow_pack.id] =
		    mksp<BattleUnitImagePack>();
	}
	for (const auto &c : cases)
	{
		auto battle = makeRoom(state, 80);
		auto place = [&](const UString &type, Vec2<int> offset, StateRef<Organisation> owner)
		{
			auto unit = mksp<BattleUnit>();
			unit->id = BattleUnit::generateObjectID(state);
			unit->agent = state.agent_generator.createAgent(state, owner, {&state, type});
			unit->agent->unit = {&state, unit->id};
			unit->owner = owner;
			unit->position = Vec3<float>{middle} + Vec3<float>{offset.x + 0.5f, offset.y + 0.5f, 0};
			if (type == psimorph)
			{
				unit->current_body_state = unit->target_body_state = BodyState::Flying;
			}
			battle->units[unit->id] = unit;
			battle->map->addObjectToMap(unit);
			return unit;
		};
		auto viewer = place(c.viewer, {0, 0}, state.getAliens());
		auto target = place(human, c.offset, state.getPlayer());
		viewer->facing = c.facing;
		target->cloaked = c.cloaked;
		TEST_CHECK(viewer->calculateVisionToUnit(state, *target) == c.seen,
		           "{0} facing {1},{2}, target at {3},{4}, cloaked {5}: want seen {6}", c.viewer,
		           c.facing.x, c.facing.y, c.offset.x, c.offset.y, c.cloaked, c.seen);
	}
	for (const auto &type : {psimorph, spitter})
	{
		state.battle_unit_image_packs.erase(state.agent_types.at(type)->shadow_pack.id);
	}
	return true;
}

// TACP 0x7F110: strength S and load L give a speed of (7S/160 + 16)(M - L x L) / (128 L x L + M),
// with M = 49 x S x S / 25. 0x7F230 throws at that speed under a gravity of 0.242 t x t.
static bool test_how_far_units_throw()
{
	auto &state = *g_state;
	auto battle = makeRoom(state, 80, 10);
	auto type = mksp<AEquipmentType>();
	type->id = "AEQUIPMENTTYPE_TEST_THROWN";
	state.agent_equipment[type->id] = type;
	auto item = mksp<AEquipment>();
	item->type = {&state, type->id};
	struct Case
	{
		int strength, weight, levelsDown, tiles;
	};
	// Speeds of 4, 10, 13, 9 and 18 are 1.4, 8.6, 14.5, 7.0 and 27.9 tiles
	for (const auto &c : std::vector<Case>{{20, 4, 0, 1},
	                                       {40, 4, 0, 8},
	                                       {60, 4, 0, 14},
	                                       {60, 4, 1, 16},
	                                       {60, 4, -1, 12},
	                                       {80, 10, 0, 6},
	                                       {80, 1, 0, 27},
	                                       {10, 20, 0, 0}})
	{
		type->weight = c.weight;
		const Vec3<float> from = {10.5f, 40.5f, 2.0f};
		int tiles = 0;
		while (
		    item->getCanThrow(*battle->map, c.strength, from, {11 + tiles, 40, 2 - c.levelsDown}))
		{
			tiles++;
		}
		TEST_CHECK(tiles == c.tiles,
		           "strength {0}, weight {1}, {2} levels down: {3} tiles, want {4}", c.strength,
		           c.weight, c.levelsDown, tiles, c.tiles);
	}

	type->weight = 4;
	auto unit = mksp<BattleUnit>();
	unit->id = BattleUnit::generateObjectID(state);
	unit->agent = state.agent_generator.createAgent(state, state.getPlayer(),
	                                                {&state, "AGENTTYPE_X-COM_AGENT_HUMAN"});
	unit->owner = state.getPlayer();
	unit->position = {10.5f, 40.5f, 1.0f};
	battle->units[unit->id] = unit;
	battle->map->addObjectToMap(unit);
	unit->agent->modified_stats.strength = 40;
	struct Hold
	{
		EquipmentSlotType slot;
		int left, right;
		int strength;
	};
	for (const auto &h : std::vector<Hold>{{EquipmentSlotType::RightHand, 1, 0, 40},
	                                       {EquipmentSlotType::RightHand, 0, 1, 10},
	                                       {EquipmentSlotType::LeftHand, 0, 1, 36},
	                                       {EquipmentSlotType::LeftHand, 1, 0, 9},
	                                       {EquipmentSlotType::General, 1, 0, 40},
	                                       {EquipmentSlotType::General, 1, 1, 10}})
	{
		item->equippedSlotType = h.slot;
		unit->fatalWounds[BodyPart::LeftArm] = h.left;
		unit->fatalWounds[BodyPart::RightArm] = h.right;
		for (int x = 11; x < 40; x++)
		{
			const Vec3<int> target = {x, 40, 1};
			TEST_REQUIRE(item->getCanThrow(*unit, target) ==
			                 item->getCanThrow(*battle->map, h.strength,
			                                   unit->getThrownItemLocation(), target),
			             "slot {0}, wounds {1} and {2}: not a throw of strength {3} at {4} tiles",
			             (int)h.slot, h.left, h.right, h.strength, x - 10);
		}
	}
	state.agent_equipment.erase(type->id);
	return true;
}

// TACP 0x5BAD8: whoever stands in front of the target is in the way of a shot at it
static bool test_who_blocks_a_shot()
{
	auto &state = *g_state;
	auto battle = makeRoom(state, 20);
	auto place = [&](int x, StateRef<Organisation> owner)
	{
		auto unit = addUnit(state, *battle);
		unit->owner = owner;
		unit->facing = {1, 0};
		unit->setPosition(state, {x + 0.5f, 5.5f, 1.0f});
		unit->body_animation_ticks_total = 1;
		return unit;
	};
	const StateRef<Organisation> player = state.getPlayer(), aliens = state.getAliens();
	auto shooter = place(2, player);
	auto target = place(10, aliens);
	TEST_CHECK(shooter->hasLineToUnit(target), "nobody is in the way");
	for (const auto &owner : {player, aliens})
	{
		auto other = place(6, owner);
		TEST_CHECK(!shooter->hasLineToUnit(target), "{0} is not in the way", owner.id);
		TEST_CHECK(shooter->hasLineToUnit(target, true), "{0} blocks sight", owner.id);
		TEST_CHECK(shooter->hasLineToUnit(other), "cannot shoot the one in front");
		other->setPosition(state, {6.5f, 9.5f, 1.0f});
	}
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
	// Units look for their shadow and, for a Popper, its pictures when they are put on a map
	g_state->battle_unit_image_packs["BATTLEUNITIMAGEPACK_shadow"] = mksp<BattleUnitImagePack>();
	g_state->battle_unit_image_packs["BATTLEUNITIMAGEPACK_poppers"] = mksp<BattleUnitImagePack>();
	const int rc = runTestSuite({
	    {"who_blocks_a_shot", test_who_blocks_a_shot},
	    {"tick_derived_constants", test_tick_derived_constants},
	    {"fire_hazard_item_resist", test_fire_hazard_item_resist},
	    {"fire_overlay_terrain_threshold", test_fire_overlay_terrain_threshold},
	    {"fire_scheduler_state_machine", test_fire_scheduler_state_machine},
	    {"gas_thins_out_as_it_spreads", test_gas_thins_out_as_it_spreads},
	    {"walls_and_floors_hold_gas", test_walls_and_floors_hold_gas},
	    {"fire_burns_out", test_fire_burns_out},
	    {"fire_spreads_to_what_burns", test_fire_spreads_to_what_burns},
	    {"units_burn_and_choke", test_units_burn_and_choke},
	    {"turn_based_contact_follows_time_units", test_turn_based_contact_follows_time_units},
	    {"blasts_leave_hazards", test_blasts_leave_hazards},
	    {"popper_trail", test_popper_trail},
	    {"smoke_shortens_sight", test_smoke_shortens_sight},
	    {"sight_range_and_width", test_sight_range_and_width},
	    {"how_far_units_throw", test_how_far_units_throw},
	});
	g_state->current_battle = nullptr;
	g_state.reset();
	return rc;
}
