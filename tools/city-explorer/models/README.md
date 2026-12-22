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
| `index.html` | Preview page |
| `compare.py`, `capture.mjs` | Private comparison with the original sprites |
| `vendor/` | three.js r170 loaders; `GLTFLoader.js` imports its helper from this folder |

## Build and check

Blender 5.3.0 is required. A build is repeatable on the same machine and
Blender version; `extras.openapoc.digest` ties each GLB to its source.

```sh
cd tools/city-explorer/models
blender --background --factory-startup --python-exit-code 1 --python source/build.py -- megapol
node validate.mjs
node --test validate.test.mjs
python3 checklist.py ../../../data/mods/base/base_gamestate
```

Without a name after `--`, every model is built. To preview, run this from the
repository root and open `http://localhost:8000/models/`:

```sh
python3 -m http.server --directory tools/city-explorer
```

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
- **Units:** models have natural proportions. One Ground tile is 21.33 units
  wide and one level is 29.03 high, so a standing agent fills the 18 of 20
  voxels that the original gives it. The Ground grid is 24 x 24 x 20, so a
  loader multiplies everything by 1.125, and height also by sqrt(3/8). One city tile is 32 units wide.
- **Ground loader:** `(x, y, z) = 1.125 * (z, -x, y * sqrt(3/8))`. This mirrors the
  model, so the loader must also reverse the triangle winding.
- **City loader:** `craft.js` uses `(x, z, y)`, which is also a mirror; the
  city view multiplies height by `sqrt(3/2)`. Reverse the winding here too.
- **Materials:** named `<model>.<slot>`, or `<model>.<detail>.<slot>` when a
  model needs two of one slot (`valkyrie-interceptor.wing.paint`). A damaged
  variant keeps the names of its base. All are single sided. Every slot has base
  colour, normal, and one texture for occlusion (red), roughness (green) and
  metal (blue). `glow` only emits and has no texture. `glass` is the only
  blended slot. `clay` marks a blockout.
- **Skeleton:** all people share the `humanoid` rig, with identical bones and
  rest pose. Their clips are in one file without geometry,
  `humanoid-clips.glb`, and turn bones by name; only `root` and `hips` may
  also move. `spec.json` lists the clips, and the bones above the hips: to aim
  or fire on the move, play a moving clip for the legs and another clip for
  those bones. Creatures have their own rig and clips in their own file, whose
  clips may also move and scale bones; a loader must apply all three.
- **Attachment points:** empty nodes. `grip_r`, `grip_l`, `back` and
  `overhead` on agents; `grip`, `support` and `muzzle` on weapons;
  `slot_00` and up on craft, numbered as in the original equipment layout;
  `mount` on vehicle equipment. A child is placed so its `grip` or `mount`
  meets the parent's socket.
- **Damage:** a second file named `<model>.damaged` with the same sockets.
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
| `art` | The original look to compare with, when one game entry has several (`gang2`) |
| `facing` | Degrees a saucer is turned in its city sprite; 31 when absent |
| `sources`, `digest`, `blender` | What the file was built from; a changed source makes it stale |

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

The game's own numbers set the scale. Its hit box for a standing person is 36
of 40 steps per level, which is 18 voxels, and shots leave at 32 steps, about
eye height. A 26.1-unit agent therefore stands 18 voxels tall after the 1.125
above. All units and hand weapons share that one factor, so they keep their
proportions to each other. The original draws its unit sprites about 1.24
times larger still.

City craft match their sprites at sqrt(2) pixels per unit. The game's hit boxes
for vehicles are coarse: a few shared outlines and a height that is often lower
than the sprite. Hit tests must use the game data, not the mesh.
