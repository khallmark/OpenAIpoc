# Dimension Gate Generator and giant mushrooms

`gate-mushrooms.py` builds `alien/models/gate-mushrooms.glb`: `gate`, `cap`, `stem/47/false`, `stem/48/false` and `stem/48/true`.

## What works

- The gate has 23,584 triangles, the cap 992 and the stems 480 to 560. The GLB is 1.17 MB with one 1024×512 texture. The scene grows by 256 rows of shared paint and 0.46 MB.
- The caps stand about 8 map units higher than the old models, where the sprites draw them, on a longer neck. The cap's top is at 20.6 instead of 14.2. The gaps between cap, stems and ground are at most 0.01.
- The gate's fingers follow the sprite: a thin spire with a separate, stouter finger in front of it, and an open tube with a raw pink mouth behind. A floor 2.6 units down closes the tube. Its foot ends at least 0.5 units inside the head all round. The spire ends 2.6 units lower than the old one.
- A low mossy web around its foot spreads up to 8.4 units past the old one, as in the sprite.
- The hide is the sprite's yellow-green. The UFOpaedia picture has the same hue with darker olive shadows.

## Where craft can fly

- Round the gates, 45,000 random legs: 673 newly blocked and 873 newly passing, nearly all at the height of the fingers. Another 68 blocked legs lie in sealed pockets inside the old heads, which nothing could reach. For craft of radius 5, 17 and 21 the blocked legs are 163, 242 and 268, and the passing ones 259, 305 and 309.
- Of 6,888 straight flights right across the three gates, both ways, 148, 108 and 120 close and 102, 86 and 110 open for the three sizes.
- All three sizes still fit at the middle of every dimension portal and can reach it, but the spire and the tube now stand nearer the portals. Of 3,000 straight lines through the middle of a portal, from every side, 1,781 are clear for radius 5 (1,932 before), 633 for 17 (1,163 before) and 276 for 21 (843 before). Counting only the way in, 2,344, 1,594 and 1,254 are clear (2,421, 1,936 and 1,741 before).
- Round the mushrooms, 81,000 random legs: 6,185 newly blocked by the taller caps and 1,181 newly passing.
- No place is cut off for any of the three sizes, between tile centers or on a grid of 8 units round the gates. Craft lose only the spots that the caps and fingers now fill, and spots too close to them.

## What is inferred

How far the front finger, the spire and the tube stand from each other in depth: each was placed where its foot in the sprite meets the head. The backs, the undersides of the caps, the rear of the mossy web and the folds that the sprite hides. The native game's flight mode has not been tried with these models.

## To test

Remove `mushrooms.glb` and the `gate` node of `organisms.glb` in your own checkout first. The baker rejects two models with one name.
