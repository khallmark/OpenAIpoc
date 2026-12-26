# Incubator and Spawning Chamber

`blender -b --factory-startup -P incubator-spawning.py` writes
`../models/incubator-spawning.glb` with the nodes `incubator` and `spawning`.
`models.mjs` rejects duplicate names, so `alien/bake.mjs` fails on this branch
until both nodes are removed from `../models/organisms.glb`. The lead does that.

## What works

- Both buildings are complete: 17,760 and 20,308 triangles, one 1024 x 1024
  RGB sheet, one `flesh` material, about 1.05 MB.
- Baked in place of the old two, the scene has 1,057 paint rows (929 before) and
  grows by about 0.26 MB. The limits are 260 rows and 1 MB.
- The Incubator's crown still leans over a spreading foot, and the whole model
  stays inside the old surface.
- Above height 33 the Spawning Chamber follows the original's plain bell, up to
  about 3.3 units outside the old pinch near height 40. Elsewhere no part leaves
  the old surface by more than about 0.2.
- In a grid check of the whole scene at hulls 4, 8 and 12, the Spawning Chamber
  cuts no free cell off from open sky. The wider bell fills 32, 20 and 5 cells of
  open sky, and the slimmer parts free 118, 156 and 182. Of 2,800 straight test
  legs per hull, 9, 8 and 2 are newly blocked and 42, 51 and 35 newly pass.
- Seen in the viewer beside the original and the old model: unlit from the front
  and behind, in normal fog and light, and in Enhanced.

## What is left

- Fly a craft past both buildings in the live viewer; only its collision code
  has been run.
- An independent check, and the merge by the lead.
