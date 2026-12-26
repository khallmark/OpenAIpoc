## What

A GLB model now draws every part of the five human city maps, in the game and in the web City. Nothing is drawn from code or voxels any more. This joins Claude Code's buildings, plants, tubes and walls (#535) with the roads and ground already on develop.

1. Every building, plant and tube loads from a Blender model. The ground under pillars and the Space Port's paving do too, and the bridge legs lean as their sprites do.
2. The raised junctions 43–51 get the narrow decks of their sprites. The tube posts and the three broken wall vents become models.
3. The Space Port, offices, slums, industry and civic buildings move closer to their sprites.
4. The broken vents lose the yellow bars between their slats, the block under vent 128 reaches its tube, and catwalk 209 gets its blue and pink panels back.
5. The galleries' night windows sit between their gold ribs in the game, as they do in the web City.
6. Dark lines no longer run through the grass banks. This is Claude Code's fix from #604, with its commit, and a second commit that lowers the earth sides just below the grass. The grass keeps its heights.
7. The people tubes, junctions and transfer towers keep their evening lights. The game and the web City now recognise the new models.

![Before and after in the game](https://raw.githubusercontent.com/khallmark/OpenAIpoc/5dd5b774762648aa4a681619799872c50982fae8/buildings-before-after.jpg)

"Before" is develop before any of this work, and "After" is the first join, before the corrections in the third commit. The next picture has them:

![Offices, industry and civic towers in the game](https://raw.githubusercontent.com/khallmark/OpenAIpoc/59d519ca308d7304a813f85e94e40211535d6c61/city-now.jpg)

Vents and catwalk 209 in the web City, before (top) and after (bottom):

![Broken vents and catwalk 209 before and after](https://raw.githubusercontent.com/khallmark/OpenAIpoc/00c1b946d5443cdda652f8b405bb9455c865837a/vent-and-catwalk.jpg)

Gallery windows in the game at 21:00, before (top) and after (bottom):

![Gallery windows before and after](https://raw.githubusercontent.com/khallmark/OpenAIpoc/00c1b946d5443cdda652f8b405bb9455c865837a/gallery-windows-night.jpg)

People tubes in the game at 21:00, without (left) and with (right) commit 8:

![Tube lights in the game at night](https://ampcode.com/user-content/artifacts/3d7333171ca7382a48dc356cfeb281a0740d78028f615697fccd70b1ac1645a3-tube-lights-night.jpg)

## Why

The game and the web City drew these from two copies of the same code. Both now load the same models.

## For Kevin: what changes for craft in the web City

You have not answered on these two yet. They affect the web City only, where craft stop at what is drawn. Clicks, shots and flight in the game still use the original voxels.

**Bridge legs.** The leaning legs close the gap between them for a hoverbike at 9 places, in 14 directions of flight. Levels count from 0. The upright legs can come back if you want the gaps.

| Map | Tile (x, y) | Level | Part | Closed for flight along |
|---|---|---|---|---|
| 3 | 56, 10 | 1 | 947 | x |
| 3 | 32, 40 | 2 | 949 | x and y |
| 3 | 44, 28 | 2 | 949 | x and y |
| 3 | 44, 72 | 2 | 949 | x and y |
| 3 | 56, 16 | 2 | 949 | x and y |
| 3 | 56, 84 | 2 | 949 | x and y |
| 3 | 32, 60 | 2 | 949 | y |
| 3 | 69, 89 | 2 | 949 | y |
| 5 | 48, 77 | 1 | 951 | y |

**Offices.** Parts 143, 144, 145, 155, 161, 899, 904 and 906 leave craft less room beside or above them. Narrowing 161 and 899 would give most of it back.

## For #595

I compared its City commit (b19df29e1) with this branch. It has no City model or model source that is newer than the ones here. It does have changes to the game's drawing code that this PR leaves out. **Keep them when rebasing #595**, because its later commits call `updateLamps` and `effectDepth`:

- street lamps go dark when they are destroyed (`citylight.cpp`, `citylight.h`, and the lamp upload in `citygl.cpp`)
- fading buildings survive a repair (`cityfade.cpp`, `cityfade.h`)
- blasts sort in front of their craft at a low camera (`effectDepth` in `citymesh.cpp`, `citymesh.h`)
- the haze is rebuilt after a resize (`hazeSize` in `citygl.cpp`)
- their tests (`test_native_city.cpp`, `test_native_scenes.py`), the `ground/backs.js` and `effects.cpp` lines in `game/ui/CMakeLists.txt`, and the unused `orbitKeys` removed from `citytileview.h`

## Gap matrix

- Row(s): none
- Lock test(s): `test_city_explorer`, `test_city_parts`
- Ghidra used: no
- Offsets cited (binary + generation): none

## Testing

- [x] On each commit: all native tests, `validate.mjs` and the model source check pass, the baked scenes match a fresh bake, and the game matches the web City on all five maps
- [x] `./tools/check_ignored_binaries.sh`
- [x] Orbs that did not make them compared the bridge legs, junctions, Space Port, offices, slums, industry and civic buildings with the original pictures. The models they found worse were fixed or left out.
- [x] A second orb passed the tube posts, all 24 gallery parts, and the fixed vents, catwalk 209 and gallery windows.
- [x] It also passed the last two commits, the grass banks and the tube lights. It did not check native pictures, flight past these parts or views from below.

## Risks

- No file of ruined Toronto changes. #535 also took the ruins off the slum's shafts and catwalks in the game. That changes what a shot hits, so it is left out until Kevin decides.
- `validate.mjs` has new expected values for the port's sign and rear wall, and hangars 301 and 782 no longer have to look the same from front and back. The sprites show them that way.
- `test_city_explorer` expects 8 glass faces on the tall port towers, because the new glass follows the sprite.
- The repository's files grow by about 13 MB.
- Some models still differ from their sprites, such as shop fronts 134–139 and the stilts of the tall raised homes. The [notes](https://github.com/khallmark/OpenAIpoc/tree/city-wip/handoff) list them all.

## Links

Replaces #599, #604 and the drafts #535 and #546
Part of AI-1707



