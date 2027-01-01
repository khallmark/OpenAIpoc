#pragma once

#include "library/sp.h"
#include "library/strings.h"
#include <list>
#include <optional>
#include <set>
#include <utility>
#include <variant>
#include <vector>

struct lua_State;

namespace OpenApoc
{

class BattleUnit;
class GameState;

// The Lua scripts of the enabled mods. The engine calls events, a script answers with the functions
// in docs/modding.md. Every function is written by hand in scripts.cpp: scripts see none of the
// engine's classes, so those stay free to change.
class Scripts
{
  public:
	// A list of choices for the player
	struct Menu
	{
		UString title;
		UString text;
		std::vector<UString> choices;
		// The mod that asked
		UString modId;
	};
	// A battle that a script sets up. Nobody has equipment, nothing is won or lost but what the
	// script decides, and soldiers get their equipment back afterwards.
	struct StagedBattle
	{
		UString map;
		// Ids of soldiers
		std::vector<UString> soldiers;
		// Types of units that appear on either side
		std::vector<UString> allies;
		std::vector<UString> enemies;
		int spectators = 0;
	};

	using Argument = std::variant<bool, int, UString, sp<BattleUnit>>;

	// Runs the scripts of all enabled mods
	explicit Scripts(GameState &state);
	~Scripts();
	Scripts(const Scripts &) = delete;
	Scripts &operator=(const Scripts &) = delete;

	// Runs a script from memory, as if it belonged to the mod with this id
	bool run(const UString &modId, const UString &name, const UString &source);

	// Calls the functions that scripts gave for this event, in the order of the mods. Returns true
	// as soon as one of them returns true, which means it replaces what the game does by itself.
	bool call(const UString &event, const std::vector<Argument> &arguments = {});

	// What a script has asked for since the last call, for the screens to show
	std::optional<Menu> takeMenu() { return std::exchange(menu, {}); }
	std::optional<StagedBattle> takeBattle() { return std::exchange(battle, {}); }
	// Calls the function behind a choice. Returns false if the script leaves it to the game.
	bool choose(const Menu &menu, size_t index);

	std::optional<Menu> menu;
	std::optional<StagedBattle> battle;

	// One mod's script. Mods cannot see each other's variables.
	struct Script
	{
		GameState &state;
		UString modId;
		lua_State *L = nullptr;
		// Events with a function that still works
		std::set<UString> events;
	};

  private:
	void report(const Script &script, const UString &problem) const;

	GameState &state;
	std::list<Script> scripts;
};

} // namespace OpenApoc
