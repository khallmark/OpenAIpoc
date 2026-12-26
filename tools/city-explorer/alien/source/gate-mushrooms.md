# Dimension Gate Generator and giant mushrooms

`gate-mushrooms.py` builds `alien/models/gate-mushrooms.glb`: `gate`, `cap`, `stem/47/false`, `stem/48/false` and `stem/48/true`. Two builds give the same file.

## What works

- The gate has 22,916 triangles, the cap 992 and the stems 480 to 560. The GLB is 1.1 MB with one 1024×512 texture.
- The scene grows by 248 rows of shared paint and 0.44 MB.
- The new outline stays within 0.35 units of the old one, all of it at the gate's foot. The mushroom pieces now meet; the old cap floated 0.9 above its stem and 1.2 above the ground.
- 107,000 random flight legs round every gate and mushroom, for the three craft sizes: none newly blocked, about 1% newly free.

## What is left

- Look at the last pictures of the placed models, and record the flight past a gate.
- Send the lead the comparison sheets and the measurements.
- Kevin decides whether the caps should stand 8 map units higher, where the sprites draw them. That changes where craft can fly.

## To test

Remove `mushrooms.glb` and the `gate` node of `organisms.glb` in your own checkout first. The baker rejects two models with one name.
