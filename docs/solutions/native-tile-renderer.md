# Native tile renderer mods

This fork can load one trusted desktop renderer alongside ordinary mods. A stock
OpenApoc executable without the loader cannot run these modules. The default
renderer stays classic. Build the game and the mod from a configured checkout:

```sh
cmake --build build --config Release --target OpenApoc package_voxel_mod
```

Extract `build/voxel.zip` under the game's configured `Game.ModPath`, so
`voxel/` sits alongside `base/`. The archive includes only the manifest and
the compiled module, even if `build/mods/voxel` contains local models. Launch with
`--Game.Mods=base:voxel --Game.TileRenderer=voxel` (keep any other data mods
in the list). Clear `Game.TileRenderer` to revert. Enabling a data mod alone
never opts into running its native code.

Ship `modinfo.xml` and `tiles` with the platform's CMake module suffix, built
for the player's OS and CPU. Native modules run with the game's permissions.
Do not package the CD, extracted assets or private reference inputs. The CPU
city backend needs no viewer checkout. For the GLES version, configure with
`-DCITY_RENDERER_JS=/path/to/renderer.js` and EGL/GLES3 development libraries.
The shader source is compiled into the module; the game does not run JS.
See [the pixel checks](city-pixel-parity.md) for the matching reference setup.

## Local model images for the fixed gameplay camera

City scenery is reconstructed at runtime from the player's game data. For
vehicles and battles, use `tools/city-explorer` as `VIEWER_ROOT` and build
`OpenApoc_Explorer` with its city and ground shaders. For unit poses also
configure `CHARACTER_VIEWER_JS`, bake the [roster](city-pixel-parity.md#include-the-tactical-roster)
and pass its directory. From the OpenApoc root:

```sh
VIEWER_ROOT="$PWD/tools/city-explorer"
uv run "$VIEWER_ROOT/ground/assemble.py" /path/to/cd.iso "$PWD"
node tools/bake_tile_models.mjs build/bin/OpenApoc_Explorer "$VIEWER_ROOT" \
  build/mods/voxel/models.dat "$ROSTER"
```

With `CITY_CHROME_HEADLESS_SHELL` and the matching ANGLE libraries set up as
in the pixel checks, compare the packed poses to WebGL. This checks the
standing pose and final step of each supported fitted rig at game scale,
including facing, ground offset and partial coverage at the edges:

```sh
TILE_MODELS=build/mods/voxel/models.dat node tools/check_character_pixels.mjs \
  "$ROSTER" build/bin/OpenApoc_Explorer
```

The baker uses the C++ renderer to project the models once, so entering a
battle doesn't start a second render loop. Keep `models.dat` private and rebuild it
when the geometry, shader or source art changes. Without it the module still
draws the city. It does not generate arbitrary camera angles in battle.

The object pass matches static tactical pieces, complete unit image packs and
stock vehicle exteriors. Units can stand, kneel, lie prone or walk unarmed.
Rebuild roster studies with `tools/bake_character_studies.mjs` before baking
the model pack. The baker uses the standing mesh's lowest point to register
each fitted suit or single-tile alien. It keeps the same scale and floor
offset through every step. Kneeling and prone poses use the sprite-derived
meshes. Variants that share an ambiguous image pack stay classic.
Walking follows the game's distance clock, including different cycle lengths
by direction. A missing frame falls back to the original animation. The four
flight models support level flight, banking, climbing and descending. Internal
modules such as cargo and passenger space don't change the hull.

Mixed armour, held items, other movement, special effects and large units
stay classic. Per-piece images do not reproduce scene-wide cast shadows. The
mod contains no gameplay logic. The staged Ground demo and its equipment are
separate from the actual battle and never determine a live unit's appearance.

## The live city in 3D

`live3d` draws the running city with one depth buffer: scenery, vehicle models
and the equipment fitted to the player's own vehicles. The game still owns
routes, orders, clicks, visibility and saves. Build it with EGL, GLES3 and Node:

```sh
cmake -S . -B build -DCITY_RENDERER_JS="$PWD/tools/city-explorer/renderer.js"
cmake --build build --target OpenApoc OpenApoc_Live3d
uv run tools/bake_live3d.py build/mods/live3d/models.dat
```

macOS has no EGL, so an Apple silicon Mac needs ANGLE, which draws over Metal. Run
`tools/fetch_angle.sh` before the first command. It fills `build/angle`; another
folder needs `-DANGLE_DIR`. Only the modules link ANGLE. The game builds and runs
without it, and a module that cannot find it leaves the view Classic.

Copy `build/mods/live3d` beside `base/` under `Game.ModPath` and launch with
`--Game.Mods=base:live3d --Game.TileRenderer=live3d`. Q and E turn the view, R
and F tilt it, the wheel zooms, T restores the classic angle and G switches to
Classic and back. L switches between the web viewer's dynamic light and its plain
daylight, and K steps through rain, storm and clear sky. Models switch between
four detail levels by their size on screen. The view stays Classic while the city mesh builds, and whenever the
module or its models are missing. A vehicle without a model keeps its sprite.

Dynamic light follows the game's clock: the sun and its shadows move, then street
lamps and windows take over. Shots, blasts and full engine flames light what is around
them, eight at most, and one of those places is kept for the strongest flame. The game
has no weather, so rain and lightning are only a look. They run on real time, never use
the game's random numbers and are not saved. The shaders come from `tools/city-explorer`,
so a change there reaches both. Not ported: ray tracing, thunder and headlights.

The player's own craft work as in the web viewer, a port of `models/effects.js`. Each
look follows the game's state, on the game's clock:

| Look | State |
| --- | --- |
| Fans, flames, jet plumes | Speed |
| Full flame of aircraft, and its light on the city | Speed: none below 7, full from 14. Aircraft engines reach 10 to 15 |
| Muzzle flash, recoil, energy weapons that dip and gather | Time since the shot, from the reload |
| Shield | Shield left. It flares when that drops between two frames |
| Cloak | Time without a shot. It ends at the same moment and opacity as in Classic |
| Searching light of weapon controls | An attack order |
| Blinking lamps of modules and the control system | They are fitted |

Other owners' craft show only what Classic shows: the hull, its damage and a finished
cloak. The game keeps no moment of a teleport or dimension shift and does not use the
missile evasion matrix, so those looks are left out.

The flame, flash and shield shapes come from `tools/city-explorer/models/effects.glb`,
which the pack also holds. The module refuses a pack without them.

Close to the street, buildings in front of the point looked at are lowered to it with
their roofs on, and rise again behind it. The classic angle and zoom lower nothing. A
building has one height, that of its lowest tile (`OASceneFrame::tops`), since many
models are hollow and a step would show their insides. `CityInput::findMasses()` decides
what one building is: the parts of a lot, or of the city wall, that join above the second
storey. `TileView::sceneCut()` places this cutaway, `lowered()` in
`tools/bake_viewer_shaders.mjs` draws it and `TileView::shown()` keeps clicks to what
is shown. Change their numbers together. Only the depth passes (`cityDepth`, `cityFallen`)
discard what is left out. Hills are lowered point by point, since they have no walls to
fill a step. A building that collapses there sinks behind the same cut with its roof on. Each
of its columns stays closed while any part of it stands and goes down as one piece.
The city is not rebuilt while a part falls or is about to, however long the game is paused.
The overpass and its ramps stay whole (`CityInput::bridges`): cars drive on it, and one can
see below it.
Ground vehicles stand on the drawn road, which is smoother than the game's blocks.

The module exports `openapoc_tile_renderer_v2`. The host rejects a module whose
structure sizes differ, so build both from the same checkout.

Through the [harness](../../tools/oa_harness.py), `gs view3d` reports whether the
last frame really was 3D. `gs trace`, `gs fence` and
[`oa_city_compare.py`](../../tools/oa_city_compare.py) compare the simulation of
two runs, such as Classic and 3D.

## Replacing the module

Implement `openapoc_tile_renderer_v1` from
[`tilerenderer.h`](../../game/ui/tileview/tilerenderer.h) with C linkage and
export it from the replacement library. Use a different folder and set both
options to its name. The function returns a static table. Each view owns a
separate instance. Join background work in `destroy` before the game unloads
the library. The host copies pixels synchronously. Never retain input pointers.

`city` replaces the human city's isometric scenery. Return zero when a frame
is unavailable. Return the same nonzero revision when only the screen offset
changes, and a new revision when any pixel changes. Alpha encodes the nearest
surface's draw floor, not opacity. The host interleaves these layers with the
game's moving objects. `object` instead supplies ordinary straight-alpha RGBA
for a visible object at its existing draw position. The host caches the answer
(including a miss) by kind, ID, pose and facing. Either callback can be null.

The game still handles input, picking, visibility, simulation, HUD and strategy
maps. Unsupported objects, missing modules and incompatible entry points use
the original draw path. **V** opens the separate inspection camera; it does not
change the live camera or enable the mod.
