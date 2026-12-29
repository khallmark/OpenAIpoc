# Model library

Remastered 3D models for the browser viewers and, later, the C++ renderer.
Geometry and materials are authored from scratch. The original sprites and
UFOpaedia art are only used to check shape and colour, and never enter Git.

[CHECKLIST.md](CHECKLIST.md) lists every model the game needs and its state.

| File | Role |
| --- | --- |
| `spec.json` | Units, material slots, bones, clips, sockets, budgets |
| `source/*.py` | One script per model or family; the only thing to edit |
| `source/kit.py` | Shared modelling, baking, rigging and export |
| `glb/*.glb` | Built models |
| `validate.mjs` | Checks every GLB against `spec.json` |
| `checklist.py` | Rebuilds the checklist from extracted game data |
| `shots.py`, `shots/` | A picture of every model, for the gallery and the checklist |
| `index.html` | Gallery and comparison page, for models and with `?show=vehicles` for vehicles |
| `versions.mjs`, `versions.json` | The first finished version of every model, as a place in Git history |
| `sprites.py` | File with the original sprites and UFOpaedia pictures for the page |
| `live.js` | Draws the models inside the city and ground viewers |
| `tiers.py`, `levels.py` | Makes the simpler levels of detail and puts them into the GLBs |
| `tiers.js` | Which level a view needs |
| `effects.js` | Moving parts and light of vehicle equipment: fans, fire, shots and working devices |
| `effects.glb` | The shapes those effects are drawn on: `flame`, `flash`, `ring` and `shield`. The file is the source, no script makes it |
| `city-ground.glb` | Bare land, scrub, the Space Port's apron, paving and lots, see [City parts](#city-parts). `source/city_ground_parts.py` makes it |
| `city-slums.glb` | The slum houses and fortresses, from `source/city_slums_parts.py`. See [City parts](#city-parts). |
| `city-offices.glb` | The office and apartment blocks, from `source/city_offices_parts.py`. See [City parts](#city-parts). |
| `city-landmarks.glb` | The factories, towers, halls and terminals, from `source/city_landmarks_parts.py`. See [City parts](#city-parts). |
| `city-derelict.glb` | The derelict lift shaft and the scaffold of the slums, from `source/city_derelict_parts.py`. See [City parts](#city-parts). |
| `city-catwalks.glb` | The two suspension walks of the industrial district, from `source/city_catwalks_parts.py`. See [City parts](#city-parts). |
| `city-port.glb` | The towers, dishes, edge walls and shafts of the Space Port's lot, from `source/city_port_parts.py`. See [City parts](#city-parts). |
| `city-terminal.glb` | The terminal of the Space Port, its two towers with their wings, and the outer sides of a shaft, from the same script. See [City parts](#city-parts). |
| `city-vent.glb` | The vent in the city wall, see [City parts](#city-parts). The file is the source, no script makes it |
| `city-tubes.glb` | The people tubes, their junctions and the transfer towers, see [City parts](#city-parts). The file is the source, no script makes it |
| `city-street.glb` | The street lamps and the lift shaft, see [City parts](#city-parts). The file is the source, no script makes it |
| `city-plants.glb` | The park gardens, the monument and the groves, see [City parts](#city-parts). The file is the source, no script makes it |
| `city-wall.glb` | The sections of the city wall, see [City parts](#city-parts). The file is the source, no script makes it |
| `city-round-tower.glb` | The ringed quarters of Hard's freestanding towers. Only the complete 114/115 over 116/117 tile pattern uses these instead of shield wall bends. |
| `city-streets.glb`, `city-lanes.glb`, `city-bridges.glb`, `city-hills.glb` | The streets, worn streets, bridges with their ramps, and grass banks, see [City parts](#city-parts). `source/city_*_parts.py` makes them |
| `curtain.glb` | The city wall's transparent air seal. `straight` and `bend` share the filament texture. Their origins sit on the cap, 14 units above the tile base. Rebuild `models.dat` with `tools/bake_live3d.py` after editing this file. |
| `../fields.js` | Shields and cloaks, for this page, City, Battlescape and their ray tracers |
| `old.js`, `old-craft.js` | The models the viewers drew before this library, shown beside the new ones and nowhere else |
| `compare.py`, `capture.mjs` | Private comparison with the original sprites |
| `vendor/` | three.js r170 loaders; `GLTFLoader.js` imports its helper from this folder. `meshopt_decoder.js` is meshoptimizer 1.3.0 |

## Preview a dance

In Models, choose **Dance** under View. **Isolate** hides the comparisons.
Clear **Play** to freeze a frame, or choose **Off** to return to the previous
pose. **View in scenery** opens the equipped model on a Battlescape floor.
Rigid objects and the city-sized Overspawn are displayed as miniatures there.
For a group, pick **People**, **Aliens** or **Everyone** in the Battlescape line-up.
Try **Everyone → Break crew** for synchronized robot hits, low kickouts and a
double spin. **Power moves** strings together windmills, a headspin and a
one-handed freeze. Anchored creatures pulse and wave on the same beats.
**Aliens → Victory finale** mirrors the two sides of the line-up,
then holds the whole group in a victory pose for two seconds before looping.
**Everyone → Humans vs aliens** gives humans (including civilians) six seconds
of Break crew, then aliens answer with six seconds of Power moves. The other
team cheers. Both teams finish together for four seconds. Use
`LIVE3D_DANCE=battle` with the preview pack below for the same turns in place.
A crowded floor can leave some units out.

The Live3D battle renderer can preview the same loops on stationary, standing
units at ease. Build a separate preview mod's pack from the repository root:

```sh
uv run tools/bake_battle_models.py --dances MOD_FOLDER/battle/models.dat
```

Launch the game with that Live3D mod and set `LIVE3D_DANCE=finale` for the
six-second alien group routine. Rebuild older preview packs to include the
alien roster. Aliens stay in their battle positions and join on the current
beat when they come to rest. Humans keep their normal poses.

For everyone including civilians, set `LIVE3D_DANCE` to `power`, `breakbeat`, `swing`, `shuffle`, `robot`,
`victory` or `salute` in the game's environment. Relaunch with a
different value to switch, or unset it for normal poses. This uses the battle
clock, so pausing the battle pauses playback. Classic, city craft and loose
items do not use this preview.

To rebuild the separate animation GLBs, run
`blender -b -t 2 --python-exit-code 1 -P dances.py` followed by
`node ground-dances.mjs` in this directory. The second pass fits the power
moves to the floor using the rendered skins. Shared rigs use a representative
body, so hats, weapons and armour can extend through the floor.

## Build and check

Blender 5.3.0 is required. A build is repeatable on the same machine and
Blender version; `extras.openapoc.digest` ties each GLB to its source.

```sh
cd tools/city-explorer/models
blender --background --factory-startup --python-exit-code 1 --python source/build.py -- megapol
node validate.mjs
node --test validate.test.mjs
python3 shots.py
uv run tiers.py
python3 checklist.py ../../../data/mods/base/base_gamestate
node versions.mjs
```

`shots.py` needs Pillow and Chrome, and redraws only the models that changed.
`python3 shots.py --level 2 OUTPUT megapol` draws a model at one level of detail
instead, to compare the levels.

`python3 zoom_audit.py OUTPUT gym-rings desk-fan` compares the last two levels
at the scale where the viewer switches while zooming out. It saves transparent
before/after PNGs for eight directions and ranks changes in `OUTPUT/zoom-out.csv`.
Use Node 22.12+ and the same dependencies as `shots.py`. See the
[112-model sample](../../../docs/glb-audit/zoom-out.md) for how to interpret the numbers.

`tiers.py` makes the levels of detail of new and changed models, which takes a
few seconds for a pod and up to two minutes for a person. After a change to the
script itself it makes all of them again, in about 20 minutes on eight cores.
`uv run tiers.py --check` makes them in memory and compares. `validate.mjs`, and
so CI, fails if a model has no levels, stale ones or an unlisted lack of them.
`versions.mjs` needs the whole Git history and a commit with the new model.

Without a name after `--`, every model is built. To preview, run this from the
repository root and open `http://localhost:8000/models/`:

```sh
python3 -m http.server --directory tools/city-explorer
```

## In the viewers

`../pages.mjs` puts this page and the models into the public site. The city
viewer flies the new craft, and the ground viewer fields the new people and
weapons. Each has a button that brings back the old ones. Only models with a
finished surface appear there; a `blockout` keeps its old stand-in.

A person's left hand follows the clip, which fits the M4000. `steady()` in
`stage.js` moves it to the `support` point of whatever weapon is held. It then
lifts the left elbow if the Disruptor's fin or the rim of Marsec's upper arm
would go into the floor.
The checklist marks weapons that take both hands with `hands: 2`; for the
others the ground viewer plays the `_one_handed` clips.

## Every version, side by side

The page opens with the sprite, the UFOpaedia picture and the 3D model at one
scale and from one angle. **Display** adds two older versions for reference, with
the same equipment and animation where they have them:

- **3D model:** the file in `glb/`, which every viewer draws.
- **First draft:** the first remaster with a finished surface, taken from Git
  history by `../pages.mjs`. When it looks the same as the 3D model, the page
  says so instead of drawing it twice. A plain file server has no history, so
  this view needs a build.
- **Old model:** what the viewers drew before this library. `legacy-weapons.glb`
  freezes the 11 distinct Ground weapons from `bcc1ed05b` (`ground/arms.js`,
  transformed by `old.js`'s `weapon`, exported with three.js r170). Groups use
  the Equip Unit icon IDs. This comparison must not track changes to the live
  weapons or replace the current models in `glb/`.
  `legacy-craft.glb` freezes the four hulls that `craft.js` drew then, and
  `old-craft.js` keeps their paint.
- **Sprite** and **UFOpaedia:** the original art. Where the two differ, the
  UFOpaedia picture decides how a model should look. People's sprites are drawn
  1.39 times larger than the models, so they are shown at 72%; a tick shows them
  at their own size.

**Props** lists the props of the ground maps by family, from
`../ground/props/enhanced/index.js`. They have no entry in the checklist, and
their sprites and older shapes are not on this page.

A view without anything to show says why. The site build takes the original art
and the old vehicle hulls from the `viewer-originals-v1` release. For a build
without it, `sprites.py` makes one file of the art from your own disc: save it as
`sprites.json` beside the page, or open it in the **Sprite** view, which keeps it
in that browser. Never commit it.

The old models come from:

| 3D model | Old model from |
| --- | --- |
| People and aliens | Characters viewer |
| Craft | Vehicles viewer; the Scout, Valkyrie, Hawk and Hoverbike also from the city view |
| Vehicle equipment | Vehicles viewer |
| Eleven hand weapons | Ground viewer |

Old characters and vehicles need built art, which stays out of Git. Follow
[Vehicles](../README.md#vehicles) to build them.

Take what is better from the old model, and let the original art decide between
them. `compare.py --old` scores the old model against the same sprites. Copy
shapes and proportions, not its textures: they are painted over original art.

`compare.py` needs numpy, Pillow and a private reference folder; its header
explains the inputs. Its sheets contain original art. Keep them out of Git,
pull requests and Pages.

## Format

- **File:** binary glTF 2.0 with embedded JPEG textures. No Draco, meshopt or
  KTX2, so a small C++ loader is enough. The only extension allowed is
  `KHR_materials_emissive_strength`.
- **Axes:** +Z forward, +X the subject's left, +Y up. The origin is on the
  ground between the feet, at the middle of a craft, at the grip of a weapon
  and at the mount of vehicle equipment.
- **Units:** models have natural proportions. One Ground tile is 24 units wide
  and one level is 32.66 high. The Ground grid is 24 x 24 x 20, so a loader
  multiplies height by sqrt(3/8). One city tile is 32 units wide.
- **Ground loader:** `(x, y, z) = (z, -x, y * sqrt(3/8))`. This mirrors the
  model, so the loader must also reverse the triangle winding.
- **City loader:** `craft.js` uses `(x, z, y)`, which is also a mirror; the
  city view multiplies height by `sqrt(3/2)`. Reverse the winding here too.
- **Materials:** named `<model>.<slot>`, or `<model>.<detail>.<slot>` when a
  model needs two of one slot (`valkyrie-interceptor.wing.paint`). A damaged
  variant keeps the names of its base. All are single sided. Every slot has base
  colour, normal, and one texture for occlusion (red), roughness (green) and
  metal (blue). `glow` only emits and has no texture.
  `<model>.window.glow` is a lit window: its strength is for full night, and
  `windowLight()` in `stage.js` turns it down to a twentieth by day. `glass` is the only
  blended slot. `clay` marks a blockout.
- **Skeleton:** all people share the `humanoid` rig, with identical bones and
  rest pose. Their clips are in one file without geometry,
  `humanoid-clips.glb`, and turn bones by name; only `root` and `hips` may
  also move. `spec.json` lists the clips, and the bones above the hips: to aim
  or fire on the move, play a moving clip for the legs and another clip for
  those bones. A skirt may add up to 40 `skirt_*` bones below `hips`. Its
  motion is worked out by `source/skirt_parts.py` and stored in the model's own
  file, as clips named like the shared ones that turn only those bones; a
  loader must play both together. A body built unlike a human's, such as the
  Skeletoid with its snout or Police with their knee pads, may replace the turns
  of the shared bones that its `turns` lists, so that it does not lie in the
  floor (`source/floor_parts.py`).
  Those tracks play instead of the shared ones. `validate.test.mjs` keeps
  kneeling knees and prone elbows within half a unit of the floor and lists the
  models that may go deeper. Creatures have their own rig and clips in their own file, whose
  clips may also move and scale bones; a loader must apply all three.
- **Levels of detail:** the GLB holds them all. The scene is the full model, which
  is the closest level. `tiers.py` adds up to three simpler ones with the extension
  `MSFT_lod`: extra nodes outside the scene whose meshes use the vertices, materials
  and textures of the full model and bring only their own triangles. So paint,
  normals, skin weights, clips and sockets are the same at every level, and a loader
  that ignores the extension draws the full model. `levels.py` describes the format.
  Slots and moving parts stay on the full model's nodes. The error of a level is the
  largest distance to the full model in model units, at rest and in the poses that
  bend the limbs most. A thin plate, key or label is hardly nearer than what lies
  under it, so a piece that would still cover more than about a pixel stays whole.
  A viewer draws the simplest level whose error stays below 0.75 device pixels
  (`tiers.js`); a simpler one must stay 15% below that to take
  over, so a view at the limit does not flicker. Corners where two parts of a suit
  meet never move, so parts of any two suits meet at any two levels. A model that
  keeps more than 80% of its triangles in every trial of `tiers.py` stays at full
  detail and is listed with the reason under `fullOnly` in `spec.json`.
- **Attachment points:** empty nodes. `grip_r`, `grip_l`, `back` and
  `overhead` on agents; `grip`, `support` and `muzzle` on weapons;
  `slot_00` and up on craft, numbered as in the original equipment layout;
  `mount` on vehicle equipment. A child is placed so its `grip` or `mount`
  meets the parent's socket.
- **Blood:** models leave it out. The sprites of a falling and dead Queenspawn
  include a purple pool on the floor, which a viewer has to draw itself.
- **Damage:** a second file named `<model>.damaged` with the same sockets.
- **Turning parts:** the Ground viewer turns a prop's node called `spin` about its
  origin and the way it faces. A prop has at most one, such as the blades of a desk
  fan, and native battles turn it too. Of a prop drawn tile by tile, the part that turns
  stays whole on the tile that holds its origin. `rate` of its kind is its turns a second.
- **Names:** no spaces, `.`, `[`, `]`, `:` or `/` in node names; three.js
  changes them.
- **Closed parts:** faces point outwards. The validator checks every closed
  part, but it cannot judge an open sheet, so close any part that can be seen
  from both sides. Do not put a separate hollow inside a closed part.

The scene's `extras.openapoc` describes the file:

| Key | Meaning |
| --- | --- |
| `format`, `id`, `kind`, `space` | Format version, file name, type from `spec.json` (`clips` for a file of shared animations), `ground` or `city` |
| `status` | `blockout`, `pilot` or `finished` |
| `covers` | Game entries this model serves |
| `rig` | `humanoid` for people (required), `own` for creatures |
| `slots` | Craft mounts and the kind of equipment each takes |
| `hidden` | Mounts inside a closed hull, such as an engine under a hood. They keep their point and their item, but a viewer does not draw the item |
| `fits`, `cells` | Vehicle equipment: `weapon`, `engine` or `general`, and its size on the equipment screen |
| `variantOf` | The base of a `.damaged` file |
| `inferred` | Surfaces the original art never shows |
| `turns` | Shared bones whose turns the model replaces in some clips |
| `body`, `wears` | A suit in `humans/glb` cut to one body: that body, whose `<body>.clips` it plays, and the suit in `glb` that it was cut from and whose pictures it borrows |
| `art` | The original look to compare with, when one game entry has several (`gang2`) |
| `facing` | Degrees a saucer is turned in its city sprite; 31 when absent |
| `sources`, `digest`, `blender` | What the file was built from; a changed source makes it stale |

## City parts

The game and the web City read every `city-*.glb` in this folder, and place their nodes by the original map. No list names
the files. A node's name may occur in one file only. Edit them
in Blender, except the slums, the offices, the landmarks, the Space Port, the derelict parts and the catwalks. For those, edit
`source/city_slums_parts.py`, `city_offices_parts.py`, `city_landmarks_parts.py`, `city_port_parts.py`, `city_derelict_parts.py`
or `city_catwalks_parts.py`, and run it from `tools/city-explorer/models` with Blender 5.3.0, for example:

```sh
blender -b -t 2 --factory-startup --python-exit-code 1 -P source/city_slums_parts.py
node --test ../cityparts.test.mjs
```

These files have no pictures, levels or `extras`. The library's `validate.mjs` skips
them. Run `ctest --test-dir build -R '^test_city_(explorer|parts)$' --output-on-failure`
from the repository root after building `test_city_explorer` with Node available.
The cross-check feeds web vertices to the native reader without any original art.

- A node named `tile-951` stands wherever the map has part 951, in the game and on the web, with no change to the code. It goes before
  every other rule for that part, and the ground below it is drawn. Its picture `tile` is optional. Parts below 134 that are walls, roads,
  tubes or plants keep their own rules.
- One node is one shape, and the code finds it by its name. Nodes stand apart only
  so that Blender shows them all. Apply every rotation and scale. The node's own
  origin is the middle of its tile, at the bottom of its level.
- Y is up and all axes are equal, as in the library. A tile is 32 wide and a level
  16 / √1.5, about 13.06, high.
- The material `ink-26` is colour 26 of the game's palette. The paint is laid on
  from the player's own data, so the colour in the file is only a preview.
- Any other material names a picture that the code lays on from the player's own data, because the
  original art stays out of Git. `tile` is the original picture of the part itself, 65 by 49 texels.
  `plants` holds the park floors and the crowns of the trees, see `vegetation.js`.
  `TEXCOORD_0` is the place in the picture, with 256 texels to 1. To see it in Blender, put the
  picture in the top left corner of an image of 256 by 256.
- The numbers in `port-wall-484`, `port-dish-497` and `grove-98` are the original map part each one stands for.
- `COLOR_0` is the fixed light of a face, in grey. Its first corner counts. A face that is
  brighter than white has an alpha below 1: its light is the grey divided by the alpha.
- `city-tubes.glb` is a kit, and the code puts one shape together for each tile. `tube-ns`, `tube-ew`
  and the upright `tube-lift` stand alone. `tube-junction` gets a `tube-arm` on each side that has
  a neighbour, a `tube-sill` on the others, and the `tube-cap` where no tube goes up. The `tower`
  gets a `tower-dock` for each tube, moved up 16 for each level. Its picture `tower` is the
  original parts 90, 89 and 88 on top of each other, 65 by 81 texels. `n`, `e`, `s` and `w` differ
  only in light and paint. A test compares the 28 corners where the parts meet.
- `wall-vent` is added to `wall-straight-outer-top`, which must stay first: `pages.mjs` finds the
  vents by the faces of the wall's cap. Its pictures `ventsouth` and `ventnorth` are the original parts
  132, 126, 122 and 133, 127, 123 on top of each other.
- `port-terminal` covers all 8 by 2 tiles of the terminal. Its pictures `crown`, `doors` and `letters`
  are read from the front of the sprites by `starport()` and have 160 by 42, 160 by 50 and 42 by 14 texels. A
  `port-tower` stands at each end, or a `port-tower-low` without glass where the map has two levels less.
  `port-shaft-sides` belongs around `port-shaft`.
- `port-wing-498` and `port-wing-509` reach 3.4 into the next tile, because the tower is narrower than its tile.
- `shaft-177` also needs the picture `ground`, the original part 171. Its lip is a piece of that waste ground.
- `scaffold-211` has braces that end 2.4 above its storey, as in the sprite. Its posts go on in the storey above.
- `catwalk-209` runs along X and `catwalk-210` along Y. Their floor and parapets take their paint only from places
  where the sprite shows them. Outside its outline the picture is empty, which comes out black.
- `tube-post-plain`, `-stacked`, `-extended` and `-gap` are the posts under the tubes, for what stands above and below them. `tube-post-foot` reaches down to a support that ends short of the post.
- `grove-98` has the trees that fit into one storey. `grove-98-tall` adds those that reach into the
  storey above, and `grove-98-low` has their low form, for a grove with something above it. Parks
  are the same. All of it still belongs to the one tile.
- `lamp-even` and `lamp-odd` are the lamps of streets with an even and an odd part number. The lights
  find a lamp by its 11 faces, its foot at 2 and its top at 15.6, and shine from its tenth
  face, the top of the head. Keep the order of the materials.
- A node named `scenery-14` is the whole of original map part 14, with its turn. The
  roads and hills need theirs. Any other part that no code builds takes its node when
  there is one, and is drawn from its voxels when there is not.
- A material that is not an ink names a picture, such as `straight` or `grass`. Its UVs
  count that picture's own units, and the readers lay it on from the player's own data.
  `tile` is the part's own sprite.
- `compare_parts.py` shows a part beside its sprite and measures how far it leaves its
  voxels, which still decide what clicks, shots and craft hit.
- `ground-cover` lies over the ground under buildings on pillars, and under the fins of the Space Port. Its picture `ground` is the top of the part below.
- `ground-5` is part 5 of the ground: a solid block with four sides and a top, but no
  underside. The city draws only what the neighbours of a part leave open of each face.
  Craft, clicks and shots still meet the original voxels, so keep the block their size.
- The ground's materials name pictures instead of inks. `tile` is the part's own sprite,
  `waste` the plain colour of the scrub, and `rear` the paint of a side that the sprite
  never shows. The city takes that from the opposite side of the building or part.
  `TEXCOORD_0` times 256 is the place in the 65 x 49 sprite.
- Two triangles that follow each other and share the first and last corner of the
  first one are one quad. Indices and `COLOR_0` have 16 bits, and nothing is
  interleaved, as Blender exports them. Choose **Active Vertex Color** in the exporter. A
  bent quad comes back from Blender as two triangles, which draws the same.
- An end stops 0.05 inside the outline, because a shared edge shows from outside as
  a dark line. A rim behind the sides closes that gap, and the foot of each end
  reaches 0.1 into the storey below.

### Paint and placement

Use `ink-0` through `ink-255` or a picture name made of lowercase letters.
Both readers reject images and textures in a City GLB. For a picture, supply
one float32 pair per vertex in `TEXCOORD_0`. Measure right and down from the
top left. For example, texel (32, 16) is stored as (0.125, 0.0625).

The caller of `authored()` supplies a function for each picture name. It takes
local texels and returns atlas coordinates. For `tile`, the caller selects the
sprite from the matched map cell. The material name carries no tile number.

The slums, offices and landmarks live in `slums.js`, `offices.js` and
`citylandmarks.js`, paired with `cityslums.cpp`, `cityoffices.cpp` and
`citylandmarks.cpp`. Leave matching, cell ownership and placement order in the
shared passes. A GLB node supplies geometry inside the existing placement.
`fortress-197` through `fortress-200`, `fortress-203`, `fortress-204` and
`fortress-208` each occupy one tile and sample their own tile number.

`source/city_parts.py` writes quads as `a b c, a c d` in face order, including
across material changes. Preserve that order. Gallery lighting recognizes six
profile quads per strip followed by two ends. Regrouping materials or changing
the diagonal can break the panes even when the outline looks right.

`cmake/CityModels.cmake` writes the files into the game at build time and needs only
CMake. The build stops when a file is missing or has something it cannot draw.
`cityparts.js` reads the same files for the page that
[bakes the public scenes](../README.md#rebuild-geometry-privately), so bake those
again after a change. A new file goes into `CITY_MODELS` in both
`game/ui/CMakeLists.txt` and `assemble.py`. Allow its exact filename in
`tools/city-explorer/.gitignore` too.

## Reuse before modelling

The original artists built many items from the same parts. Follow them:

- **People** are a base body in five parts: `body`, `legs`, `helmet`,
  `left_arm`, `right_arm`. The sprites are split the same way. Any part of one
  suit fits any other suit, and each undersuit runs past its seam.
- **Engines** are a turbine and a slim booster in different numbers. Weapons
  Control is one box used once, twice or three times. The checklist lists the
  other families, grouped by the original equipment pictures.
- **Repeated modules** use `place()` from `kit.py`: the GLB stores one mesh and
  several nodes. Position every copy before baking, so shading sees it.
- **Symmetry:** build the left side, then mirror it with `Suit.on("r")` or a
  loop over `s in (-1, 1)`. A node may not be mirrored; mirror the geometry.

## Scale of units and craft

The game's own numbers set the scale. `TACP.EXE` gives a standing person 32 of
40 steps per level, which is 16 of 20 voxels, and a 26.1-unit agent stands 16
voxels tall. OpenApoc's extractor adds 4 steps so that shots do not pass through
units in front. Use its 18 voxels for hit tests only: a model that tall does not
fit under the 19-voxel openings. The original draws its unit sprites about 1.39
times larger still.

City craft match their sprites at sqrt(2) pixels per unit. The game's hit boxes
for vehicles are coarse: a few shared outlines and a height that is often lower
than the sprite. Hit tests must use the game data, not the mesh.
