# 08 - Integrated schedule: Day 1 to victory (Superhuman)

One schedule that books cash, beds, hires, kit, ammunition, garrisons, craft, research and the alien-building chain against each other, day by day. Files 01 (cash), 02 (research) and 03 (soldiers) cite the milestones in section 11 and print no calendar of their own.

**Nothing here is measured.** No campaign has been won and no run has followed this schedule. Every Day below is arithmetic from `docs/superhuman-plan/evidence/schedule_model.py` (standard library, about a second). `python3 schedule_model.py` prints every table in this file; `--daily a` prints the day-by-day ledger. Baseline: develop `874a5700`, checked 2026-12-21, data from that build's `data/mods/base/base_gamestate`. Day N is the harness day: Day 1 is a Tuesday and starts at 12:00; Mondays are Days 7, 14, 21.

## 1. The default schedule (variant a: 100,000 opening, 80,000 a week)

| Day | What happens | What allowed it |
| --- | --- | --- |
| 1 | The Day-1 list (section 3). No second base, no extra labs | Committed list; floor 20,000 |
| 1-14 | Roster grows from 12 to 27. Lethal primaries: 5, 14 from Day 7, 26 from Day 14 | Squad A held at 6 until Day 7; then applicants, armour stock, weapon stock |
| 5 on | Squad A flies two alert sweeps a week (Wednesday, Saturday) | Valkyrie, 12 seats |
| 10, 12 | E1 (first manned UFO recovery won) and E3 (Transporter recovery won) | Input dates. Squad A: 10 soldiers with all the lethal kit |
| 14 | Monday restock: 26 lethal kits. Lethal kit in every garrison becomes a hard rule | Market |
| 15 | First Cult raid; then Tuesday and Friday every week | 8 raiders with guns on the Wolfhound; a garrison of 10 with lethal kit stays home |
| 23 | Base 2 bought with a garrison of 10; Advanced Workshop ordered | Workshop topic done Day 22; 32 lethal kits since Day 21; spending rule passes Day 23 |
| 26 | Advanced Quantum Lab ordered | Topic done Day 24; spending rule |
| 32, 34 | Advanced Workshop and Advanced Quantum Lab built; staff hired in the last three build days | 9 and 8 midnights |
| 33 | Advanced Biochemistry Lab and base 2's last two quarters ordered | Cash after the air budget |
| 38 | First Bio-Transport hull | Bio-Transport topic Day 34; 10 engineers since Day 36 |
| 39 | Crossing unlock at 00:00; The Alien Dimension researched 08:00 | A craft in the alien city at a day rollover |
| 40 | First hull sold; the hull line runs from here | Second hull; 43.75 h each with 10 engineers |
| 41 | Advanced Biochemistry Lab built | 8 midnights |
| 44 | Raid 1 (Sleeping Chamber) | Topic + 48 h preparation; squads A + B (16) |
| 65 | Raid 6 (Control Chamber) | Same cycle, about 4.4 days a building |
| 84 | Raid 10 (Dimension Gate Generator): victory | |

Totals: 20 Cult raids, 23 sweeps, 24 hulls sold, 45 soldiers and 40 technicians at peak, 32 soldiers killed (assumed rates), lowest cash 53,220 on Day 13, no constraint broken. With the spending rule off the same plan wins on Day 79, but cash falls below the floor on Day 24 and to -41,120 on Day 29. The rule costs five days.

## 2. Inputs

### 2.1 Data (read from the build; the model's `DATA` block)

| Item | Value | Source |
| --- | --- | --- |
| Start roster, pay | 10 soldiers at 600; 5 + 5 + 5 technicians at 800. Hire fee = one week's pay, charged at once | [ENGINE gamestate.xml `initial_agents`, `agent_salary`; game/ui/base/recruitscreen.cpp] |
| Start upkeep | 4,700 a week (one lift); pay plus upkeep 22,700. A facility under construction pays no upkeep | [ENGINE facility_types.xml; game/state/gamestate.cpp `weeklyPlayerUpdate`] |
| Facilities: cost / midnights / upkeep | Living Quarters 5,000 / 3 / 300 (10 beds); Security Station 2,000 / 2 / 200; Stores 1,000 / 2 / 100; Quantum lab 10,000 / 5 / 100; Advanced Quantum Lab 25,000 / 8 / 200; Advanced Workshop 12,000 / 9 / 200; Advanced Biochemistry Lab 20,000 / 8 / 200. The three advanced ones are 2x2 with 10 seats | [ENGINE facility_types.xml] |
| Lab and workshop rate | Sum of seated skill per hour. Skill is 60-100, so 400 man-hours an hour for 5 seats and 800 for 10 | [ENGINE game/state/city/research.cpp `Lab::update`; agent_types.xml] |
| Critical path, man-hours | Cheapest first autopsy 6,000 (Hyperworm, Spitter or Popper); three systems 25,000 + 25,000 + 30,000 (after E1); Advanced Quantum Lab 16,000 (after any one system); Dimension Probe 12,000; Advanced Workshop 24,000; UFO type 3 12,000 (after E3); Bio-Transport 18,000 (large lab); The Alien Dimension 6,000; ten buildings 30,000 to 48,000 in raid order, 390,000 in all | [ENGINE research.xml, buildings.xml `accessTopic`, `researchUnlock`] |
| Bio-Transport hull | 35,000 man-hours and 12,000 in a large workshop; 4 seats and eight 2x2 module bays; no engine needed | [ENGINE research.xml, vehicle_types.xml] |
| Alien-building topics | No `required_lab_size`: a 5-seat lab can do them. The Advanced Biochemistry Lab is speed, not a gate | [ENGINE research.xml; game/state/city/research.h] |
| Crossing unlock | Fires at a day rollover with a player craft in the alien city | [ENGINE game/ui/tileview/cityview.cpp `switchDimension`] |
| Market rule | Third-party rows re-roll each Monday: `clamp(rand(0..average + unsold), min, max)` | [ENGINE economy.xml; game/state/city/economyinfo.cpp `EconomyInfo::update`] |
| Weapon rows, mean a week if bought out | Auto Cannon 3.9 (min 3); Megapol Plasma Gun 3.5 (min 3, from week 2); Heavy Launcher 2.3 (week 2); Minilauncher 2.6 (week 3) | [DERIVED from the rule] |
| Armour rows | A set needs five pieces from five rows, so sets a week = the smallest of five rolls: Megapol 8.0, Marsec 2.3 (week 2) | [DERIVED] |
| Ammunition rows | Auto Cannon AP clip 21.8 a week (24 rounds); Megapol Plasma Pod 18.1 (42 shots, week 2); Auto Cannon HE and IN clips 21.8 each. No pod or clip recharges | [DERIVED; ENGINE agent_equipment.xml] |
| Other rows | AP grenade 23 a week, medi-kit 5.5, Hoverbike 6.8 (min 4), Janitor missile 86 (min 50) | [DERIVED] |
| Starters' weapons | 2 Auto Cannons, 2 Laser Snipers, 2 M4000, 2 Stun Grapples, 2 Lawpistols: two lethal kits | [ENGINE gamestate.xml `initial_agent_equipment`] |
| Applicants | New each midnight whatever the relations: 1.5 on average per class (human soldiers and each technical class), plus 0.5 Hybrids and 0.5 Androids while the Mutant Alliance and S.E.L.F. are at 0 or better; each day 0 to a third plus one of each class leave | [ENGINE game/state/gamestate.cpp `updateApplicants`] |
| Healing | 20 health at midnight after a full day at the home base, for up to ten wounded per Medical Bay | [ENGINE game/state/shared/agent.cpp `updateHourly`, `updateDaily`] |
| Craft seats | Valkyrie 8 + 4 (Passenger Module), with a Cargo Module; Wolfhound APC 14, Cargo Module, road only; Bio-Transport 4, so three Passenger Modules for 16 | [ENGINE vehicle_types.xml, vehicle_equipment.xml, gamestate.xml `initial_vehicles`] |
| Hull sale | 34,000. A craft sale pays the current price and writes no stock, so the weekly price rule never lowers it | [ENGINE economy.xml; game/ui/base/buyandsellscreen.cpp `executeOrders`] |
| Start site | One of eight buildings at random, 22 to 32 cells. The two smallest (22 cells) have six free 1x1 cells once the Psi-Gym is gone | [ENGINE base_layouts.xml; data/difficulty4_patch buildings.xml] |
| Base 2 | Warehouse Eight (29 cells) or Ten (24 cells), 20,000; the list below needs 21 cells. At least one of the two is always for sale | [ENGINE game/ui/city/basebuyscreen.cpp price rule; sizes as listed in 03] |

### 2.2 Derived

| Day | Guns owned if bought out (mean stock) | Guns + launchers (mean) | Guns (minimum stock) | Guns + launchers (minimum) | Megapol armour sets | Marsec armour sets |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 5 | 5 | 5 | 5 | 18 | 0 |
| 7 | 12 | 14 | 11 | 13 | 26 | 2 |
| 14 | 20 | 26 | 17 | 23 | 34 | 4 |
| 21 | 27 | 38 | 23 | 33 | 42 | 6 |
| 28 | 35 | 51 | 29 | 43 | 50 | 9 |
| 35 | 42 | 63 | 35 | 53 | 58 | 11 |

"Guns" are Auto Cannons and Plasma Guns; launchers are the Heavy Launcher and Minilauncher. The armour column includes the ten starting sets.

Soldiers that must be present to field the garrison target after staff dilution. The roster has `36 - 4 x stations` slots, shared pro rata between soldiers and technicians; the table is for two stations [EXE BD04, TD10]:

| Technicians at the base | Soldiers present to field 8 | to field 10 | to field 12 |
| --- | --- | --- | --- |
| 10 | 8 | 10 | 12 |
| 15 | 8 | 10 | 12 |
| 20 | 8 | 12 | 15 |
| 25 | 10 | 14 | 19 |
| 30 | 12 | 17 | 23 |
| 45 | 18 | 25 | 34 |

### 2.3 Assumptions (the model's `BASE` block; none is measured)

| Input | Default | Optimistic / late |
| --- | --- | --- |
| E1, E3, first alien body | Day 10, 12, 8 | 8, 8, 4 / 15, 22, 15 |
| Cult raid | 30,000 gross, 3,000 clips and repairs, 0.5 soldiers killed | 45,000, 0.25 / 15,000, 1.0 |
| Alert sweep | Two a week from Day 3, 1,000 each, 0.25 killed | 0.1 killed / three a week, 0.5 killed |
| Killed per recovery / per alien-building raid | 1.0 / 1.5 | 0.5, 1.0 / 2.0, 2.5 |
| Ammunition | One clip per soldier with a gun per battle | 1 / 1.5 |
| Applicant supply | x1.0 | x1.3 / x0.6 |
| Market stock | Mean | Mean / minimum every week |
| Preparation per alien building | 48 h | 24 / 105 |
| Air budget (file 03 owns it) | 4 Hoverbikes + arrays + 50 missiles on Day 1 (30,300); then 5,000, 16,000, then 27,400 on each of the next three Mondays, 15,000 after | Scaled in sections 6-7 |
| Funding | Flat. Score tiers are ignored; the Government-balance cap does not bind (section 10) | - |
| Objective breakers | Per alien-building raid, 02 RS-31: Heavy Launcher HE missiles (240 to 1,400) or, for raids 3 and 6, 21 Marsec High Explosive (16,800); three launchers bought for raid 1 (2,400). The charge and missile rows' stock is not tracked | - |
| Battles | Every modelled battle is won; a dead soldier's weapon comes home, the armour does not | - |
| People | A recruit counts in a garrison or squad on the day of hire. Wounded soldiers are not tracked: at 0.8 health an hour a soldier is back in one to three days, and a squad flies every second or third day | - |
| Timing and hiring details | Squad A is 6 until Day 7, which holds the roster at 14 on Days 2 to 6; a lab restarts 3 h after a topic ends; an alien-building raid takes 10 h; the two spares are hired on the critical-path reserve from Day 14 | - |
| Other | The Cult graph stays at 49% or less; the Wolfhound reaches a temple by road; the start base has no free 2x2; launchers count as lethal kit for garrisons only, because explosives destroy loot (alien-building raids carry them as objective breakers, 02 RS-31) | [MEASURE] each |

## 3. Rules the schedule obeys

1. **Day-1 list.** These are committed before any income is seen. Nothing else is bought before the first Monday unless it leaves 20,000.

| Day 1 | Amount |
| --- | --- |
| Opening balance | 100,000 |
| Sales: Stormdog, Airguard rounds, Elerium-115, displaced bike cannons | 26,830 |
| 2 Security Stations, 2 Living Quarters | -14,000 |
| Air arm: 4 Hoverbikes with Janitor arrays, 50 Janitor missiles | -30,300 |
| Hire fees: 2 soldiers (all the applicant pool holds; the rest of the 4 on Day 2) | -1,200 |
| Their armour, 2 AP grenades, medi-kit and sidearm each; 3 Auto Cannons with clips | -8,890 |
| Balance at the end of Day 1 | 72,440 |

   These figures count the Stormdog at 10,830, which develop paid when the model ran. It now pays the original's 6,000 (F-M7), so the balance is 67,610.

   Kept, not sold: the Wolfhound (the Cult-raid carrier), the Valkyrie, both Phoenixes. Demolished: the Psi-Gym (900 a week, no refund).
2. **Spending rule.** Keep 20,000 at all times. From the first Monday a purchase must also leave one Monday of pay and upkeep, counting no income, because a funding cut is announced only on the Monday it happens. The two spares count as garrison from the second Monday: held to the stricter test below, base 2's garrison falls short. Squad B and other buys off the critical path leave 1.5 Mondays plus 10,000. Hull materials are exempt from the floor: 12,000 returns 34,000 in two days. Lethal kit for a soldier already in a garrison or squad is bought down to the floor.
3. **Air budget last.** It is paid after the floor, the next payroll, and any due order for base 2, the Advanced Workshop or the Advanced Quantum Lab. What cannot be paid is owed and shown in the tables. On a Monday it is paid before that day's hires and before the Advanced Biochemistry Lab, which is speed and not a gate.
4. **Hires.** A hire needs an applicant, a finished bed at that base, cash, and for a soldier a complete armour set in the market. A recruit gets armour, 2 AP grenades, a medi-kit and a Lawpistol; a lethal primary follows when the market has one.
5. **Garrison.** 8 fielded to Day 14 and 10 from Day 15, after dilution, at every owned base, counted with every squad away. From Day 14 every soldier who counts toward a garrison or squad carries a lethal primary.
6. **Sorties.** One sortie a day for the whole force: the model's stand-in for travel and repair. Emergency sweeps under 03's ladder may fly more often; the model does not book them. Squad A (10) flies the Valkyrie: recoveries and sweeps. Cult raids use the Wolfhound and 8 raiders with guns: squad B when it has 8, otherwise squad A. Alien-building raids use both squads on the Bio-Transport. A sweep that finds the day booked flies the next free day.
7. **Ammunition.** Every gun is bought with three clips. Each battle spends one clip per soldier with a gun: AP clips and plasma pods first, HE and IN clips when those run out. The model keeps AP clips and pods in one pool and lets HE and IN clips feed any gun; in the game pods fit only the Plasma Gun and the others only the Auto Cannon, and HE destroys loot. So ammunition is tighter than shown. A battle with no clips left is a broken constraint.
8. **Seats.** A lab or workshop seat produces only when its facility is finished and its technician is hired and housed at that base. Staff for a 2x2 facility are hired in its last three build days. Moved staff lose a day.
9. **Research** follows the original unlock rules: a manned recovery for the three systems, a Transporter for UFO type 3, the rollover crossing, one alien-building topic per won raid. **Engine today:** a Probe or Scout wreck also unlocks the systems (RR-12, RR-13); the schedule does not use it.

## 4. Decisions

- **Cult raids begin Day 15, twice a week.** Before Day 14 the market has sold 14 lethal primaries: enough for the recovery squad or the garrison, not both, and squad A must be home for E1 and E3. Day 14's restock gives 26. File 01 owns the tactical-score cap that this pace must fit. Three a week is the cash measure used in sections 6-7. Raids are a pillar: without them victory moves from Day 84 to Day 122 with the full air budget still paid, or to Day 99 if the air budget is cut to a quarter.
- **Base 2 is bought on Day 23, not Day 1.** It is needed for 2x2 floor space. It is bought the first day that a 2x2 topic is within 48 h, ten soldiers with lethal kit exist beyond base 1's garrison and squad A, and the spending rule passes. The kit is there on Day 21; the cash on Day 23.
- **Base 2 is exposed for its first three midnights.** Living Quarters take three midnights and Security Stations two. The garrison is flown in on the purchase day and stands there as visitors until the quarters finish. Both rule sets draft defenders by presence [EXE BD04]. They must be standing in the building: on develop a base whose only people sit in a docked craft counts as empty and is destroyed without a fight. Whether the harness can hold visitors in a base is [MEASURE].
- **The two extra Quantum labs are not ordered.** With them the early topics finish sooner, but the orders wait for cash and ten physicists wait for beds at base 2, so Bio-Transport is no earlier. 52,400 of air budget goes unpaid and victory slips to Day 95. Part of that slip is the model moving all ten physicists at once; no variation tried made the pair pay. The arm also needs seven free 1x1 cells, which Warehouse Two and Warehouse Eleven do not have. Order the pair only as a declared comparison arm.
- **All three 2x2 facilities go to base 2.** Workshop first, because nine midnights is the longest wait on the path. Base 2 holds a lift, three 2x2, two Security Stations, five Living Quarters and a Stores: 21 cells. Three quarters are bought with the base and the last two with the Advanced Biochemistry Lab. Until those finish on Day 36 base 1's five engineers have no bed there. Ordering them with the workshop instead gains nothing: one day later in variant a, 8 in b and 13 in c. Declared alternative, not the default: the starting-base planner (off by default, changes seeds, no harness support) on Warehouse One, Lovecraft or Thomas More holds the whole list in one base and removes base 2 and its garrison.
- **The Advanced Biochemistry Lab is ordered third (Day 33).** It is not a gate. Its topic is done on Day 10; the order waits for base 2 and the other two orders (Day 26), then 7 more days for cash after the air budget. The chain is 390,000 man-hours: without the lab victory is Day 103.
- **Technicians: 40.** Base 1 keeps 5 physicists and 5 biochemists. 5 engineers are hired at base 2 for the Advanced Workshop; base 1's 5 follow when beds allow (Day 36). 10 physicists and 10 biochemists are hired for base 2. Base 2 then holds 30 technicians and needs 17 soldiers to field 10.
- **Squad B (8) fills as kit and cash allow.** It is complete on Day 46. Raid 1 takes 16 soldiers, so it does not wait for the last two.
- **Hull line.** After the gate craft, the Advanced Workshop builds hulls for sale: 3.8 a week at 22,000 margin each, more than the funding. A craft sale writes no market stock in the original either, so its price does not fall [EXE F-M6; `evidence/resolved-facts.md` 10.3]. If it did, selling at the 17,000 floor would cost 7 days in variant a (Day 91, the same as no hull line), 48 in b and 59 in c.
- **Buy out the AP clip and plasma pod rows every Monday.** At one clip a soldier a battle the plan spends 478 of them and has bought out the market by Day 54; HE and IN clips (87 used) carry the rest. At two clips a battle every clip row is empty on Day 62. Clip use per battle is the first thing to measure in a raid.

## 5. Variant a: original rules, and the engine since fix G4

Each row is a Monday: money moved since the previous row, and the state after that Monday's funding, payroll and purchases. Week 1 also has 26,830 of sales. "B1/B2/A/B/spare" is soldiers by duty; before base 2 exists its staged garrison shows as spare. Seats and technicians are Physics / Biochemistry / Engineering.

| Day | Cash | Funding | Cult loot (raids) | Hulls sold | Pay + upkeep | Air paid (owed) | Capex + kit | Soldiers (lethal kits) | B1/B2/A/B/spare | Technicians P/B/E | Seats P/B/E | Bases | Milestones |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7 | 82,990 | 80,000 | 0 (0) | 0 | 25,200 | 35,300 (0) | 63,340 | 18 (14) | 8/0/10/0/0 | 5/5/5 | 5/5/5 | 1 | Day-1 list |
| 14 | 62,000 | 80,000 | 0 (0) | 0 | 30,900 | 11,420 (4,580) | 58,670 | 27 (26) | 8/0/10/0/9 | 5/5/5 | 5/5/5 | 1 | first body; E1; E3 |
| 21 | 91,490 | 80,000 | 60,000 (2) | 0 | 36,300 | 31,980 (0) | 42,230 | 32 (32) | 10/0/10/8/4 | 5/5/5 | 5/5/5 | 1 | Cult raid 1; 3 systems |
| 28 | 68,220 | 80,000 | 60,000 (2) | 0 | 38,500 | 27,400 (0) | 97,370 | 34 (34) | 10/12/10/2/0 | 5/5/5 | 5/5/5 | 2 | AW topic; base 2; AW ordered; AQPL topic; AQPL ordered |
| 35 | 71,500 | 80,000 | 60,000 (2) | 0 | 51,500 | 17,000 (10,400) | 68,220 | 34 (34) | 10/14/10/0/0 | 15/5/10 | 15/5/15 | 2 | AW built; ABL ordered; AQPL built; Bio-Transport topic |
| 42 | 113,290 | 80,000 | 60,000 (2) | 68,000 | 62,500 | 25,400 (0) | 78,310 | 39 (39) | 10/17/10/2/0 | 15/15/10 | 15/15/15 | 2 | hull 1; crossing; Alien Dimension topic; first hull sold; ABL built |
| 49 | 175,560 | 80,000 | 60,000 (2) | 102,000 | 65,700 | 15,000 (0) | 99,030 | 45 (45) | 10/17/10/8/0 | 15/15/10 | 15/15/15 | 2 | raid 1; raid 2 |
| 56 | 276,930 | 80,000 | 60,000 (2) | 136,000 | 66,900 | 15,000 (0) | 92,730 | 44 (45) | 10/17/10/7/0 | 15/15/10 | 15/15/15 | 2 | raid 3; raid 4 |
| 63 | 396,990 | 80,000 | 60,000 (2) | 136,000 | 66,900 | 15,000 (0) | 74,040 | 45 (45) | 10/17/10/8/0 | 15/15/10 | 15/15/15 | 2 | raid 5 |
| 70 | 498,960 | 80,000 | 60,000 (2) | 136,000 | 66,900 | 15,000 (0) | 92,130 | 43 (45) | 10/17/10/6/0 | 15/15/10 | 15/15/15 | 2 | raid 6; raid 7 |
| 77 | 615,910 | 80,000 | 60,000 (2) | 136,000 | 66,900 | 15,000 (0) | 77,150 | 45 (45) | 10/17/10/8/0 | 15/15/10 | 15/15/15 | 2 | raid 8 |
| 84 | 711,280 | 80,000 | 60,000 (2) | 102,000 | 66,900 | 15,000 (0) | 64,730 | 44 (45) | 10/17/10/7/0 | 15/15/10 | 15/15/15 | 2 | raid 9; raid 10; VICTORY |

**Nothing breaks; five things bind.** Up to 10,400 of air budget is paid a week late. (1) Weapon stock: on Day 15 the plan wants 30 lethal kits (two garrisons of 10 and squad A) and owns 26, so base 2's garrison is armed on Day 21. (2) Cash in weeks 4-6: base 2 waits two days, the Advanced Quantum Lab order two days, the Advanced Biochemistry Lab order 7 days, and technician hires a few days each. (3) Beds and dilution at base 2: from Day 32 to Day 36 the workshop has 5 engineers of 10 (section 4). (4) Lethal kit and soldiers for squads A and B: 16 are ready on Day 44, the day of raid 1. (5) AP clips and plasma pods from Day 54. From week 7 pay and upkeep are 66,900 and the air budget 15,000 against 80,000 of funding: without raids and hulls the plan stands still (section 9).

## 6. Variant b: the engine before fix G4 (180,000 opening, 10,000 a week)

**As designed it is not feasible.** The air budget goes unpaid from Day 14 and the debt reaches 172,900, so in effect there is no air arm. Base 2 slips to Day 40, hull 1 to Day 67, raid 1 to Day 107 and victory to Day 147. Cuts that make it feasible: no Hoverbikes on Day 1 (the three starting air craft only), half the air budget, three Cult raids a week from Day 15.

| Day | Cash | Funding | Cult loot (raids) | Hulls sold | Pay + upkeep | Air paid (owed) | Capex + kit | Soldiers (lethal kits) | B1/B2/A/B/spare | Technicians P/B/E | Seats P/B/E | Bases | Milestones |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7 | 123,790 | 10,000 | 0 (0) | 0 | 25,200 | 2,500 (0) | 63,340 | 18 (14) | 8/0/10/0/0 | 5/5/5 | 5/5/5 | 1 | Day-1 list |
| 14 | 41,120 | 10,000 | 0 (0) | 0 | 32,100 | 0 (8,000) | 60,570 | 27 (26) | 8/0/10/0/9 | 5/5/5 | 5/5/5 | 1 | first body; E1; E3 |
| 21 | 61,490 | 10,000 | 90,000 (3) | 0 | 36,300 | 0 (21,700) | 43,330 | 32 (32) | 10/0/10/8/4 | 5/5/5 | 5/5/5 | 1 | Cult raid 1; 3 systems |
| 28 | 67,270 | 10,000 | 90,000 (3) | 0 | 37,000 | 0 (35,400) | 57,220 | 32 (32) | 10/10/10/2/0 | 5/5/5 | 5/5/5 | 2 | AW topic; AQPL topic; base 2 |
| 35 | 56,000 | 10,000 | 90,000 (3) | 0 | 37,900 | 19,150 (29,950) | 54,220 | 32 (32) | 10/12/10/0/0 | 5/5/5 | 5/5/5 | 2 | AW ordered; AQPL ordered |
| 42 | 55,800 | 10,000 | 90,000 (3) | 0 | 49,100 | 15,480 (21,970) | 35,620 | 34 (34) | 10/12/10/2/0 | 12/5/10 | 15/5/15 | 2 | AW built; AQPL built |
| 49 | 77,210 | 10,000 | 90,000 (3) | 68,000 | 49,900 | 29,470 (0) | 67,220 | 34 (34) | 10/12/10/2/0 | 13/5/10 | 15/5/15 | 2 | Bio-Transport topic; hull 1; crossing; Alien Dimension topic; first hull sold |
| 56 | 77,750 | 10,000 | 60,000 (2) | 136,000 | 56,900 | 7,500 (0) | 141,060 | 42 (43) | 10/17/10/5/0 | 15/5/10 | 15/5/15 | 2 | ABL ordered; raid 1 |
| 63 | 118,670 | 10,000 | 60,000 (2) | 136,000 | 66,900 | 7,500 (0) | 90,680 | 45 (45) | 10/17/10/8/0 | 15/15/10 | 15/15/15 | 2 | ABL built; raid 2 |
| 70 | 131,140 | 10,000 | 30,000 (1) | 136,000 | 66,300 | 7,500 (0) | 89,730 | 44 (45) | 10/17/10/7/0 | 15/15/10 | 15/15/15 | 2 | raid 3; raid 4 |
| 77 | 191,190 | 10,000 | 90,000 (3) | 102,000 | 66,300 | 7,500 (0) | 68,150 | 45 (45) | 10/17/10/8/0 | 15/15/10 | 15/15/15 | 2 | raid 5 |
| 84 | 200,550 | 10,000 | 30,000 (1) | 136,000 | 66,900 | 7,500 (0) | 92,240 | 45 (45) | 10/17/10/8/0 | 15/15/10 | 15/15/15 | 2 | raid 6; raid 7 |
| 91 | 288,220 | 10,000 | 90,000 (3) | 136,000 | 66,900 | 7,500 (0) | 73,930 | 45 (45) | 10/17/10/8/0 | 15/15/10 | 15/15/15 | 2 | raid 8 |
| 97 | 358,490 | 0 | 30,000 (1) | 102,000 | 0 | 0 (0) | 61,730 | 44 (45) | 10/17/10/7/0 | 15/15/10 | 15/15/15 | 2 | raid 9; raid 10; VICTORY |

Lowest cash 41,120 (Day 14), most air budget owed 35,400, 28 Cult raids, 27 sweeps, 28 hulls, 37 killed. Until hull 1 on Day 44 Cult loot is nine tenths of income. The G4 fix is worth 13 days, a full air budget, the Day-1 bikes, and a raid pace that can keep to 01's score cap. With the same cuts in both economies the gap is 18 days (Day 79 against 97).

**This opening is observed, not inferred.** A new game built from the baseline, `874a5700`, at difficulty 4 (three seeds, no play) holds 180,000 with 10,000 a week. Running the weekly pass on it directly moves the balance by -12,700 each time: funding 10,000 less the 22,700 of section 2.1. No clock was run.

## 7. Variant c: original rules, funding cut at the third Monday

**As designed it is not feasible.** After Day 21 two raids a week (54,000 net) barely cover the payroll. The air debt reaches 213,270, cash breaks the floor on Day 77, hull 1 slips to Day 92, and there is no victory by Day 150. Cuts, applied on the Monday of the cut: air budget to a quarter (ammunition for what still flies) and three Cult raids a week. Nothing bought before Day 21 has to be undone, because the spending rule never counted the funding.

| Day | Cash | Funding | Cult loot (raids) | Hulls sold | Pay + upkeep | Air paid (owed) | Capex + kit | Soldiers (lethal kits) | B1/B2/A/B/spare | Technicians P/B/E | Seats P/B/E | Bases | Milestones |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7 | 82,990 | 80,000 | 0 (0) | 0 | 25,200 | 35,300 (0) | 63,340 | 18 (14) | 8/0/10/0/0 | 5/5/5 | 5/5/5 | 1 | Day-1 list |
| 14 | 62,000 | 80,000 | 0 (0) | 0 | 30,900 | 11,420 (4,580) | 58,670 | 27 (26) | 8/0/10/0/9 | 5/5/5 | 5/5/5 | 1 | first body; E1; E3 |
| 21 | 43,470 | 0 | 60,000 (2) | 0 | 36,300 | 0 (11,430) | 42,230 | 32 (32) | 10/0/10/8/4 | 5/5/5 | 5/5/5 | 1 | Cult raid 1; 3 systems; Funding cut |
| 28 | 80,550 | 0 | 90,000 (3) | 0 | 35,700 | 0 (18,280) | 17,220 | 32 (32) | 10/0/10/8/4 | 5/5/5 | 5/5/5 | 1 | AW topic; AQPL topic |
| 35 | 64,030 | 0 | 90,000 (3) | 0 | 37,300 | 0 (25,130) | 69,220 | 32 (32) | 10/10/10/2/0 | 5/5/5 | 5/5/5 | 2 | base 2; AW ordered |
| 42 | 46,400 | 0 | 90,000 (3) | 0 | 42,700 | 13,020 (15,860) | 51,910 | 33 (34) | 10/12/10/1/0 | 5/5/10 | 5/5/15 | 2 | AQPL ordered; AW built |
| 49 | 34,420 | 0 | 90,000 (3) | 0 | 49,300 | 15,860 (3,750) | 36,820 | 33 (34) | 10/12/10/1/0 | 13/5/10 | 15/5/15 | 2 | AQPL built; Bio-Transport topic; hull 1 |
| 56 | 53,150 | 0 | 90,000 (3) | 102,000 | 52,300 | 3,750 (3,750) | 117,220 | 38 (39) | 10/17/10/1/0 | 13/5/10 | 15/5/15 | 2 | crossing; Alien Dimension topic; first hull sold; ABL ordered |
| 63 | 73,840 | 0 | 60,000 (2) | 136,000 | 65,700 | 3,750 (3,750) | 105,860 | 43 (45) | 10/17/10/6/0 | 15/15/10 | 15/15/15 | 2 | ABL built; raid 1 |
| 70 | 123,650 | 0 | 90,000 (3) | 136,000 | 66,900 | 7,500 (0) | 101,790 | 43 (45) | 10/17/10/6/0 | 15/15/10 | 15/15/15 | 2 | raid 2; raid 3 |
| 77 | 172,450 | 0 | 60,000 (2) | 136,000 | 66,300 | 3,750 (0) | 77,150 | 45 (45) | 10/17/10/8/0 | 15/15/10 | 15/15/15 | 2 | raid 4 |
| 84 | 202,560 | 0 | 60,000 (2) | 136,000 | 66,300 | 3,750 (0) | 95,840 | 45 (45) | 10/17/10/8/0 | 15/15/10 | 15/15/15 | 2 | raid 5; raid 6 |
| 91 | 235,580 | 0 | 60,000 (2) | 102,000 | 66,900 | 3,750 (0) | 58,330 | 45 (45) | 10/17/10/8/0 | 15/15/10 | 15/15/15 | 2 | raid 7 |
| 98 | 254,090 | 0 | 30,000 (1) | 136,000 | 66,300 | 3,750 (0) | 77,440 | 45 (45) | 10/17/10/8/0 | 15/15/10 | 15/15/15 | 2 | raid 8; raid 9 |
| 102 | 315,980 | 0 | 30,000 (1) | 68,000 | 0 | 0 (0) | 36,110 | 43 (45) | 10/17/10/6/0 | 15/15/10 | 15/15/15 | 2 | raid 10; VICTORY |

Lowest cash 22,420 (Day 49), most air budget owed 25,130, 30 Cult raids, 28 sweeps, 28 hulls, 39 killed. The cut costs 18 days.

## 8. What the integration cut

1. **A second base on Day 1.** Bought Day 23, with its garrison.
2. **Cult raids from Day 2.** Day 15. Starting on Day 8 gains three days in this arithmetic, but it takes squad A's kit away during the E1 window.
3. **The two extra Quantum labs** (section 4).
4. **Eight Hoverbikes on Day 1.** Four: the Hoverbike row's guaranteed stock is 4 (mean 6.8). The start stores already hold 150 Janitor missiles; 50 more are the row's guaranteed stock.
5. **A lethal garrison in weeks 1-2.** Not purchasable. On Days 1-13 the garrison of 8 stands in armour with grenades, the starters' lasers and M4000s, and eight turrets; the 5 (then 14) lethal primaries go with squad A. This is accepted. It is the largest open risk before Day 14.
6. **A recovery squad of 10 in addition to a lethal garrison at E1.** Same shortage: squad A takes 10 of 14 kits.
7. **A second sortie squad from week 3.** Complete on Day 46.
8. **A second Valkyrie (75,000).** Replaced by keeping the Wolfhound (10,250 of sale forgone) [MEASURE road access].
9. **A garrison of 12 under named threats.** Not funded: it needs 23 soldiers at base 2 and 12 at base 1, eight more than the roster of 45. If a named threat appears, squad B stands down into base 2.
10. **Four AP grenades and a medi-kit for every recruit.** The market sells 23 grenades and 5.5 medi-kits a week: 2 grenades each, and medi-kits for about five recruits a week.
11. **A third Security Station.** Each station takes four roster slots. At a base with 30 technicians a third raises the soldiers needed from 17 to 22.
12. **A Medical Bay at base 2 (12,000, 800 a week).** A wounded soldier of that garrison swaps with one from base 1.
13. **Research for kit and score.** Not scheduled. Free lab time for 02 to fill: the Quantum lab Days 2-9 and from Day 26; the base-1 Biochemistry lab Days 11-38; the Advanced Quantum Lab from Day 35; and the Advanced Biochemistry Lab for about 60 h of each raid cycle.
14. **In b:** the Day-1 bikes and half the air budget. **In c:** three quarters of the air budget from the Monday of the cut; the bikes are already bought.

## 9. Band and single changes

Same model; b and c with their cuts. Optimistic and late change only the inputs of section 2.3.

| Variant | Case | Cult raid 1 | E1 | Base 2 | AQPL built | AW built | Hull 1 | Crossing | Raid 1 | Raid 6 | Victory | Lowest cash | on Day | First break |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a | optimistic | 15 | 8 | 21 | 30 | 30 | 32 | 34 | 37 | 53 | 68 | 50,110 | 12 | none |
| a | default | 15 | 10 | 23 | 34 | 32 | 38 | 39 | 44 | 65 | 84 | 53,220 | 13 | none |
| a | late | 18 | 15 | 32 | 48 | 44 | 52 | 54 | 69 | 102 | 130 | 50,260 | 52 | Day 32 garrison short at B2 |
| b | optimistic | 15 | 8 | 21 | 30 | 31 | 35 | 36 | 40 | 56 | 71 | 40,520 | 14 | none |
| b | default | 15 | 10 | 26 | 41 | 39 | 44 | 45 | 55 | 78 | 97 | 41,120 | 14 | none |
| b | late | 18 | 15 | - | - | - | - | - | - | - | - | -234,460 | 147 | Day 42 cash below floor |
| c | optimistic | 15 | 8 | 23 | 34 | 32 | 36 | 37 | 44 | 60 | 75 | 50,110 | 12 | none |
| c | default | 15 | 10 | 30 | 45 | 42 | 48 | 50 | 62 | 83 | 102 | 22,420 | 49 | none |
| c | late | 18 | 15 | - | - | - | - | - | - | - | - | -412,750 | 147 | Day 35 cash below floor |

The late case does not finish in b or c. Loot is the reason: the same late inputs with loot at 30,000 finish both, with a base-2 garrison one soldier short for a time. At 15,000 a raid, three raids a week do not carry the payroll to the first hull, and cash breaks the floor on Day 42 (b) and Day 35 (c). There the plan is 01's cut ladder (dismiss, sell), and this file gives no victory date.

**With little or no funding, the Cult raids pay for everything.** File 01 limits raids by guard tier (EC-19) and lifetime score (EC-17). In variant a either limit costs no days. In b and c they cost weeks or months, and poor loot costs the campaign. This table runs to Day 300; "-" means no victory by then:

| Variant | Change | Base 2 | Hull 1 | Raid 1 | Victory | Lowest cash | on Day | First break |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| b | default | 26 | 44 | 55 | 97 | 41,120 | 14 | none |
| b | raids stop at the tier-9 Monday, Day 49 | 26 | 44 | 76 | 130 | 41,120 | 14 | none |
| b | raids stop after 16 (4,000 score at 250 each) | 26 | 44 | 68 | 125 | 41,120 | 14 | none |
| b | loot 20,000 a raid | 44 | 85 | 115 | 155 | 34,000 | 84 | none |
| b | loot 15,000 a raid | 264 | - | - | - | 39,310 | 21 | Day 277 garrison short at B2 |
| c | default | 30 | 48 | 62 | 102 | 22,420 | 49 | none |
| c | raids stop at the tier-9 Monday, Day 49 | 30 | 48 | 104 | 183 | 18,400 | 63 | Day 63 cash below floor |
| c | raids stop after 16 (4,000 score at 250 each) | 30 | 48 | 97 | 174 | 22,420 | 49 | none |
| c | loot 20,000 a raid | 68 | - | - | - | 23,470 | 21 | none |
| c | loot 15,000 a raid | - | - | - | - | -804,830 | 294 | Day 28 cash below floor |

At the default inputs a stop costs 28 to 33 days in b and 72 to 81 in c, and in c stopping on Day 49 breaks the cash floor. Neither range is firm. In b, cutting the air budget to a quarter costs no days and shrinks the cost of a stop to 11 to 18; doubled casualties raise it to about 70. In c several single changes, such as a later first recovery, turn that stop into no victory at all. Loot decides both variants: at 15,000 a raid, with nothing else changed, neither finishes; at 20,000 b wins on Day 155 and c does not. So once funding is gone the raids go on (01 EC-17, EC-39), and loot per raid is the first thing to measure.

One change at a time, variant a:

| Change (variant a) | Base 2 | Hull 1 | Raid 1 | Victory | Most soldiers | Killed | Lowest cash | on Day | Most air budget owed | HE and IN clips used | First break |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| default | 23 | 38 | 44 | 84 | 45 | 32 | 53,220 | 13 | 10,400 | 87 | none |
| two extra Quantum labs ordered Day 3 | 23 | 48 | 54 | 95 | 45 | 33 | 38,120 | 5 | 52,400 | 59 | none |
| no Advanced Biochemistry Lab | 23 | 38 | 44 | 103 | 40 | 36 | 53,220 | 13 | 0 | 73 | none |
| launchers not counted as lethal kit | 28 | 41 | 47 | 87 | 45 | 33 | 52,190 | 13 | 10,610 | 79 | none |
| market at minimum stock every week | 23 | 38 | 44 | 84 | 45 | 32 | 51,400 | 13 | 9,680 | 142 | none |
| no staff dilution (roster rule of the engine today) | 23 | 36 | 43 | 83 | 38 | 30 | 53,220 | 13 | 4,580 | 71 | none |
| air budget halved | 21 | 35 | 41 | 81 | 45 | 30 | 52,610 | 13 | 6,210 | 67 | none |
| base 2's last two quarters ordered with the workshop | 23 | 39 | 45 | 85 | 45 | 31 | 53,220 | 13 | 4,580 | 63 | none |
| three Cult raids a week | 21 | 34 | 40 | 81 | 45 | 33 | 53,220 | 13 | 4,580 | 107 | none |
| Cult raids from Day 8 | 21 | 34 | 41 | 81 | 45 | 31 | 58,120 | 5 | 23,750 | 83 | none |
| no Cult raids | 28 | 66 | 82 | 122 | 45 | 25 | 42,270 | 68 | 64,210 | 0 | none |
| no hull line | 23 | 38 | 51 | 91 | 45 | 33 | 53,220 | 13 | 10,400 | 75 | none |
| hulls sell at the 17,000 floor | 23 | 38 | 51 | 91 | 45 | 33 | 53,220 | 13 | 10,400 | 75 | none |
| no sweeps | 21 | 38 | 44 | 84 | 45 | 26 | 53,110 | 13 | 5,890 | 0 | none |
| three sweeps a week, 0.5 killed each | 23 | 38 | 47 | 87 | 45 | 44 | 49,110 | 13 | 7,570 | 185 | none |
| two clips a soldier a battle | 23 | 38 | 44 | 84 | 45 | 32 | 53,220 | 13 | 10,400 | 526 | Day 62 ammunition short |
| no Cult raids and no hull line | 28 | 66 | - | - | 39 | 12 | 53,220 | 13 | 64,210 | 0 | none |
| Cult window closes Day 35 | 23 | 38 | 50 | 90 | 45 | 26 | 53,220 | 13 | 10,400 | 0 | none |
| Cult raids stop at the tier-9 Monday, Day 49 | 23 | 38 | 44 | 84 | 45 | 27 | 53,220 | 13 | 10,400 | 11 | none |
| Cult raids stop after 16 (4,000 score at 250 each) | 23 | 38 | 44 | 84 | 45 | 30 | 53,220 | 13 | 10,400 | 59 | none |
| loot 15,000 a raid | 23 | 41 | 55 | 95 | 45 | 33 | 53,100 | 41 | 39,820 | 59 | none |
| preparation 0 h per building | 23 | 38 | 44 | 71 | 45 | 28 | 53,220 | 13 | 10,400 | 79 | none |
| preparation 105 h per building | 23 | 38 | 46 | 108 | 45 | 37 | 53,220 | 13 | 10,400 | 59 | none |
| spending rule off (buy on the planned day) | 21 | 34 | 38 | 79 | 45 | 30 | -41,120 | 29 | 0 | 67 | Day 24 cash below floor |

## 10. Arithmetic, not measurement

Every Day in this file is arithmetic. E1, E3 and the first body are inputs, not forecasts. Loot per raid, sweeps per week, clips per battle and every casualty rate are guesses. Every battle is assumed won. The hull line has never been run: no benchmark run has manufactured anything. Market means assume the row is bought out every week. Funding is held flat.

Left out of the model, each a way the real calendar can be later:

- Travel, refuel and repair time (one sortie a day stands in for them).
- Wounded soldiers and training: a recruit is as good as a veteran on the day of hire.
- Base defences, and the sweeps of X-COM's own buildings they turn into.
- Lost battles, lost craft, and weapons lost with the dead.
- Score: funding tiers, and the effect of Cult raids on relations. The cap at half the Government's balance is not a worry at the start: a new game leaves the Government 2,319,503 (observed), so the cap stands at over a million.
- Purchase delivery time and the transfer of soldiers between bases.

The measurements that would replace inputs (01 section 11 has the full list and order): (1) funding over the first Mondays of a played campaign (the opening balance and first payment are pinned by `test_starting_base`); (2) one Cult raid: loot, casualties, clips spent, road access for the Wolfhound, weapons recovered; (3) the Monday stock of the weapon, armour and clip rows over three weeks; (4) sweeps flown per week under the containment ladder, and their casualties; (5) the day the first manned UFO is recovered; (6) one hull built and sold, and its price the week after.

## 11. Milestones (variant a, default inputs)

Other files cite these by name. A milestone is met when its condition holds, on whatever Day that is; the Day column is this model's arithmetic.

| Milestone | Day | Condition |
| --- | --- | --- |
| Day-1 list committed | 1 | Section 3 list bought; balance 72,440 or more |
| First alien body | 8 | Input. A body in base 1's stores; needs a Bio-Transport Module on the craft |
| E1 | 10 | Input. A ground mission against a manned UFO won; the three system topics are listed |
| E3 | 12 | Input. A Transporter recovery won; UFO type 3 is listed |
| Lethal garrison | 14 | Every soldier counted in a garrison or squad carries an Auto Cannon, Plasma Gun or launcher |
| First Cult raid | 15 | 8 raiders with guns, Wolfhound with Cargo Module, garrison of 10 intact, Cult graph 49% or less |
| Three systems | 18 | Propulsion, Energy and Control done in the one Quantum lab |
| Base 2 | 23 | A 2x2 topic within 48 h; 10 soldiers with lethal kit staged; spending rule passes |
| Advanced Workshop ordered / built | 23 / 32 | Topic done (Day 22); nine midnights |
| Advanced Quantum Lab ordered / built | 26 / 34 | Topic done (Day 24) and spending rule; eight midnights |
| Bio-Transport researched | 34 | Advanced Quantum Lab staffed |
| Hull 1 | 38 | Advanced Workshop staffed with 10; 12,000 paid |
| Crossing | 39 | Hull across a gate through a midnight; The Alien Dimension is listed |
| Advanced Biochemistry Lab ordered / built | 33 / 41 | First autopsy and its topic done; after the other two orders; spending rule |
| First hull sold | 40 | Hull line running |
| Raid 1 (Sleeping Chamber) | 44 | Topic done + 48 h; squads A + B = 16 with lethal kit; objective breakers aboard (02 RS-31); both garrisons intact |
| Raids 2-5 | 48, 52, 56, 61 | Food Chamber, Alien Farm, Maintenance Factory, Incubator Chamber |
| Raid 6 (Control Chamber) | 65 | As raid 1 |
| Raids 7-9 | 70, 75, 79 | Spawning Chamber, Organic Factory, Megapod Chamber |
| Victory (Dimension Gate Generator) | 84 | Raid 10: tenth building destroyed |

Variant b with its cuts: base 2 Day 26, hull 1 Day 44, raid 1 Day 55, victory Day 97. Variant c with its cuts: Day 30, 48, 62, 102.

**How far to trust a Day.** In the funded case small changes to the policy move victory by about ten days either way (section 9). In b and c raid pace, garrison size and loot can each move it by weeks. Use the order of events and what each waits for; do not plan to a single date.
