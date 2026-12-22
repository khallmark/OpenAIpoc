# Human bodies

Ten adult bodies, five women and five men, each with a face, hair and an
opaque base layer. They are the start of the shared bodies that clothes,
uniforms and armour are fitted to. Nothing here changes the finished models in
`../glb`.

| File | Role |
| --- | --- |
| `people.py` | The people: build, face, skin, makeup, hair |
| `shape.py` | Shapes and poses the CC0 MakeHuman mesh |
| `paint.py` | Paints complexion, brows, lips and makeup |
| `relief.py` | Draws muscle, bone and tendon relief |
| `hair.py` | Grows hair and beards over the finished head |
| `make.py` | Blender meshes, materials, eyes, lashes, base layer |
| `studio.py` | Renders people for review |
| `fit.py` | Puts a body on the suits' 20 bones and measures it |
| `refit.py` | Cuts a finished suit to that body |
| `fitting.py` | Dresses people in suits, poses, renders and checks them |
| `moves.py` | Solves the shared poses again for one skeleton |
| `export.py` | Writes fitted suits and their clips as game models |
| `unsimplified.py` | Builds suits without simpler levels, to compare with |

Face paint, muscle relief, hairlines and hems are all drawn on the unshaped
mesh, so one drawing fits every build.

## Render

Needs Blender 5.3.0, and Python with NumPy and Pillow. The mesh, shape
targets and joint weights are CC0 data from
[mpfb2](https://github.com/makehumancommunity/mpfb2), read from a clone
outside this repository (built with commit `30c159e4`):

```sh
python people.py WORK
blender --background --factory-startup --python-exit-code 1 --python studio.py -- \
  MPFB2/src/mpfb/data WORK out.png view=face turn=-10 civilian-female
```

`view` is `face`, `bust`, `body` or `game`; `game` uses the original sprites'
angle and scale. Leave out the names to render everyone.

## Fit armour

`refit.py` reads where each point of a suit in `../glb` lies on the average
trooper (which way round, how far along, how high above the undersuit) and
puts it at the same place on another body. The suit files are only read. A new
undersuit is made from the body itself, in sections that meet on the same rings
of the shared mesh, so parts of different suits join on one person.

```sh
blender --background --factory-startup --python-exit-code 1 --python fitting.py -- \
  MPFB2/src/mpfb/data out.png work=WORK civilian-female-2:megapol \
  muscular-man:marsec/megapol/xcom-disruptor/megapol/megapol
```

The second person wears body, legs, helmet, left arm and right arm from
different suits. `clip=walk time=0.25` poses them, solved again for each
skeleton. `check=1` prints how much of the body shows from eight sides.

## Export

`export.py` writes a person's suits and clips into `glb/`, and thins the suits
with `level_parts.py`. It needs suits built by the same revision. The models
page shows them under "Wearer (experimental)"; nothing else loads them.

```sh
blender --background --factory-startup --python-exit-code 1 --python export.py -- \
  MPFB2/src/mpfb/data WORK heavy-man.megapol heavy-man.clips
```

Each file records a digest of the sources it was built from, and `validate.mjs`
fails once one of them has changed. CI runs it for every pull request that
touches `tools/city-explorer`, so a change to these files outside this folder
means exporting again in the same pull request:

| Changed | Out of date |
| --- | --- |
| `glb/megapol.glb`, `glb/marsec.glb` or `glb/xcom-disruptor.glb` | That suit on all ten bodies |
| `source/level_parts.py` | All 30 suits |
| `source/humanoid_clips.py` | All 10 clip files and the Disruptors |
| `source/floor_parts.py` | The Disruptors |
| `source/kit.py`, `bodysuit_parts.py`, `suit_parts.py` or `humanoid_parts.py` | All 40 files |

Leave out the names to export all 40. This needs Blender, the mpfb2 clone and
the `WORK` pictures from above, none of which are in this repository.

Play a person's own clips with that person's suits. The shared clips would
tilt the pelvis, since each body stands a little differently.

The Disruptor's long elbow fin would go through the floor when its wearer lies
down. `export.py` rests those elbows higher and stores the arm turns in the
suit's own file. They play only when the Disruptor is the suit that the other
parts are put on. The fin then stays within the floor limit with empty hands
and with the M4000. For most other weapons `steady()` in `stage.js` moves the
left hand afterwards, and the fin can go up to 1.1 units deep, as on the shared
Disruptor.

`unsimplified.py` builds the same suits without thinning them, both before and
after the fitting, so that a check can see what the simpler levels lose.

## Not done yet

- Review detail is far above the 20,000 triangles a person may have: hair
  alone takes 160,000 to 520,000. `count` and `width` in `people.py` reduce it.
- Skin and relief are Blender shaders and still need baking into textures.
- Women and men still share one set of poses, solved for each skeleton.
