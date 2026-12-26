# Control Chamber: status

`control.py` builds `alien/models/control.glb`. From `tools/city-explorer`:

    blender -b --python-exit-code 1 -P alien/source/control.py

## Works

- 36,192 triangles, a 1.9 MB GLB and one 1024 x 1024 texture painted by the script.
- Baked in place of the old `control`, the scene uses 1,081 paint rows (152 more than before) and grows by 0.61 MB.
- The shell stays within 0.25 units of the old surface on the outside, the limbs within 0.33.
- An earlier build blocked none of 8,000 sampled flight legs that were open before, and let 106 pass that were stopped.

## Left

- Repeat the flight-leg comparison on this build and fly past it in the viewer.
- Look again at Enhanced lighting, where an earlier build showed triangle facets.
- Make the comparison sheets.

## For Kevin to decide

The UFOpaedia picture shows an open gap between shell and body, crossed by posts. The old model closed it. This one keeps it closed and paints the gap as a shallow relief.

## Next step

Before baking, remove the `control` node from `alien/models/organisms.glb`. The loader rejects two nodes with one name.
