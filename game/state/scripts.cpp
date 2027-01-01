#include "game/state/scripts.h"
#include "dependencies/lua/lauxlib.h"
#include "dependencies/lua/lua.h"
#include "dependencies/lua/lualib.h"
#include "framework/data.h"
#include "framework/framework.h"
#include "framework/logger.h"
#include "framework/mods.h"
#include "framework/sound.h"
#include "game/state/battle/battle.h"
#include "game/state/battle/battlemappart.h"
#include "game/state/battle/battleunit.h"
#include "game/state/city/base.h"
#include "game/state/city/building.h"
#include "game/state/gameevent.h"
#include "game/state/gamestate.h"
#include "game/state/rules/battle/battlemap.h"
#include "game/state/rules/battle/battlemapparttype.h"
#include "game/state/rules/doodadtype.h"
#include "game/state/shared/agent.h"
#include "game/state/shared/organisation.h"
#include "game/state/tilemap/tilemap.h"
#include "game/state/tilemap/tileobject_battlemappart.h"
#include "game/state/tilemap/tileobject_battleunit.h"
#include "library/strings_format.h"
#include <algorithm>
#include <cstdlib>
#include <fstream>
#include <iterator>

namespace OpenApoc
{

namespace
{
// A call that runs longer than this hangs the game, so it ends with an error
constexpr int MAX_INSTRUCTIONS = 20000000;
constexpr const char *UNIT = "OpenApoc.Unit";

Scripts::Script &scriptOf(lua_State *L)
{
	return **static_cast<Scripts::Script **>(lua_getextraspace(L));
}

GameState &stateOf(lua_State *L) { return scriptOf(L).state; }

Battle &battleOf(lua_State *L)
{
	auto &battle = stateOf(L).current_battle;
	if (!battle || !battle->map)
	{
		luaL_error(L, "there is no battle");
	}
	return *battle;
}

UString stringArgument(lua_State *L, int index)
{
	size_t length = 0;
	const char *text = luaL_checklstring(L, index, &length);
	return UString(text, length);
}

// Units are tables with an id, so that a script can keep one without keeping the unit alive
void pushUnit(lua_State *L, const sp<BattleUnit> &unit)
{
	if (!unit)
	{
		lua_pushnil(L);
		return;
	}
	lua_createtable(L, 0, 1);
	lua_pushlstring(L, unit->id.data(), unit->id.size());
	lua_setfield(L, -2, "id");
	luaL_setmetatable(L, UNIT);
}

sp<BattleUnit> findUnit(lua_State *L, int index)
{
	auto &state = stateOf(L);
	if (!lua_istable(L, index) || !state.current_battle)
	{
		return nullptr;
	}
	lua_pushliteral(L, "id");
	lua_rawget(L, lua_absindex(L, index));
	const char *id = lua_tostring(L, -1);
	const auto found =
	    id ? state.current_battle->units.find(id) : state.current_battle->units.end();
	lua_pop(L, 1);
	return found == state.current_battle->units.end() ? nullptr : found->second;
}

// Throws a script error unless the argument is a unit that is on the map
sp<BattleUnit> unitArgument(lua_State *L, int index)
{
	auto unit = findUnit(L, index);
	if (!unit || !unit->tileObject)
	{
		luaL_argerror(L, index, "not a unit on the map");
	}
	return unit;
}

StateRef<BattleUnit> optionalUnit(lua_State *L, int index)
{
	auto unit = findUnit(L, index);
	return unit ? StateRef<BattleUnit>{&stateOf(L), unit->id} : StateRef<BattleUnit>{};
}

Vec3<float> positionArgument(lua_State *L, int index)
{
	return {(float)luaL_checknumber(L, index), (float)luaL_checknumber(L, index + 1),
	        (float)luaL_checknumber(L, index + 2)};
}

Tile &tileArgument(lua_State *L, int index)
{
	auto &map = *battleOf(L).map;
	const Vec3<int> position = positionArgument(L, index);
	if (!map.tileIsValid(position))
	{
		luaL_argerror(L, index, "outside the map");
	}
	return *map.getTile(position);
}

// [unit]

int unitHostile(lua_State *L)
{
	lua_pushboolean(L, unitArgument(L, 1)->owner->isRelatedTo(unitArgument(L, 2)->owner) ==
	                       Organisation::Relation::Hostile);
	return 1;
}

int unitReaches(lua_State *L)
{
	const auto unit = unitArgument(L, 1);
	const auto target = unitArgument(L, 2);
	auto *from = unit->tileObject->getOwningTile();
	auto *to = target->tileObject->getOwningTile();
	const auto delta = to->position - from->position;
	bool reaches = !unit->falling && !target->falling && delta.z == 0 &&
	               std::max(std::abs(delta.x), std::abs(delta.y)) == 1;
	if (reaches)
	{
		BattleUnitTileHelper helper(unit->tileObject->map, false, true, false,
		                            unit->agent->type->bodyType->maxHeight, unit->tileObject);
		reaches = helper.canEnterTile(from, to, true, true, true);
	}
	lua_pushboolean(L, reaches);
	return 1;
}

int unitAct(lua_State *L)
{
	const auto unit = unitArgument(L, 1);
	const auto action = stringArgument(L, 2);
	const auto target = unitArgument(L, 3);
	auto &state = stateOf(L);
	lua_pushboolean(
	    L, unit->setMission(state, BattleUnitMission::act(*unit, action, {&state, target->id})));
	return 1;
}

int unitSpend(lua_State *L)
{
	const auto unit = unitArgument(L, 1);
	const int percent = luaL_checkinteger(L, 2);
	lua_pushboolean(L,
	                unit->spendTU(stateOf(L), unit->initialTU * percent / 100, true, false, false));
	return 1;
}

int unitDrop(lua_State *L)
{
	const auto unit = unitArgument(L, 1);
	const auto at = unit->tileObject->getOwningTile()->position;
	Vec3<float> landing;
	if (!unit->canJumpDown({at.x + luaL_checkinteger(L, 2), at.y + luaL_checkinteger(L, 3), at.z},
	                       landing, true))
	{
		return 0;
	}
	lua_pushnumber(L, unit->tileObject->getOwningTile()->getRestingPosition(false).z - landing.z);
	return 1;
}

int unitFling(lua_State *L)
{
	const auto unit = unitArgument(L, 1);
	const auto at = unit->tileObject->getOwningTile()->position;
	Vec3<float> landing;
	const bool possible = unit->canJumpDown(
	    {at.x + luaL_checkinteger(L, 2), at.y + luaL_checkinteger(L, 3), at.z}, landing, true);
	if (possible)
	{
		unit->fling(stateOf(L), landing);
	}
	lua_pushboolean(L, possible);
	return 1;
}

int unitDamage(lua_State *L)
{
	const int damage = luaL_checkinteger(L, 2);
	unitArgument(L, 1)->applyDamageDirect(stateOf(L), damage, false, BodyPart::Body, 0,
	                                      optionalUnit(L, 3));
	return 0;
}

int unitStun(lua_State *L)
{
	const int damage = luaL_checkinteger(L, 2);
	luaL_argcheck(L, damage > 0, 2, "must be above 0");
	unitArgument(L, 1)->applyDamageDirect(stateOf(L), damage, false, BodyPart::Body, damage,
	                                      optionalUnit(L, 3));
	return 0;
}

int unitControl(lua_State *L)
{
	unitArgument(L, 1)->scripted = true;
	return 0;
}

int unitMove(lua_State *L)
{
	const auto unit = unitArgument(L, 1);
	const Vec3<int> target = positionArgument(L, 2);
	tileArgument(L, 2);
	lua_pushboolean(L,
	                unit->setMission(stateOf(L), BattleUnitMission::gotoLocation(*unit, target)));
	return 1;
}

int unitFace(lua_State *L)
{
	const auto unit = unitArgument(L, 1);
	const Vec3<int> target = positionArgument(L, 2);
	lua_pushboolean(L, unit->setMission(stateOf(L), BattleUnitMission::turn(*unit, target)));
	return 1;
}

// Changes what the unit is, for good
int unitSet(lua_State *L)
{
	const auto unit = unitArgument(L, 1);
	const UString key = stringArgument(L, 2);
	const int value = luaL_checkinteger(L, 3);
	luaL_argcheck(L, value > 0, 3, "must be above 0");
	auto &now = unit->agent->modified_stats;
	auto &full = unit->agent->current_stats;
	if (key == "health")
		now.health = std::min(value, full.health);
	else if (key == "max_health")
		full.health = value;
	else if (key == "strength")
		now.strength = full.strength = value;
	else if (key == "reactions")
		now.reactions = full.reactions = value;
	else if (key == "bravery")
		now.bravery = full.bravery = value;
	else
		luaL_argerror(L, 2, "cannot be set");
	return 0;
}

const luaL_Reg unitFunctions[] = {
    {"hostile", unitHostile}, {"reaches", unitReaches}, {"act", unitAct},
    {"spend", unitSpend},     {"drop", unitDrop},       {"fling", unitFling},
    {"damage", unitDamage},   {"stun", unitStun},       {"control", unitControl},
    {"move", unitMove},       {"face", unitFace},       {"set", unitSet},
    {nullptr, nullptr}};

// unit.name and the like. The functions are in the upvalue.
int unitIndex(lua_State *L)
{
	lua_pushvalue(L, 2);
	if (lua_rawget(L, lua_upvalueindex(1)) != LUA_TNIL)
	{
		return 1;
	}
	const auto unit = findUnit(L, 1);
	if (!unit)
	{
		return 0;
	}
	const UString key = luaL_checkstring(L, 2);
	const auto text = [L](const UString &value) { lua_pushlstring(L, value.data(), value.size()); };
	if (key == "name")
		text(unit->agent->name);
	else if (key == "type")
		text(unit->agent->type.id);
	else if (key == "owner")
		text(unit->owner.id);
	else if (key == "player")
		lua_pushboolean(L, unit->owner == stateOf(L).getPlayer());
	else if (key == "x")
		lua_pushnumber(L, unit->position.x);
	else if (key == "y")
		lua_pushnumber(L, unit->position.y);
	else if (key == "z")
		lua_pushnumber(L, unit->position.z);
	else if (key == "health")
		lua_pushinteger(L, unit->agent->modified_stats.health);
	else if (key == "max_health")
		lua_pushinteger(L, unit->agent->current_stats.health);
	else if (key == "stunned")
		lua_pushinteger(L, unit->stunDamage);
	else if (key == "strength")
		lua_pushinteger(L, unit->agent->modified_stats.strength);
	else if (key == "reactions")
		lua_pushinteger(L, unit->agent->modified_stats.reactions);
	else if (key == "bravery")
		lua_pushinteger(L, unit->agent->modified_stats.bravery);
	else if (key == "moving")
		lua_pushboolean(L, !unit->missions.empty());
	else if (key == "agent")
		text(unit->agent.id);
	else if (key == "conscious")
		lua_pushboolean(L, unit->isConscious());
	else if (key == "dead")
		lua_pushboolean(L, unit->isDead());
	else if (key == "large")
		lua_pushboolean(L, unit->isLarge());
	else if (key == "falling")
		lua_pushboolean(L, unit->falling);
	else
		return luaL_error(L, "a unit has no \"%s\"", key.c_str());
	return 1;
}

int unitEquals(lua_State *L)
{
	lua_getfield(L, 1, "id");
	lua_getfield(L, 2, "id");
	lua_pushboolean(L, lua_rawequal(L, -1, -2));
	return 1;
}

// [battle]

int battleUnit(lua_State *L)
{
	const auto &units = battleOf(L).units;
	const auto found = units.find(stringArgument(L, 1));
	pushUnit(L, found == units.end() ? nullptr : found->second);
	return 1;
}

int battleUnitAt(lua_State *L)
{
	const auto found =
	    tileArgument(L, 1).getUnitIfPresent(!lua_toboolean(L, 4), true, false, nullptr);
	pushUnit(L, found ? found->getUnit() : nullptr);
	return 1;
}

int battleUnits(lua_State *L)
{
	lua_newtable(L);
	int index = 0;
	for (const auto &unit : battleOf(L).units)
	{
		pushUnit(L, unit.second);
		lua_rawseti(L, -2, ++index);
	}
	return 1;
}

int battleBreak(lua_State *L)
{
	auto &tile = tileArgument(L, 1);
	const int strongest = luaL_checkinteger(L, 4);
	int broken = 0;
	// Breaking a part changes what the tile holds
	const auto objects = tile.ownedObjects;
	for (const auto &object : objects)
	{
		if (object->getType() != TileObject::Type::Feature)
		{
			continue;
		}
		const auto part = std::static_pointer_cast<TileObjectBattleMapPart>(object)->getOwner();
		if (part->isAlive() && part->type->constitution <= strongest)
		{
			part->die(stateOf(L));
			broken++;
		}
	}
	lua_pushinteger(L, broken);
	return 1;
}

int battleEffect(lua_State *L)
{
	auto &state = stateOf(L);
	const auto id = stringArgument(L, 1);
	const auto position = positionArgument(L, 2);
	tileArgument(L, 2);
	luaL_argcheck(L, state.doodad_types.count(id), 1, "no such doodad type");
	battleOf(L).placeDoodad({&state, id}, position);
	return 0;
}

int battleSound(lua_State *L)
{
	const auto position = positionArgument(L, 2);
	const auto sample = fw().data->loadSample(stringArgument(L, 1));
	luaL_argcheck(L, sample, 1, "no such sound");
	if (fw().soundBackend)
	{
		fw().soundBackend->playSample(sample, position);
	}
	return 0;
}

int battleSay(lua_State *L)
{
	const auto text = stringArgument(L, 1);
	battleOf(L);
	fw().pushEvent(new GameTextEvent(GameEventType::ModMessage, text, positionArgument(L, 2)));
	return 0;
}

int battleWatch(lua_State *L)
{
	const auto unit = unitArgument(L, 1);
	battleOf(L).watchedUnit = {&stateOf(L), unit->id};
	return 0;
}

int battleOver(lua_State *L)
{
	lua_pushboolean(L, battleOf(L).missionEndTimer > 0);
	return 1;
}

const luaL_Reg battleFunctions[] = {{"unit", battleUnit},     {"unit_at", battleUnitAt},
                                    {"units", battleUnits},   {"smash", battleBreak},
                                    {"effect", battleEffect}, {"sound", battleSound},
                                    {"say", battleSay},       {"watch", battleWatch},
                                    {"over", battleOver},     {nullptr, nullptr}};

// [game]

// The functions for an event are a list in the registry, under the name of the event
int gameOn(lua_State *L)
{
	const auto event = stringArgument(L, 1);
	luaL_checktype(L, 2, LUA_TFUNCTION);
	luaL_getsubtable(L, LUA_REGISTRYINDEX, ("on:" + event).c_str());
	lua_pushvalue(L, 2);
	lua_rawseti(L, -2, lua_rawlen(L, -2) + 1);
	scriptOf(L).events.insert(event);
	return 0;
}

int gameRandom(lua_State *L)
{
	const int from = luaL_checkinteger(L, 1);
	const int to = luaL_checkinteger(L, 2);
	luaL_argcheck(L, from <= to, 2, "must not be below the first");
	lua_pushinteger(L, randBoundsInclusive(stateOf(L).rng, from, to));
	return 1;
}

UString dataKey(lua_State *L) { return scriptOf(L).modId + ":" + stringArgument(L, 1); }

int gameSave(lua_State *L)
{
	auto &data = stateOf(L).scriptData;
	if (lua_isnoneornil(L, 2))
	{
		data.erase(dataKey(L));
	}
	else
	{
		data[dataKey(L)] = stringArgument(L, 2);
	}
	return 0;
}

int gameLoad(lua_State *L)
{
	const auto &data = stateOf(L).scriptData;
	const auto found = data.find(dataKey(L));
	if (found == data.end())
	{
		return 0;
	}
	lua_pushlstring(L, found->second.data(), found->second.size());
	return 1;
}

int gameHours(lua_State *L)
{
	lua_pushinteger(L, stateOf(L).gameTime.getTicks() / TICKS_PER_HOUR);
	return 1;
}

void setField(lua_State *L, const char *name, const UString &value)
{
	lua_pushlstring(L, value.data(), value.size());
	lua_setfield(L, -2, name);
}

void setField(lua_State *L, const char *name, int value)
{
	lua_pushinteger(L, value);
	lua_setfield(L, -2, name);
}

Base &baseOf(lua_State *L)
{
	auto &state = stateOf(L);
	if (!state.current_base)
	{
		luaL_error(L, "there is no base");
	}
	return *state.current_base;
}

int gameSoldiers(lua_State *L)
{
	auto &state = stateOf(L);
	const auto &building = baseOf(L).building;
	lua_newtable(L);
	int index = 0;
	for (const auto &[id, agent] : state.agents)
	{
		if (agent->owner != state.getPlayer() || agent->type->role != AgentType::Role::Soldier ||
		    agent->currentBuilding != building)
		{
			continue;
		}
		lua_newtable(L);
		setField(L, "id", id);
		setField(L, "name", agent->name);
		setField(L, "strength", agent->modified_stats.strength);
		setField(L, "health", agent->modified_stats.health);
		setField(L, "max_health", agent->current_stats.health);
		lua_rawseti(L, -2, ++index);
	}
	return 1;
}

int gameCaptives(lua_State *L)
{
	auto &state = stateOf(L);
	const auto &held = baseOf(L).inventoryBioEquipment;
	lua_newtable(L);
	int index = 0;
	for (const auto &[id, type] : state.agent_types)
	{
		const auto found = held.find(type->liveSpeciesItem.id);
		if (!type->liveSpeciesItem || found == held.end() || found->second == 0)
		{
			continue;
		}
		lua_newtable(L);
		setField(L, "type", id);
		setField(L, "name", type->name);
		setField(L, "count", found->second);
		lua_pushboolean(L, type->bodyType->large);
		lua_setfield(L, -2, "large");
		// Whether it can take hold of someone
		lua_pushboolean(L, type->bodyType->allowed_body_states.count(BodyState::Throwing) > 0);
		lua_setfield(L, -2, "throws");
		lua_rawseti(L, -2, ++index);
	}
	return 1;
}

int gameBase(lua_State *L)
{
	baseOf(L);
	const auto &id = stateOf(L).current_base.id;
	lua_pushlstring(L, id.data(), id.size());
	return 1;
}

// game.menu(title, text, {{label, function}, ...}). Without a function the game goes on as usual.
int gameMenu(lua_State *L)
{
	Scripts::Menu menu;
	menu.title = stringArgument(L, 1);
	menu.text = stringArgument(L, 2);
	luaL_checktype(L, 3, LUA_TTABLE);
	menu.modId = scriptOf(L).modId;
	lua_newtable(L);
	const int functions = lua_gettop(L);
	const int count = luaL_len(L, 3);
	for (int i = 1; i <= count; i++)
	{
		lua_geti(L, 3, i);
		luaL_argcheck(L, lua_istable(L, -1), 3, "must be a list of {label, function}");
		lua_geti(L, -1, 1);
		menu.choices.push_back(stringArgument(L, -1));
		lua_pop(L, 1);
		lua_geti(L, -1, 2);
		lua_rawseti(L, functions, i);
		lua_pop(L, 1);
	}
	luaL_argcheck(L, count > 0, 3, "needs a choice");
	lua_setfield(L, LUA_REGISTRYINDEX, "menu");
	stateOf(L).scripts->menu = menu;
	return 0;
}

int gameStage(lua_State *L)
{
	auto &state = stateOf(L);
	luaL_checktype(L, 1, LUA_TTABLE);
	if (state.current_battle)
	{
		return luaL_error(L, "there is a battle already");
	}
	Scripts::StagedBattle battle;
	const auto list = [L](const char *name, std::vector<UString> &into, const auto &known)
	{
		if (lua_getfield(L, 1, name) == LUA_TTABLE)
		{
			const int count = luaL_len(L, -1);
			for (int i = 1; i <= count; i++)
			{
				lua_geti(L, -1, i);
				into.push_back(stringArgument(L, -1));
				if (!known.count(into.back()))
				{
					luaL_error(L, "%s: there is no %s", name, into.back().c_str());
				}
				lua_pop(L, 1);
			}
		}
		lua_pop(L, 1);
	};
	lua_getfield(L, 1, "map");
	battle.map = stringArgument(L, -1);
	if (!state.battle_maps.count(battle.map))
	{
		return luaL_error(L, "there is no map %s. Rules of a mod need a new campaign.",
		                  battle.map.c_str());
	}
	list("soldiers", battle.soldiers, state.agents);
	list("allies", battle.allies, state.agent_types);
	list("enemies", battle.enemies, state.agent_types);
	luaL_argcheck(L, !battle.enemies.empty() && battle.soldiers.size() + battle.allies.size() > 0,
	              1, "needs units on both sides");
	lua_getfield(L, 1, "spectators");
	battle.spectators = luaL_optinteger(L, -1, 0);
	state.scripts->battle = battle;
	return 0;
}

const luaL_Reg gameFunctions[] = {{"on", gameOn},
                                  {"random", gameRandom},
                                  {"save", gameSave},
                                  {"load", gameLoad},
                                  {"hours", gameHours},
                                  {"base", gameBase},
                                  {"soldiers", gameSoldiers},
                                  {"captives", gameCaptives},
                                  {"menu", gameMenu},
                                  {"stage", gameStage},
                                  {nullptr, nullptr}};

int print(lua_State *L)
{
	UString text;
	for (int i = 1; i <= lua_gettop(L); i++)
	{
		size_t length = 0;
		const char *part = luaL_tolstring(L, i, &length);
		text += (i > 1 ? " " : "") + UString(part, length);
		lua_pop(L, 1);
	}
	LogInfo("{0}: {1}", scriptOf(L).modId, text);
	return 0;
}

void tooLong(lua_State *L, lua_Debug *) { luaL_error(L, "the script takes too long"); }

int withTraceback(lua_State *L)
{
	const char *problem = lua_tostring(L, 1);
	luaL_traceback(L, L, problem ? problem : "unknown error", 1);
	LogWarning("{0}", lua_tostring(L, -1));
	lua_settop(L, 1);
	return 1;
}

// Calls the function below its arguments. On failure, leaves the message on the stack.
bool protectedCall(lua_State *L, int arguments, int results)
{
	const int handler = lua_gettop(L) - arguments;
	lua_pushcfunction(L, withTraceback);
	lua_insert(L, handler);
	// This also starts the count anew
	lua_sethook(L, tooLong, LUA_MASKCOUNT, MAX_INSTRUCTIONS);
	const bool fine = lua_pcall(L, arguments, results, handler) == LUA_OK;
	lua_remove(L, handler);
	return fine;
}

UString popMessage(lua_State *L)
{
	const char *text = lua_tostring(L, -1);
	const UString message = text ? text : "unknown error";
	lua_pop(L, 1);
	return message;
}

lua_State *createState(Scripts::Script &script)
{
	lua_State *L = luaL_newstate();
	*static_cast<Scripts::Script **>(lua_getextraspace(L)) = &script;
	luaL_requiref(L, LUA_GNAME, luaopen_base, 1);
	luaL_requiref(L, LUA_TABLIBNAME, luaopen_table, 1);
	luaL_requiref(L, LUA_STRLIBNAME, luaopen_string, 1);
	luaL_requiref(L, LUA_MATHLIBNAME, luaopen_math, 1);
	luaL_requiref(L, LUA_UTF8LIBNAME, luaopen_utf8, 1);
	// Games must be repeatable, so chance comes from game.random
	for (const char *name : {"random", "randomseed"})
	{
		lua_getglobal(L, LUA_MATHLIBNAME);
		lua_pushnil(L);
		lua_setfield(L, -2, name);
	}
	// These read files, or compiled code that can crash the game
	for (const char *name : {"dofile", "loadfile", "load"})
	{
		lua_pushnil(L);
		lua_setglobal(L, name);
	}
	lua_register(L, "print", print);

	luaL_newmetatable(L, UNIT);
	luaL_newlib(L, unitFunctions);
	lua_pushcclosure(L, unitIndex, 1);
	lua_setfield(L, -2, "__index");
	lua_pushcfunction(L, unitEquals);
	lua_setfield(L, -2, "__eq");

	luaL_newlib(L, battleFunctions);
	lua_setglobal(L, "battle");
	luaL_newlib(L, gameFunctions);
	lua_setglobal(L, "game");
	lua_settop(L, 0);
	return L;
}

void push(lua_State *L, const Scripts::Argument &argument)
{
	if (const auto *boolean = std::get_if<bool>(&argument))
		lua_pushboolean(L, *boolean);
	else if (const auto *number = std::get_if<int>(&argument))
		lua_pushinteger(L, *number);
	else if (const auto *text = std::get_if<UString>(&argument))
		lua_pushlstring(L, text->data(), text->size());
	else
		pushUnit(L, std::get<sp<BattleUnit>>(argument));
}
} // namespace

Scripts::Scripts(GameState &state) : state(state)
{
	for (const auto &mod : enabledMods())
	{
		const auto &path = mod.info.getScriptPath();
		if (!mod.error.empty() || path.empty())
		{
			continue;
		}
		// The list of mods already warns about a missing file
		std::ifstream file(mod.path + "/" + path, std::ios::binary);
		if (file)
		{
			run(mod.info.getID(), path, {std::istreambuf_iterator<char>(file), {}});
		}
	}
}

Scripts::~Scripts()
{
	for (auto &script : scripts)
	{
		lua_close(script.L);
	}
}

void Scripts::report(const Script &script, const UString &problem) const
{
	reportProblem(format(tr("Mod \"{0}\": {1}"), script.modId, problem));
}

bool Scripts::run(const UString &modId, const UString &name, const UString &source)
{
	auto &script = scripts.emplace_back(Script{state, modId});
	script.L = createState(script);
	// Only source code: compiled code is not checked and can crash the game
	if (luaL_loadbufferx(script.L, source.data(), source.size(), ("@" + name).c_str(), "t") !=
	        LUA_OK ||
	    !protectedCall(script.L, 0, 0))
	{
		report(script, popMessage(script.L));
		// Half a script does more harm than none
		script.events.clear();
		return false;
	}
	return true;
}

bool Scripts::choose(const Menu &menu, size_t index)
{
	for (auto &script : scripts)
	{
		if (script.modId != menu.modId)
		{
			continue;
		}
		auto *L = script.L;
		const int top = lua_gettop(L);
		bool handled = false;
		if (lua_getfield(L, LUA_REGISTRYINDEX, "menu") == LUA_TTABLE &&
		    lua_rawgeti(L, -1, index + 1) == LUA_TFUNCTION)
		{
			handled = true;
			if (!protectedCall(L, 0, 0))
			{
				report(script, popMessage(L));
			}
		}
		lua_settop(L, top);
		return handled;
	}
	return false;
}

bool Scripts::call(const UString &event, const std::vector<Argument> &arguments)
{
	for (auto &script : scripts)
	{
		if (!script.events.count(event))
		{
			continue;
		}
		auto *L = script.L;
		const int top = lua_gettop(L);
		lua_getfield(L, LUA_REGISTRYINDEX, ("on:" + event).c_str());
		const int functions = lua_gettop(L);
		const int count = lua_rawlen(L, functions);
		for (int i = 1; i <= count; i++)
		{
			lua_rawgeti(L, functions, i);
			for (const auto &argument : arguments)
			{
				push(L, argument);
			}
			if (!protectedCall(L, arguments.size(), 1))
			{
				report(script, popMessage(L));
				// It would fail again each time
				script.events.erase(event);
				break;
			}
			const bool replaces = lua_toboolean(L, -1);
			lua_pop(L, 1);
			if (replaces)
			{
				lua_settop(L, top);
				return true;
			}
		}
		lua_settop(L, top);
	}
	return false;
}

} // namespace OpenApoc
