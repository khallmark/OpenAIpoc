# City collapse, falling columns and rubble

BOUND: `UFO2P.EXE` file `0xE1CD8` (tile change), `0xE1E78` (columns), `0xE2454` (falling), `0xE2BCC` (dust).

How the original decides what falls when a piece of the city breaks, what it hits and what it leaves
behind. File offsets are for the ISO non-4 `UFO2P.EXE`. Add `0x626A4` to a code address to get one.

`game/state/city/citycollapse.cpp` implements these rules behind
`OpenApoc.NewFeature.OriginalCollapse`, which also covers battles and is on by default.

Levels here are the original's, 0 to 9. OpenApoc's are one higher.

## What breaks

| Rule | Offset |
| --- | --- |
| A shot breaks a tile when 50% to 150% of its damage reaches the tile's constitution. 255 never breaks | `0xBE3AC` |
| A broken tile becomes its damaged tile, and that one's damaged tile, until one has the strength to carry the mass above it | `0xE1CD8` |
| Level 0 never empties. It becomes tile 1, bare ground | `0xE1CD8` |
| A cell that emptied is queued. With 128 in the queue nothing more breaks | `0xE1CD8` |
| When an X-COM base is lost, its building loses all of level 1 and the rest falls | `0x1163F0` |

## What falls

Nothing looks for support, and nothing falls when a game begins. Every second vanilla tick
(`0x734E9`) the queue is worked through:

- Everything above the empty cell, up to the next gap, falls as one column. At most 64 are in the
  air. If more are needed, the whole queue is tried again.
- Beside the empty cell and beside each tile that left, a tile with nothing beneath it falls too.
  So overhangs come down with what they touched, and a tile with something beneath it stays.

## How it falls and what it hits

A column falls a quarter of its speed per step, in sixteenths of a level. The speed grows by one per
step, up to 20. It then meets the first tile below, or level 0, with

`impact = mass of the whole column + 4 * (levels fallen - 1)`

| What is hit | Breaks when | Offset |
| --- | --- | --- |
| The tile it lands on | its strength is below the impact | `0xE25F8` |
| If that broke, the eight tiles around the cell above it | constitution below the impact | `0xE265A` |
| Always, the eight tiles around it, or level 1 when it landed on level 0 | constitution below the impact | `0xE27B7` |

Constitution 255 is spared by all three. An empty cell among those nine fills with dust, unless it
already has some.

Each landing uses up the column's lowest tile. The rest then lands on the same spot with the same
impact, so a tall building breaks its neighbours again and again.

## Craft

Falling scenery uses the damage of two vehicle weapons, 50% to 150% of it, after shields and armour:

| Hit | Weapon record | Damage | Armour |
| --- | --- | --- | --- |
| A column reaches a craft | 12 | 68 | fifth value |
| Dust fills a craft's cell | 10, twice | 50 | first, then second value |

A column that reaches a craft stops and hits it on every step until the craft moves or dies. The
extractor names the fifth, first and second armour values bottom, rear and top. That naming is not
checked against the original here.

## Rubble

In the human city the last tile of a column leaves rubble on the cell above the one it hit, if the
column weighed more than 5 or that tile's number is 212 or more:

| Mass of the column | Tile |
| --- | --- |
| up to 10 | 215 |
| 11 to 25 | 214 |
| 26 to 45 | 213 |
| more | 212 |

## How it was compared

The original's own routines ran in an emulator on its own six city maps, and OpenApoc's city ran on
the same maps with the same hits: 520 cases of a building losing its first level, a single hit, or
25 hits around one place. Both maps were compared cell by cell on every second step.

| Comparison | Recovered rules | OpenApoc's rules |
| --- | --- | --- |
| The same tiles of the city lost at the end | 520 of 520 | 93 of 520 |
| Every cell the same at every compared step, rubble included | 520 of 520 | not comparable |
| Tiles lost in only one of the two games, of 33,539 lost in the original | 0 | 15,745 |
| Tiles lost in all cases together | 33,539 | 18,868 |

The craft rules come from reading the code. The comparison had no craft in it.

Saving the real city in the middle of a collapse and loading it again ends with the same city.

## What differs on purpose

- Shots do not break landing pads. In the original they break like anything else.
- "Armored roads" and "Invulnerable roads" still apply.
- Agents on foot do not run from a building when a part of it falls (`0xDD118`).
- The original stops adding dust when it has about 140 effects on screen. OpenApoc has no limit.
- The original's nightly repair (`0xE1528`) is not ported. In OpenApoc construction vehicles replace
  rubble with what stood there, and rubble on open ground is gone the next day.
