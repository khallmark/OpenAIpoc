#pragma once

#include "game/state/stateobject.h"
#include "library/sp.h"
#include "library/strings.h"

namespace OpenApoc
{

class GameState;
class Building;

// Read-only campaign target: the lowest numbered open, surviving alien building.
StateRef<Building> nextRaidableAlienBuilding(GameState &state);

struct TurboBlockers
{
	size_t hostiles = 0;
	size_t attackMissions = 0;
};

// Without diagnostics the per-frame speed check stops at the first blocker.
bool checkCityTurbo(const GameState &state, TurboBlockers *counts = nullptr);

// Answers the harness "GS <query>" command with a single line of key=value pairs.
// Returns an empty string for an unrecognised query.
UString introspectGameState(GameState &state, const UString &query);

// One line for the harness city trace: tick, RNG state, a hash over every vehicle, then the
// player's vehicles in full. Two runs of the same commands must produce identical lines.
UString traceCityStep(const GameState &state);

// The same for a battle: one hash per kind of thing, so a difference names what diverged first,
// then the current player's units in full.
UString traceBattleStep(const GameState &state);

// Installs introspectGameState as the framework harness query handler, bound weakly to this
// state. Safe to call repeatedly; the most recent live state wins. Called from the two root
// gameplay stages (CityView, BattleView) so the hook survives city<->battle transitions.
void registerGameStateIntrospection(const sp<GameState> &state);

} // namespace OpenApoc
