# City gunnery: scatter, reload, speed, reach and lead

Source: ISO non-4 `UFO2P.EXE`. File offset = VA + `0x626A4`. "Emulated" means the original routine
was run in the Unicorn emulator from the fixed-up LE image and its output read back.

The question was whether a lost UFO defence costs the player what it did in the original. Missed
shots are charged the same way, but our craft scattered shots that the original fires dead
straight, and our misses flew about twice as far.

## Missed shots are charged as in the original

A projectile that hits building scenery in the human city is charged at the tile's full value when
the firer's organisation is 0 or 1 (`0x56458`, file `0xB8AFC`). Nothing there asks what the shot
was aimed at. See [city-damage-scoring.md](city-damage-scoring.md). The charging code needs no
change.

## What differed

`tests/test_city_gunnery.cpp` locks each row. It failed on every one before the fix.

| Rule | Original | OpenApoc before the fix | Evidence |
| --- | --- | --- | --- |
| Scatter, no control module | None: every shot goes to its aim point | `100 - accuracy` thousandths, 40 for a Medium Disruptor | `0x5C284`, `0x5C1B0`, emulated |
| Scatter, with modules | raw × speed factor × 7 if the target is cloaked × module total / 100 | raw − module total, with an invented cloak formula | as above |
| Speed factor | ×0.75 at rest, ×0.85 below 3/5 of top speed, ×1.15 above 2/3 | none | `0x5C2BC`–`0x5C351`, emulated |
| Stacked modules | best/1 + second/2 + third/3 | best/1 + second/2 + third/4 | `0x5C239`–`0x5C268`, emulated |
| Reload | delay/2 + random 0..delay | always delay | `0x5A685`–`0x5A6C2` |
| Shot speed | 18 × speed voxels a second along its longest axis | 16 × speed in a straight line | `0x5651C`, emulated |
| Shot life used per voxel | 2 straight, 3 on a flat diagonal, more when climbing | 1 | `0x552C4`–`0x55568`, emulated |
| Range test | longest axis < range | straight-line distance <= range | `0x5A253`–`0x5A32B` |
| Lead | target velocity × whole reload units, floor(distance / speed) | solved intercept | `0x5A303`–`0x5A521` |

A reload unit is 1/18 of a game second. Each update adds the step at `0xD4D58` to a
36-per-second counter (`0x4AC53`) and takes half that step off the reload (`0x579B4`), so the ratio
holds at every game speed.

### The control modules work backwards

`0x5C1B0` stores 100 − (module total) in craft word `+0x18A`. `0x5C284` then multiplies the scatter
by (100 − that word) / 100, which is the module total itself. With no module the result is 0, and
the scatter routine `0x5C3B4` returns at once for 0. A better module therefore scatters more. A
player's experiment reached the same result: see
[UFOpaedia](https://www.ufopaedia.org/Talk:Light_Weapons_Control_(Apocalypse)).

No craft's stock loadout holds a control module, alien or human, so every UFO fires dead straight.
Only craft the player has refitted scatter.

Emulated scatter in thousandths of the distance, Medium Disruptor (raw 40), at rest / under 3/5 /
between / above 2/3 of top speed: 15 / 17 / 20 / 23 with the 50% module, and 0 with none. With 30%,
20% and 10% modules at rest: 12.

### How far shots fly

Life used = 2 × longest flat axis + the other flat axis + 3 × height, or
2 × height + 3 × longest flat axis + the other when height is the longest. The shot ends on the
first update after this passes the weapon's life. Emulated, longest-axis voxels at normal step 2:

| Weapon row (speed, life) | Straight | Flat diagonal | Diagonal and climbing 1:2 | Ours, any direction |
| --- | --- | --- | --- | --- |
| 5 (28, 1000) | 504 | 336 | 224 | 1000 |
| 6 (30, 2200) | 1110 | 750 | 510 | 2200 |
| 7 (32, 3000) | 1504 | 1024 | 672 | 3000 |

## What a lost defence costs

Eight simulated visits, five game minutes each: four stock Valkyries against two Fast Attack Ships
and two Escorts over the middle of the city, with the same placement and seeds on both versions.
X-COM shot down no UFO in any of them.

| Average score per visit | Before | After |
| --- | --- | --- |
| Buildings hit by shots | -538 (-360 to -870) | -238 (-135 to -386) |
| X-COM craft shot down | -300 (2 of 4) | -431 (2 or 3 of 4) |
| Together | -838 | -669 |

The fights ran in the simulation without the game's screen. They compare the two versions of
OpenApoc and were not played in the original.

## Not proven

- What a blocked shot does to manual fire. For craft against craft it sets the reload to 3 units
  (`0x5A901`); out of arc sets 5 (`0x5A8EE`).
- The original keeps at most 50 shots in flight (`0x5473C`). OpenApoc has no such limit.
- Turn rate of guided shots, and whether other craft-weapon callers (`0x5AEFD`, `0x5B422`,
  `0x5BAEB`) use the same range and lead rules. They do use the same scatter.
