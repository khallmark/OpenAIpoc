# City models: where the work stands

Written 26 December 2026, 12:50 UTC, by the lead of the city models:
https://ampcode.com/threads/T-01a2b1e4-0f5a-73ea-86ca-0bb03028e618. The lead's draft PR has the current state.
This branch holds notes and helper scripts only. Never merge it.

## What `city-wip/joined` holds

It started from develop at 93712e122. On top, in this order:

1. The ten source commits of #528 (without its bake): ground, rubble, raised roads, tunnel mouths, bridge legs.
2. A merge of #535 at 30c41b1c4: Claude Code's buildings, plants, tubes, Space Port and Senate.
   `resolve535.py` resolves its source conflicts. The Toronto maps are taken from #535 as they are.
3. `ground-cover`, a node in `city-ground.glb`. It replaces the quads that the code laid under buildings on pillars
   and under the Space Port's fins. The web bake did not change.
4. `city-fit/supports` (203e5c797): the legs 947–951 lean as their sprites do, with a rule in `modules.js` and
   `citymesh.cpp` that draws the ground below them.
5. A merge of develop at d73a2a3cc, which has #504, and a fresh bake of the five public maps: 94dbd520a.
6. `city-fit/streets` (bc723fca3): narrow junctions 43–51 and splayed legs of 18 and 19, with the loader and check changes its
   orb asked for, a back wall for the ramps 937–940, and another bake.

It is a working branch. Its commits are unsigned and it has a merge commit. For develop, make a new branch on top of
the replacement for #528, with signed commits and no merge commit (`signpush.py`).

## Fixes under way, one orb each

| Branch | What | Thread |
|---|---|---|
| `city-fit/streets` | Junctions 43–51, legs of 18 and 19, done and joined | https://ampcode.com/threads/T-01a2b1f2-e857-7083-858b-05ee7b46f998 |
| `city-fit/supports` | Legs 947–951, done and joined | https://ampcode.com/threads/T-01a2b1f2-8bcf-73f5-ac33-818d39ffdf7b |
| `city-fit/mills` | Industry, in `city_landmarks_parts.py` | https://ampcode.com/threads/T-01a2b1f2-9c37-7525-8e0a-56d40f53f3a2 |
| `city-fit/civic` | Senate, spires, towers, in the same script | https://ampcode.com/threads/T-01a2b1f2-affe-717d-8838-2accc8b1b519 |
| `city-fit/offices` | Offices, apartments, shops | https://ampcode.com/threads/T-01a2b1f2-7dba-73c1-927a-36f8ff030368 |
| `city-fit/port` | Space Port | https://ampcode.com/threads/T-01a2b1f2-bdca-74ae-8e21-8e3b86c9882b |
| `city-fit/tubes` | Tube posts 91–93, broken vents 122, 124, 128, tubes | https://ampcode.com/threads/T-01a2b1f2-cce7-70c0-9a3e-7efb50bdc513 |
| `city-fit/slums` | Slums, scaffold, catwalks, plants, lamps | https://ampcode.com/threads/T-01a2b1f2-dc2a-73c4-90a4-4fdd7514e7ed |

`city-fit/streets` and `city-fit/supports` start from `city-wip/fit-base`, the others from `city-wip/joined`. The mills
and civic orbs edit different functions of one script: merge the script, then run it to build `city-landmarks.glb`.
The tube posts need wiring in `transit.js` and `citytransit.cpp`, in place of `flutedPost()`.

Streets 16–21 and 180–185 and bridge 34 keep their paint. The dark patches in their sprites are painted shadows.

## Bake

The original disc is needed. The page and `sprites-*.bin` contain original art: never commit them.

    uv run -q tools/city-explorer/assemble.py PRIVATE/cd.iso --output PRIVATE/city.html
    node tools/city-explorer/validate.mjs PRIVATE/city.html
    node tools/city-explorer/bake.mjs PRIVATE/city.html PRIVATE/bake
    cp PRIVATE/bake/city-?.bin PRIVATE/bake/materials-?.bin tools/city-explorer/scenes/

After building `test_city_explorer`, compare the game with the web City:

    node tools/check_city_explorer.mjs PRIVATE/city.html BUILD/bin/test_city_explorer

`census.mjs PAGE WORKTREE` lists what draws every part of the maps: a GLB, code or voxels. `scenediff.mjs OLD NEW`
compares two bakes, and `rows.mjs BAKE` counts the rows used in the paint sheet (at most 4,096). The shell scripts hold paths of the lead's orb.

## Toronto

Export the ruins last, once the open Toronto PR (#544) is in, because it changes `toronto.cpp`.
`layouts.py` and `dump.cpp` come from Claude's modeling support.

    uv run layouts.py PRIVATE/cd.iso        # writes layout-1.i32 to layout-5.i32 here; keep them private
    c++ -std=gnu++17 -O2 -I. -Idependencies -Idependencies/miniz dump.cpp game/ui/tileview/live3d/toronto.cpp MINIZ_OBJECTS -o dump
    ./dump tools/city-explorer/scenes/toronto.bin layout-N.i32 blocks-N.bin     # N from 1 to 5
    node tools/city-explorer/toronto-bake.mjs BLOCKS tools/city-explorer/scenes/toronto.bin

Do not reuse older blocks. `shared.glb` did not change the last time.

## After the merge

- Remove code that nothing calls any more: `facade`, `pitched`, `elevation`, `extrusion` and `capsule`, on the web and in C++.
- CI's Lint uses clang-format 21: `uvx clang-format@21.1.8 -i FILE`.
