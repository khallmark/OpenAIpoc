# Dimension Gate Generator and giant mushrooms

`gate-mushrooms.py` builds `alien/models/gate-mushrooms.glb`: `gate`, `cap`, `stem/47/false`, `stem/48/false` and `stem/48/true`.

## What works

- The gate has 23,236 triangles, the cap 992 and the stems 480 to 560. The GLB is 1.15 MB with one 1024×512 texture. The scene grows by 248 rows of shared paint and 0.45 MB.
- The caps stand about 8 map units higher than the old models, where the sprites draw them, on a longer neck. The cap's top is at 20.6 instead of 14.2. The gaps between cap, stems and ground are at most 0.01.
- The gate keeps the old height. A low mossy web around its foot spreads up to 8.4 units past the old one, as in the sprite.
- The hide is the sprite's yellow-green. The UFOpaedia picture has the same hue with darker olive shadows.

## Where craft can fly

- Of 108,000 random flight legs round every gate and mushroom, for craft of radius 5, 17 and 21, 6,186 are newly blocked and 1,518 newly pass. All but one of the blocked legs are at the taller caps.
- Between tile centers, every place that craft can still use connects to the same places as before. Craft lose the spots that the taller caps fill. They also lose 12 places in sealed pockets inside the old gates, which nothing could reach.

## What is inferred

The backs, the undersides of the caps, the rear of the mossy web and the folds that the sprite hides. The native 3D game has not been run with these models.

## To test

Remove `mushrooms.glb` and the `gate` node of `organisms.glb` in your own checkout first. The baker rejects two models with one name.
