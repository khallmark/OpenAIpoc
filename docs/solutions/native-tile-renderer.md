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
routes, orders, clicks, visibility and saves. Install Node and the EGL and GLES3 development
libraries on Linux or Windows. On Mac, use `brew install node glslang spirv-cross` instead:

```sh
cmake -S . -B build -DCITY_RENDERER_JS="$PWD/tools/city-explorer/renderer.js"
cmake --build build --target OpenApoc OpenApoc_Live3d
uv run tools/bake_live3d.py build/mods/live3d/models.dat
```

Mac and iPad render the same scenes with Metal. `tools/bake_live3d_metal.py` translates the
shared shader sources and reflects their bindings at build time. Change the shared shaders,
not the generated header. A new scene command needs a corresponding Metal implementation.
The Metal renderer lends the module its command queue and samples the resulting texture
directly. Model previews and non-Metal hosts still receive pixels. With
`--Framework.ProfileFrames=30`, look for `Live 3D Metal GPU handoff` followed by `Metal
presented` in the log. The latter measures display intervals, including missed refreshes.

Copy `build/mods/live3d` beside `base/` under `Game.ModPath`, or into the folder that
**Mods > Open mods folder** shows, and tick **3D view** in the Mods screen. A launch with
`--Game.Mods=base:live3d --Game.TileRenderer=live3d` does the same. Q and E turn the view, R
and F tilt it, the wheel zooms, T restores the classic angle and G switches to
Classic and back. L switches between the web viewer's dynamic light and its plain
daylight. The sky starts clear, and K steps through rain, storm and clear again. Craft and
their equipment switch between the levels of detail in their GLBs by the same rule as
the web viewers (`models/tiers.js`). The view stays Classic while the city mesh builds,
and whenever the module or its models are missing. A vehicle without a model keeps its sprite.

Outside the walls lies what is left of Toronto, at its true place and size: one unit is 0.6 m
and one tile 19 m. The old street grid is turned upright, 17.4 degrees, which lines it up with
the city's roads. City Hall is eight tiles below the middle, so the CN Tower, the rail corridor
and the Gardiner Expressway lie between the wall and the lake. `tools/bake_toronto.py` breaks
about 53,700 real buildings into cells, decides which still stand and packs them with the shore,
streets, tracks, highway and dead trees into `tools/city-explorer/scenes/toronto.bin`. The City's
model of Union Station has its train shed as one solid block, so the baker builds the shed again
from its platforms in OpenStreetMap. The first lines of the baker say where the data comes from. `toronto.cpp` cuts the ruins for each of the five city maps and builds
their surfaces, and `wasteland.js` paints them, the lake and the city's own bare land. Without
`toronto.bin` the module logs a message and leaves the surroundings empty.

Ruins near the wall stay below 1/1.45 of their distance to it, so at the classic angle they do not
cover the city. The slum's lift shafts and the ground under its catwalks (parts 175 to 177) count as
city, so no ruin stands there and those beside them stay low. From other angles the parts of a ruin
that hide the city or the shield on its wall fade to about a fifth: `hiding()` in `wasteland.js`
follows the line of sight over the height of each city tile. Scrolling stops when the edge of the
city is in the middle of the picture.

Shots break the ruins, also past the edge of the map, and in manual control a click aims at them.
They belong to nobody, so this costs no score, money or relations. While the 3D view shows the
human city it sets `City::outside`, and `City::update()` asks that where a shot meets a ruin.
Classic and the strategy map show no ruins, so there shots end at the edge of the map as before. The
save keeps only the place and power of each hit in `City::ruinHits`. `Toronto` applies them in the
same order when it builds the ruins. The same ruins are left because `chance()` depends only on the
place, places are rounded to what the game's units hold exactly, and the land is cut for the city
before any damage.

`Toronto::strike()` breaks the cells around a hit, and `collapse()` finds what comes down with them:
a cell that leans more than three cells from its support, a floor with less than 45% of its area
left below it, and a part too thin for its height. About three tenths of it becomes rubble. A worker
builds the changed blocks again, and only those are uploaded. A pointed remnant can still stand
for a few hits. The web City has the same rules in `tools/city-explorer/ruins.js`, and
`ruins.test.mjs` there holds results of `toronto.cpp`. Change the two together.

The buildings, shore, streets and trees contain information licensed under the
[Open Government Licence – Toronto](https://open.toronto.ca/open-data-license/): the Toronto
Centreline, 3D Massing and Topographic Mapping - Physical Location of Trees data sets. The tracks and the highway are ©
[OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under the ODbL. The height
of the highway comes from Natural Resources Canada's
[CanElevation](https://open.canada.ca/data/en/dataset/7069387e-9986-4297-9f55-0288e9676947) laser
scan, under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada).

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
cloak. Their shots still leave from the weapon that fired. Alien ships have no visible
guns, so `bake_live3d.py` puts three ports under each hull, placed after the equipment
layout. The game keeps no moment of a teleport or dimension shift and does not use the
missile evasion matrix, so those looks are left out.

The flame, flash and shield shapes come from `tools/city-explorer/models/effects.glb`,
which the pack also holds. The module refuses a pack without them.

The city wall, the Space Port's towers, dishes, edge walls and shafts, the street lamps, the
lift shaft, the park gardens and the groves come from `city-wall.glb`, `city-port.glb`,
`city-street.glb` and `city-plants.glb` in `tools/city-explorer/models/`, which the build
writes into the game and its modules. The web City uses the same files.

The city keeps its full height from every angle. Nothing is lowered, cut open or left out
to show a vehicle, so a building or a hill can hide one. Turn or tilt the view then, or
follow the vehicle. A click hits the nearest thing on the screen.

While Follow Vehicle is on, also on pause, what stands between the camera and the vehicle
or the street beside it turns transparent, and comes back when the view is clear. This is
all that following changes. `CityFade` looks along lines from the vehicle to the camera and
fades whole models: a building with its entrances and scaffolds, a walkway, a stretch of
people tube, a bridge, or a gate, tower or stretch of the city wall. Ground, hills,
single trees and roads on the ground stay. The module sorts the triangles of those models
out once, when they start or stop to fade (`CityGL::State::separate()`). It draws the city
without them and blends their outer surface over the finished scene (`haze()`), so no
inside shows. Their shadows stay. The more of them stand in a row, the thinner each is
drawn, so the vehicle stays clear. They no longer darken what stands beside them. A click
goes through a model that is more than half faded. A building that starts to fall turns
solid again.

The city is not rebuilt while a part falls or is about to, however long the game is paused.
Ground vehicles stand on the drawn road, which is smoother than the game's blocks.

The module exports `openapoc_tile_renderer_v5`. The host rejects a module whose
structure sizes differ, so build both from the same checkout.

Through the [harness](../../tools/oa_harness.py), `gs view3d` reports whether the
last frame really was 3D. `gs trace`, `gs fence` and
[`oa_city_compare.py`](../../tools/oa_city_compare.py) compare the simulation of
two runs, such as Classic and 3D.

## The live battle in 3D

The same module and mod draw the Battlescape. The game owns turns, orders, line of
fire, vision, random numbers and saves. The renderer gets a list of what the current
player may see, drawn with the ground scene of `tools/city-explorer` and its people,
alien and weapon models. Bake the two private packs beside the city's:

```sh
uv run tools/bake_battle3d.py cd.iso build/mods/live3d/battle
uv run tools/bake_battle_models.py build/mods/live3d/battle/models.dat
```

The tileset packs include the model library's props, placed by the web viewer's own code,
and `props.dat` holds the pictures of those models, about 950 MB. A prop over several tiles
needs all of them: once one is destroyed, the others get their original shapes back. A wall
lamp goes with its wall.

`bake_battle_models.py` also writes `debris.dat`: the broken pieces of the web viewer's
`debris.glb`. What breaks in a battle then flies apart as wood, metal, glass, stone or alien
tissue, in its own colours, and the pieces stay where they land. The game never reads them back,
so they cannot block a shot or a step. They are not in saves. Without this file a battle shows no
pieces, and the log says so. At most 2,000 pieces lie around; the oldest go first.

People, aliens, items and props also switch between the levels in their GLBs. The tactical
camera has no perspective, so every copy of a model has the same level. Bodies that others
step on are always measured at full detail. A railing's model is the shape of its wall, so
a standing railing changes level the same way and one that falls keeps its full shape. Bake
both packs again after an update: the module stays Classic with a pack of another format.

Each pack also stores a stamp of the models and prop shapes it was baked from. The module is
built with the stamps of its own checkout, from `ground/stamps.mjs`. When they differ, the
old pack is still drawn, and the battle's message line and the log say that it is outdated.
`gs view3d` then has `outdated=1`. Build the module after an update too: an old one doesn't
know about newer models. The city's `models.dat` has no stamp.

The street, slum and UFO maps lie under the open sky. Their light follows the game's clock like
the City's: dark after 19:00, light from 7:00, with two hours of dusk and dawn before. It mixes
`groundDayRigs` and `groundRigs`, the web viewer's Day switch on and off. Other maps look the
same at any hour.

Z and X turn the view, R and F tilt it, the wheel zooms, T restores the classic angle,
B hides the walls and G switches to Classic and back within a battle. E still ends the
turn. The view stays Classic when a tileset or model is missing. A
unit, its armour, what it holds or an item on the ground without a model turns 3D off for
that battle, because whatever is missing from the picture could still shoot or be shot at.

`battleplugin.cpp` decides what is passed on, and is the only place that does:

| Thing | Passed when |
| --- | --- |
| Map parts, items, smoke, fire, blasts, shots | Their tile is discovered |
| What broke, for its pieces | Its tile is discovered, and it broke in the last five seconds |
| Units | They are the player's, are in `visibleUnits`, or are down |
| Lights and shadows | What casts them is passed |

The centre of an explosion has to be discovered even when a spreading tile is in view.
Only the centre gets the full burst. Gas keeps its puff. The burst carries no shooter or
firing direction. The Dimension Missile and Vortex Mine share the launcher's centre
picture. A unique match by damage type, power and depletion selects the special blast.
Ambiguous blasts keep the ordinary look.

The view keeps up to 48 soot marks. Saves omit them. Blast centres and spread tiles with
even `x + y` leave marks with a radius of 38 texels. Stationary fires use 28 texels.

Rebake the battle model pack for the stun arc, enzyme drops and Devastator core.
If the pack lacks a model or its named mesh, the hit keeps its tinted sprite.
For fewer smoke sprites, set `LIVE3D_LOW_FX=1`.
Set `LIVE3D_LOW_FX=2` to also cut the light limit from eight to four. Leave it unset
for full effects. All settings use the same game clock and keep the flash.

Shots also show one storey above the view, as in Classic. A Megaspawn or Queenspawn fires from
there, so its shots would otherwise start in mid-air. A missile needs a known payload
and room for its entire model in discovered space. The trail starts at the exhaust,
even across colour changes. Without a model the glow and trail start at the head.
This also applies after loading a save, which omits the payload identity, and during
map reveal, which omits the discovery mask.

A tile nobody discovered is left out, where Classic paints it black. A click takes the
first map part on the way through the game's own voxels, never through a mesh, and skips
undiscovered tiles. Units a little in front of it win. If a flying unit is selected, a
click past the current floor means the air on that floor.

A suit of armour is one model with five parts. The game says which piece a thing on the
ground or in a hand is (`OABattleItem::piece`), and only that part is drawn, placed by its
own shape and not by the feet of the suit. Whatever is on the ground lies on its side with
the middle of its shape over its place and its lowest point on the floor, and keeps that
much above its place while it is thrown.

A cloaked unit is drawn after every solid unit and thing, the farthest first, so the
order in which the game names units does not change the picture. All of them wait for the
pass after the beams of the lifts, on a lift or not: a beam, a lamp's halo or a clear pane
has no depth of its own and would be cut out behind a cloaked unit drawn before it. Where
one of those is in front of a cloaked unit, the unit is laid over it. Each is drawn twice:
first only where its outside is, then its colour there, so its own far side does not show
through it.

A unit that aims up or down leans from its `spine` bone. A model with clips named
`aim_up1`, `aim_up2`, `aim_down1`, `aim_down2` and the same for `fire` takes those
instead, by Classic's steps of 10 degrees; the Megaspawn is the only one. A large unit
aims from its upper tile, as in Classic.

The game has one movement state for a step to either side. The bridge tells the sides
apart by where the unit is going (`OA_STRAFE`, `OA_STRAFE_RIGHT`), and a flying unit
takes `fly_back`, `fly_left` or `fly_right` when it goes that way.

A unit is posed with the clips of its body, whatever it wears. Armour on the left arm
adds two things, as `load()` and `steady()` in `models/stage.js` do for a whole suit: its
own turns of the upper arm, forearm and hand replace the body's (the Disruptor has them
for lying down), and when the left hand goes to a weapon for two hands, the arm turns
about the line from shoulder to hand until the hard edges of the armour are out of the
floor (the Disruptor's fin, the rim of Marsec's upper arm).

What a model holds in a node called `spin` turns in the battle as in the web viewer: the
blade of a desk fan, for one. `ground/live.mjs` writes it into the tileset's pack as a
motion `spin` with the point it turns about, its axle and its turns a second, after the
four numbers that every motion has. A pack from before has no such motion: it still loads
and its fans stand still, and it counts as outdated because `live.mjs` changed. A module
from before refuses a pack that has one and the battle stays Classic.

Poses, strides, doors and blasts follow the game's counters, not a clock of their own.
An open door slides behind the wall beside it. Units on a lift are drawn over its beam,
as in Classic: once more after the beam and before the glass, so glass in front of a
rider still tints it. What is seen through of a rider or of the thing in its hand is
drawn that second time alone. So are cloaked units, or a rider would be twice as dense
as a cloaked unit elsewhere.

`gs view3d`, `gs pick X Y` and `gs centre X Y Z` report the last frame, the tile a click
means, and move the camera. `gs trace` and `gs fence` work in battles too. Without a
fixed order, two Classic runs from one save can differ once fire spreads: the game keeps
some battle objects in sets ordered by memory address. Rule that out before blaming a
renderer for a difference.

A battle needs far more memory than its save's size suggests. In a base defense the game
peaked at 1.6 GB in Classic and at up to 2.5 GB in 3D while saving. A machine that runs out
kills the game and leaves a short, broken file.

The module exports `openapoc_battle_renderer_v4` from
[`battlerenderer.h`](../../game/ui/tileview/battlerenderer.h). The number goes up whenever
the meaning of a frame changes, also when no size does. A game and a module of different
numbers do not find each other, and the battle is drawn the classic way.

`test_tile_renderer` draws a small made-up battle with this module, on CI too. Drivers finish
compiling a shader at its first draw, so a shader can build and link and still crash there.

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
