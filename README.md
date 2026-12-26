# City models: where the work stands

Written 26 December 2026, 13:25 UTC, by the lead of the city models:
https://ampcode.com/threads/T-01a2b1e4-0f5a-73ea-86ca-0bb03028e618. Draft PR #546 (`city-wip/joined`) has the test results.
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
#556, which replaces #528, with signed commits and no merge commit (`signpush.py`).

7. The tube posts 91–93 and the broken vents 122, 124 and 128 (a4e6dff49). With them, no part of the five maps is drawn from code
   or voxels any more (`census.mjs`).
8. The reviewed fixes of the port, office, slum, mill and civic orbs, without the warehouse, and a bake (360c0a029).
9. A wall behind the straight galleries, map-side shades for the gallery ends, catwalk 209 at y = -2, and a bake (77ceff5fc).
10. Two merges of develop, with #544, and a new export of the ruins of Toronto (e56f3bb07, f51b8e018), and the recipe check fitted to
    develop's (1a9cd272a). f51b8e018 alone fails that check.

`city-wip/joined` and `city-wip/joined-fixes` are both at 1a9cd272a. The three city tests, `validate.mjs`, the recipe check and the
game against the web City pass there. `city-wip/joined-next` is an older step.

## Next

State at 14:40 UTC: `city-wip/land` (c87e6aea6) holds the three commits, unsigned, on b0774e4f0 (with #581) plus #586 at 856ad34cc. Each
passes all 89 native tests, the web checks and the comparison (`landtest.sh`; `datatest.sh` extracts the data that the tests need). If #586
lands unchanged and nothing else touches these files, run `land.py origin/develop`, check that its tree equals `city-wip/land` apart from
develop's other changes, and go to step 4.

The release thread, https://ampcode.com/threads/T-01a2b23c-79bc-75e4-b60f-f202d4f6d8ff, has merged #556 and #553. The new PR made
from this work waits for #586, which replaced #577, and for #581 if it is queued by then. #546 is never merged.

1. `city-wip/rehearsal` (015f9162c) is the joined city with #556, #553 and #577 merged in. It is tested. Fetch it as `rehearse`.
2. Once they are on develop, run `land.py origin/develop`. It makes the branch `land` with three commits (`land-steps.txt`).
   A conflicting file takes the tested answer of the rehearsal, except Toronto's, which stay develop's. The script stops if develop
   changed such a file since. It needs the tag `rehearsed` (`city-rehearsed` on GitHub), develop as the rehearsal knew it: b5021698a with #577.
3. On `land`: `assemble.py`, `validate.mjs`, a bake that must equal the scenes, the recipe check, the native tests and the comparison.
   Test the first two commits as well: only the last one has been tested so far.
4. Push it with `signpush.py` to a new branch, open the PR with the pictures of #546, and tell the release thread.
5. If `toronto.bin` changed on develop, export the ruins to check that its files fit (below).

## The orbs' branches

Every commit message lists the models: right, fixed, still wrong, not checked.

| Branch | What | Review | Thread |
|---|---|---|---|
| `city-fit/supports` | Legs 947–951 | passed | https://ampcode.com/threads/T-01a2b1f2-8bcf-73f5-ac33-818d39ffdf7b |
| `city-fit/streets` | Junctions 43–51, legs of 18 and 19 | passed | https://ampcode.com/threads/T-01a2b1f2-e857-7083-858b-05ee7b46f998 |
| `city-fit/tubes` | Posts and broken vents (joined); new lift and wall vent (left out) | none yet | https://ampcode.com/threads/T-01a2b1f2-cce7-70c0-9a3e-7efb50bdc513 |
| `city-fit/port` | Space Port | joined; faults below | https://ampcode.com/threads/T-01a2b1f2-bdca-74ae-8e21-8e3b86c9882b |
| `city-fit/civic` | Senate, spires, towers | joined, with `stepped_hall` and the gap in `senate` fixed | https://ampcode.com/threads/T-01a2b1f2-affe-717d-8838-2accc8b1b519 |
| `city-fit/mills` | Industry | joined, except the warehouse: its new canopy was wrong on 42 of 85 | https://ampcode.com/threads/T-01a2b1f2-9c37-7525-8e0a-56d40f53f3a2 |
| `city-fit/offices` | Offices, apartments, shops | joined; the galleries were fixed after it | https://ampcode.com/threads/T-01a2b1f2-7dba-73c1-927a-36f8ff030368 |
| `city-fit/slums` | Slums, scaffold, catwalks, plants, lamps | joined; catwalk 209 was moved after it | https://ampcode.com/threads/T-01a2b1f2-dc2a-73c4-90a4-4fdd7514e7ed |

The mills and civic orbs edit different functions of one script: merge the script, then run it to build `city-landmarks.glb`.

## Known and not done

- New `tube-lift`: `validate.mjs` wants it to look the same after a quarter turn. New `wall-vent`: the check wants a brighter hood, and
  two of its turns have the wrong light, which needs one node per turn. Tube 87 needs its own node.
- Tall raised homes (`house-tall`, map 1): build the stilts from 948, 951, 951 and 950. Today they miss 13.3% of the outline and add 27.9%.
- Lantern at 42,9 in City 3 reaches 11 units into the tube above. Use `lantern-1` there: `districts.js` line 28 and `citylandmarks.cpp`
  line 422. The code is in the civic orb's thread, untested.
- Port: the dark sides are speckled. In `buildings.js`, give `starport` the finish `c=>[7,11,241].includes(c)?null:material(c)` and the
  `port-wing` parts `enamel`, and do the same in `clad()` in `citymodel.cpp`.
- Furnace with one stack, map 2: `furnace-rear` was tried and left out. It had jagged seams and stray wings.
- Industry: an orange band on the skylights, the near visor stripe of `large_hangar`, blue vaults, and cross-links 400 and 409 that float.
- Offices: 906 misses 15.6% of its outline and 143 misses 12.2%. The gold ledge of 143 should run out to the corners. 156 and 157 lack the
  teal bands on their wall ends. On map 1 near 66,42,5 the blue roof has small pale patches.
- The fortress and roof models have no underside. At 39 places a corner of 200, 205 or 208 hangs over a round corner of 196, open from below.
- 206: its pipes stand up to 11 units outside the voxels, so a shot can pass through one. 202's chimneys: 9 units.
- Street 19 has ribbed steel sides where its sprite has the plain ones of 17 (ink 26). Drop its `girder` case in
  `city_streets_parts.py`, and its 4 panels in `validate.mjs`.
- "Teal row" is probably the green terminal, `terminal()`, map 1 at 50,7, level 3 (parts 340–357). Its roof should be one raised plate
  with a slanted outline, and it lacks the dark ends with small green blocks beside the white cylinders.
- Shop fronts 134–139: one symmetric model stands for six different pieces. They need new models.
- Offices 143, 144, 145, 155, 161, 899, 904 and 906 follow their sprites and leave craft in the web City less room beside or above
  them. If Kevin wants the room back, narrow 161 and 899.
- Port walls 488 and 496 lost the dark opening that their sprites show, and stand about 7 units too far forward (+Y). Bends 487 and 495
  must move with them, and 495 should be dark outside. The horns on 484 and 492 are too small.
- Port terminal: a saw-toothed line at the front roof edge on map 1, perhaps from a row too many in the `crown` picture. The dark
  slanting band under the right-hand end plate is missing.
- Slums: the glass of 204 should stand 4 units in, and groves 104, 106, 107 and 109 have one crown each that is too wide.
- Hospital: the shafts end at 138 without a top, and a brown triangle shows on each outer face. Broadcast: slanted windows, a flatter
  base. Rotunda: a seam at the top of the dome. Terraces: the slanted recess is missing.
- Plinth, plain block and landing 607 are smooth where the sprites are rough stone.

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

This work changes no file of Toronto. At e56f3bb07 the export gave all six of develop's files byte for byte, with the rule that parts
175 to 177 carry no ruins. Always keep develop's files, and export only to check them.
`layouts.py` and `dump.cpp` come from Claude's modeling support.

    uv run layouts.py PRIVATE/cd.iso        # writes layout-1.i32 to layout-5.i32 here; keep them private
    c++ -std=gnu++17 -O2 -I. -Idependencies -Idependencies/miniz dump.cpp game/ui/tileview/live3d/toronto.cpp MINIZ_OBJECTS -o dump
    ./dump tools/city-explorer/scenes/toronto.bin layout-N.i32 blocks-N.bin     # N from 1 to 5
    node tools/city-explorer/toronto-bake.mjs BLOCKS tools/city-explorer/scenes/toronto.bin

Do not reuse older blocks. `shared.glb` did not change the last time.

## After the merge

- Remove code that nothing calls any more: `facade`, `pitched`, `elevation`, `extrusion` and `capsule`, on the web and in C++.
- CI's Lint uses clang-format 21: `uvx clang-format@21.1.8 -i FILE`.
