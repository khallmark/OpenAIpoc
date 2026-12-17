# City vehicle movement and civilian traffic: road vehicles, flyers and ATVs

Binary `canonical/UFO2P.EXE` (ISO non-4), Ghidra project
`OpenApoc-og-research/ghidra_projects/OpenApocOG`, image base 0. Ghidra 12.1.4 was run with
`-noanalysis -readOnly`. Receipts are in the sibling lab's `export/`:

- `traffic_01..03.stdout.log`: `FUN_000395E4`'s helpers (`0x41d80`, `0x3c694`, `0x3de08`,
  `0x409e0`, `0x4087c`, `0x40e54`, `0x3f704`, `0x58280`, `0x41644`, `0x386f8`, `0x38678`,
  `0x41ef8`) and its listing `0x39f40-0x3a4d0`.
- `traffic_04..08.stdout.log`: callers of the slot allocator `FUN_0005d68c`, the park counters
  `DAT_00170ec0`, the vehicle array `0x160FD8`, and the vehicle initializer `FUN_0005d6e4`.
- `traffic_09..13.stdout.log`: the city frame loop `FUN_00010908` around `0x10f0d`, the road
  vehicle update `FUN_000303e4` and everything it calls.
- `traffic_14..17.stdout.log`: the traffic generators `FUN_00034860`, `FUN_0007a730` and
  `FUN_0003280c`, their scheduler `FUN_0006d384`, the cap `FUN_00034b14`, and the tables
  `0x2FB40`, `0xD6A00` and `0xE6A30` (`DumpRoadTables.java`, `DumpWords.java`).

An earlier version of this note described `FUN_000395E4` as the road-vehicle mover. It is not:
road vehicles never run it.

## Vehicle kinds

The vehicle initializer copies the type's `vehicle_data.movement_type` into the slot's `+0x02`
(`FUN_0005d6e4`, `0x5d70e-0x5d775`: `MOV DX,[0x1285e8 + type*0x7e + 2]; MOV [EBP+2],DX`). The
extractor reads that field as 0 = Road and 1 = Flying or UFO
(`tools/extractors/extract_vehicles.cpp:158,191`); its remaining branch is ATV. Every update
below dispatches on `+0x02`. EXE type indices follow the name table at string `0x1495a2`: 0-9 the
alien craft, 10 Police Hovercar, 11 Airtaxi, 12 Rescue Transport, 13 Construction Vehicle,
14 Airtrans, 15 Space Liner, 16 Phoenix Hovercar, 17 Hoverbike, 18 Valkyrie, 19 Hawk, ...,
25 Autotaxi, 26 Autotrans, 27 Police Car, 28 Civilian Car, 29 Stormdog, 30 Wolfhound APC,
31 Blazer Turbo Bike, 32 Griffon AFV.

The city frame loop `FUN_00010908` runs `FUN_000303e4`, the road vehicles (kind 0), at `0x10f0d`.
It then runs `FUN_000395E4`, kinds 1 and 2, at `0x10f12`.

## Road vehicles (kind 0)

`FUN_000303e4` walks the 80 slots and takes kind 0 in the current city. For each it runs
`FUN_00033818` (the step), `FUN_00032428` (stuck handling) and `FUN_000325a8` (position).

1. **Movement.** A car moves tile to tile along the road tile's `connection[dir]`. The road
   record is `DAT_00153068 + scenery*0x34`: byte 0 = road, byte 1 = junction, bytes 2-5 = NESW
   connections. At a junction the car takes the next direction of its stored route
   (`+0x72[+0xce]`); elsewhere it takes the one exit that is not back. Inside a tile it follows a
   trajectory chosen by entry side and exit heading: `+0x62 = entry + exit*4`, plus 0x10 or 0x20
   for slopes. The trajectories are in the table at `0xD6A00`: 8-byte entries of a point list,
   length and speed, with points (dx, dy, dz, facing) in a 32-unit tile.
2. **Two lanes, right-hand traffic.** The straight trajectories run at a fixed off-centre line.
   Northbound (2) is at x = 20 and southbound (8) at x = 11. Eastbound (7) is at y = 20 and
   westbound (13) at y = 11. That is ±4.5 about 15.5, to the right of the way of travel.
   Trajectories 0, 5, 10 and 15 are U-turns within the tile.
3. **Same tile** (`FUN_00031a4c`). Another road vehicle blocks me only if it is on my tile with
   **my heading** (`+0x66`) and ahead of me in progress (`+0x64`). I take its speed and set the
   blocked flag `+0x104`.
4. **Next tile** (`FUN_00031be0`). A road vehicle on my next tile caps my speed if its heading is
   my next heading (`+0xfa`): I queue behind it. One with any other heading holds me up only on
   a **junction** tile. There it does so only where the 16×16 trajectory table `DAT_000e6a30`
   (`[mine*16 + theirs]`) says the two ways cross. For example, northbound straight (2) clears
   southbound straight (8), the left turn W→S (11) and the right turn N→W (12).
5. **Two cars entering the same junction tile** (`FUN_00031f1c`). Priority goes to the faster car,
   then the one farther along, then the lower slot. The same conflict table applies.
6. **Opposite-direction cars on ordinary road never block each other.** One vehicle per road tile
   is not the road rule.
7. **Stuck breaker** (`FUN_00032428`). While speed `+0x6e` is 0, the count `+0x70` gains half the
   speed setting a frame. At `0x3d` (61), on a straight trajectory (2, 7, 8, 0xd), the car turns
   round. Its heading goes ±2 and its trajectory becomes the same-side U-turn (8→0, 0xd→5, 2→10,
   7→0xf). It also sets path index `+0xce = 0x31`. The clock gains the whole setting a frame, so
   61 counts is 122 vanilla ticks, 488 OpenApoc ticks. Any movement resets the count.
   The ISO non-4 listing at VA `0x324b9` / file `0x94b5d` rejects road-record byte 1 equal to 2
   (terminal), then tests the trajectory ID. The bytes `80 78 01 02 0f 84 d6 00 00 00` are the compare and conditional
   jump. It does **not** reject junction records (byte 1 equal to 1): a straight
   trajectory through a T junction or crossroads is eligible. `traffic_11.stdout.log` retains
   that predicate; `traffic_15.stdout.log` retains the U-turn point lists, which cross to the
   opposite lane within the current tile. Road topology and sprite facing alone do not
   reconstruct this trajectory state.
8. **No road to the destination.** A road vehicle whose route request fails is deactivated:
   `FUN_00034860` calls `FUN_00058280` at `0x34af2` when `FUN_0004dd14` fails at `0x34a4b`.

Inferences: the tile `FUN_00031be0` tests for "junction" is the mover's next tile, and
`+0xce = 0x31` makes the route be planned again at the next junction. Neither is verified.

## Flyers and ATVs (kinds 1 and 2): `FUN_000395E4`

The update covers the 0x50 slots at `0x160FD8`, stride `0x276`, and skips kind 0.

1. **Prospective box.** Before stepping to the next path node, the vehicle builds a box over the
   current tile and the next node, plus its size (`+0x40/+0x42/+0x44`; `0x3a039-0x3a08f`).
2. **Occupancy scan** (`0x3a093-0x3a133`). The box is checked against the reserved box
   (`+0x56..+0x60`) of every other active kind-1 or kind-2 slot in the city. On overlap the scan
   calls `FUN_00041d80(me, other)` at `0x3a11d`.
3. **Self-overlap exemption.** `FUN_00041d80` returns 1 iff the other's reserved box overlaps my
   *current* tile box, and then I am not blocked.
4. **Stationary blocker on my destination** (`0x3a142-0x3a1a4`). `FUN_000409e0` spiral-searches
   for a free nearby target.
5. **Local replan.** The kind-1 call is `FUN_0003c694`, a 26-direction 3D planner. The kind-2 call
   is `FUN_0003f704(me, blocker)` at `0x3a210`.
   - It builds a ±8-tile grid and marks impassable the non-road, out-of-map and gate cells, and,
     with a blocker, every other vehicle's reserved box.
   - It tries up to 26 greedy walks of up to 8 cardinal steps. Each step takes the first direction,
     from a row of the table `DAT_00182a64` (via `FUN_000386f8`), whose next cell is free,
     unvisited and passes `FUN_00041ef8`.
   - Walks are scored by the distance `FUN_00038678` (`h = 2·max(dx,dy) + min(dx,dy)`, folded the
     same way with `2·dz`), less `0x18` for ending on the target. The lowest score wins, even one
     farther than the start.
   - The whole walk becomes the path, and the step is retried once (`0x3a25e`).
6. **Boxed in → wait.** The path resets to the current position (`0x3a21e-0x3a257`). Then
   `0x3a290` sets `+0x70 = 0xc`, a 12-count wait (96 OpenApoc ticks), and shrinks the reserved box
   to the current tile.
7. **Slot deactivation.** `FUN_00058280` deactivates a slot when a *blocker-less* replan fails
   after the path is exhausted (`0x3a016`).

## Civilian traffic

`FUN_0006d384`, in the human city only, counts `DAT_000d508c` down by the speed setting each
frame. At 0 it reloads the count with `0x438` (1080 vanilla ticks, 4320 OpenApoc ticks) and calls
`FUN_00034860`, which **spawns fresh vehicles**.

The fresh allocation call is at VA `0x34a07` / canonical file `0x970ab`, targeting
`FUN_0005d68c` (VA `0x5d68c` / file `0xbfd30`); its bytes are `e8 80 8c 02 00`.
The dispatcher starts at file `0x96f04`. These offsets are for ISO non-4 `UFO2P.EXE`,
SHA-256 `99f8787d5f1cb532e2620af2130bffb2558a869f9d4540d7fcf1b7487833d00f`.

- **Batch size.** It requests `B/2 + rand(0..B)` vehicles. B is from the 24-word table at
  `0x2FB40` (`4 2 2 2 2 2 4 8 12 8 6 4 10 8 6 4 4 12 12 8 4 4 4 4`), indexed by the word at
  `0xD4D68`. That index is taken to be the hour, an inference.
- **Cap** (`FUN_00034b14`). The batch is cut to the free slots less a reserve of 45 minus X-COM's
  vehicles (25 once X-COM has 20). The resulting threshold of about 35 other vehicles limits
  ambient admissions. It does not cap trips from other sources, such as passenger pickups.
- **Type** (`FUN_0005d1d8(16)` at `0x348ff`, a roll of 0-16):

  | roll | share | vehicle |
  |---|---|---|
  | 0-5 | 6/17 | Civilian Car |
  | 7-9 | 3/17 | Autotaxi |
  | 14-16 | 3/17 | Blazer Turbo Bike |
  | 6 | 1/17 | Construction Vehicle |
  | 10 | 1/17 | Airtaxi |
  | 11 | 1/17 | Airtrans |
  | 12 | 1/17 | Autotrans |
  | 13 | 1/17 | Rescue Transport |

- **Source and owner.** The vehicle starts at a random building with road data and is owned by
  that building's owner, at least org 2 (`0x349ca-0x349d7`). It is sent to a random building.
- **Alien gate.** While an alien vehicle is about in the human city, only an owner whose relation
  to the aliens exceeds 74 sends any (`FUN_00091de4`, `0x349ec`). The matrix `DAT_0016ec28` holds
  the same -100..100 relations as OpenApoc.
- **Taxis on demand.** `FUN_0003280c`, the people update, calls `FUN_0007a730`. That spawns an
  Autotaxi, or an Airtaxi when the person's `+0x22 == 6`, to carry a person who needs to travel.
  The selector is at file `0xDCE28` in ISO `UFO2P.EXE` and `0xDCD87` in `UFO2P4.EXE`.
  `traffic_14.stdout.log` shows both directions of the relation check with organisation 9,
  then a direct allocation at the passenger's building without the ambient batch limiter.
  **The selector is rank.** In the non-4 ISO pair, `UFO2P.EXE` file `0x10F37E` copies
  `+0x22` to transfer byte `+0x25`. `TACP.EXE` `0x6F8AD` copies that to `+0x2F`, the
  promotion switch input at `0x10ECD0` (last promotion at `0x10EE5D–0x10EE88`). The reverse
  copies are at `TACP.EXE` `0x6FFB0` and `UFO2P.EXE` `0x114940`. Six is Commander. This
  does not imply a random share of ordinary residents should request an Airtaxi.
  The movement words at vehicle table `0x189C8C` / `0x18AA8C`, stride `0x7E`, offset `+2`,
  put types 11–14 (including Construction Vehicle) in the air. The ambient switch therefore
  has four air and thirteen road outcomes. These are draws, not counts of vehicles on screen.
- **Freight.** The purchase path in `traffic_06.stdout.log` (`FUN_00090d68`) selects type 14
  (Airtrans) before calling `FUN_0005d68c` at VA `0x90E5E`. The type load is at ISO `UFO2P.EXE`
  file `0xF34F7`; the corresponding load and call in `UFO2P4.EXE` start at `0xF376D`.
  Autotrans has four cargo modules in the extracted loadout. That establishes carrying capacity,
  not a rule for assigning transfers to road vehicles.
- **Megapol.** ISO `UFO2P.EXE` / `UFO2P4.EXE` file offsets respectively: new game adds three
  pending requests per mode (`0x11BBB0` / `0x11C850`). `FUN_00010380` checks stock and a
  source building, allocates type 10 (`0x72A84` / `0x72894`) or 27 (`0x72B3B` / `0x7294B`)
  for org 3. Removal adds a request if fewer than five are pending (`0xBA99E` / `0xBA55E`).
  The hourly call (`0xAD519` / `0xAD209`) processes outstanding requests, not three new ones.
  Neither ambient nor taxi dispatch sends Phoenix Hovercars or Hoverbikes. Building defence
  (`FUN_0005ca04`) is separate.
- **Flight limits of this evidence.** Non-4 `UFO2P.EXE` sets the hovercar role to 6 at
  `0x72AA0`. The initializer `0xC05C0` sets a 10% withdrawal threshold and mode zero
  (`0x18F36A` word 0, `0x18F36C` byte 10). The shared allocator initially sets `+0x107`
  at `0xC0180`; the flyer mover skips that state at `0x9BCF1`. A building launch needs
  additional state (`0xC254E` checks `+0x100`). Allocation alone proves neither immediate
  flight nor a patrol duration. In the mode-zero waypoint branch `0x9D750–0x9D7A8`, only
  type 15 retires directly. No fixed police route or matched original journey time established.

## OpenApoc

- **Road vehicles** (`VehicleMission::advanceAlongPath`, `roadBlocker`, `roadUTurn`) follow events
  3, 4, 6 and 7 approximately through tile goals:
  - a car is held up only by a road vehicle on, or entering, its next tile that leaves it the same
    way, or, on a junction tile, one whose way across crosses its own (`DAT_000e6a30`, transcribed);
  - while held up it keeps its route and tries again every `QUEUE_WAIT_TICKS`;
  - after `ROAD_UTURN_TICKS` (488) it attempts to drive back to the last junction, where the
    route is planned again. Connected opposite directions on a nonterminal tile permit this
    recovery through a junction. The earlier degree-two guard was more restrictive than the
    original straight-trajectory predicate; a captured twenty-car queue exposes that difference;
  - a road vehicle's goal is `ROAD_LANE_OFFSET` (4.5/32 tile) right of the tile centre.

  A queue wait keeps a known outgoing route heading for conflict checks. Reverting to the
  sprite's old approach facing held two cars on adjacent T junctions for more than 22 game
  hours in a coarse-update diagnostic. The real-map regression uses their observed poses and
  reciprocal next tiles with explicitly inferred straight continuations; both complete after
  the correction. Entering cars retain the entry/exit conflict check. This is an OpenApoc
  departure approximation, not a reconstruction of the original point-by-point trajectories.

  Recovery branches must not immediately return through the junction they just left. A
  rejected candidate created a reciprocal T-junction/corner pair that waited more than 23
  game hours. The branch filter prevents that loop, and ordinary road movement repairs a
  persisted leading current-tile excursion before its obsolete admission check. Adjacent
  normal-route duplicates are normalized; Land and TakeOff preserve their entrance goals.
  The saved twenty-car and twenty-seven-car queues both complete their captured first targets
  after the correction. See the head-specific observations and retained negative candidates
  in [the traffic evidence](../../solutions/2026-10-07-civilian-traffic-replenishment.md).

  Other vehicle kinds do not hold road cars up, as the EXE's road scans see only kind 0.
- **ATVs** keep the kind-2 rules: occupancy, `planAroundVehicles` (`FUN_0003f704`), and the 12-count
  wait. A head-on pair passes, a deliberate deviation measured below.
- **Civilian traffic** is `City::dispatchAmbientTraffic`, run every `AMBIENT_TRAFFIC_TICKS` while the
  human city is current. It uses the batch size, cap, type mix and alien gate above. The
  hand-written per-organisation patterns that sent only cars and bikes are gone from the
  extractor, and `GameState::initState` drops them from older saves. One of them named
  `VEHICLETYPE_AIRRANS`, a type that does not exist. Megapol's road patrols and Transtellar's
  space liners remain.
- **Air patrols are a reconstruction.** `dispatchPoliceHovercars` fills three city patrol
  positions at startup and each human-city hour using idle Megapol craft with pad access.
  Saved patrol orders stand in for the original counters. Losses and completed sorties open
  positions; building defence orders stay separate. OpenApoc's standard patrol visits ten
  waypoints, then the normal idle behaviour sends the vehicle home. No speed or cap adjustment.

Generated trips are marked `ambientTraffic` in saves and retired silently once their mission
queue finishes. Vehicles in older saves and permanently purchased fleets retain the default
false marker. Traffic does not satisfy organisation fleet purchase quotas. An intact road
entrance or landing pad is required; a pending generated trip releases its slot if its source
access is destroyed.
An empty generated vehicle outside a building also releases its slot if the active trip's
destination loses its last usable entrance. Player ownership, cargo and passengers protect it.
Coarse human-city updates advance between every ambient boundary; Speed 5 previously used
the ten-interval count as a boolean and dispatched only once per five-minute frame.

Deviations:

- **Return journey and retirement.** A generated trip visiting another organisation returns to
  its source as soon as the exit is free, preserving OpenApoc's existing return leg. A six-hour
  comparison from the same real UI new-game save showed that one-way retirement reduced mean
  civilian map population from 28.12 to 18.83 despite starting more trips. The exports establish
  fresh allocation and building entry, but do not establish original-game retirement on arrival;
  the bounded generated-trip lifecycle is OpenApoc's choice.
- **Reachable destinations only.** Road trips go only where the cached road route reaches, and air
  trips only between buildings with landing pads. A road car with no route is removed (event 8).
- **The cap counts this city's map and pending generated trips**, not 80 slots across both cities.
- **Passenger trips.** `Building::updateCargo` services `AwaitPickup` separately from ambient
  traffic. With `CallExistingFerry` off, a temporary taxi starts at the pickup and retires after
  delivery. The default fleet option calls an existing taxi instead and allows shared rides.
  `Building::taxiFor` uses commander rank (`+0x22 == 6`) and also selects
  air when the road route fails but both pads work (OpenApoc fallback).
- **Civilian demand is a reconstruction.** The people update shows taxi requests during travel
  and path failure, but does not establish a commuter schedule. Each human-city traffic interval
  can request one trip between staffed non-player buildings, even when ambient slots are full.
  The hourly batch value limits concurrent civilian trips (2–12). Residents travel again from
  their last stop. New requests pause during alien activity or while a player waits. Unserved
  civilians abandon the request after the existing three-hour pickup timeout.
- **Freight dispatch is a reconstruction.** Prefer Autotrans for ordinary transfers and Airtrans
  for purchases. Both need access at each end. Only Airtrans can carry biological cargo.
  `tests/test_ambient_traffic_lifecycle.cpp` exercises both fleet and temporary dispatch.
- **Crossing motion and entrant priority.** OpenApoc holds at tile goals rather than reproducing
  the original speed-2 creep within a crossing trajectory. The original speed/progress/slot
  arbitration between simultaneous entrants (`FUN_00031f1c`) is not reconstructed.

### Measured: head-on passing for ATVs, and how road cars fared before

Before road cars had their own rules, they used the kind-2 rules above. On a long learner game
(130-150 ground vehicles on one map, against the EXE's 80 across both cities), cars gave way, came
back and gave way again on single-lane stretches; one Blazer Turbo Bike reversed 363 times on one
tile pair. Variants measured on the same save, 60,000 ticks at Speed4:

| Head-on response | Moves that undid the one before | Worst car, reversals on one tile pair |
|---|---|---|
| replan every block (EXE kind-2 event 5) | 26.8% | 363 |
| one of the pair, by name, waits; the other replans | 19.9% | 363 |
| + a boxed-in car moves as soon as its way clears | 15.0% | 108 |
| + the car that gave way waits for the other to clear its way back | 10.8-13.3% | 16-17 |
| **pass** | **0.6%** | **2** |

That is why ATVs pass head-on. For road cars, passing is the EXE's own rule.

Regression test: `tests/test_ground_vehicle_traffic.cpp`. It checks:

- a head-on pair passes;
- a road car keeps right;
- a car queues behind a stopped one and turns round after `ROAD_UTURN_TICKS`;
- the dispatcher sends Autotaxis, Airtaxis, Construction Vehicles and Rescue Transports as well
  as cars and bikes, and no organisation still schedules civilian trips itself;
- six hours of replenishment without purchased organisation vehicles, completed-trip retirement,
  bounded pending population and intact building references;
- permanent fleet purchases remain independent of generated traffic;
- destroyed pads reject new flyers and release pending generated trips;
- the transient marker survives a packed save, with the false default for older records.

The unstocked regression fixture stops before `fillOrgStartingProperty`. A normal new game
through the UI calls that method and stocks the parks immediately; the fixture is a test of
inventory independence, not evidence that every real new game starts without organisation cars.
`tests/traffic_census.cpp` resumes a real save without reseeding or modifying missions, records
movement and confirmed arrivals, and checks actual clock advancement. See the measured comparison
in `docs/solutions/2026-10-07-civilian-traffic-replenishment.md`.
