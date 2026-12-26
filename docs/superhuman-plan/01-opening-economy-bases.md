# 01 - Opening, economy, staffing, bases and income (Superhuman)

How the money works, what to buy and when, who to hire and where to put them, and the three income pillars: raid the Cult of Sirius and sell the loot, manufacture and sell, and expand to a second base when the schedule needs it. Rules are `EC-n`. Dates are not printed here: every Day comes from `08-integrated-schedule.md` and is cited by milestone name.

Baseline: develop `874a5700`, checked 2026-12-21; data values were read from that build's `data/mods/base` archives and patches. **Nothing here has won a campaign.** No run has raided the Cult, manufactured for sale, or followed this spending rule.

**The plan in ten lines**

1. The original opens with 100,000 and 80,000 a week; start pay and upkeep are 22,700, so the first Monday nets +57,300 [DERIVED 2.1]. The engine matches since fix G4; builds before it open at 180,000 with 10,000 a week. Read the first funding screen and play the matching variant of 08.
2. Day 1 buys one committed list (EC-1) and ends at 72,440. No second base, no extra labs, no technicians.
3. One spending rule (EC-2): keep 20,000 always; from the first Monday a purchase must also leave one Monday of pay and upkeep. Income is never counted.
4. Guns are scarcer than cash. The market sells about four Auto Cannons a week, and Lawpistols, M4000s and Laser Snipers barely hurt armoured guards on this build. Hire to 14 on Day 2, then as fast as armour, beds and applicants allow; lethal primaries follow each Monday's restock.
5. Cult raids start at 08's milestone **First Cult raid**, twice a week, with the RAID button and a craft that has a Cargo Module. Plan on 30,000 a raid until one is measured. While funding lasts they stop at a lifetime tactical score of 4,000 (EC-17); without funding they cannot stop.
6. Base 2 is bought at milestone **Base 2**, for 2x2 floor space, with ten armed soldiers standing in it the same day. It holds all three advanced facilities.
7. The Advanced Workshop builds Bio-Transport hulls for sale from milestone **First hull sold**: 3.8 a week at 22,000 margin each. A craft sale never lowers the craft price.
8. Without Cult raids 08's victory moves 38 days later, or 18 if the air budget is cut to a quarter as well; without raids and hulls the plan never finishes.
9. Funding ends for good at a Monday when the Government's view of X-COM is below -50, or when the lifetime score of completed weeks is below -2,400. Section 9 owns the score bands.
10. After a cut: air budget to a quarter, three raids a week, then the ladder of EC-39. The game is lost at the first Monday that leaves the balance below -5,000.

## 1. Conventions

Tags: **[EXE id]** bound to the 1997 binaries, the id being a validation key (precedence `evidence/adjudications.md`, then `evidence/resolved-facts.md`, then `evidence/validation_register.md`); **[ENGINE path symbol]** code or data at the baseline; **[GUIDE name url]** community source, paraphrased; **[DERIVED]** arithmetic on tagged inputs; **[MEASURE]** unknown, with section 11 saying how to measure it; **[UNBOUND]** no binary evidence yet.

**Day N** is the harness day: Day 1 is a Tuesday starting at 12:00, and Mondays are Days 7, 14, 21. A Monday's 00:00 runs, in order: organisation finances, UFO growth, market restock and prices, funding, the score rollover, pay and upkeep, guard tier +1 [ENGINE game/state/gamestate.cpp `updateEndOfWeek`, `weeklyPlayerUpdate`]. A facility placed on Day d with T build days is usable at 00:00 of Day d+T; it pays no upkeep until then. "Superhuman" is UI button 5, engine difficulty 4. An **Engine today** note marks where develop still differs from the original in a way that changes play now; fix keys are in `04-engine-fidelity.md`.

## 2. How the money works

### 2.1 Parameters

| Item | Value | Source |
| --- | --- | --- |
| Opening (original) | 100,000; stored weekly income 80,000; nothing charged at new game | [EXE G4]; [ENGINE data/difficulty4_patch organisations.xml] |
| Start roster | 10 soldiers at 600 and 5 + 5 + 5 technicians at 800 = 18,000 a week. 30 beds, 25 used | [ENGINE gamestate.xml `initial_agents`, `agent_salary`] |
| Start upkeep | 4,700 a week: lift 200, Repair Bay 500, Containment 400, Biochemistry lab 100, 3 Living Quarters 900, Medical Bay 800, Psi-Gym 900, Quantum lab 100, 2 Stores 200, Training Area 500, Workshop 100 | [ENGINE facility_types.xml `weeklyCost`] |
| Start burn | 22,700 a week; 21,800 once the Psi-Gym is gone | [DERIVED] |
| Hire fee | One week's pay at once; pay again each Monday. Dismissal is free. A hire needs a free bed in finished quarters | [EXE V-AG-07]; [ENGINE game/ui/base/recruitscreen.cpp] |
| Prices | One price per row for buying and selling. Buying from a maker whose view of X-COM is -50 or lower is refused. An unresearched alien item sells for 0 | [EXE F-M5] |
| Cancel and demolish | Cancelling a build refunds `cost x days left / build days`. A finished facility refunds nothing | [EXE G9] |
| Undelivered order | Refunded after 6 game hours | [ENGINE game/state/city/vehicle.h `TICKS_CARGO_TTL`] |

Facilities [ENGINE facility_types.xml]:

| Facility | Cost | Build days | Upkeep | Holds |
| --- | --- | --- | --- | --- |
| Living Quarters | 5,000 | 3 | 300 | 10 beds |
| Security Station | 2,000 | 2 | 200 | 4 turrets |
| Stores | 1,000 | 2 | 100 | 10,000 units |
| Workshop | 6,000 | 6 | 100 | 5 engineers |
| Quantum or Biochemistry lab | 10,000 | 5 | 100 | 5 scientists |
| Medical Bay | 12,000 | 4 | 800 | 10 patients |
| Training Area / Psi-Gym | 8,000 / 15,000 | 5 / 6 | 500 / 900 | 10 |
| Alien Containment | 7,000 | 4 | 400 | 20 |
| Repair Bay (2x2) | 9,000 | 5 | 500 | 12 |
| Advanced Workshop (2x2) | 12,000 | 9 | 200 | 10 engineers |
| Advanced Quantum Lab (2x2) | 25,000 | 8 | 200 | 10 |
| Advanced Biochemistry Lab (2x2) | 20,000 | 8 | 200 | 10 |

### 2.2 The Monday funding pass

The pass credits the stored income F, then tests the cut (section 9.1), then changes F by the week's score and stores the result [EXE G1, G2]; [ENGINE `weeklyPlayerUpdate`, `calculateFundingModifier`]. Tiers are strict and the most extreme one wins:

| Week score | Change to F | At F = 80,000 |
| --- | --- | --- |
| above 12,800 / 6,400 / 3,200 | +F/4 / +F/5 / +F/8 | +20,000 / +16,000 / +10,000 |
| above 1,600 / 800 / 400 | +F/12 / +F/16 / +F/20 | +6,667 / +5,000 / +4,000 |
| 0 to 400 | none | 0 |
| below 0 / -400 / -800 / -1,600 | -F/15 / -F/10 / -F/5 / -F/4 | -5,333 / -8,000 / -16,000 / -20,000 |

The result is stored, so tiers compound: four weeks below -1,600 take 80,000 to about 25,300 [DERIVED]. F is also capped at half the Government's balance [EXE G5]; a new game leaves it 2,319,503 (observed), so the cap does not bind. A Government with no money sets F to 0 without the permanent cut, and F then stays 0 because every tier is a fraction of F [ENGINE `weeklyPlayerUpdate`]. 08 holds funding flat.

**Engine today.** Matches since fix G4 ([#151](https://github.com/khallmark/OpenAIpoc/pull/151)): a new game opens at 100,000 with 80,000 a week, and the first scoreless Monday leaves 157,300 on the starting payroll with nothing bought [ENGINE gamestate.cpp `updateEndOfWeek`; `test_starting_base`]. Before the fix the weekly pass ran once at new game, so campaigns opened at 180,000 with 10,000 a week and lost 12,700 each Monday. Saves started on such a build keep that economy; for them the plan is 08's variant b: no Hoverbikes on Day 1, half the air budget, three Cult raids a week.

**Engine today (G8, open, softer).** The original ends the game at the first Monday that leaves the balance below -5,000 [EXE G8]. Develop has no such rule; `GameLost` fires only when the last base dies. The harness must apply the -5,000 rule itself, or its survival days are not the original's.

### 2.3 What a soldier, a scientist and an engineer are worth

A lab or workshop produces the sum of its seated skills each hour. Skill is fixed at hire, 60 to 100 [EXE RR-05]; [ENGINE game/state/city/research.cpp `Lab::update`]. One person at skill 80 gives 13,440 man-hours a week [DERIVED 80 x 168].

| Role | Weekly cost | What it buys |
| --- | --- | --- |
| Soldier | 600, plus 30 for a tenth of a Living Quarters | A place in a garrison or a squad. Kit: armour 1,800, Auto Cannon with three clips 1,290, grenades and medi-kit 390 |
| Scientist | 830 | Time on the critical path, and score. Research never pays cash |
| Engineer | 830 | On the hull line 13,440 x 0.629 = 8,450 of margin a week, ten times the wage [DERIVED] |

## 3. The spending rule

**EC-1 Day-1 list.** These purchases are committed before any income is seen. The list and its arithmetic are 08 section 3. The Stormdog is priced as develop pays it; at the original's 6,000 the balance is 67,610. On a build before fix G4 the Hoverbike row is dropped (EC-5).

| Day 1 | Amount |
| --- | --- |
| Opening balance | 100,000 |
| Sell Stormdog, 500 Airguard rounds, 500 Elerium-115, four displaced Hoverbike cannons | +26,830 |
| 2 Security Stations, 2 Living Quarters | -14,000 |
| 4 Hoverbikes with Janitor arrays, 50 Janitor missiles (03 owns the air arm) | -30,300 |
| 2 soldiers hired, with armour, 2 AP grenades, medi-kit and sidearm; 3 Auto Cannons with clips | -10,090 |
| Balance | 72,440 |

**EC-2 Floor and reserve.** No purchase may leave less than:

| Purchase | Must leave |
| --- | --- |
| Anything before the first Monday that is not on the Day-1 list | 20,000 |
| A lethal primary for a soldier already counted in a garrison or in squad A | 20,000 |
| The materials of a hull (12,000, back as 34,000 in two days) | 0 |
| Critical path: garrison and squad A hires and their armour, base 2 and its build list, the three advanced facilities, their staff | 20,000 + one Monday of pay and upkeep |
| Everything else: squad B, extra labs, Marsec armour, bribes | 20,000 + 1.5 Mondays of pay and upkeep + 10,000 |

"One Monday" is the pay and upkeep the coming Monday will charge after the purchase. Income is never counted, because a funding cut is announced only on the Monday it happens. 08 computed what this rule costs: five days of calendar against a plan that breaks the floor on Day 24 without it.

**EC-3 What a short week gives up, in order.** The air budget is paid last, after the floor, the next payroll and any due order for base 2, the Advanced Workshop or the Advanced Quantum Lab; what cannot be paid is carried as owed. On a Monday it is paid before that day's hires and the Advanced Biochemistry Lab, which is speed and not a gate. Then squad B waits. Outside that Monday payment, garrison hires, lethal kit for standing soldiers and those three orders are never deferred for the air budget.

**EC-4 Sunday check.** Every Sunday 12:00: if the balance is below Monday's pay and upkeep plus 20,000, sell loot and surplus stock in full (EC-27), then a spare Phoenix. Never the Valkyrie or the Wolfhound.

**EC-5 Which economy is this.** At Day 1 12:00 read the funds, and at the first Monday read the Weekly Funding screen. 100,000 then 80,000 is the original: play 08's variant a. About 180,000 then 10,000 is a build before fix G4, or a save started on one: play variant b with its cuts from Day 1. Record both numbers with the run.

From milestone **First hull sold** 08's cash grows by about 100,000 a week and is not spent. Files 02 and 03 may claim it through the "everything else" row: Marsec armour, replacement soldiers, the full air budget, kit research.

## 4. Opening

### 4.1 What we start with

| Asset | Decision | Why |
| --- | --- | --- |
| Valkyrie (Lancer, Janitor array, Passenger and Cargo Modules; 8 + 4 seats) | Keep | The only flying troop carrier; squad A's |
| Wolfhound APC (14 seats, Cargo Module, GLM array, road only) | **Keep** | The Cult-raid carrier. Selling it pays 10,250 (08); a second Valkyrie costs 75,000. It cannot start a UFO recovery [ENGINE game/state/city/vehiclemission.cpp `canRecoverVehicle`]. Road access to a temple: [MEASURE] |
| 2 Phoenix hovercars (4 seats, Bolter, Janitor array) | Keep | 03's air arm |
| Stormdog (road, Airguard cannon) | Sell | 6,000 by the original's rule: `(price - default equipment) x health / constitution + installed equipment` [EXE F-M7]. **Engine today (F-M7, open):** 10,830, because loaded ammunition is paid for and health is ignored [ENGINE game/ui/general/transactioncontrol.cpp] |
| 500 Airguard rounds, 500 Elerium-115 | Sell: 4,000 and 10,000 | The Stormdog was the only Airguard user; every starting engine burns Fusion Powerfuel [ENGINE vehicle_equipment.xml] |
| 150 Janitor missiles, 50 GLM, 1,000 Fusion Powerfuel, 2 spare Bolters, 2 spare Lancers; 20 each of AP, stun and smoke grenades | Keep | Air arm, Wolfhound, fuel, loadouts |
| Psi-Gym | Demolish | 900 a week, refunds nothing. 03 may keep it only for a declared psi cadre |

Of the ten starting soldiers two carry Auto Cannons; the others carry Laser Snipers, M4000s, Stun Grapples and Lawpistols [ENGINE gamestate.xml `initial_agent_equipment`]. All ten wear a full Megapol set.

### 4.2 Day 1 in order

1. Read funds, bases, agents, craft and facilities. Save.
2. Research: Bio-Transport Module (9,000 man-hours, +80 score) in the Biochemistry lab and Dimension Gates (5,000, +50) in the Quantum lab. These are the only two startable topics [ENGINE research.xml]. No alien-building topic exists until The Alien Dimension is researched.
3. Base screen: demolish the Psi-Gym; place two Security Stations beside the lift; place two Living Quarters.
4. Buy and sell: the EC-1 list. Order early so the 6-hour delivery window closes before night.
5. Recruit: the two best soldiers listed. Take the other two of the first four on Day 2; 29 of 30 beds are then used until the new quarters finish.
6. Do not hire technicians, build labs or buy a base. 02's first critical-path topic needs a manned UFO recovered, which is 08's input milestone **E1**.
7. Save. The first incursion attempt comes between 22:00 and 24:00 [ENGINE gamestate.cpp `startGame`, gametime.h]; 03 owns the response.

When the Bio-Transport Module is done the Workshop builds two (700 and 4,000 man-hours each) for the recovery craft; 02 owns capture logistics. They are not a product: the margin is 250.

### 4.3 The first two weeks

08 section 5 is the ledger. What drives it:

- **Soldiers.** A hire needs an applicant, a bed, cash under EC-2 and a complete armour set in the market. The roster reaches 18 at the first Monday and 27 at the second in 08's arithmetic.
- **Guns.** Lethal primaries owned if every Monday's stock is bought out: 5 on Day 1, 14 after the first Monday, 26 after the second (launchers included) [DERIVED 08 section 2.2]. Squad A takes them first. Until milestone **Lethal garrison** the base garrison stands in armour with grenades, the starting lasers and eight turrets. This is the largest open risk of the opening.
- **Monday routine.** 00:05 read Weekly Funding and Score. Then buy out guns, armour sets, AP clips and Plasma Pods; hire into free beds; pay what EC-3 allows of the air budget.

## 5. Staffing

### 5.1 The applicant pool

**Original** [EXE RR-10]: once a day, for each of the four classes, the oldest third of the listed applicants may leave and up to three arrive, whatever any organisation thinks of X-COM. Mean 1.5 arrivals a class a day. Employed plus listed are capped at 100 agents and 50 per technical class inside 180 persons [EXE RR-09]. A base refuses a seventh small lab or workshop and a fifth large one [EXE F-M12].

**Engine today (RR-09 + RR-10 + F-M12, open, softer).** Each organisation rolls for new applicants with chance `25 + relation` percent (half of `50 + relation` when negative), a hostile organisation supplies nobody, a third of the unhired leave each day, and there are no caps [ENGINE game/state/shared/organisation.cpp `updateHirableAgents`]. At start relations that is 2.29 soldiers and 2.57 per technical class a day [DERIVED 08 section 2.1]. 08's late case multiplies supply by 0.6, which is the original's 1.5. The harness keeps inside the original's caps itself; 08's peak of 45 soldiers and 40 technicians is well inside them.

### 5.2 Rules

| ID | Rule |
| --- | --- |
| EC-6 | **Soldiers.** Hire while the roster is below garrisons plus squad A (critical path), with two spares from the second Monday, then squad B (everything else). Each recruit gets armour, 2 AP grenades, a medi-kit and a sidearm on the day; a lethal primary when the market has one. 03 picks who |
| EC-7 | **Technicians** are hired only into a finished seat with a startable topic or job. Staff for a 2x2 facility are hired in its last three build days. Take the highest role skill listed each morning. There is no skill floor while a critical-path seat is empty; the oldest applicants leave first, so waiting for a better one loses the one on screen |
| EC-8 | **Beds first.** Order Living Quarters three midnights before the hire that needs them. Quarters needed = `ceil((people + 3) / 10)` |
| EC-9 | **Replace, do not trade up.** A lost member of a critical-path lab is replaced from the next list. Dismissing on Sunday and rehiring on Monday saves nothing: the fee is a week's pay |
| EC-10 | **Technicians do not fight.** Keep them out of every dispatch. In the original every employee standing in a base is drafted into its defence, armed or not [EXE BD04] |

08 section 4 has the 40 seats. Two extra Quantum labs at base 1 are not ordered: in 08 they gain nothing and victory comes later.

## 6. Bases

### 6.1 Facts

| Fact | Source |
| --- | --- |
| A bought base is a lift and nothing else. Price is `min(w,8) x min(h,8) x 2,000` of the building footprint. Only Government buildings with a base layout are for sale: eight sites, one of which is the start base | [ENGINE game/ui/city/basebuyscreen.cpp; data/difficulty4_patch buildings.xml]. The original's price rule is [UNBOUND] |
| Beds, Stores, labs and containment are per base. Lab staff must be homed and present at the lab's base | [ENGINE game/state/city/base.cpp, research.cpp] |
| Loot goes to whichever owned base the craft lands at. Live aliens stay aboard at a base without containment | [ENGINE game/state/city/vehicle.cpp `cargoDeliverableAtCurrentBuilding`] |
| People move between bases by road taxi, or air taxi where no road connects; not at all if Transtellar is hostile | [ENGINE game/state/city/building.cpp `taxiFor`] |
| A finished non-craft job halts if the unit would overflow Stores. A finished craft appears at the workshop's base and needs no Stores | [ENGINE research.cpp `Lab::update`] |
| A base is destroyed when an attack arrives and nobody stands in the building. Any employee counts; people aboard a parked craft do not, and healthy soldiers stay aboard after landing, so disembark them | [EXE BD17]; [ENGINE vehiclemission.cpp, organisation.cpp `currentAgents.empty()`; vehicle.cpp] |
| A defence that is lost or abandoned removes the base; the game is lost when the last one goes. The original re-homes the people to the next base [EXE BD14a]. **Engine today (BD14a + BD16, open, harsher):** everyone and every craft inside dies | [ENGINE base.cpp `Base::die`] |
| When three or more aliens move in one hour they may go to one of the first 15 intact buildings within 14 tiles. Entering a base's building exposes the base with chance 5% a mover; it starts no defence | [EXE BD06]; [ENGINE building.cpp `alienMovement`] |

### 6.2 The eight sites

| Site | Price | Cells | Most 2x2 when empty | Type | Use |
| --- | --- | --- | --- | --- | --- |
| Warehouse Eight | 20,000 | 29 | 4 | warehouse | **Base 2**, first choice |
| Warehouse Ten | 20,000 | 24 | 5 | warehouse | Base 2 if Eight is the start base |
| Warehouse Eleven | 32,000 | 22 | 4 | warehouse | 3.5 tiles from Ten: never both |
| Lovecraft Block | 32,000 | 32 | 7 | slums | Weak walls; third choice |
| Warehouse One | 56,000 | 32 | 7 | warehouse | Roomiest warehouse |
| Thomas More Tower | 80,000 | 32 | 6 | slums | Avoid |
| Grimoire Block | 80,000 | 28 | 5 | slums | Avoid |
| Warehouse Two | 98,000 | 22 | 3 | warehouse | Overpriced |

[ENGINE base_layouts.xml, buildings.xml bounds; DERIVED]. Warehouses stand up to damage and slums do not [GUIDE UFOpaedia Base Locations https://ufopaedia.org/Base_Locations_(Apocalypse)]. Eight and Ten are 60 tiles apart. A start base on a 22-cell site has six free 1x1 cells once the Psi-Gym is gone and no room for a 2x2.

### 6.3 Base 2

**EC-11 When.** Buy base 2 on the first day that all three hold: a topic that unlocks a 2x2 facility is within 48 hours of finishing; ten soldiers with lethal primaries exist beyond base 1's garrison and squad A; the purchase and its build list (40,000) pass EC-2. This is 08's milestone **Base 2**. Never on Day 1: the harness does that today in 24 of 24 runs, and the base stood empty of people in all 19 two-base saves.

**EC-12 How.**

1. Fly the ten to the site first and confirm they are there.
2. Buy. Check the funds fell by the listed price and the base is listed.
3. Disembark them into the building and read back the count before the clock runs.
4. Place two Security Stations beside the lift, three Living Quarters and a Stores the same hour (20,000). Place the first 2x2 facility the hour its topic finishes. Order the last two quarters with the Advanced Biochemistry Lab (08 section 4).
5. When the quarters finish, re-home the ten or hire local replacements one at a time. The count standing in the building never drops below the garrison.

The garrison stands as visitors for three midnights, because quarters take three and stations two. Whether the harness can hold visitors in a base is [MEASURE]; if it cannot, expansion stops until it can. A site can hold the aliens seeded at new game: on one December seed of eight the bought Warehouse Eight held four. They start no defence; sweep the building at once (03 ML-32).

**What goes where.**

| Base | Holds | Never |
| --- | --- | --- |
| Base 1 | Hangar, Repair Bay, Medical Bay, Training Area, Containment, the three small labs, squads A and B, garrison. One more Living Quarters in week 1, six in all | A second Repair Bay |
| Base 2 | Lift, Advanced Workshop, Advanced Quantum Lab, Advanced Biochemistry Lab, two Security Stations, five Living Quarters, one Stores: 21 cells. 30 technicians and 17 soldiers | Repair Bay, Training Area. No Medical Bay: a wounded soldier swaps with one from base 1 |

Order the Workshop first: nine midnights is the longest wait on the path. The Advanced Biochemistry Lab is speed, not a gate: alien-building topics carry no lab-size requirement [ENGINE research.xml]. There is no third base: each adds a garrison of 10 to 17 soldiers and one more target.

**Declared arm, not the default: the starting-base planner.** Two options, off by default and free, let the player pick the start site and arrange its facilities [ENGINE framework/options.cpp `ChooseStartingBaseLocation`, `CustomStartingBaseLayout`]. On Warehouse One, Lovecraft Block or Thomas More Tower the three advanced facilities, two stations and the Day-1 list's two quarters fill the 16 cells beside the start set, which removes base 2 and its garrison. Limits: that is 50 beds against a one-base roster of about 80, so the three small labs and workshop must give way to quarters once the advanced ones are staffed [DERIVED]; the feature is not in the original; a chosen site draws no random numbers, so its seeds do not compare with default runs; the site list omits the alien-seeded building, which leaks hidden information; the harness cannot drive the screens.

### 6.4 Garrison and Security Stations

**EC-13 Garrison.** Field 8 soldiers at every owned base until 08's milestone **Lethal garrison**, 10 from the next day, counted with every squad away. From that milestone each counted soldier carries an Auto Cannon, Plasma Gun or launcher. Under a named threat squad B stands down into the threatened base; a standing 12 is not funded.

**EC-14 Two Security Stations per base, no third.** In the original a station gives four turrets and reserves four of the 36 defender slots, to a limit of 12. The remaining slots are shared pro rata between soldiers and technicians present [EXE BD04, TD10]. With two stations the budget is 28:

| Technicians at the base | Soldiers present to field 8 | to field 10 | to field 12 |
| --- | --- | --- | --- |
| 15 or fewer | 8 | 10 | 12 |
| 20 | 8 | 12 | 15 |
| 30 | 12 | 17 | 23 |
| 45 | 18 | 25 | 34 |

[DERIVED `floor(s x 28 / (s + t))` when `s + t > 28`]. A third station cuts the budget to 24: at 30 technicians the soldiers needed rise from 17 to 22.

**Engine today (BD04 + TD10 + TD8 + TD9, open).** Develop drafts soldiers first, then staff by home base, to 36, with no dilution and no slots charged for stations. Turrets are an invented laser type, 580 health after scaling, armour 0 [ENGINE game/state/rules/battle/battlemap.cpp; data/common_patch agent_types.xml]. Size garrisons by the table, not by engine results. BD03 (open) is 03's: a UFO-landed defence fields the building's whole alien crew, to 36.

**EC-15 Never empty, never abandoned.** No dispatch may leave a base below its garrison. A base defence is fought to the end: retreat removes the base.

**Raids by hostile organisations.** Original [EXE BD08 to BD12]: once a day each organisation at -50 or lower toward X-COM may trigger an incident against a random live X-COM building; a bought base is a target from the hour of purchase. A Cult trigger is a Raid 25% of the time; the share of those that fall on a base is [UNBOUND]. Triggers per day are [MEASURE]. **Engine today (BD08, open, softer):** the target list is built when the city loads, before X-COM owns a base, so a continuous campaign never sees these raids and a reloaded save does [ENGINE organisation.cpp `pickRandomBuilding`; city.cpp `initCity`; code reading]. Keep the garrison either way.

## 7. Pillar: Cult of Sirius raids

### 7.1 What one raid pays

| Item | Value | Source |
| --- | --- | --- |
| Loot spots | Three kinds on the temple map. Mean value of a spot at base price: A 1,934, B 3,100, C 4,500. Psiclone is 4,500 | [ENGINE organisations.xml `loot`, economy.xml; DERIVED]; [EXE F-M9] |
| Spots per battle | Not settled: the research archive gives 7 to 23. A full map is about 77,000 | `income_cult_raids.md` section 2.5; [MEASURE] |
| Guards | 7 to 12, mean 9.55; nine Cultists to one Leader. Each drops its kit when killed or stunned | [ENGINE organisation.cpp `guardCountFromRoll`; organisations.xml] |
| Guard weapons at the start tier | Of ten rows: 2 Lawpistol, 3 M4000, 2 Laser Sniper, 1 Auto Cannon, 1 Plasma Gun, 1 Heavy Launcher | [ENGINE equipment_sets.xml `HUMAN_2`] |
| Cargo | Without a player craft with a Cargo Module in the building, all cargo loot is lost. The Wolfhound qualifies | [ENGINE game/state/battle/battle.cpp `isCargoCarrierPresent`] |
| Score | About +250 tactical for a lethal raid: +10 a guard, +3 a Psiclone, leadership | [DERIVED; MEASURE] |
| Relations | The Cult starts at -70 to -50 toward X-COM. Launching a raid costs nothing lasting. Only the Aliens care about the Cult | [EXE F-M11]; [ENGINE organisations.xml, gamestate.cpp] |
| **Planning figure** | **30,000 gross, 3,000 of clips and repairs, 0.5 soldiers killed** | Assumed; 08's band is 15,000 to 45,000 |

Guards wear no armour items; their armour is natural, scaled to 26 on the body at Superhuman, with 46 to 58 health. Natural armour wears since [#148](https://github.com/khallmark/OpenAIpoc/pull/148), so a Lawpistol, M4000 or Laser Sniper needs about 6 to 9 body hits to kill a Cultist, down from 17 to 79 [DERIVED 03 section 5.2]. The raid kit is an Auto Cannon with AP clips or a Plasma Gun for every raider. Guns first; grenades away from loot; launchers never, because explosions destroy loot.

**Engine today (RAID-UNITS, open, mixed): a raid also fights the building's aliens.** The original's Raid fields guards only and moves any aliens next door [EXE, static reading]. Develop brings the building's aliens into the battle and deletes them afterwards [ENGINE battlemap.cpp `createBattle`; battle.cpp]. Raid a temple with no alien flag.

The original also bills the raided owner 50 for each map part destroyed and, from 70 parts, lowers a relation [EXE F-M13, F10]. Against the Cult that costs X-COM nothing. Develop has no such charge.

### 7.2 Rules

| ID | Rule |
| --- | --- |
| EC-16 | **Start.** The first raid flies when eight raiders carry lethal primaries, the Wolfhound with its Cargo Module can reach a temple, and every base keeps its garrison with lethal kit. That is 08's milestone **First Cult raid**. Before it the guns sold cannot arm a raid squad and a recovery squad at once |
| EC-17 | **Score cap, while funding lasts.** No lethal Cult raid starts when the Score screen's lifetime Tactical Missions total is 4,000 or more, unless cash is inside the EC-4 line. Lifted when funding is cut or opens at 10,000 (a build before fix G4): there 08 shows the stop costing a month in variant b, and in c two to three months or the campaign. See 7.3 |
| EC-18 | **Window.** Raid only while the Cult's infiltration reads 49% or less. At 50% a takeover roll may already be live [ENGINE organisation.cpp `takeOver`]. A temple is one of the Senate's four spread neighbours, so alien drops on the Senate shorten the window (03 section 2.2). After a takeover, stop: guards join the aliens and nothing can be bought back |
| EC-19 | **Guard tier.** Guard kit rises one tier each Monday. From the seventh Monday an un-taken Cult is at tier 9: Disruptor Guns on four weapon rows in ten and a Personal Disruptor Shield on every guard as extracted [ENGINE equipment_sets.xml `HUMAN_9`; gamestate.cpp `updateEndOfWeek`]. Disruptor Guns enter guard kit at tier 6 and Devastator Cannons at tier 8. 03 section 6.3 has the kit for shielded guards. The first tier-9 raid is a probe by squad A [MEASURE]. With funding intact, raids go on only if it passes EC-22; stopping there costs no days in 08. Without funding they go on unless raids lose more than they earn. **Engine today (T10, open, softer):** develop omits the original's +3 tiers after a takeover |
| EC-20 | **Pace.** Two a week, Tuesday and Friday, one sortie a day for the whole force. Three a week when EC-4 applies or funding is cut. Squad B raids when it has eight; until then squad A |
| EC-21 | **Procedure.** Nearest temple by road. Open the building screen, select the raiders, press RAID. Never EXTERMINATE: that is an alien-extermination mission and places no organisation loot. Win, load, drive home, sell under EC-27 the same day |
| EC-22 | **Keep or stop.** Record every raid: guards, aliens present, own killed and wounded, clips spent, items by type, funds from sale, tactical score before and after, game minutes door to door. Stop if a win brings no Psiclones: no cargo craft was present. After two raids continue only if mean net is 15,000 or more and mean killed is 1.5 or fewer. Stop on any attack on a base until the garrison is re-counted |
| EC-23 | **Keep the guns.** Looted Auto Cannons, Plasma Guns and their clips go to soldiers, not to market, until every counted soldier has one. About two guards in ten carry one at the start tier and four in ten two tiers later. 08 does not count them |

### 7.3 The score cap, and why 4,000

Aliens draw their kit by the lifetime tactical score [ENGINE game/state/shared/agent.cpp; data/mods/base difficulty 4 equipment_sets.xml]:

| Lifetime tactical score | Weapon rows of ten | Other |
| --- | --- | --- |
| below 1,000 | Brainsucker Launcher 10 | none |
| 1,000 | Disruptor Gun 7 | grenade rows begin |
| 2,200 | Disruptor Gun 8 | more grenade rows |
| 4,000 | Devastator Cannon 5, Disruptor Gun 4 | |
| 6,600 | Devastator Cannon 6 | Personal Disruptor Shield on every equipment row as extracted |
| 10,000 / 18,000 / 28,000 | Entropy Launcher, Dimension Missile Launcher | Cloaking Fields |

Every battle adds to this score; sweeps, recoveries and alien-building raids are not optional, Cult raids are. At +250 a raid the cap allows 16 raids if nothing else scored, fewer in practice [DERIVED]. The first step cannot be avoided and brings the first Disruptor Gun specimens. The 4,000 step puts Devastator Cannons on five weapon rows in ten, and the squads will meet them in the alien dimension. Discretionary raids must not be what carries the score across it.

In 08's variant a the tier-9 Monday (EC-19) falls nine days after the first hull sale, and even at three raids a week from the first raid the Cult alone adds 3,750 by then [DERIVED]. Where the cap falls earlier depends on what sweeps and recoveries add [MEASURE]. In variant a stopping at either limit costs no days, and a window that closes on Day 35 costs six. Without funding a stop is expensive (08 section 9): about a month in variant b, less if the air budget is cut to a quarter first; two to three months in variant c, or the campaign. There the squads accept Devastators early. That is one more reason to hold the Government. Above the cap a bad score week is repaired with research and UFO kills (9.2), not raids.

Stun-first raids are a probe arm, not doctrine. A Stun Grapple (400) knocks out a Cultist in one hit about six times in ten [DERIVED from the engine's damage code] and scores about a quarter as much. Whether armour reduces stun in the original is [UNBOUND].

### 7.4 Other organisations

| Target | Rule |
| --- | --- |
| Government, Megapol, Transtellar, Marsec, Superdynamics, Cyberweb, General Metro, Solmine | **EC-24 Never.** They fund, police, carry or supply X-COM. A non-hostile guard killed costs 30 with the owner [EXE F11] |
| Diablo, Osiron, Psyke | Off. Their guard kits are two tiers ahead of the Cult's |
| A taken-over organisation | Off. In the original a Raid does not fight the aliens inside, so it is not a sweep; 03 owns sweeps |
| Stun raids on friendly organisations | Do not use: the `worth` charge applies win or lose |

## 8. Pillar: manufacture and sell

### 8.1 The market

**Original** [EXE F-M1 to F-M4, F-M6]. Each Monday every row's stock decays (mean survival about 0.70) and then its price is tested. For goods X-COM can make and for alien goods, Psiclone and Elerium included, the price is cut 3 to 15% when the post-decay stock is at or above half the row's maximum; it never rises again. A sale pays the price shown and adds its units to stock, so the cut lands on later sales. Human-made rows drift 3% a week and ignore our sales. **A craft sale writes no stock, so craft prices never fall.**

**Engine today (F-M1 + F-M2 + F-M3, open, softer).** Goods X-COM manufactures are cut by the week's sold quantity. The fifteen priced goods of this kind that X-COM does not make, Psiclone and Elerium among them, are frozen at base price for ever [ENGINE game/state/city/economyinfo.cpp `EconomyInfo::update`; gamestate.cpp `updateItemMarket`]. Cult-loot income in develop is therefore overstated beyond about six weeks. Craft sales write no stock here either [ENGINE game/ui/base/buyandsellscreen.cpp].

### 8.2 Products

Margin is base price less materials [ENGINE research.xml `MANUFACTURE_*`, economy.xml]. Five engineers at skill 80 give 67,200 man-hours a week. `L` is the largest market stock that can never trigger a price cut in the original: `s - floor(s/8) < floor(max/2)` [DERIVED].

| Product | Workshop | Margin | Per man-hour | Market max | L |
| --- | --- | --- | --- | --- | --- |
| **Bio-Transport hull** | large | 22,000 | 0.629 | - | no limit |
| Explorer / Retaliator / Annihilator | large | 22,000 / 35,000 / 50,000 | 0.40 / 0.47 / 0.50 | - | no limit |
| Stasis Field Bomb | large | 1,450 | 0.725 | 20 | 10 |
| Toxigun | small | 1,580 | 0.527 | 8 | 3 |
| Disruptor Armour, body or head / arm or legs | small | 1,980 / 1,630 | 0.52 / 0.48 | 20 each | 10 each |
| Personal Teleporter | small | 12,200 | 0.488 | 40 | 21 |
| Toxin B / C clip | small | 400 / 500 | 0.44 / 0.50 | 16 | 8 |
| Devastator Cannon / Personal Disruptor Shield | small | 3,300 / 3,770 | 0.275 / 0.269 | 20 / 30 | 10 / 16 |
| Disruptor Gun / Boomeroid | small | 1,500 / 610 | 0.214 / 0.203 | 10 / 15 | 4 / 6 |
| Bio-Transport Module | small | 250 | 0.062 | 4 | do not sell |

Every row but the first needs research and specimens that 02 owns and 08 does not schedule; they are for a workshop that would otherwise idle. Loot rows: Psiclone and Elerium max 40, L 21.

### 8.3 The hull line

**EC-25.** When the Advanced Workshop is staffed with ten engineers and the gate craft is built, it builds Bio-Transport hulls without pause and each is sold the day it is finished. One hull is 35,000 man-hours and 12,000 of materials and sells for 34,000. Ten engineers make 3.84 a week: 84,500 of margin against 8,300 of wages and beds [DERIVED]. A job needs only its 12,000 in hand: EC-2 exempts it from the floor. Each hull arrives with four Cargo and four Bio-Transport Modules already fitted [ENGINE vehicle_types.xml]; they are part of the sale price.

This is an upper bound until measured: the staffed rate, the day a hull is ready and the price a week later have never been observed. At the 17,000 price floor 08 finds victory 7 days later with full funding and 48 to 59 days later without.

**EC-26 Product test for anything else.** Research done; specimen in hand; margin of 0.15 a man-hour or more; a displayed sale price; Stores room for the batch; cash for two units above the EC-2 floor; and the batch fits under `L`.

### 8.4 Selling

| ID | Rule |
| --- | --- |
| EC-27 | **Until the first hull is sold, sell every haul the day it lands.** In the original, selling two hauls a week costs about 7% of Psiclone proceeds over six weeks [EXE F-M2 replay, `v_market.md` section 5.2]; in develop it costs nothing |
| EC-28 | **Afterwards hold alien goods and our own products to `L`.** Sell only while the market's displayed stock of the type is below `L`. Sell human guard kit at once, less what EC-23 keeps and, until the last alien-building raid, the Heavy Launchers and HE missiles of 02 RS-31 |
| EC-29 | **Specimens.** Keep one of each alien item until its research and its manufacture topic are done. An unresearched item sells for nothing in the original |

Keep Stores under 80% full. Land a loot craft only at a base with Stores, and a capture craft only at a base with containment.

### 8.5 Bribes

Nothing repairs a relation by itself [EXE F14]. Develop prices a bribe at `5 x points x clamp(balance / 1,000, 1, 400) + 17,000` at Superhuman, where the points take the relation to the next band edge (-50, -25, +25, +75) [ENGINE organisation.cpp `costOfBribeBy`, `bribedBy`]. The Cult, any taken-over organisation and any ally of the Aliens refuse. Read the price off the screen.

| ID | When | Then |
| --- | --- | --- |
| EC-30 | The Government reads Unfriendly or worse, is not taken over, and it is before Monday 00:00 | Pay if the price leaves the EC-2 critical-path reserve. Lifted to -50 it is no longer below -50 |
| EC-31 | Megapol, Marsec, Transtellar or Superdynamics is hostile and not taken over | Pay under the "everything else" row |
| EC-32 | An organisation offers a settlement after a quarrel | Accept only for the Government or the four above, under the same rows. **Engine today (F15b, open, softer):** an accepted offer on a positive relation jumps to 100 [ENGINE organisation.cpp `signTreatyWith`] |

## 9. Funding protection

File 03 owns the military half: keeping the Government's infiltration at 49% or less, interception, fire discipline. This section owns the ledger.

### 9.1 The cut

At each Monday, before the score rolls over [EXE G2]; [ENGINE `weeklyPlayerUpdate`]:

1. Funding is cut if the Government's view of X-COM is below -50, or if `P`, the lifetime score of all completed weeks, is below -2,400. The week being assessed is not in `P`.
2. A cut takes back that Monday's credit, sets income to 0 and is permanent.
3. Pay and upkeep are charged every Monday, cut or not.

So whatever the Score screen's lifetime total reads at one Monday midnight is the `P` tested at the next. One week below -2,400 ends funding a week later; nothing scored in between can change it. A week-1 cut can come only from the relation. A takeover sets the relation to -100 and the cut follows at the next Monday: 11 of the 12 cuts in the December batch came that way.

### 9.2 One set of score bands

`LT` is the Score screen's lifetime total, completed weeks plus this week. It becomes `P` at the Monday after next. These bands govern spending here and military choices in 03.

| ID | `LT` | Mode | Economy actions |
| --- | --- | --- | --- |
| EC-33 | above -800 | Normal | None |
| EC-34 | -800 to -1,600 | Caution | Queue research by score per man-hour: autopsies first, then live-specimen topics, then Physics. No purchase from the "everything else" row that does not add score or income |
| EC-35 | -1,600 to -2,000 | Recovery | Finish any topic within 48 hours of completion before Monday. Cult raids up to three a week inside EC-17. 03's recovery actions |
| EC-36 | below -2,000 | Emergency | As Recovery, and nothing is bought from the "everything else" row. Assume the cut and stage EC-39 steps 1 and 2 |
| EC-37 | `P` below -2,400 | Cut locked | Go to EC-39 now; the coming Monday cuts whatever happens this week |

What moves the score [EXE SCORE-C1 to C7 unless marked]:

| Source | Size | Note |
| --- | --- | --- |
| Research | The topic's score once: 99 topics, 21,010 in all. Anthropod autopsy 200, alien-building topics 300 to 480 | [ENGINE research.xml]. **Engine today (SCORE-C1, open):** credited in a UI handler and sometimes lost |
| Tactical | Kills, captures, loot, leadership; losses subtract | About +250 a Cult raid |
| UFO shot down by X-COM | Probe 50, Scout 100, Transporter 150, Fast Attack 200, Destroyer or Escort 250, Assault Ship or Bomber 300, Battleship 500, Mothership 700 | [ENGINE vehicle_types.xml `score`] |
| Alien ship leaving through a gate | Minus a quarter of that hull score | |
| New building incident | -30 each | |
| X-COM craft lost | Minus its score: Hoverbike 10, Phoenix 40, Valkyrie 150, Bio-Transport 250 | |
| City damage | Minus 0 to 40 a hit on a building, about 9 on average | **Engine today (SCORE-C6, open, harsher):** every crashing vehicle that ploughs through a building is charged too |
| Alien building destroyed | +250 to +500 | |

### 9.3 The Government's relation

It starts at 55 to 75 [ENGINE organisations.xml; gamestate.cpp]. The cut is 106 to 126 points away.

| Act | Original | Engine today (F02 + F05, open, harsher) |
| --- | --- | --- |
| Deliberate hit on a building: tile survives / destroyed | -5 / -25 | -5 / -25 |
| Stray hit: tile survives / destroyed | 0 / -5 | -5 / -25 |
| A Government or Megapol craft destroyed | -10 | -30 |
| Investigating a building with no aliens in it | -9 | -9 |

**EC-38.** Check the Government's band every Sunday 12:00 and after every takeover notice. Never fire at Government or Megapol craft. Spend the -9 investigations only as 03's containment ladder directs. Unfriendly or worse: EC-30.

### 9.4 After a cut

**EC-39 Ladder.** Applied on the Monday funding ends, or as soon as EC-37 locks it. Nothing bought earlier has to be undone, because EC-2 never counted the funding.

| Step | Action |
| --- | --- |
| 1 | Air budget to a quarter: ammunition for what still flies |
| 2 | Three Cult raids a week for as long as EC-18 allows. EC-17 is lifted: on the hull line alone victory comes months later or not at all (08 section 9) |
| 3 | No hires or builds outside the critical path. The hull line is the way out: keep its orders |
| 4 | Dismiss technicians with no seat or no topic after three idle days. Demolish any facility with upkeep and no user |
| 5 | Sell stock in full, then spare craft. The Valkyrie, the Wolfhound and the gate craft are last |
| 6 | Every Sunday: if `balance - Monday's pay and upkeep` is below -5,000, liquidate before midnight |

Survivable Mondays with no income are `floor((balance + 5,000) / burn)` [EXE G8; DERIVED]. 08's variant c, with steps 1 and 2, reaches the hull line and wins 18 days later than variant a. In 08's late case, at 15,000 a raid, steps 1 and 2 do not carry the payroll and the plan is steps 3 to 6 with no victory date.

## 10. What the harness cannot do yet

File 05 owns the work. The economy needs, in order:

- Buy what it orders. In December 1,055 of 1,227 loadout orders bought nothing, because one line from a hostile maker cancels the whole order (05 step A1).
- Stop buying a base on Day 1; implement EC-11 and EC-12 with a read-back of people standing in each base.
- A Cult raid action that presses RAID, verifies cargo and writes the EC-22 record. Today's only action on a city building presses EXTERMINATE.
- EC-2 as code, with the -5,000 rule and the original's hire and lab caps.
- Recruit by best listed skill, not row 0; readers for Weekly Funding, Score, market stock and price, and each organisation's infiltration and relation.
- A manufacturing action, and game-clock triggers for the Sunday and Monday routines.

## 11. Measure first

In order.

1. Funds on Day 1 and the first Weekly Funding screen (EC-5).
2. One Cult raid: loot spots, sale proceeds, killed, clips, tactical score gained, aliens present, guns recovered, and whether the Wolfhound reached the temple by road.
3. Monday stock of the gun, armour and clip rows for three weeks.
4. Applicants a day by class for two weeks.
5. A base purchase: price charged, visitors held in the building, and whether a hostile organisation's raid reaches it without a reload.
6. One hull built and sold: man-hours an hour with ten engineers, the day it appears, the craft price the Monday after.
7. Whether the displayed market stock is the stock the Monday pass reads; EC-28 depends on it.
8. Tactical score added by one alert sweep and one recovery, to place the EC-17 cap in the calendar.

**Unbound in the original:** the base purchase price and refusal rule; loot recovery and the cargo requirement (F-M14); turret ammunition and count beyond three stations (TD11, BD20); guard equipment rows at tier 9 and above (TD6); pay growth with experience (G14); where a finished craft is placed.
