# Control Chamber: status

`control.py` builds `alien/models/control.glb`. From `tools/city-explorer`:

    blender -b --python-exit-code 1 -P alien/source/control.py

## Works

- 36,304 triangles, a 1.9 MB GLB and one 1024 x 1024 texture painted by the script.
- Baked in place of the old `control`, the scene uses 1,081 paint rows (152 more than before) and grows by 0.56 MB.
- The shell sticks out of the old surface by at most 0.25 units, the limbs by at most 0.33. Relief is cut inward: an independent check measured the new surface a median of 0.85 units from the old one, and at most 5.50.
- The shell has no slits. Seen from above and from 16 tilted sides, no back face shows through it.
- Of 8,000 sampled flight legs, none is newly blocked and 92 newly pass, the same in both directions.
- In the viewer's Fly mode, a Hoverbike clears the shell and stops at its edge and at the body.

## Left

- An independent check, then the lead removes `control` from `organisms.glb`.

## For Kevin to decide

The UFOpaedia picture shows an open gap between shell and body, crossed by posts. The old model closed it. This one keeps it closed and paints the gap as a shallow relief.

## Next step

Before baking, remove the `control` node from `alien/models/organisms.glb`. The loader rejects two nodes with one name.
