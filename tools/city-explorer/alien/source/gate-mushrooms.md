# Dimension Gate Generator and giant mushrooms

`gate-mushrooms.py` builds `alien/models/gate-mushrooms.glb`: `gate`, `cap`, `stem/47/false`, `stem/48/false` and `stem/48/true`. Two builds give the same file.

## What works

- The gate has 22,916 triangles, the cap 992 and the stems 480 to 560. The GLB is 1.1 MB with one 1024×512 texture.
- The scene grows by 248 rows of shared paint and 0.44 MB.
- The gate passes the old outline by 0.35 units at most, at its foot. The mushrooms stay inside the old outline to 0.05, except where the pieces now meet: the old cap floated 0.9 above its stem and 1.2 above the ground, and the new neck fills that gap. The foot of `stem/48/false` reaches 0.9 into the ground.
- 108,000 random flight legs round every gate and mushroom, for craft of radius 5, 17 and 21: none newly blocked, 1,028 (1.0%) newly passing. A craft one unit wider would still be stopped on 893 of those.
- The placed models were checked in the viewer from the front and behind, with and without fog, and beside the sprites.

## What is left

- Kevin decides whether the caps should stand 8 map units higher, where the sprites draw them. That changes where craft can fly.

## To test

Remove `mushrooms.glb` and the `gate` node of `organisms.glb` in your own checkout first. The baker rejects two models with one name.
