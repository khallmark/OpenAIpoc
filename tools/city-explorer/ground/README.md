# Ground missions

[Explore ground missions](https://khallmark.github.io/OpenAIpoc/ground/) in the Mega-Primus viewer. It reconstructs terrain and stages scripted firefights without running OpenApoc. For the public version see the [main build](../README.md). To rebuild from your Apocalypse CD and compare against the original sprites, run from `tools/city-explorer`:

```sh
uv run ground/assemble.py /path/to/cd.iso /path/to/OpenApoc
node ground/validate.mjs
python3 -m http.server 8000 --bind 127.0.0.1 --directory build/ground-explorer
```

Use the non-4 CD image and Node 22.12 or later. Open the local server in a
browser with WebGL 2 and gzip `DecompressionStream` support. Keep the output
private: the ignored build directory contains derived game artwork and layouts.
Serve only that directory. No runtime CDN, native build or extracted game state
is needed.

To preview the complete site after extraction, run:

```sh
node ground/bake.mjs build/full --full
node pages.mjs scenes build/preview build/full
```

The baker checks every layout's 3D placements, sprite order and full texture against the offline renderer. Keep `build/full` out of Git. The Pages build takes those 48 render files from a separate release. See the [deployment and withdrawal instructions](../README.md#run-the-public-version-locally).

To review the reduced fallback, run `node ground/bake.mjs build/review-ground`, copy `scenes/city-*.bin` into that directory and run `node pages.mjs build/review-ground build/reduced-preview`. Only replace `scenes/ground-*.bin` after review. The reduced baker averages groups of four surface samples, retains alpha only for cutouts and omits unused swatches.

## Fit geometry from sprite composites

After extraction, `ground/reconstruct.py` compares nearest pixels and Lanczos
with three 4× [Real-ESRGAN models](https://github.com/xinntao/Real-ESRGAN/blob/master/docs/model_zoo.md).
Download `realesr-general-x4v3.pth` and `realesr-animevideov3.pth` from
[v0.2.5.0](https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0) and
`RealESRGAN_x4plus_anime_6B.pth` from [v0.2.2.4](https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.2.4)
into one private directory. The script verifies the weights and runs locally.
On Linux with a CPU:

```sh
uv venv --python 3.12 build/sr
uv pip install --python build/sr/bin/python --index https://download.pytorch.org/whl/cpu torch==2.8.0+cpu torchvision==0.23.0+cpu
uv pip install --python build/sr/bin/python spandrel==0.4.2 pillow scipy
build/sr/bin/python ground/reconstruct.py /path/to/weights
```

`build/reconstruction/comparison.png` shows Senate 11, the same pad with
the dotted field omitted, Water Purifier 10 and two Flyer Factory details.
These are native-scale CD sprite composites, not DOS screenshots. Anime 6B
erases the field and bends the spokes when both layers are present. Fitting
the lamps separately gives a radius of 17.0–17.4 mask units. The three models
place the waterline at 15.53–15.56 units, consistent with the source sprite's
first row at 9. The viewer uses 17.3 and 15.5 respectively. Only the fitted
shapes go into the scene. The neural models never run in the browser.

## Inspect a room

Pick a tileset and a layout. Drag to orbit, Shift-drag or right-drag to pan,
and scroll to zoom toward the pointer. On touchscreens, use two fingers to
pan and pinch. Q/E turn 45°, T looks down, and R restores the isometric view.
Select a floor or press ↑/↓ to cut off the levels above. **Solo** (I) hides
the lower floors too. **Walls** (W) toggles left and right wall parts, not
features such as rock or machinery. Empty levels are disabled.

In the full build, **Sprites** redraws the same terrain with the original artwork in
z/y/x order, rather than showing a screenshot from the DOS game. **Compare**
locks the two views to the same isometric camera. Drag the divider across a
detail, or drag the map to pan both views. Try Police Station floor 2,
X-COM Base sector 25 (vehicle repair bay), or the Megapod Chamber.

On outdoor maps **Day** switches between daylight and night. Compare starts
with dry daylight to match the sprite reference. You can still change the
weather or lighting on the 3D side. Leaving Compare restores the previous
day and weather settings.

For closeups, try the four-way staircase in Police Station sector 15 on floor 3,
the benches in sector 04 on floor 2, the chairs in X-COM Base sector 20 on
floor 1, and the pods in Megapod Chamber sector 03 on floor 2. Zooming in
shifts the rotation center from the map's midpoint to the selected floor.

For architecture, vehicles and machinery, try these sector previews:

| Tileset | Sector | Floor | Detail |
| --- | --- | --- | --- |
| Senate | 11 | 1 | Look at the lift in the center. Rotate to see the recessed wall sockets and the highlights on the pad. |
| Police Station | 07, 11 | 3 | Two different police vehicles. Drop to floor 2 to see inside. |
| Police Station | 12 | 5 | View the grand staircase head-on with walls off. |
| Police Station | 13 | 1 | Inspect the lift from above with T. |
| Offices | 01, 04 | 3 | Fluted columns on stone plinths. Drop one floor in 04 to see the bases. |
| Offices | 03, 11 | 2 | Turned gilt pillars in 03 and benches facing three directions in 11. |
| Temple of Sirius | 02 | 3 | Octagonal marble pillars on gilt bases beside the benches. |
| Astrodome | 02 | 6 | Tiered seating with backrests split across levels. |
| Procreation Park | 11 | 2, 3, 5 | Loungers, marble figures, and the full tree canopy. |
| Shopping Mall | 05 | 1 | Red coupe with tail fins. |
| Robot Factory | 01, 12 | 3 | Assembly line and curved freight bays in 01. Compare open and glazed Autotrans cabs in 12. |
| Flyer Factory | 01 | 2 | Yellow flyers. Switch to floor 1 for the exposed cockpits. |
| Flyer Factory | 07, 10 | 4 | Use Solo to inspect turbines beside the belts in 07 and separated cockpits in 10. |
| Hydro-Farm | 10 | 2, 5 | Curved greenhouse walls and the roof over the growing aisles. |
| People Tubes | 00 | 5, 9 | Smoked glass around the atrium and sloped panes over the station. |
| Appliances Factory | 01 | 1, 3 | Conveyor rollers below, pipe runs and service robots above. |
| Sewage Works | 01 | 2 | Pipe elbows around the outer edge. |

## Stage a firefight

**Fire** (F) bakes a scripted firefight on the selected floor and plays it.
Every shot, blast, wall break, collapse and debris path comes from the map and
the **Seed**, so the same seed and floor always replay the same fight. Drag the
time slider to scrub, **Replay** (B) starts over, and **Reset** restores the
intact building. Damage stays when you orbit, change floor, toggle walls or
solo a floor; effects above the cutaway are hidden with the geometry.

`arsenal.js` adds the rest of the items for the weapons playground, and
`looks.js` holds how each kind flies, goes off, lands or works.

Light from shots, blasts, fires and devices stops at floors and walls, and
passes once they break. `lightWalls` in `renderer.js` writes one texel per tile
on texture unit 10, and each lit pixel follows one ray through it to each light.
Panes let most of it through. An object shades by its height only. There are
eight lights: shots come first, and lit props share what is left.

The sequence uses twelve original weapons, from the Lawpistol to the Heavy
Launcher's incendiary round, whose fire burns out before the scene ends. `battle.js` lists each one's Equip Unit icon
(`UFODATA/PEQUIP.PCK`) and UFOpaedia plate. Their damage and blast radii are
chosen for readability, not taken from the original tables. `arms.js` holds
the held-weapon meshes in grip space (+X down the barrel, one tile = 24), and
`effects.js` draws them along with tracers, fire, smoke, flashes, scorch marks
and debris.
[fields.js](../fields.js) draws shields and cloaks after them.

The soldiers and their weapons come from the [model library](../models/README.md).
A fight waits until it has loaded, so a build without the library shows only the
map. The simple figures in `arms.js` and the armour in `../characters/ground.js`
remain for the native viewer and for `check_ground_fx.mjs`, which compares both.

With the [model library](../models/README.md), its finished suits and weapons
take the place of those figures. `units.js` picks them from
`models/checklist.json`. A suit that is not finished borrows one that is. A weapon or
alien without a loaded model is not drawn, and the console says why.
The **Line-up** list stands the finished people or aliens on open cells of the
selected floor. Its textures are only as wide as the closest view can show, ten
texels to a unit of skin, and less for a large group or a phone. They are freed
when the line-up goes. The list does not appear in a build without the library.

For reference frames, open the console and run `groundFx.load(7, 2)`, then
`groundFx.focus([300,150,30], 3.2)` and `groundFx.seek(17.83)`.

## Lamps and glowing surfaces

In Dynamic light, [lamps.js](lamps.js) lists the sprites that are painted as a
light source: wall lamps, sconces, floodlights, consoles, slot machines, magma
and alien growths. Each one lights the room around it in its own color. The film
studio's lamps and hanging spotlights throw a beam instead. `beams` gives each
one its direction and the place of its lens. **Full ray tracing** follows the
same beams, and paints Blender models from their own pictures.

A map can hold over 1,700 lamps, so the viewer traces them once, when it
first shows the map in Dynamic light, into a 3D texture with eight samples per tile. Walls, floors and solid
blocks stop the light, glass dims it, and two short passes spread it around
corners. When a shot breaks a wall, only the area within reach is traced again.
Rooms with lamps have less even light, and their bare floors reflect them. Clear
glass mirrors the lamp light around it. Each unit takes the eight lights that
reach it best, counting shots, enhanced props and lamps.

The list uses each tileset's own sprite numbers. Check it against the sprites if
the atlas order changes. `node ground/lamps.test.mjs` checks shadows, doorways and
relighting on made-up rooms. The native renderer bakes in the same list and
traces it in `groundlighting.cpp`, so a change to the light belongs in both.

## What the layouts represent

The menu groups the 48 nonempty `battleMapPaths` by the location classes in
`game/ui/skirmish/mapselector.cpp`. It lists each terrain set once, rather
than repeating every building that uses it. In particular, `50SENSO` is the
ninth building function and the Car Factory shares `25FLYER`.

| View | Source |
| --- | --- |
| 34 assembled maps | A deterministic packing of real sectors into the `BUILDING.DAT` chunk grid. Uses SDT dimensions and occurrence limits, preferring the largest required sector when the required volumes exceed the grid, as in `BattleMap`. This isn't the native random seed sequence. |
| 13 full single-sector maps | One SMP fills the grid, including all eight UFO recovery sites. |
| 16 starting bases | Original 8 × 8 corridor and lift plans, with repeatable placements of `data/common_patch/gamestate.xml` starting facilities. Floor 4 opens under the roof. These aren't player saves. |
| 446 source sectors | The four SMP channels decoded in `extractMapSectors` order. The selector uses the real suffixes, including gaps. A tileset with only one sector shows it as the full map. `47MAINT` sector 02 includes OpenApoc's missing-ground patch. |

`59ALIEN1` and `60ALIEN2` contain 31 more sector records but no `BUILDING.DAT`
or `MAPUNITS`. Neither has an OpenApoc tileset binding. The builder reports
them without guessing dimensions or substituting unrelated art.

## Reconstruction limits

`assemble.py` follows the battle map extractors, `PCKLoader` and `LOFTemps`.
The ISO non-4 `UFO2P.EXE` tables supply base layouts (0x14258C), vehicle names
(0x1495A2), facility names (0x14A66C) and building functions (0x14AB46).
The viewer takes a still frame of animated scenery except for the 3D lift glow.
The layouts precede runtime effects, exit substitution, unit placement and damage.

`model.js` and `renderer.js` adapt the [city explorer](https://github.com/khallmark/xcomapoc-3d-map/tree/e9d3fe9ebdf8cf459fccdaa93c0420da132e75ce)'s
merged faces, sprite padding and edge-aware filtering to 24 × 24 × 20 tactical
masks. Sprite pixels come from the tileset PCKs and `TACTICAL.PAL`, except
for People Tubes, which uses its own 8-bit `MAPUNITS/PALETTE.PAL`.

`scenery.js` replaces selected collision shapes with furniture, stair flights,
rails, trusses, trees, statues, conveyors, pipework, control stations, static
robots, cabinets, braced crates, freight bays, alien vaults, pods and beveled recovery-site hulls. The
builder groups identical sprite bytes within a layer. A tag like `02L8` names
the first occurrence (tileset 02, left wall, index 8). This shares a model
across buildings without changing unrelated parts that use the same mask.
These shapes and the paint on hidden sides are approximations. Sprites still
uses the untouched source artwork.

`props.js` swaps repeated props for shared models at draw time, in the private
viewer and both baked formats. It covers 415 feature tags: filing cabinets,
desks, tables, stools, chairs, bookcases, washroom fixtures, kitchens, office
machines, arcade cabinets, floodlights, crates, urns, sculptures, planters,
hedges and pines. Cardboard boxes are left as they were. The original batches
still decide damage and fall heights.

Each file in `props/` describes its families once. A tag there only sets the
position, turn, colors and, where the art shows a real difference, the variant.
`shapes.js` holds the geometry kit. Model each prop to its sprite's outline, but
keep it under 20 units tall, where the next storey starts. A color is a palette
index, so props carry no artwork, except that shrubs and pines paint their
leaves from the original sprite. `chairs.js` holds the cantilever chair: 37 tags
across 25 tilesets use one mesh, and only cushion color and placement vary.

Every prop comes in two sets, picked with **Vanilla** and **Enhanced** in the header
or the V key. Vanilla follows the sprites. Enhanced goes past them: `enhanced.js`
smooths the edges, shades the corners and gives each ink a material such as wood,
leather, chrome or porcelain, and lit screens and lamps light the room.
`props/enhanced` has a file for each kind, with its materials and, where it has
one, its finer shape. Both sets share tags, positions, colors and moving parts,
so switching never changes the map or a firefight. Add `/enhanced` to a map link
to open it that way.

Enhanced also changes how things break. `debris.js` reads the finished fight and
swaps its plain boxes for pieces of what broke: boards, blocks and plaster, shards,
bent metal, cloth, leaves, or the torn tissue and shell of alien buildings. It takes
the material of each part from `../materials`, the list that also lights it, and
`breaking` at the top of `debris.js` says how each material breaks as a floor, a wall
and a prop. A `group-*.js` file sets the same for its objects with `breaks`. There
are never more pieces than boxes, and they can't change what breaks or when:
`debris.test.mjs` checks both.

The Police Station has a finer list of its own. Its storeys are treated as 0.3 m of
concrete with thin floorboards on top, so a broken floor drops mostly straight down,
light parts fly out, and the heap is as deep as that slab makes when it lies loose.
Holes in floors of stone or boards keep a torn edge.

The pieces are models: `../models/source/debris.py` builds several versions of each
kind and bakes their materials into `../models/glb/debris.glb`. `pieces.js` loads
the file when Enhanced opens a map, `debris.js` picks a version
and decides its size, paint and path, and `effects.js` draws it. Without the file a
fight shows the holes and a note, but no pieces.

Robots break into casings, limbs, plates and collars in their own colors, from the
same file. Put `breaks:'metal'` in a `group-*.js` file to break its objects that way.

Enhanced also leaves rubble, by the original's rules. `remains.js` holds them and
their tables, read from `FEATMAP.DAT`, the wall and floor files beside it, and
`RUBBLE.DAT`:

- A prop that is shot or blown up turns into its damaged form, if that has a model.
- A part without a damaged form falls when an explosion destroys it. Most walls
  have none. So does everything in a section that collapses, and a heap whose
  floor goes.
- A part falls to the first floor below it, and leaves the first of five heaps
  there. Each later one turns the heap into the next. Walls have their own five.
  Nothing is left where a part of the same kind still stands.

`settle()` works this out once for a fight, from the parts it removes and when, so
scrubbing back undoes it. Heaps are only drawn: they stop no shots and change
nothing that breaks. A part's loose boxes go when its heap appears. Heaps of props
and floors are turned by tile, so a wide collapse doesn't repeat one outline. The Police
Station takes only the first rule, because `debris.js` already piles up its
concrete. Alien Dimension buildings list no heaps, and UFOs none for walls.
`remains.test.mjs` checks the rules by hand-made columns of tiles and in real fights.

Whole objects, such as the four-poster bed, the red car and the two-floor park
statue, are in the enhanced set only. Each file lists its `copies`: the tag and
offset of every tile in `cells`, and a `yaw` when the same object also faces another
way. The object is built and shaded whole, then cut at the tile edges, so damage and
floor cutaways still work tile by tile. `wholes` in `props.js` checks the neighbors
on the map, and an incomplete object keeps its original shape. Each family has its
own `group-*.js`, which lists its objects and where their sprites sit in each atlas.

The maps don't always repeat an object exactly. In `cells`, a sprite used more than
once lists every offset, and `grid` in `parts.js` reads them from a plan. `swaps`
names a sprite that may stand in for another, and `optional` names those that may be
missing. `rises:1` lets an object stand into the storey above without a sprite there.
Use it only where that storey is open. A sprite can belong to several objects, because
its neighbors decide which one it is part of. `loose` counts the ones the maps also place on their own.

Files in `models/glb` stand on the maps with their own pictures. A kind sets `model`
to the file's name, and a copy may name another one. `scale` is the map units for one
unit of the file, which a craft from the city needs. A file's zero height is the top of
the floor, 2 steps up; `at:[x,y,0]` puts it at the storey's zero instead. A copy that
shows only part of a larger model sets `tile`, the low corner of that part, and `size`,
the tiles of the whole. `also` lists other files that stand in the same place, each with a
`scale` of its own, such as the cargo bed in `autotrans.js`, which is drawn in map units inside
a hull from the city. They are cut by tile with the model and break with it, and the object
stays unseen until all of them have loaded. `library.js` reads the files after the map has
loaded. Until then the object's place is empty, and the page says when a file could not
be loaded. Parts without a picture that shine, such as lamps, keep the file's emission
and roughness. Start the name of a `glow` material with `screen`, such as
`slot-machine.screen-bright.glow`, and its faces play like a screen. `screen-poker`,
`screen-blackjack` and `screen-reels` play that game instead, see `casino.js`. With `blink` they
pulse like a lamp. Both also light the room. A `glass` material with an alpha below .5 is a
clear pane. It is drawn after the solid parts in one even tint, as strong as its alpha. It
casts no shadow and mirrors nearby lamps. Give it only the face that looks out, so two
layers never overlap. Glass with a higher alpha is drawn solid. `exchange` names two
materials without a picture that trade places on the front half, for sprites that have a
craft's beacons the other way round.

Lamps are painted on wall sprites, and the wall has to stay. A kind with `wall:true`,
such as those in `group-wall-lamps.js`, hangs its model on the wall instead of
replacing the tile. Each copy names one wall sprite, and `at` puts the model at the
wall's face, 3 steps in from the edge. `fixtures` in `props.js` lists them by sprite.
The renderer gets a second batch for the wall's slot, marked `fixture`, so the lamp
goes when the wall breaks or is hidden. Only parts that stand still are drawn, so
`screen` and `blink` don't work there, and a fixture lights its room only if
`lamps.js` lists its wall sprite.

Some wall sprites, such as the Temple's piers, have a block deeper than a plain wall. It
would bury the model. `behind` on a copy names a plain wall sprite of the same side and
tileset, and Enhanced and the game draw the block as thin as that wall. Only the picture
changes: shots, damage and Vanilla keep the block. So does the wall when its file is missing.

When the wall's picture shows the object too, it would appear twice from the side. `paint` on a
copy names the plain wall whose picture to draw behind the model, such as behind the fire
extinguishers of `group-wall-racks.js`. Until the model has loaded, the wall keeps its own.
Light, shots and damage still go by the original wall.

Where the sprite is the whole wall, such as the rib gate in `group-alien-ribs.js`, add
`replaces:true`. The model is then drawn instead of the wall, also while a door slides in
the game. Leave out `at`, and build the model in its place in the tile, up to the edges
that meet other walls.

A railing is a wall by itself. A kind with `fence:true`, such as those in
`group-railings.js`, replaces the whole wall with its model, in the wall's own slot. So it
breaks, falls and hides like the wall it stands for. Each copy names one wall sprite, and
`fences` in `props.js` lists them. Railings of the decks and stairs meet at the corners of
their tiles, up to one step past the edge, so the kind has `over:2`. Those on ramp sprites
`08F74` and `08F76` to `08F78` are part of the ramp's model in `group-port-ramps.js`. For the game,
`live.mjs` makes the model the shape of the wall itself. A railing that stands draws the
simpler levels of its model as any prop does, by the same rule, and one that falls keeps the
full shape. The panels in `group-braced-panels.js` fill the whole wall and use `mirrored`
for left walls.

The same `fence:true` replaces a ground sprite, such as those of the mound in
`group-alien-mound.js`. Keep such a model close to the heights of the collision mask,
because units still stand on those.

A slope that climbs away from the original camera is drawn with a second sprite, which holds
the paint it borrows. `lent` in a group file, such as `group-corphq-hills.js`, lists the
numbers of those sprites beside `runs`. They are the same in every pack, and `validate.mjs`
checks them. The hills keep the surface that `scenery.js` gives them.

On alien maps and in craft, bright saturated paint glows and pulses like living tissue. Set
`dull:true` on a kind whose library model is only painted that way. Its lamps still shine.

A kind that Vanilla draws too, from `props/*.js` or `chairs.js`, can also set `model`.
`models` names other files by tag, such as `'04F78'` for one in another color, or by
shape. The kind needs no `copies`, `build` or `surface`: every tag keeps its place and
turn, and Vanilla keeps its shape. The whole model must fit in the tile. `places` moves
single tags in Enhanced only, as `shrubs.js` does for tips that stand on a taller plant.

From afar the renderer draws the simpler levels of detail that `models/tiers.py` put into
the file, by the rule in `models/tiers.js`. All tiles of one object change level together,
because their cut edges only meet at the same level. Shadows keep full detail, and so does
a file without levels.

Older kinds use `import_model.py`, which simplifies a GLB to a triangle budget and
palette colors, and `props/enhanced/library.js`, which draws the result. New ones should
use `model`.

Parts drawn with `moving` animate: fan blades, screens, and lamps with their
light beams. The renderer adds them after the cached still image, so a room
without them costs nothing extra. Reduced motion holds them still.

If the atlas order changes, run `node ground/validate.mjs` after extraction.
It checks the sprite bindings against the original feature tags, that every
copy stays inside its cell, that the 37 chairs share one shape, and that the pieces
of a large object add up to the whole.

![Repeated props sharing one set of models, rendered without map artwork](../../../docs/ground-props.jpg)

![One chair with three cushion colors, rendered without map artwork](../../../docs/ground-chairs.jpg)

In Vanilla, `vehicles.js` joins the original sprites in map order before projecting them
onto five vehicle designs. It keeps a separate texture for each floor
so the canopy doesn't cover the cockpit in a cutaway. Clipping the bodywork
back to the source tiles preserves incomplete vehicles on the assembly line.
When a flyer lacks a complete 4 × 8 footprint, its exposed components use
their own sprites and modeled seats and controls. Complete flyers still use
the joined artwork.

Enhanced uses the City models in [parked-vehicles.js](props/enhanced/parked-vehicles.js).
The Police Station parks Police Hovercars in 07 and Police Cars in 11. The
Shopping Mall has the Phoenix Hovercar, the Flyer Factory builds Airtaxis and
the Robot Factory uses the same Autotrans as the weapons store. Only
the neighbor check uses the tile numbers found as described below. The draw slots
stay in place.

The police vehicles and the whole Airtaxis draw the `-parked` copies from
`models/source/parked_vehicles.py`: the City's craft with a hollow canopy, a
cockpit and red seats, which show when the floor above is cut away.

The half-built Airtaxis in the bays and on the belts have models of their own,
from `models/source/airtaxi_sections.py`: the hull before its canopy and doors
are fitted, with seats in the cockpit and with frames and machinery on every
cut face. Each model holds several pieces in the taxi's own plan, and the span
of a copy picks one of them. The Autotrans over the Robot Factory's service pit
has no glass tiles on the map. It draws `autotrans-pit`, whose cab is open at
the brow and shows its two seats. One floor down it shows an empty cargo bed.

A whole vehicle floor has one composite sprite, so a library model can't tell its tiles
apart. `parked-vehicles.js` finds the original ones: in the unbaked viewer by their place in
the sprite list, in the baked maps by their meshes, which are still in the order of the
atlas. The fan shafts and lids of the Power Station need it in Enhanced, and so do the
slopes of the People Tubes that borrow another slope's paint.
So do the Shopping Mall's ramps that climb away from the original camera: they borrow a
sprite with a number of its own, which differs between the full and the reduced maps.

The Ufopaedia illustrations `03POLIC2`, `04POLICE`, `18PHEONX`, `07TAXI2`
and `10TRANS1` show vehicle profiles and front views. Directional city sprites
in `SAUCER.PCK` and `VEHICLE.PCK` show the rear lights. The rear panels, glass,
fins and trim are interpretations drawn with the tactical palette. These
references aren't required at runtime.

The original draws each tile from one side only and lights it from the left. [backs.js](backs.js)
paints a second picture of a sprite for the sides it never showed: the baked shade, outline and
shadow dither give way to the paint of the lit side. Unseen faces add 1024 to their U, and the last
row of the atlas leads from a sprite to its back. An atlas without that row still draws, with the
front on both sides. A corner of an alien vault chooses its paint once for each strip from foot to
crest, so that no stepped edge shows. `../pathtrace.js` follows the same mark, and so must
any other reader of the vertices. East sides, which the art shows in baked shade, wear their back
once the camera has turned past yaw 0. That happens in one step. Walls keep the paint that `rearFinishes` picks, and glass its own picture.
`node audit/backs.mjs list=40` measures how dark and how speckled the backs are.

The 446 source sectors have 1,772,234 sprite placements. The 3D view draws
250,459 detailed model instances, counting a shared lift section once per
floor. Other scenery uses physical occupancy, then visibility masks. Where a
tileset gives a part neither, the picture borrows the shape that another tileset
has for the same art if that fits the sprite, or a plain slab, wall or block if
the sprite fills its outline. `lend` in `assemble.py` and in `model.js` do this. Picking, collision
and falls still see no shape. The other 1,310 placements, mostly single pixels,
glows and scraps, are textured planes.

The 3D shader follows the artwork's 2:1 diagonals at high zoom. A light-space
depth pass casts shadows through openings and under walkways. Changing the
layout, floor, Solo or Walls rebuilds that pass; rotating and zooming reuse it.
Hills climb one level across two tiles. The collision grid cuts them into steps,
so `slope` builds the smooth planes that the sprites show, with folds at the
corners. Slopes facing away from the original camera are thin slivers in their
own sprites, so they borrow the sprite of a matching slope on the near side.
`rock` gives each loose rock the outline of its sprite and a rounded back. The
maps also line up corner rock faces along edges the camera never saw. `rockRun`
finds those and uses a straight face there.

The original draws only two sides of a building. `rearFinishes` paints the
others when a map loads. Outdoors a wall takes the finish of the same
building's front. If only part of a roofed building is on the map, the front
that is there finishes the whole wall. With no front at all, the wall takes
the usual front of that floor, or keeps its own plain paint if there is none.
Indoors it takes the finish that the same room shows across from it. Many
rooms have no ceiling tiles, so walls on three sides also count as indoors.
That is decided once per wall, and never behind a building that has a roof.
Lone posters and lamps are skipped. Doors, windows and partial walls keep
their own paint. This is interpretation, not recovered art.

Where an object and a wall share a surface, the wall wins on its outer face
and top. Goods stacked against a wall stay hidden from outside. Masonry
blocks fill their whole outline and keep their tops, but the maps line their
far sides with walls too, and those show. The narrow end of such a wall is no
lining, so a block lined on one side keeps its other side whole. On the edge of
the map, where no room begins, a block keeps its own sides. Stairs and other objects that
paint over the wall's top edge keep their tops.

Recovery sites also have blocks with a beveled corner, and their sprites include
the lining. The original drew it for the corner that faces its camera only. In a
lined room `linedBevels` gives the other three the nearest one on that floor.
`liningSprites` lists these blocks. Windows with the same corner are left out,
and so are other tilesets: their corners show one material from all sides.
`linings.test.mjs` checks all this on made-up rooms, also ray traced.

A hull block has a rounded lip. Where the roof steps up one storey beside it, over
something other than hull, the lip would leave a slit. `underStep` finds those
blocks, and they keep their square collision shape.

Walls, floors and canopies that the original draws as a checkerboard use a
separate translucent pass for glazing. The undithered frame of a window or
grille is drawn with the opaque scene, so it hides what is behind it and
casts a shadow. The reduced atlas marks frames with zero coverage. Two
UFOs' membranes keep their collision shape and skip the sky tint. Panes draw after actors and do not
cast shadows. Sprites keeps the original dither.
The People Tubes slope color still needs a matched DOS reference. Near native
isometric scale the full atlas preserves the checkerboard of alien membranes.
Glass is smooth at every scale. A pane without a frame takes the mean color of
its sprite, so stray texels can't repeat on each tile. Panes with a frame, a
grid or a picture in the original keep that paint.
Nearby lights, such as a shot in flight, reflect on the clear part of a pane
and move with the light. They add to the glass without making it more opaque.

A shaft has one pad, at the bottom. Above it are the beam and, where the sprites
show one, a white rim round the hole in the floor. The rim is a solid mesh, drawn before the glass, in the same placements as its
light. In the packs its draw list has the effect `rim` and adds no placements. Nobody
stands on the light. `liftTag` in `scenery.js` lists
the tilesets that draw a part of the lift with their own pixels. People Tubes
has red lamps and a green beam.
The 279 lift pads share a beveled rim, twelve amber lenses and a domed hub.
The twelve fan blades turn once every 30 seconds inside the fixed lenses.
All four quarters use one center for the brushed metal grain. Reflections
move with the camera. Offices 04 also uses a lone pad quarter as flooring
under columns in eight cells. Those use the flat mask and original texture.
The bronze columns have eight continuous flutes above a turned foot. The
sprite supplies the patina. Gold and cool highlights approximate reflected
light strips, so they move around the ribs as the camera turns.

The 3D lift flares from 39 mask units across at the fan's inner lip to 48
at the first ceiling, then keeps that diameter up the shaft. Each pad
quarter supplies its own arc even where a solid wall borders the fan.
Above it, one cylinder replaces the dotted panels on both the perimeter
and the internal seams of each 2×2 section. Rings and sparks travel the
full distance even when Solo shows just one floor.
Try Hydro-Farm sector 01, floors 1 through 10. The beam follows the cap
tiles or a complete set of dotted walls. It can cross one empty level
when the field resumes directly above it (Water Purifier 08). A second
fan starts its own beam. Unconnected fields keep their original shape.

A shared projected 2×2 dot pattern keeps the field aligned on turns. Six DOS frames at
Cultivator Two (Hydro 01, floor 2) show the same points changing color in
unison. The viewer cycles between the observed colors at the two-second
period used by OpenApoc, not a measured DOS frame rate. In 3D, zoom in to
see rising rings, light from the twelve lenses and drifting sparks. These
are new effects. The viewer tests their depth against the room and reuses
the opaque scene while the camera is still. Sprites, Mesh, reduced motion
and distant views stay still.

The shader estimates glass and metal highlights from sprite colors. It adds grain, fabric weave, marble veins and metallic reflections to the hand-painted details. These
lighting effects are illustrative and never affect the Sprites reference.

`validate.mjs` checks all sectors for geometry and matching placement counts,
then checks every assembled grid for gaps, overlaps and out-of-bounds sectors.
It does not test graphics drivers or certify original-game parity.
