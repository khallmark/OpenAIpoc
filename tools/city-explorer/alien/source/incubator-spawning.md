# Incubator and Spawning Chamber: work in progress

`blender -b --factory-startup -P incubator-spawning.py` writes
`../models/incubator-spawning.glb` with the nodes `incubator` and `spawning`.
`models.mjs` rejects duplicate names, so `alien/bake.mjs` fails on this branch
until both nodes are removed from `../models/organisms.glb`. The lead does that.

## What works

- Both buildings are complete: 17,760 and 20,308 triangles, one 1024 x 1024
  RGB sheet, one `flesh` material, about 1.05 MB.
- Baked in place of the old two, the scene has 1,057 paint rows (929 before) and
  grows by about 0.27 MB. The limits are 260 rows and 1 MB.
- The Incubator's crown still leans over a spreading foot.
- 6,000 random flight legs per hull size of 4, 8 and 12 units block nothing that
  was open. About 2 to 3% of all legs newly pass, because the relief cuts
  inward by about one unit on average.

- Above height 33 the Spawning Chamber follows the original's plain bell, up to
  4 units wider than the old pinch at height 40. No other part leaves the old
  outline by more than about 0.2.
- The version before this bell and stronger color was checked in the viewer:
  unlit from both sides, in normal fog and light, and in Enhanced.

## What is left

- Look at this revision in the viewer the same way.
- Test flight past the wider bell in the whole scene, with the tubes nearby.
- Make the comparison sheets and send the handover to the lead.

## Next step

Remove the two nodes from a copy of `organisms.glb`, bake, and compare the
viewer's picture with the original.
