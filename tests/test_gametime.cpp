#include "framework/frameschedule.h"
#include "game/state/battle/battle.h"
#include "game/state/battle/battledoor.h"
#include "game/state/battle/battleexplosion.h"
#include "game/state/battle/battlehazard.h"
#include "game/state/battle/battlescanner.h"
#include "game/state/battle/battleunit.h"
#include "game/state/gamestate.h"
#include "game/state/rules/battle/damage.h"
#include "game/state/shared/projectile.h"
#include "game/state/tilemap/tilemap.h"
#include "game/state/tilemap/tileobject_projectile.h"

using namespace OpenApoc;

// Run the real battle update with no combatants, advancing only at simulation deadlines.
static bool checkMissionDelay(int rate, unsigned speed)
{
	GameState state;
	auto battle = mksp<Battle>();
	battle->map.reset(new TileMap({1, 1, 1}, VELOCITY_SCALE_BATTLE, {24, 24, 20}, {}));
	state.current_battle = battle;
	battle->missionEndTimer = 1;
	FrameSchedule schedule({}, FrameSchedule::originalRate, rate);
	unsigned draws = 0;
	const unsigned elapsed = 576 * speed;
	while (battle->missionEndTimer <= TICKS_PER_TURN && state.gameTime.getTicks() <= elapsed)
	{
		const auto work = schedule.advance(schedule.nextDeadline());
		if (work.simulate)
			state.update(speed);
		draws += work.render;
	}
	state.current_battle.reset();
	// The base game's mission timer counts simulation calls, while AI uses game time.
	return battle->missionEndTimer == 577 && state.gameTime.getTicks() == elapsed && draws > 0 &&
	       battle->aiBlock.ticksLastThink == elapsed - 36;
}

static bool checkBattleTimers()
{
	GameState state;
	auto battle = mksp<Battle>();
	state.current_battle = battle;
	battle->map.reset(new TileMap({3, 1, 1}, VELOCITY_SCALE_BATTLE, {24, 24, 20},
	                              {{TileObject::Type::Projectile}}));
	auto shot = mksp<Projectile>();
	shot->position = shot->previousPosition = {0.5f, 0.5f, 0.5f};
	shot->spritePositions.push_back(shot->position);
	shot->sprite_distance = 0.25f;
	shot->tail_length = 4;
	shot->velocity = {9, 0, 0};
	shot->lifetime = 0.75f;
	state.damage_types["DAMAGETYPE_TEST"] = mksp<DamageType>();
	shot->damageType = {&state, "DAMAGETYPE_TEST"};
	shot->delay_ticks_remaining = 3;
	battle->map->addObjectToMap(shot);
	battle->projectiles.insert(shot);
	auto hazard = mksp<BattleHazard>();
	hazard->ticksUntilVisible = 5;
	battle->hazards.insert(hazard);
	auto blast = mksp<BattleExplosion>();
	blast->ticksUntilExpansion = 8;
	battle->explosions.insert(blast);

	// Six ticks in two batches: three ticks of flight at 1/4 tile per tick.
	state.update(2);
	state.update(4);
	const bool atRange = shot->tileObject && shot->position.x == 1.25f && shot->age == 0.75f;
	state.update(1);
	state.current_battle.reset();
	return atRange && !shot->tileObject && battle->projectiles.empty() &&
	       shot->delay_ticks_remaining == 0 && hazard->ticksUntilVisible == 0 &&
	       hazard->nextUpdateTicksAccumulated == 7 && blast->ticksUntilExpansion == 1;
}

int main()
{
	GameTime clock(143);
	if (clock.addTicks(0) || clock.secondPassed() || clock.addTicks(1) != 1 ||
	    !clock.secondPassed())
		return 1;
	if (clock.addTicks(1) || !clock.secondPassed() || clock.fiveMinutesPassed())
		return 2;
	clock.clearFlags();
	if (clock.secondPassed() || clock.addTicks(43200 - 145) != 299 || !clock.fiveMinutesPassed())
		return 3;
	if (clock.addTicks(TURBO_TICKS) != 300 || clock.hourPassed())
		return 4;
	clock = GameTime(6 * TICKS_PER_DAY - 1);
	clock.addTicks(1);
	if (!clock.weekPassed() || !clock.dayPassed() || !clock.hourPassed() ||
	    !clock.fiveMinutesPassed() || !clock.secondPassed())
		return 5;
	clock.clearFlags();
	clock.addTicks(TICKS_PER_DAY);
	if (!clock.dayPassed() || clock.weekPassed())
		return 6;
	clock.addTicks(7 * TICKS_PER_DAY);
	if (!clock.weekPassed())
		return 7;
	for (int rate : {15, 60, 144})
		for (unsigned speed : {1, 2, 4})
			if (!checkMissionDelay(rate, speed))
				return 8;

	GameState state;
	Battle battle;
	battle.participants.emplace_back(&state, "ORG_PLAYER");
	battle.updateTB(state);
	if (battle.ticksWithoutAction != 1 ||
	    battle.ticksWithoutSeenAction[battle.participants.front()] != 1)
		return 9;
	if (!checkBattleTimers())
		return 10;
	if (clock.getTicksBetween(1, 22, 59, 59, 1, 23, 59, 59) != 518400 ||
	    clock.getTicksBetween(1, 23, 59, 59, 2, 0, 0, 0) != 144 ||
	    clock.getTicksBetween(2, 0, 0, 0, 1, 23, 59, 59) != 0)
		return 11;
	// The campaign begins on Tuesday March 7. March 31 is Friday, April 2 is Sunday.
	if (GameTime(24 * TICKS_PER_DAY).daysUntilSunday() != 2 ||
	    GameTime(26 * TICKS_PER_DAY).daysUntilSunday() != 0)
		return 12;
	return 0;
}
