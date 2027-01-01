// The Lua scripts of mods: what docs/modding.md promises their authors, and the Cage Match mod in a
// real generated battle.

#include "framework/configfile.h"
#include "framework/filesystem.h"
#include "framework/framework.h"
#include "framework/mods.h"
#include "framework/options.h"
#include "game/state/battle/battle.h"
#include "game/state/battle/battlemappart.h"
#include "game/state/battle/battleunit.h"
#include "game/state/city/base.h"
#include "game/state/city/building.h"
#include "game/state/city/vehicle.h"
#include "game/state/gamestate.h"
#include "game/state/rules/agenttype.h"
#include "game/state/rules/battle/battlemap.h"
#include "game/state/rules/battle/battlemapparttype.h"
#include "game/state/rules/battle/damage.h"
#include "game/state/rules/city/vehicletype.h"
#include "game/state/scripts.h"
#include "game/state/shared/aequipment.h"
#include "game/state/shared/agent.h"
#include "game/state/shared/organisation.h"
#include "game/state/tilemap/tilemap.h"
#include "game/state/tilemap/tileobject_battlemappart.h"
#include "game/state/tilemap/tileobject_battleunit.h"
#include "tests/test_helpers.h"
#include <list>
#include <set>

using namespace OpenApoc;
using namespace OpenApoc::TestHelpers;

namespace
{

sp<GameState> g_state;

UString problems()
{
	UString text;
	for (const auto &problem : takeProblems())
	{
		text += problem + "|";
	}
	return text;
}

bool testEvents()
{
	GameState state;
	Scripts scripts(state);
	TEST_REQUIRE(scripts.run("one", "one.lua", R"(
		mine = 1
		game.on("poke", function(n) game.save("seen", (game.load("seen") or "") .. n) end)
		game.on("poke", function(n) return n == 2 end)
	)"),
	             "first script: {0}", problems());
	TEST_REQUIRE(scripts.run("two", "two.lua", R"(
		assert(mine == nil, "mods share variables")
		game.on("poke", function(n) game.save("seen", (game.load("seen") or "") .. n) end)
	)"),
	             "second script: {0}", problems());
	TEST_CHECK(!scripts.call("poke", {1}), "nobody replaced the game's own action");
	TEST_CHECK(scripts.call("poke", {2}), "true replaces the game's own action");
	TEST_CHECK(!scripts.call("unknown", {3}), "an event nobody wants");
	TEST_CHECK(state.scriptData["one:seen"] == "12", "the first mod saw both, got {0}",
	           state.scriptData["one:seen"]);
	TEST_CHECK(state.scriptData["two:seen"] == "1", "the second was not asked again, got {0}",
	           state.scriptData["two:seen"]);
	return true;
}

// A mod must not reach the player's files, hang the game or make it unrepeatable
bool testSandbox()
{
	GameState state;
	Scripts scripts(state);
	TEST_CHECK(scripts.run("safe", "safe.lua", R"(
		for _, name in ipairs({"io", "os", "debug", "package", "require", "dofile", "loadfile",
		                       "load"}) do
			assert(_G[name] == nil, name)
		end
		assert(math.random == nil and math.randomseed == nil)
	)"),
	           "{0}", problems());
	takeProblems();
	TEST_CHECK(!scripts.run("endless", "endless.lua", "while true do end"), "an endless loop ends");
	TEST_CHECK(problems().find("too long") != UString::npos, "and the player reads why");
	TEST_CHECK(!scripts.run("binary", "binary.lua", "\x1bLua"), "compiled code is refused");
	takeProblems();
	// Without a battle there is an error, not a crash
	scripts.run("early", "early.lua", "battle.units()");
	TEST_CHECK(problems().find("no battle") != UString::npos, "no battle");
	return true;
}

bool testErrors()
{
	GameState state;
	Scripts scripts(state);
	takeProblems();
	scripts.run("bad", "bad.lua", R"(
		game.on("poke", function()
			game.save("count", (game.load("count") or "") .. "x")
			error("ouch")
		end)
		game.on("prod", function() return true end)
	)");
	scripts.run("good", "good.lua", "game.on('poke', function() return true end)");
	TEST_CHECK(scripts.call("poke"), "the next mod still gets its turn");
	const auto text = problems();
	TEST_CHECK(text.find("bad.lua:4: ouch") != UString::npos, "names the line, got {0}", text);
	scripts.call("poke");
	TEST_CHECK(state.scriptData["bad:count"] == "x", "a broken function runs only once");
	TEST_CHECK(scripts.call("prod"), "other events of that mod still work");
	return true;
}

// [The mod in a battle]

sp<Battle> startBattle(GameState &state)
{
	state.current_battle = nullptr;
	StateRef<VehicleType> craftType;
	for (auto &type : state.vehicle_types)
	{
		if (type.second->battle_map)
		{
			craftType = {&state, type.first};
			break;
		}
	}
	auto craft = mksp<Vehicle>();
	const auto id = Vehicle::generateObjectID(state);
	craft->type = craftType;
	craft->name = "Ring";
	craft->owner = state.getAliens();
	state.vehicles[id] = craft;
	std::list<StateRef<Agent>> agents;
	for (auto &agent : state.agents)
	{
		if (agent.second->owner == state.getPlayer() &&
		    agent.second->type->role == AgentType::Role::Soldier)
		{
			agents.emplace_back(&state, agent.first);
			break;
		}
	}
	std::map<StateRef<AgentType>, int> aliens = {{{&state, "AGENTTYPE_ANTHROPOD"}, 1}};
	Battle::beginBattle(state, false, state.getAliens(), agents, &aliens, {}, {&state, id});
	if (state.current_battle)
	{
		Battle::enterBattle(state);
	}
	return state.current_battle;
}

// An empty stretch of the map with a platform on level 2. It reaches one tile past the wrestlers.
struct Ring
{
	sp<Battle> battle;
	sp<BattleUnit> agent;
	sp<BattleUnit> alien;
	Vec3<int> corner;

	UString build(GameState &state, bool ledge)
	{
		battle = startBattle(state);
		if (!battle)
		{
			return "no battle";
		}
		auto &map = *battle->map;
		if (map.size.x < 8 || map.size.y < 8 || map.size.z < 4)
		{
			return "the map is too small";
		}
		corner = {map.size.x / 2 - 2, map.size.y / 2 - 2, 0};
		const auto inside = [&](Vec3<int> at) {
			return at.x >= corner.x && at.x < corner.x + 5 && at.y >= corner.y &&
			       at.y < corner.y + 5;
		};
		for (auto it = battle->map_parts.begin(); it != battle->map_parts.end();)
		{
			if (inside((*it)->position) && (*it)->tileObject)
			{
				(*it)->tileObject->removeFromMap();
				(*it)->tileObject = nullptr;
				it = battle->map_parts.erase(it);
			}
			else
			{
				++it;
			}
		}
		for (int x = 0; x < 5; x++)
		{
			for (int y = 0; y < 5; y++)
			{
				place(state, corner + Vec3<int>{x, y, 0}, BattleMapPartType::Type::Ground, 255);
				if (x < 3 || !ledge)
				{
					place(state, corner + Vec3<int>{x, y, 2}, BattleMapPartType::Type::Ground, 255);
				}
			}
		}
		map.updateAllBattlescapeInfo();
		for (auto &unit : battle->units)
		{
			(unit.second->owner == state.getPlayer() ? agent : alien) = unit.second;
		}
		if (!agent || !alien)
		{
			return "the wrestlers are missing";
		}
		const auto stand = [&](BattleUnit &unit, int x)
		{
			unit.falling = false;
			unit.setPosition(state, Vec3<float>(corner.x + x + 0.5f, corner.y + 2.5f, 2.0f), true);
			unit.resetGoal();
		};
		stand(*agent, 1);
		stand(*alien, 2);
		agent->agent->modified_stats.strength = 100;
		alien->agent->modified_stats.strength = 1;
		alien->agent->modified_stats.health = alien->agent->current_stats.health = 1000;
		return "";
	}

	sp<BattleMapPart> place(GameState &state, Vec3<int> at, BattleMapPartType::Type kind,
	                        int constitution)
	{
		const UString id = format("BATTLEMAPPART_TEST_RING_{0}_{1}", (int)kind, constitution);
		auto &type = state.battleMapTiles[id];
		if (!type)
		{
			type = mksp<BattleMapPartType>();
			type->type = kind;
			type->floor = kind == BattleMapPartType::Type::Ground;
			type->constitution = constitution;
			type->size = 6;
			type->damageModifier = {&state, "DAMAGEMODIFIER_TERRAIN_1_"};
		}
		auto part = mksp<BattleMapPart>();
		part->type = {&state, id};
		part->owner = state.getAliens();
		part->position = Vec3<float>(at.x + 0.5f, at.y + 0.5f, at.z);
		battle->map_parts.push_back(part);
		battle->map->addObjectToMap(part);
		return part;
	}

	// Grapples until one works, then lets everything come to rest
	bool grapple(GameState &state)
	{
		for (int attempt = 0; attempt < 30 && alien->isConscious(); attempt++)
		{
			agent->agent->modified_stats.time_units = agent->initialTU;
			state.scripts->call("grapple", {agent, alien});
		}
		for (int tick = 0; tick < 2000 && alien->falling; tick++)
		{
			alien->update(state, 1);
		}
		return !alien->falling;
	}
};

bool testThrow()
{
	auto &state = *g_state;
	Ring ring;
	const auto failure = ring.build(state, true);
	TEST_REQUIRE(failure.empty(), "{0}", failure);
	auto weak =
	    ring.place(state, ring.corner + Vec3<int>{3, 2, 0}, BattleMapPartType::Type::Feature, 20);
	ring.battle->map->updateAllBattlescapeInfo();

	TEST_REQUIRE(ring.grapple(state), "the alien never landed");
	TEST_CHECK(ring.alien->position.z < 1.0f, "fell to the ground, now at {0}",
	           ring.alien->position);
	TEST_CHECK((int)ring.alien->position.x == ring.corner.x + 3, "straight ahead, now at {0}",
	           ring.alien->position);
	const int hurt = 1000 - ring.alien->agent->modified_stats.health;
	// 18 for each of two levels, give or take half
	TEST_CHECK(hurt >= 18 && hurt <= 54, "two levels did {0} damage", hurt);
	TEST_CHECK(weak->destroyed || !weak->isAlive(), "the table broke");
	TEST_CHECK(state.scriptData.empty(), "nothing is left behind in the save");
	TEST_CHECK(problems().empty(), "no problems");
	return true;
}

bool testSlam()
{
	auto &state = *g_state;
	Ring ring;
	const auto failure = ring.build(state, false);
	TEST_REQUIRE(failure.empty(), "{0}", failure);
	ring.alien->agent->modified_stats.health = ring.alien->agent->current_stats.health = 100;
	TEST_REQUIRE(ring.grapple(state), "the alien never landed");
	TEST_CHECK(!ring.alien->isConscious(), "slams knock out");
	TEST_CHECK(ring.alien->position.z >= 2.0f, "stays on the platform, now at {0}",
	           ring.alien->position);
	TEST_CHECK(problems().empty(), "no problems");
	return true;
}

// Without the mod the same fall is as harmless as it was
bool testWithoutMod()
{
	auto &state = *g_state;
	Ring ring;
	const auto failure = ring.build(state, true);
	TEST_REQUIRE(failure.empty(), "{0}", failure);
	const auto scripts = state.scripts;
	Options::modList.set("base");
	state.scripts = mksp<Scripts>(state);
	TEST_CHECK(!state.scripts->call("key", {UString("J"), ring.agent, 0, 0, 0}), "J still jumps");
	ring.alien->applyDamageDirect(state, 1010, false, BodyPart::Body, 1010, {});
	ring.alien->fling(state, Vec3<float>(ring.corner.x + 3.5f, ring.corner.y + 2.5f, 0.0f));
	for (int tick = 0; tick < 2000 && ring.alien->falling; tick++)
	{
		ring.alien->update(state, 1);
	}
	TEST_CHECK(ring.alien->position.z < 1.0f, "fell, now at {0}", ring.alien->position);
	TEST_CHECK(ring.alien->agent->modified_stats.health == 1000, "unhurt");
	state.scripts = scripts;
	return true;
}

// [Cage matches]

// Chooses the first choice that begins with this text, and returns whether there is one
bool choose(GameState &state, const UString &text)
{
	const auto menu = state.scripts->takeMenu();
	if (!menu)
	{
		return false;
	}
	for (size_t i = 0; i < menu->choices.size(); i++)
	{
		if (menu->choices[i].find(text) == 0)
		{
			return state.scripts->choose(*menu, i);
		}
	}
	return false;
}

// Goes through the menus of Alien Containment and enters the cage
bool enterCage(GameState &state, const std::vector<UString> &choices)
{
	TEST_REQUIRE(state.scripts->call("containment"), "no offer in Alien Containment: {0}",
	             problems());
	for (const auto &choice : choices)
	{
		TEST_REQUIRE(choose(state, choice), "cannot choose \"{0}\": {1}", choice, problems());
	}
	const auto match = state.scripts->takeBattle();
	TEST_REQUIRE(match.has_value(), "no match: {0}", problems());
	Battle::stageBattle(state, *match);
	TEST_REQUIRE(state.current_battle, "the match did not start");
	Battle::enterBattle(state);
	return true;
}

sp<BattleUnit> wrestler(GameState &state, StateRef<Organisation> owner)
{
	for (auto &unit : state.current_battle->units)
	{
		if (unit.second->owner == owner)
		{
			return unit.second;
		}
	}
	return nullptr;
}

// Returns the text on the result screen
UString leaveCage(GameState &state)
{
	Battle::finishBattle(state);
	Battle::exitBattle(state);
	const auto menu = state.scripts->takeMenu();
	return menu ? menu->text : "";
}

StateRef<Agent> prepareBase(GameState &state)
{
	state.current_battle = nullptr;
	// The other tests leave their battles in the middle
	state.battleMapTiles.clear();
	state.scriptData.clear();
	state.current_base = {&state, state.player_bases.begin()->first};
	state.current_base->inventoryBioEquipment.clear();
	StateRef<AgentType> type = {&state, "AGENTTYPE_ANTHROPOD"};
	state.current_base->inventoryBioEquipment[type->liveSpeciesItem.id] = 2;
	for (auto &agent : state.agents)
	{
		if (agent.second->owner == state.getPlayer() && !agent.second->equipment.empty() &&
		    agent.second->type->role == AgentType::Role::Soldier &&
		    agent.second->currentBuilding == state.current_base->building)
		{
			return {&state, agent.first};
		}
	}
	return {};
}

bool testSoldierMatch()
{
	auto &state = *g_state;
	auto agent = prepareBase(state);
	TEST_REQUIRE(agent, "no armed soldier in the base");
	const auto equipment = agent->equipment.size();
	const auto before = agent->current_stats;
	const auto agents = state.agents.size();
	const auto buildings = state.buildings.size();
	if (!enterCage(state, {"Cage match: agent", agent->name, ""}))
	{
		return false;
	}
	const auto soldier = wrestler(state, state.getPlayer());
	const auto alien = wrestler(state, state.getAliens());
	TEST_REQUIRE(soldier && alien, "the wrestlers are missing");
	for (const auto &unit : {soldier, alien})
	{
		TEST_CHECK(unit->agent->equipment.empty(), "{0} is armed", unit->agent->name);
		TEST_CHECK(unit->position.x > 7 && unit->position.x < 13 && unit->position.y > 7 &&
		               unit->position.y < 13 && unit->position.z < 1,
		           "{0} is outside the cage, at {1}", unit->agent->name, unit->position);
	}
	alien->applyDamageDirect(state, 1000, false, BodyPart::Body, 1000, {&state, soldier->id});
	TEST_CHECK(state.current_battle->missionEndTimer > 0 && state.current_battle->playerWon,
	           "a knockout wins");
	const auto text = leaveCage(state);
	TEST_CHECK(text.find(agent->name + " beats ") == 0, "the result is \"{0}\"", text);
	TEST_CHECK(!state.current_battle, "back in the city");
	TEST_CHECK(agent->equipment.size() == equipment, "has {0} items instead of {1}",
	           agent->equipment.size(), equipment);
	const auto &after = agent->current_stats;
	int better = 0;
	for (const auto &[from, to] : {std::pair{before.strength, after.strength},
	                               {before.health, after.health},
	                               {before.reactions, after.reactions},
	                               {before.bravery, after.bravery}})
	{
		TEST_CHECK(to >= from, "nothing gets worse");
		better += to > from;
	}
	TEST_CHECK(better == 2, "{0} stats got better", better);
	state.cleanUpDeathNote();
	TEST_CHECK(state.agents.size() == agents, "{0} agents instead of {1}", state.agents.size(),
	           agents);
	TEST_CHECK(state.buildings.size() == buildings, "the cage is not a building of the city");
	TEST_CHECK(problems().empty(), "no problems");
	return true;
}

// The aliens have to fight it out by themselves. The loser must rest before its next match.
bool testAlienMatch()
{
	auto &state = *g_state;
	TEST_REQUIRE(prepareBase(state), "no armed soldier in the base");
	if (!enterCage(state, {"Cage match: alien", "", ""}))
	{
		return false;
	}
	bool climbed = false;
	const auto home = wrestler(state, state.getPlayer());
	const auto away = wrestler(state, state.getAliens());
	TEST_REQUIRE(home && away, "the wrestlers are missing");
	int seconds = 0;
	for (; seconds < 300 && state.current_battle->missionEndTimer == 0; seconds++)
	{
		for (unsigned tick = 0; tick < TICKS_PER_SECOND; tick++)
		{
			state.update(1);
		}
		climbed |= home->position.z >= 2 || away->position.z >= 2;
	}
	TEST_REQUIRE(state.current_battle->missionEndTimer > 0, "nobody won");
	LogWarning("match took {0} s, climbed {1}", seconds, climbed);
	TEST_CHECK(!home->isDead() && !away->isDead(), "nobody dies in the cage");
	const auto text = leaveCage(state);
	TEST_CHECK(text.find("won 1 and lost 0") != UString::npos, "the result is \"{0}\"", text);

	const auto offers = [&state]
	{
		state.scripts->call("containment");
		choose(state, "Cage match: alien");
		int recovering = 0;
		int lost = 0;
		if (const auto menu = state.scripts->takeMenu())
		{
			for (const auto &choice : menu->choices)
			{
				recovering += choice.find("recovering") != UString::npos;
				lost += choice.find("lost 1") != UString::npos;
			}
		}
		return std::pair{recovering, lost};
	};
	TEST_CHECK(offers().first >= 1 && offers().second == 1, "the loser has to rest");
	state.gameTime.addTicks(24 * TICKS_PER_HOUR);
	TEST_CHECK(offers().first == 0 && offers().second == 1, "a day later it can fight again");
	TEST_CHECK(problems().empty(), "no problems");
	return true;
}

// A save from the middle of a match goes on where it was
bool testSavedMatch()
{
	auto &state = *g_state;
	auto agent = prepareBase(state);
	TEST_REQUIRE(agent, "no armed soldier in the base");
	const auto equipment = agent->equipment.size();
	if (!enterCage(state, {"Cage match: agent", agent->name, ""}))
	{
		return false;
	}
	const auto path = fs::temp_directory_path() / "openapoc_test_cage.save";
	TEST_REQUIRE(state.saveGame(path.string()), "cannot save");
	auto loaded = mksp<GameState>();
	TEST_REQUIRE(loaded->loadGame(path.string()), "cannot load");
	loaded->initState();
	fs::remove(path);
	const auto alien = wrestler(*loaded, loaded->getAliens());
	TEST_REQUIRE(alien, "the alien is gone");
	TEST_CHECK(alien->scripted, "the script still controls the alien");
	alien->applyDamageDirect(*loaded, 1000, false, BodyPart::Body, 1000, {});
	const auto text = leaveCage(*loaded);
	TEST_CHECK(text.find(agent->name + " beats ") == 0, "the result is \"{0}\"", text);
	const auto again = StateRef<Agent>{loaded.get(), agent.id};
	TEST_CHECK(again->equipment.size() == equipment, "has {0} items instead of {1}",
	           again->equipment.size(), equipment);
	TEST_CHECK(problems().empty(), "no problems");
	leaveCage(state);
	return true;
}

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
	Options::modPath.set(Options::dataPathOption.get() + "/mods");
	Options::modList.set("base:cage_match");
	g_state = mksp<GameState>();
	if (!loadStartedGameState(*g_state, config().getString("common"),
	                          config().getString("gamestate")))
	{
		return EXIT_FAILURE;
	}
	if (!g_state->loadGame(Options::modPath.get() + "/cage_match/rules"))
	{
		return EXIT_FAILURE;
	}
	takeProblems();
	const int result = runTestSuite({
	    {"events", testEvents},
	    {"sandbox", testSandbox},
	    {"errors", testErrors},
	    {"throw", testThrow},
	    {"slam", testSlam},
	    {"soldier_match", testSoldierMatch},
	    {"alien_match", testAlienMatch},
	    {"saved_match", testSavedMatch},
	    {"without_mod", testWithoutMod},
	});
	g_state->current_battle = nullptr;
	g_state.reset();
	return result;
}
