# 04 - Engine fidelity: where the engine still differs from the 1997 game, and the order to fix it

**Baseline.** develop `874a5700`, checked 2026-12-21: clean build, 80 of 80 ctest cases, `data/mods/base/base_gamestate` freshly extracted. "Superhuman" is UI button 5, engine difficulty 4. Every number below is the Superhuman value.

**Know first.**

1. The opening economy (`G4`) landed after this baseline, in [#151](https://github.com/khallmark/OpenAIpoc/pull/151): a new game opens with 100,000 and 80,000 a week, as the original does. 06 measures it as a parent and child pair. The other large difference that made the engine *harder*, armour that never wore on aliens and guards, landed in [#148](https://github.com/khallmark/OpenAIpoc/pull/148) (`NA-WEAR` part 1).
2. Nothing here is measured in a campaign at this baseline. Statuses come from reading code, data and tests.
3. An original value that is not bound in the binary is never written into the engine; it goes to section 6.

**Tags.** [EXE id] original binary; [ENGINE path symbol] code or data at the baseline; [DERIVED] arithmetic shown; [MEASURE] unknown until measured; [UNBOUND] original evidence missing. Evidence order: `evidence/adjudications.md`, `resolved-facts.md`, `validation_register.md`.

---

## 1. Status of every key

### 1.1 Landed (the rule is in the engine; no switch turns it off)

The rules reached develop on 2026-12-17 in three squashed commits: `405dff46` (city and campaign state), `5be53782` (battle), `5fd29c6b` (extractors and patch data). "Fix commit" is the single-fix commit on local branch `kevinhallmark/strategic-coach`, not an ancestor of develop.

| Key | Rule now in the engine | Engine | Test | Fix commit | Left over |
| --- | --- | --- | --- | --- | --- |
| `BD01` | Alien movement and detection never start a base defence. | `game/state/city/building.cpp` `Building::detect`, `alienMovement` | `test_city_rules` `aliens_reaching_a_base_do_not_start_a_defence` | `879d0d73` | The test forces a detection and checks only that the base survives. |
| `G2` (`G1`, `G3`, `G9`, `SCORE-C7`) | Monday funding: old income credited; cut for good if the Government is hostile or earlier weeks sum below -2,400; score tier; stored cap at half the Government balance. | `game/state/gamestate.cpp` `GameState::weeklyPlayerUpdate` | `test_weekly_funding` `credit_cap_and_debit`, `cutoff_uses_the_previous_weeks`, `cutoff_boundaries` | `879d0d73` | None. |
| `G4` | A new game keeps the difficulty's opening balance and weekly income: 100,000 and 80,000 (140,000 - 10,000 x difficulty and 92,000 - 3,000 x difficulty). Nothing is paid or charged before the first Monday. [EXE `FUN_000b94c0`, file `0x11BC47` and `0x11BC5D`; resolved-facts 3.3] | `game/state/gamestate.cpp` `GameState::updateEndOfWeek` | `test_starting_base` `checkNewGameFunding`, all five difficulties | [#151](https://github.com/khallmark/OpenAIpoc/pull/151) | The original's two quiet Government debits are not reproduced: a new game leaves the Government 2,319,503 (observed), so its cap does not bind. Saves from older builds keep their old balance and income. |
| `F-M1+F-M2+F-M3` (`F-M4`) | Weekly market: the row's first week picks the rule, not its maker. Unsold loot and X-COM goods decay by whole-number steps, and the standing stock cuts their price; city goods move 1% for each unit from the middle stock, at most 3%. | `game/state/city/economyinfo.cpp` `EconomyInfo::update` | `test_economy` | AI-1694 | Stock and price run row by row instead of in two passes. Only the order of random numbers differs. |
| `G8` (`VC-14`) | X-COM is closed down when its balance is below -5,000 after the weekly bills. [EXE `FUN_00060ea4`, file `0xC3548`] | `gamestate.cpp` `GameState::weeklyPlayerUpdate` | `test_weekly_funding` `bad_debts_end_the_game` | AI-1695 | The harness still ends a run by its own rule (`tools/oa_victory.py` `bankrupt`). |
| `SCORE-C1`, `SCORE-C4`, `SCORE-C6` | Research and incident points are booked in the simulation. A downed craft scores once. A falling craft is not charged for the buildings it hits. | `research.cpp` `Lab::update`; `building.cpp` `Building::detect`; `vehicle.cpp` `adjustRelationshipOnDowned`, `updateFalling` | `test_starting_base` `checkLabWork`; `test_city_rules` `detection_ufo2p_rules`, `downed_craft_scores_once`, `falling_craft_costs_no_city_damage` | AI-1695 | An X-COM craft lost to a crash without an attacker costs nothing. The original's only callers are in its projectile code, so this probably matches. |
| `SCORE-C0` (`TD17`, `TD18`) | Killing anyone who is not hostile costs their value. The leadership bonus is 0 once 30 times the casualty points exceed 1,000. Stunned enemies, eggs and chrysalises score with or without storage. A brainsucked agent costs three times its value, once. Only equipment left behind in a lost battle counts as lost. | `battle.cpp` `BattleScore`, `Battle::finishBattle`; `battleunit.cpp` `BattleUnit::die`; `battleunitmission.cpp` | `test_battle_score` | AI-1696 | Not done: points for enemies still standing after a forced win in the Alien Dimension (Part D2, not decoded), and a Corporate Boss worth 0. |
| `F02+F05` (`F01`, `F06`, `T13`), `F15b`, `BD09`, `F17` | Relations are whole numbers with the original's ripple. An aimed hit on a building costs 5, or 25 if it destroys the part; a stray one 0 or 5. A craft destroyed costs 10, a UFO forced down 20. A rift treaty adds 25. A relation of -50 is hostile, except for the funding cut. Bribes follow the original's price. | `organisation.cpp` `adjustRelationTo`, `isRelatedTo`, `costOfBribeBy`, `signTreatyWith`; `scenery.cpp` `handleCollision`; `vehicle.cpp` `adjustRelationshipOnDowned` | `test_org_relations`; `test_diplomacy`; `test_organisation`; `test_city_rules` `building_hits_offend_by_intent` | AI-1699 | A building that holds only Eggs or Chrysalises still starts a battle (`F08`). |
| `F11` (`F11b`, `F12`) | A battle kill costs three times the victim's value with its organisation, or half if that is hostile, half with its allies, and brings a quarter with its enemies. A kill by the victim's own side changes nothing. | `battleunit.cpp` `blameAttacker` | `test_battle_score` `battle_events` | AI-1700 | Stunning costs nothing unless `StunHostileAction` is on. The original's rule for stunning is not decoded (`F22`). |
| `RR-09+RR-10+F-M12` | Once a day up to a third of the applicants and one more leave, and up to three arrive in each class, whatever anyone thinks of X-COM. Staff and applicants stop at 100 agents and 50 per technical class, 180 in all. A base holds six small and four large labs or workshops. | `gamestate.cpp` `GameState::updateApplicants`; `base.cpp` `Base::canBuildFacility` | `test_city_rules` `applicants_come_and_go`; `test_starting_base` `checkConstructionLimits` | AI-1705 | None. |
| `BD08` (`BD10`, `BD11`) | A hostile organisation plans incidents against any building its victim owns at that moment, X-COM's bases included. Two tables from the binary give the odds, weighted by difficulty: at Superhuman the Cult raids 25.0% of the time, Megapol raids 36.8% and storms 25.0%. At most ten incidents wait at once. On an X-COM building without a base nothing happens. An organisation can also turn its victim against its own worst enemy. | `organisation.cpp` `setRaidMissions`, `pickRaidType`, `pickRandomBuilding`, `RaidMission::execute`; `gamestate.cpp` `updateEndOfDay` | `test_city_rules` `raids_reach_bought_bases`; `test_organisation` `raid_relation_pressure` | AI-1726 | The raider's own strength comes from a random building of its own; the original takes one marked building. Whether X-COM's Recyclotorium counts as a target in the original is [UNBOUND]; here it does, so with one base half the Raids and Storms do nothing. |
| `G7` | An organisation's fixed income stays fixed. What its buildings earn is paid out each week and not added to it. The owner at that moment is paid, nobody works in X-COM's buildings, and workers who lose their place count as unemployed. | `gamestate.cpp` `updateOrgFinances`; `building.cpp` `Building::updateWorkforce` | `test_organisation_finance` `weekly_building_income` | AI-1727 | Saves made earlier keep the inflated incomes. |
| `T1` | Takeover only if `rand(0..100) < raw - 100`; raw is twice the displayed percentage. Nothing flips at raw 100 or less: "displayed 49 or less" is safe. | `game/state/shared/organisation.cpp` `Organisation::takeOver` | `test_organisation` `takeover_roll_ufo2p_rules` | `dc0a0409` | No rate check at raw 200; nothing at 0, 1, 50. |
| `T2` | Each organisation is tested once every 5 hours. | `organisation.h` `TICKS_PER_TAKEOVER_ATTEMPT` | same | `dc0a0409` | Random phase per organisation instead of the original's slot order; not limited to the human city. Fidelity only; no fix planned. |
| `UFO_GROWTH_STOP+VC-10` (`RR-15`, `VC-9`, `F4`, `F5`), `T4/F14` | Winning the Control Chamber raid stops UFO growth and arms one mass assault: up to 20 craft in turn from the nine types other than the Probe, none if fewer than 10 are there. The stock is counted but not reduced. Each attacks a standing building whose owner is neither allied to the Aliens nor taken over; about half of the Motherships bring an Overspawn. Winning the Food Chamber raid frees the Mutant Alliance. | `gamestate.cpp` `updateUfoGrowth`, `launchMassAssault`; `battle.cpp` `Battle::exitBattle`; `organisation.cpp` `breakWithAliens` | `test_alien_campaign` `ufo_growth`, `mass_assault`, `food_chamber_frees_the_mutants` | AI-1697 | Stock above the weekly limit is not trimmed while the player looks at the alien dimension. |
| `BD02`, `BD03`, `BD05` | A Mothership on an Overspawn mission puts an Overspawn on open ground; it walks to buildings and tears them down. A UFO that lands on a base attacks with its own crew, less eggs, chrysalises and Queenspawn, and leaves nobody in the building. | `rampage.cpp`; `vehiclemission.cpp`; `building.cpp` | `test_alien_campaign` `mothership_drops_an_overspawn`, `overspawn_tears_buildings_down`, `landing_on_a_base`, `base_attackers_are_the_landed_crew` | AI-1697 | The original's limit of 60 units in a battle. |
| `BD13`, `BD15` | A building is ruined below a tenth of its value. UFOs choose targets by the original's distance from their gate, among standing buildings. | `building.cpp` `isRuined`; `city.cpp` | `test_alien_campaign` `ruined_buildings`, `infiltration_targets_are_near_the_gate`, `attack_targets`, `subversion_targets` | AI-1697 | None. |
| `F2` | An incursion package is launched if the stock covers each of its slots taken alone. A Battleship launched beyond the stock is owed until the weekly growth pays for it. | `gamestate.cpp` `GameState::invasion`, `updateUfoGrowth` | `test_alien_campaign` `package_slots_share_the_stock` | AI-1697 | None. |
| `F7`, `F9` | Every UFO, escorts included, leaves below its package's percentage of its health, and carries the gear its launch score allows. | `gamestate.cpp` `GameState::invasion` | `test_alien_campaign` `damaged_craft_leave_at_package_percent`, `escorts_launch_with_gear_for_the_score` | AI-1697 | None. |
| `SCORE-C2` (`BD07`, `T12`) | The original's detection roll; crew weight x100 on Day 1 before 16:00; no forced detection of X-COM buildings. | `building.cpp` `Building::detect`; `gamestate.cpp` `updateEndOfFiveMinutes` | `test_city_rules` `detection_ufo2p_rules`, `detection_weights_from_exe` | `bc4bf2c5` | None: five buildings every 5 minutes, in turn (`detection_takes_turns`). |
| Growth order | Hourly alien growth in species order, in place. | `building.cpp` `Building::alienGrowth` | `test_city_rules` `alien_growth_ufo2p_rules` | `43ee41b4` | Slot 13 (Brainsucker Pod) is not modelled. |
| `BD06` | Spread needs 3 or more movers; chance 15 + 3 per mover, +20 if the source owner is taken over or allied to the Aliens; target among the first 15 intact buildings within 14 tiles. | `building.cpp` `Building::alienMovement`, `rankNearbyIntact` | `test_city_rules` `alien_movement_ufo2p_rules`, `nearby_intact_buildings` | `76ae28fb` | The gate is on the crew present this hour; growth or a deposit can take a crew of 4 past it. Also runs straight after a UFO deposit. |
| `T8` (`T16`) | The seed building starts with 1 to 4 Brainsuckers and 1 to 5 Anthropods. | `tools/extractors/extract_agent_types.cpp`; `GameState::startGame` | `test_city_rules` `new_game_seed_and_first_incursion` | `b9d95564` | Tested at difficulty 0 only. |
| `F6` first timer | First incursion attempt 10 h plus 0 to 7,200 s after the noon start: Day 1, 22:00 to 24:00. It launches only if a wave fits the alien stock. | `game/state/gametime.h` `vanillaInitialInvasionDelayTicks` | same (timer only) | `b9d95564` | Reset timer and drain rate: `F6`, 3.2. |
| `TD1+TD2+TD3` | Every unit that is not X-COM is scaled at creation: health, time units, stamina, reactions x1.16; natural armour x1.64; inaccuracy x0.84. | `game/state/shared/agent.cpp` `Agent::applyBattleDifficulty` | `test_battle_original_rules` `battle_units_scale_with_difficulty` | `122fba8e` | The test calls the function directly; the five call sites are untested. Type-id exemption: trap 4.1. |
| `VC-1` | An alien-building raid succeeds when the objective is destroyed, not when every alien is dead; the battle stays open until then. | `game/state/battle/battle.cpp` `Battle::checkMissionEnd`, `tryDisableBuilding`; `tools/extractors/extractors.cpp` | `test_battle_original_rules` `alien_raid_waits_for_objectives`, `gate_victory_requires_last_generator`, `spawn_objectives_can_recover`, `stunned_objective_unit_is_neutralised`; `test_city_rules` `alien_building_objectives_from_exe` | `d1dc14fe`, `bce143fa`, `c5e0657f` | Unlock, collapse and score credit are not asserted. The Spawning Chamber objective is units: the Queenspawn and every egg dead or stunned. An objective tile breaks on one hit above its constitution, with no accumulation [ENGINE `battlemappart.cpp` `BattleMapPart::applyDamage`]; the original's tile rule is [UNBOUND]. |
| `VC-2+VC-3+RR-14` | Topics bind by building function; each won raid unlocks the next: Sleeping, Food, Farm, Maintenance, Incubator, Control, Spawning, Organic Factory, Megapod, Gate. | `tools/extractors/extract_buildings.cpp`; `data/common_patch/gamestate/research.xml` | `test_city_rules` `alien_raid_research_chain`, `alien_building_exe_rows` | `c4d00155` | The Alien Dimension topic appears at the first midnight with a player craft in the alien city (`game/ui/tileview/cityview.cpp`), not at the crossing; untested. |
| Post-battle aliens | Aliens that spawn into a building battle are deleted whatever the result; the crew beyond the 36 that spawn moves to one neighbour. | `battle.cpp` `Battle::finishBattle`; `building.cpp` `Building::relocateAliens` | `test_battle_original_rules` `building_battle_aliens_do_not_return` | `77e30ed7` | Tested for a lost battle only. Raids differ: `RAID-UNITS`. |
| Worn-armour wear | A worn piece loses `3 x hit / armour` on every hit of a type that damages armour and is destroyed when the loss reaches its value. A collapsing shield lets the whole hit through. | `game/state/battle/battleunit.cpp` `BattleUnit::applyDamage` | `test_battle_original_rules` `armour_wears_on_hits_it_stops`; `test_battle_disruptor_shield` | `9c234392` | None. |
| `NA-WEAR` part 1 | Natural armour wears per unit and body part by `3 x hit / armour`, tested against its value before the hit. Saves keep the remaining value. | `game/state/battle/battleunit.cpp` `BattleUnit::applyDamage`, `getNaturalArmour` | `test_battle_original_rules` `natural_armour_wears` | [#148](https://github.com/khallmark/OpenAIpoc/pull/148) | None. |
| `TD12+TD13+TD14` reinforcements | Each interval brings one alien of a species that is or was in the battle, among Anthropod, Skeletoid, Spitter and Popper, to an intact pad. At most 60 units, not counting dead aliens. Turn based: 400 of the original's ticks when every side has had its turn. | `battle.cpp` `Battle::updateReinforcements`, `spawnReinforcement`, `findReinforcementPad` | `test_battle_reinforcements` | `git log --grep="Resolves AI-1712"` | When the battle is full the original also forgets the dead alien whose record it reuses, so that species can stop coming. The engine keeps it. |
| Weight and wounded legs | A unit's own speed is kept between 5 and 14, then weight slows it, down to 1. Wounded legs cost people and human-shaped aliens 1 more point in real time and 10 time units a turn. No unit starts a turn with fewer than 10. | `battleunit.cpp` `BattleUnit::getMovementSpeed`, `beginTurn`; `agent.cpp` `Agent::slowByWeight` | `test_battle_original_rules` `weight_and_leg_wounds_slow_units` | `git log --grep="wounded legs slow"` | The original rounds walking (half) and crawling (a third) down to a whole speed. The engine does not. |
| Bleeding and medi-kits | A wound costs 1 health every 100 original ticks. In real time a medi-kit closes a wound after 150 ticks and gives back 5 health; moving or changing posture starts the 150 again. In turn based mode it closes the wound at once and gives no health back. | `battleunit.cpp` `BattleUnit::updateWoundsAndHealing`, `useMedikit` | `test_battle_original_rules` `wounds_bleed_while_a_medikit_closes_them` | `git log --grep="Resolves AI-1717"` | The original treats two body parts at once with a medi-kit in each hand. The engine treats one. |
| What happens between rounds | Once every side has had its turn, 400 of the original's ticks run for every unit: 4 bleeds, and 11 points of stun recovery, shield charge and psi energy. Weapons that recharge gain 11 rounds. | `battle.cpp` `Battle::endTurn`; `battleunit.cpp` `BattleUnit::updateTB`; `aequipment.cpp` `AEquipment::updateInner` | `test_battle_original_rules` `turn_based_rounds_run_400_ticks` | `git log --grep="Resolves AI-1717"` | None. |
| Turn based stamina | When its side's turn starts, a unit gains `max(1, most / 64)` stamina for every 36 of the original's 400 ticks that its unspent time units stand for: 11 to 33 if it spent none. `[TACP.EXE v1.0, VA 0xB8F9B]` | `battleunit.cpp` `BattleUnit::beginTurn` | `test_battle_original_rules` `unspent_time_units_give_stamina_back` | `git log --grep="Resolves AI-1733"` | None. |
| Morale and panic | A unit can panic at morale 30 or less. Real time rolls 0 to 30 against morale every 100 original ticks; turn based mode rolls 0 to 40 when the side's turn starts, then adds 10. A second roll, 0 to 9 less morale, picks frozen (6 or more), berserk (3 or more) or running. Panic gives back 5 a check, or 20 a turn, and ends above 30 with 20 more. A wound costs `50 × damage / full health × (15 - bravery) / 10`. A death frightens the whole side, less so under a good squad leader, and cheers its enemies. A unit that changes sides stops panicking and has at least 40. Berserk units shoot at their usual target or a random tile. `[TACP.EXE v1.0, VA 0xB2EC4, 0xC1B08, 0xB38DC, 0xB3710, 0xB3134, 0x6D1B0]` | `battleunit.cpp` `BattleUnit::checkMorale`, `spreadMoraleForLoss`; `unitailowmorale.cpp` | `test_battle_original_rules` `low_morale_brings_panic_and_recovery`, `wounds_and_deaths_move_morale` | `git log --grep="Resolves AI-1737"` | The original's two kinds of running (to cover, or 10 LOS blocks away) are one in the engine: to a neighbouring LOS block. What psionic panic costs is still unread. |
| Entropy Enzyme | A hit adds 18, up to 255, less what the shield takes. Every 6 original ticks it eats that much from one random piece of worn armour, or from natural armour on every part, then weakens by 1. The rest goes to carried items by size, except alien ones. It never hurts the unit itself. | `battleunit.cpp` `BattleUnit::addEnzyme`, `applyEnzymeEffect` | `test_battle_original_rules` `enzyme_eats_armour_then_items` | `git log --grep="Resolves AI-1721"` | None. |
| Fire, smoke and gas | A tile holds one hazard with a value up to 63 and is visited about every 2 seconds. A cloud moves half of itself to one random neighbour, so it thins out. A fire climbs to 75 and dies within 27 visits, feeding on scenery it can beat with its power plus 0 to 10. Units meet the hazard on their tile once a second, or 25 times in a turn's time units. Fire wears armour, sets units alight for as much as its own power and fades by 4 a second. Smoke hides a sixth of a tile of sight for each point, gas a twelfth. A Popper smokes only while X-COM sees it, by three times its current pace plus 0 to 10. | `battle.cpp` `Battle::updateHazard`, `spreadGas`, `spreadFire`; `battleunit.cpp` `BattleUnit::applyHazardContact`, `applyBlast`; `battleexplosion.cpp` | `test_battle_hazard` | `git log --grep="Resolves AI-1730"` | The shape of a blast is still the engine's own. |
| Sight and cloaking | A unit sees 25 tiles in a straight line and about 16 on the diagonal, less through smoke, and 3 of 16 bearings to either side. A Psimorph sees half as far again. Units look at each other's eye height. A Spitter senses units in front of it within 16 tiles, through walls. A cloaking field in either hand takes 12.5 tiles off how far others see the unit, at once and whatever it does, and spreads shots at it by 2000 / (2 × tiles + 3). `[TACP.EXE v1.0, VA 0x73224, 0x7453C, 0x63A44, 0x76EC8, 0x64960]` | `battleunit.cpp` `BattleUnit::isWithinVision`, `calculateVisionToUnit`, `updateCloak`; `collision.cpp` `TileMap::findCollision` | `test_battle_hazard` `sight_range_and_width`; `test_battle_original_rules` `cloaking_field` | `git log --grep="Resolves AI-1742"` | Exploring the map still uses the engine's own beams, now as wide and long as sight. |
| What spoils a shot | A unit's own miss counts x0.8 when still and x1.25 when walking or running, but not when crawling. Lost health adds its share of the best health, each wound in the arm 150, going berserk 200 and a brainsucker on the head 1000, all out of 100 and joined as a root of squares. `[TACP.EXE v1.0, VA 0x64698]` | `aequipment.cpp` `AEquipment::getAccuracy` | `test_battle_original_rules` `what_spoils_a_shot` | `git log --grep="Resolves AI-1743"` | None. |
| Throws and strays | Strength S and load L give a throwing speed of `(7S / 160 + 16) × (M - L²) / (128L² + M)`, with `M = 49S² / 25`, and an item goes where an arc at that speed reaches: 8 tiles for an item of weight 4 at strength 40, 14 at strength 60. The left hand has 9 tenths of the strength and a wounded arm a quarter. A throw has twice the unit's own miss, x1.1 from the left hand, and the same penalties for health, wounds, berserk and brainsuckers as a shot. Every shot strays level and upright, and upright counts a third. Launchers aim like guns and ignore strength. `[TACP.EXE v1.0, VA 0x7F110, 0x7F230, 0x8100C, 0x64A84, 0x62B89]` | `aequipment.cpp` `AEquipment::getThrowSpeed`, `getAccuracy`, `throwItem`, `fire`; `battle.cpp` `Battle::accuracyAlgorithmBattle` | `test_battle_hazard` `how_far_units_throw`; `test_battle_original_rules` `what_spoils_a_shot`, `shots_stray_both_ways` | `git log --grep="Resolves AI-1744"` | The arc itself is the engine's: it takes the flattest one that lands. If a launcher's stray aim has no clear arc, the engine keeps the first aim. |
| Psionics | Costs to begin and per check: Probe 8 and 3, Control 32 and 4, Stun 16 and 5, Panic 10 and 3. A check comes every 19 original ticks and deals 8 stun or takes 8 morale. In turn based mode an attack takes a tenth of the time units and plays out at once in up to 22 checks of half the effect. A controlled unit gets as much of its turn as the attacker held out for and goes back between rounds. Defence 100 is immune to all but a Probe. A mind shield adds 30, which fades by 1 a second once it leaves the hands. `[TACP.EXE v1.0, VA 0x1C6F20, 0x8879C, 0x89B8C, 0x88F50, 0x66598]` | `battleunit.cpp` `BattleUnit::startAttackPsi`, `sustainPsiAttack`, `updatePsi` | `test_battle_original_rules` `psionic_attacks`, `psionic_defence`; `test_psionics` | `git log --grep="Resolves AI-1745"` | An attack starts at once instead of on the next check. How aliens choose between attacks (`0x93664`) is not ported. |
| Line of fire | A unit holds fire while any other unit, friend or enemy, stands in front of its target. `[TACP.EXE v1.0, VA 0x5BAD8]` | `battleunit.cpp` `BattleUnit::hasLineToPosition` | `test_battle_hazard` `who_blocks_a_shot` | `git log --grep="Resolves AI-1746"` | The original lets a blocker pass that is on the target's side and touches it. |
| Withdrawal | Each squad the AI runs leaves with a chance that grows with time and with the side's losses, the squad's lost health and its lost morale. It makes for the nearest exit it can reach, a floor counting as ten tiles. Nobody withdraws from a raid on an alien building, and a unit under psionic control does not leave. `[TACP.EXE v1.0, VA 0x9BF90, 0x9C65C, 0x224AC]` | `tacticalaivanilla.cpp` `TacticalAIVanilla::withdrawChance`, `think`; `unitaihelper.cpp` `getRetreatMovement` | `test_tactical_ai_retreat` `withdraw_chance`; `test_battle_original_rules` `beaten_squads_withdraw` | `git log --grep="Resolves AI-1747"` | How soon is an estimate: the original also weighs the outcome it expects from the squad's best order, which the engine takes as even. See [battle-ai.md](../original-game/subsystems/battle-ai.md#withdrawal). |

### 1.2 Open

"Harsher": the engine is harder on the player than the original; "softer": the reverse. Keys in brackets are settled by the same fix.

| Engine is | Keys, in fix order | Blocks |
| --- | --- | --- |
| softer | `T10`; `F6` reset | 3.2 |
| neutral or mixed | `RAID-UNITS` (new key); `V-AG-14` (do not port) | 3.4 |

Findings that match, or are low-impact with no action, are in `evidence/findings-summary.md` (193 rows).

---

## 2. How a fix lands

1. **One fix, one commit,** which adds or rewrites the named test. Stage by path.
2. **The test fails first.** Run the new test against the parent commit and see it fail. Where the original defines an order (which pass runs first), the test asserts the order, not only the result.
3. **No runtime switches.** There are no `OpenApoc.Fidelity.*` options and none will be added. A benchmark arm is two binaries: the fix commit and its parent. For landed rules the pairs are the fix commits of 1.1 on `kevinhallmark/strategic-coach` (`T1` and `T2` share one). Before and after on develop compares the whole December bundle, not one rule.
4. **Data fixes are fixes.** `base_gamestate` is generated and untracked. A change in `tools/extractors/` or a patch file needs a fresh extraction, and its test must fail on stale data. A benchmark run records the hash of the game state it loaded as well as the engine commit. For a rule that lives only in data (the research chain), the control arm is the same binary on older data.
5. **Keep upstream's design:** its names, data model and APIs. Depart only with binary evidence or a proven bug, stated in the commit message (section 5).
6. **Re-baseline** after the first group (3.1) and again after each softer fix that changes fights or cash (`BD08` with the roster bundle). 06 owns the protocol.

---

## 3. Open fixes, in order

Each block has up to six parts. **Original:** the 1997 rule. **Engine:** what develop does. **Change:** the edit. **Test first:** the case that must fail before it. **Play:** what changes for the strategy files. **Risk:** what can go wrong.

### 3.1 First group: the engine is harsher than the original

All of this group has landed.

#### `NA-WEAR` - natural armour wears, and hits on limbs are capped

- **Original.** The damage routine handles armour in one of two ways, chosen by the unit's kind byte (unit +0x45). [EXE TACP `FUN_0005f860`; listing archived at `validate/r_v_tactical_difficulty_1_0_work/g1.txt` in the research archive]
  - *Kind 0 (X-COM agents, civilians, the Micronoid):* the word for the body part is the index of a worn armour item, or -1 for none. This is the landed worn-armour rule. [`0x5f9e1` to `0x5fadf`]
  - *Any other kind (aliens, human guards, the base turret):* the word is that unit's own natural armour for the part. With N the armour before the hit and H the hit after the unit's damage modifier: the armour loses `3 x H / N` (integer division), or drops to 0 if that loss is N or more; the unit takes `H - N` if H is larger than N, else nothing. A hit below a third of the armour wears nothing. The value is per unit, so the scaled x1.64 value is what wears. [`0x5fae4` to `0x5fb7f`]
  - *Cap:* for kinds below 2, a hit on the legs (part 0) or an arm (2 and 3) is cut to a third of maximum health (word +0x62). Kind 0 is X-COM, civilians and the Micronoid; kind 1 is human guards, Anthropod, Skeletoid, Spitter, Megaspawn and Psimorph; kind 2 is the turret and the other aliens. [`0x5fc40` to `0x5fc74`; kinds from `agent_type_data` +0x45; part numbers from hit location `0x63b34`]
  - *Own modifier:* what passes a worn piece is scaled by the wearer's own damage modifier. [`0x5fac2`, then `0x5fb8d`]
- **Engine.** Natural armour wears since [#148](https://github.com/khallmark/OpenAIpoc/pull/148). The own modifier and the cap follow the original too. [ENGINE `game/state/battle/battleunit.cpp` `BattleUnit::applyDamage`, `getNaturalArmour`] Guards wear no armour items; their armour is natural (body: Cultist 16, Building Security 20, Police 25, Gangster 22, each x1.64).
- **Change.** Three parts, all landed.
  1. *Wear.* Landed in #148. Each battle unit saves what remains of its natural armour per body part. A hit is tested against the value before it. Old saves start from the scaled type value.
  2. *Own modifier after worn armour.* Scales what passes a worn piece by the unit type's damage modifier.
  3. *Cap.* Cuts a hit on the arms or legs to a third of maximum health, by `AgentType::hitLayout`.
- **Tests.** `natural_armour_wears` in `tests/test_battle_original_rules.cpp` covers part 1, `wearer_modifier_applies_behind_worn_armour` part 2 and `limb_hits_are_capped` part 3.
- **Play.** Wear decides what counts as a lethal kit. Mean hits to kill at Superhuman, every hit on the body:

| Weapon and target (health, scaled body armour) | Before #148 | Original rule, now in the engine |
| --- | --- | --- |
| Lawpistol on a Cultist (46 to 58, 26) | 22 to 28 | 7 to 8 |
| M4000 on a Cultist | 70 to 87 | 9 |
| Auto Cannon AP on a Cultist | 4 to 5 | 3 to 4 |
| Lawpistol on Building Security (46 to 58, 32) | 117 to 148 | 10 |
| M4000 on Building Security | never | 12 to 13 |
| Lawpistol on a Skeletoid (39, 26) | 19 | 6 to 7 |
| Lawpistol on an Anthropod (69, 9) | 5 | 4 |
| Megapol Plasma Gun on a Megaspawn (301, 60) | never | 29 |
| Auto Cannon AP on a Megaspawn | never | 24 |

  [DERIVED: 20,000 simulated kills per row; roll 50 to 150% of the clip's damage (Lawpistol 24, M4000 21, Auto Cannon AP 40, Plasma 35); "never" means the largest roll does not exceed the armour. Hits spread over body parts wear each part more slowly, so the right-hand column is a best case.] Pistols and rifles are now slow but workable against guards and Skeletoids, and sustained fire can bring down a Megaspawn. 03's minimum lethal kit (Auto Cannon AP or Plasma Gun, plus AP grenades) stands until the build is re-baselined. The cap makes a one-hit kill through an arm or the legs impossible.
- **Risk.** Which damage types wear natural armour in the original is not mapped; keep the engine's "damages armour" set. The cap also makes human-shaped aliens and guards tougher against one large hit on a limb.

#### `BD14a+BD16` - losing a base does not kill its people

- **Original.** A base is lost when a defence ends without success, a retreat included. Nobody dies for that reason: every employed agent and every craft homed there is re-homed to the next active base in turn. Losing the last base ends the game. [EXE `FUN_000b32ac` type 2, `FUN_000b3114`, `FUN_000b3270`; that survivors of a retreat come back alive is inferred]
- **Engine.** Matches for a lost or abandoned defence (`Base::die`): the people and craft homed there move to the other bases in turn and the building stands. Quarters can overflow. The same happens when the building comes down, which is at less than a tenth of its value (`BD13`). Both places where the original removes a ruined base (files 0xB87C0 and 0xBD343) only re-home. That losing the crew quarters alone hurts nobody in a base is inferred from that. Test: `second_base_takes_everyone_in` in `tests/test_base_die.cpp`.

### 3.2 Softer group: the engine is easier than the original

Land these after the re-baseline; each makes the game harder. They can land in any order.

#### `TD8+TD9` (with `BD04`, `TD10`) - base-defence roster, station slots, turrets

- **Original.** Defenders are the people at the base plus agents in craft docked there. The budget is 36 minus 4 per finished Security Station, at most 12 off; over budget, each of the four staff classes is cut by the same factor. Each station adds 4 turrets, with no cap of three stations. The turret is unit record 5: health 500, armour 35, scaled to 580 and 57; the plain station carries a Megapol Plasma Gun, the advanced one a Disruptor Gun. [EXE `FUN_000ac7d0`, TACP `FUN_00024110`; resolved-facts 6.4]
- **Engine.** Matches. `Base::getDefenders` finds the people, `BattleMap::createBattle` applies the station places and the cut, and the same list decides whether an attacked base is empty. Turrets are two patch types with armour 35 and the original guns. A station has three numbers: facility type `0x17`/`0x18` in the binary, map sector file "23"/"24", and `FacilityType::sector` 38/39 in the engine; the code tests the last. Tests: `defenders_are_whoever_is_there`, `base_turrets_carry_real_guns`. [ENGINE `battlemap.cpp`; `data/common_patch/gamestate/agent_types.xml`, `agent_equipment.xml`]
- **Risk.** Turrets when the 60 unit slots run out are [UNBOUND] (section 6).

#### `RR-12+RR-13` - which UFO recoveries unlock research

- **Original.** Recovering a Probe or Scout sets only that type's own topic: no loot and none of the three alien-system topics. Those three are set only by a manned recovery that was won. [EXE `FUN_000b300c`, `FUN_000ac08c`, `FUN_000b32ac`; resolved-facts 7.3]
- **Engine.** Matches (tools/extractors/extract_vehicles.cpp; `Battle::finishBattle`, `Battle::exitBattle`). A lost recovery also gives up the craft's equipment. Tests: `ufo_recovery_unlocks`, `only_a_won_recovery_unlocks`.
- **Open.** Whether a retreat after the fight counts as won is [UNBOUND].

#### `V-AG-01` - training (with `V-AG-02`, `V-AG-04`)

- **Original.** A trainee at the home base earns one roll set per midnight; full rate up to 10 trainees per facility; wounded agents heal instead and do not count; psi gains are clamped. [EXE `FUN_0006bf04`, `FUN_0006c058`; resolved-facts 9.1]
- **Engine.** Matches (`Agent::updateHourly`, `Agent::updateDaily`, `Base::getCapacityUsed`). Healing follows the same routine: 20 health at midnight after a full day at home. Test: `checkTraining` in `tests/test_starting_base.cpp`.

#### The rest of the softer group

- **`F-M7`. Original:** a craft sells for (hull price minus default equipment) x health / maximum health, plus installed equipment; ammunition adds nothing. [EXE `FUN_0008da9c`] **Engine:** matches (`Vehicle::getResaleValue`, tests/test_starting_base.cpp).
- **`F-M8`. Original:** a purchase pays nobody; only X-COM's balance is written. [EXE `FUN_0008f7f4`, file `0xF33E4`] **Engine:** matches (`Organisation::purchase`; test `vehicle_ammo_settlement`, AI-1741).
- **`T10`. Original:** guard equipment tier +3 when the organisation is taken over. [EXE `FUN_000b46c4`] **Engine:** no takeover term in the guards' `EquipmentSet::getForType` call. [ENGINE `agent.cpp`] **Test first:** `taken_over_guard_tier`. **Play:** raiding a taken-over organisation meets better guns.
- **`F6` reset.** The reset timer (24 to 72 h) matches the binary, but the binary drains the counter in two places, per frame and per 5 game minutes. At normal speed that would halve every interval: first UFO about 17:00 to 18:00 on Day 1, then one every 12 to 36 h. [EXE `FUN_0006d384`, `FUN_0004ab04`; read statically only] The engine drains once. **Do not change** until the original is watched running (section 6). **Play:** plan air cover for the engine's rate; twice the rate is the risk case.
- **`BD13`. Original:** a building is dead when its remaining tiles are worth less than a tenth of the original sum, and a base falls with it. [EXE `FUN_00070acc`] **Engine:** matches for bases (`Building::buildingPartChange`, `isRuined`; test `second_base_takes_everyone_in`).
- **`BD14b` with `F-M13` and `F10`. Original:** the mission record carries `worth`, the number of map parts destroyed in the battle, counted each time a part is replaced by its damaged form, so one tile can count more than once. After a won base defence X-COM pays 50 x worth. After a building mission in the human city the building's owner pays 50 x worth whatever the result, and the owner's opinion of X-COM falls: nothing up to 69 events, then 1 per 20 events above 50 to 10 at 250, then 1 more per 50 to 50, rippling like any other change. An X-COM building is not billed. [EXE TACP `FUN_000630a0`, `FUN_00087f68`; UFO2P `FUN_000b32ac` at 0xB33C8 to 0xB34A3; record offset +0xA4] **Engine:** matches (AI-1732; `Battle::brokenParts`, `Battle::exitBattle`; test `broken_parts_are_billed`). **Play:** a won defence costs 50 per part broken; on a Cult raid the money falls on the Cult; explosives in a friendly owner's building cost relation. No test of who fired was found, so alien explosives count too.

### 3.3 Endgame group: before any victory claim

All of this group has landed.


### 3.4 Neutral keys: any time, each proven by its test alone

- **`RAID-UNITS`. Original:** the Raid button fields X-COM and the owner's guards only, no aliens and no civilians, and afterwards moves the building's whole alien crew to one neighbour. [EXE `FUN_000ac348` kind 3, file offsets `0xac5e1` to `0xac5f5`; `FUN_000b32ac` call at `0xb3792`; static reading; upstream #1738 agrees] **Engine:** a `RaidHumans` battle takes the building's crew into the fight and deletes it. [ENGINE `battlemap.cpp` `BattleMap::createBattle`, the raid branch; `battle.cpp` `Battle::finishBattle`] **Change:** spawn no aliens in that branch; leave the crew for `relocateAliens`. **Test first:** `raid_fields_no_aliens` in `test_battle_original_rules.cpp` (an infested building: no alien unit in the battle; afterwards its crew is in one neighbour). **Play:** today a Cult raid on an infested temple also fights its aliens, and clears them; after the fix it meets guards only and clears nothing (01, EC-16 to EC-23). Mixed for the player.
- **`V-AG-14`.** The original's battle AI refits a model after each battle; the engine uses fixed heuristics. Do not port (section 5).

---

## 4. Traps

1. **The Corporate Boss exemption is the turret record.** `Agent::applyBattleDifficulty` skips the type `AGENTTYPE_CORPORATE_BOSS`. That record (record 5, image id 0x15) *is* the base turret: the data gives it health 500, armour 35 and the gun-emplacement damage modifier. In the original the tactical program creates and scales turrets, so the exemption never reaches them. Today it does nothing: no code spawns that type, and turrets are separate patch types. If the turret fix spawns record 5 as the turret, turrets will skip scaling and stay at 500 and 35. Keep distinct turret type ids, or remove the exemption, and let `turret_record` prove it; the existing scaling test leaves that type out and would not notice.
2. **Bankruptcy at new game.** The test for bad debts is the last line of `weeklyPlayerUpdate`, which does not run at new game. Keep it inside that function: `updateEndOfWeek(true)` still runs at new game for the market.
3. **Thin tests behind "landed".** No test takes a raid win through to "the next topic is startable"; the scaling and post-battle tests are narrow (1.1). Add the missing cases with the neighbouring fix.
4. **A raid as a sweep is engine-only** (`RAID-UNITS`, 3.4). Do not build doctrine on raids clearing infestations.
5. **Stale data** restores old rules silently (section 2, rule 4).

---

## 5. Relation to upstream OpenApoc

Upstream's December specifications were written from the same binaries (SHA-1 `6be861d6...` for `UFO2P.EXE`, `af32ccc3...` for `TACP.EXE`). They are an independent reading, so agreement is confirmation.

| Pull request | State, 2026-12-21 | What develop has | What to do |
| --- | --- | --- | --- |
| #1730 UFO growth stops with the Organic Factory | merged, in develop | None: this fork stops growth with the Control Chamber raid instead | The binary says Control Chamber. The evidence could be offered upstream. |
| #1738 first infestation, incursions, building battles | open | The same rules for seeding, first timer, growth, movement, detection, takeover and post-battle aliens. The target picker (`BD15`) and base attackers (`BD03`) are done here from the binary. Not taken: the 60-unit cap, raid units (`RAID-UNITS`), battle-map size by unit count | Agreement on every shared rule but three. Do not port its hunk that makes the raided owner's view of X-COM a lasting -60. |
| #1740 learning battle AI | open | Nothing | Confirms `V-AG-14`. Do not port. If it arrives, the benchmark must reset its learning directory for every run. |
| #1741 damage to battle units | open | Worn-armour wear (cherry-picked); the shield rule was already here | None; all of `NA-WEAR` has landed. |
| #1752 organisation raid launches | open | Only "destroyed buildings launch nothing" | Take the rest when upstream merges. |
| #1756 objectives before a raid ends | open | Landed and extended (`VC-1`) | None. |

The three disagreements with #1738, as settled here:

1. **Countdown rate.** Upstream gives later incursions 24 to 72 h apart; the binary has a second drain it does not mention (`F6`). Neither reading is checked against the running game.
2. **Direction of the raid's -60.** Upstream reads it as the owner's view of X-COM and makes it permanent. The write is to X-COM's own row, and the mirror at the end of the battle overwrites it (`F-M11`). The engine is transient too: `finishBattle` rewrites X-COM's row.
3. **Species slots 12 and 13.** Upstream labels them Overspawn and Micronoid; the name table and the spawn code give Micronoid Aggregate (12) and Brainsucker Pod (13, folded into Brainsuckers at battle start). The engine follows the latter.

Upstream's starting-base planner (#1732, merged) is in develop behind two options, off by default; 01 treats it as a declared arm.

---

## 6. Reverse-engineering backlog

Ordered by what the answer would change. "Blocks" is the fix that waits for it.

| # | Question | Decides | Blocks | Next lead |
| --- | --- | --- | --- | --- |
| 2 | Incursion double drain | 3.5 or 7 incursions a week; first UFO at 22:00 or 17:00 | `F6` reset | Time the first incursion in the original under DOSBox at normal speed |
| 4 | Which damage types wear armour | Whether fire and stun gas wear it | none | The per-type branches before `0x5F9E1` |
| 6 | Share of Raid and Storm triggers that fall on a base | How often bases are raided | none | Owner remap at VA `0x1017C` |
| 7 | Turrets when the 60 unit slots run out | Value of a station beyond the third | turret weapons | `FUN_0001f830` slot search |
| 8 | Success flag on a retreat; which base receives re-homed people | Whether a retreat after the fight unlocks research | `RR-13` edge, `BD14a` choice | TACP `FUN_000aff9c`; `FUN_000b3270` |
| 9 | Loot recovery and cargo capacity | Whether a raid craft needs a Cargo Module in the original (the engine discards loot without one) | none | TACP `FUN_00011A90`, `FUN_00014008` |
| 11 | Smaller: objective-tile damage; battle kind 4 and its lasting -60 (`FUN_000ac348`); guard composition tables; accuracy direction; alien tier handicap; attack-incursion targets; battle-map size by unit count; whether days in the alien dimension advance the calendar | Minor | none | The register's "Validator RE leads" |

Closed: what `worth` counts and how it travels between the two programs; the Food Chamber reversal; the alien-building unlock order; the Spawning Chamber's unit objective (TACP `FUN_00025740`).

---

## 7. Low-impact findings that carry an action

| Key | Engine is | Action |
| --- | --- | --- |
| Unit caps | softer | The original caps a battle at 60 units in all; the engine caps each side at 36. Goes with `BD03`. |
| `F08` | softer | Start no battle in a building that holds only Eggs or Chrysalises. |
| `SCORE-C4`, `SCORE-EQLEVEL` | softer, harsher | Charge a craft lost with no attacker; emit all 10 alien equipment tiers (inert below a tactical score of 1,000). |
| `VC-8` | settings | `CrashingDimensionGate=false` matches the original. The first baseline keeps the default (on); switching is a harness change between batches (06 section 2.3). `AllowNearbyVehicleLootPickup` is off by default since AI-1729 (`TD19`). |

---

## 8. Corrections other documents, comments and tests still need

Each goes with the fix named, or in a documentation commit.

| Where | Wrong today | Correct |
| --- | --- | --- |
| `docs/campaign-plan.md`, body text (a banner at its top lists the errors) | Takeover every 125 minutes at any infiltration; stations inert | `T1`/`T2`; 4 turrets a station |
| `ufogrowth.h`; `ufoincursion.h` | Gate justified from UFOpaedia prose; threshold "is NOT type_percent" | `FUN_0006edac`, `FUN_000b4538` case 7; the threshold is the package slot's percentage |
| `agent.cpp`, comment in `applyBattleDifficulty` | "UFO2P skips record 0x15" | 0x15 is the image id; the record is 5, the base turret |
| `docs/original-game/findings/O2-cargo-seize-pass2.md`; `evidence/validation_register.md` rows `F-M13`, `F10` | `worth` is always zero, or unbound | Bound: the `BD14b` refuter row and 3.2 |
| `evidence/adjudications.md`, `VC-1` and `F-M11` | "Queen check"; no mention of upstream's reading | The check covers eggs too; #1738 reads the -60 the other way (section 5) |
