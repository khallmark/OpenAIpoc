# Flora: state of the work

Rebuilds the 29 `flora/*` models (tiles 573 to 579) of the Alien Dimension.

```sh
cd tools/city-explorer
blender -b --factory-startup -P alien/source/flora.py   # writes alien/models/flora-plants.glb
```

The pack is called `flora-plants.glb` because the old `flora.glb` also holds the 24 `moss/*` models. Remove only the `flora/*` nodes from the old pack before baking, or the loader reports duplicate names.

## What works

- Four mats share their outer 5 texels, so any two tiles join without a seam.
- Plants stand where the original picture shows them: 10, 6, 5, 3 and 3 on tiles 575 to 579. The old models had 1, 5, 4, 4 and 4, in other places.
- Heads are balls of tentacles around a yellow button, as in the picture, not smooth caps.
- 26,844 triangles, at most 2.99 times the old count of a model. The bake grows by 96 paint rows and 0.43 MB.

## What is left

- Look at the refitted plants in the viewer, from the front and behind, with and without fog.
- Measure flight again. The refit changes outlines: tile 578 grows from 16 to 23 units, 579 from 21 to 26, and 575 shrinks from 9 to 7. Check that no route under a tube closes.
- Make the comparison sheets and hand over to the lead.

## Next step

Bake, then compare flight legs through the old and new `city-alien.bin` with `flightSpace` from `physics.js`.
The version before the refit kept the old outline almost exactly. It is not in this branch.
