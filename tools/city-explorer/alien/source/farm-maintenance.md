# Alien Farm and Maintenance Factory: work in progress

`farm-maintenance.py` builds `../models/farm-maintenance.glb` in Blender 5.3. `farm-maintenance.json` holds the outline of the first models, measured from `organisms.glb`; the script keeps every surface inside it.

```sh
blender --background --factory-startup --python-exit-code 1 --python alien/source/farm-maintenance.py
```

## What works

- Both models build and bake. They use 18,240 and 21,300 triangles, one 1024×1024 texture and a 2.1 MB GLB.
- Baked in place of the old two, they add 200 rows to the paint sheet and 0.37 MB to `city-alien.bin`.
- The farm stays within 0.07 units of the old outline. The factory leaves it by at most 0.40 units, at one artery.
- An earlier, slimmer draft newly blocked at most 1 of 3,000 random flight legs in each finished test. It newly passed about 25 of 3,000 at the farm and up to 146 of 3,000 at the factory. The current shape sits closer to the old outline and has not finished this test.

## What is left

1. Finish the flight test on the current shape, and bring the factory closer to the old outline if too many legs newly pass.
2. Bring the artery at about (33, -24), height 69, inside the old outline.
3. Look at both models in the real viewer: clear, Enhanced, and with the normal fog and light. So far they have only been drawn by a test script.
4. Fly past one of them, then make the comparison sheets for the lead.

To test, remove the nodes `farm` and `maintenance` from `organisms.glb` in your own checkout, because the loader rejects duplicate names. Do not commit that change.
