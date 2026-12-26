# Food and Sleeping Chamber pods

`food-sleeping.py` builds `../models/food-sleeping.glb`, which replaces `food`, `sleeping/2`, `sleeping/3`, `sleeping/4` and `sleeping/7` of `organisms.glb`:

    blender -b --factory-startup -P alien/source/food-sleeping.py

## What works

- All five models build, bake and show in the viewer. They add 208 rows to the paint sheet and 0.73 MB to `city-alien.bin`.
- The four Sleeping pods are one husk cut one map level apart, as in the original map. The original stands only the tallest, `sleeping/7`, on legs.
- The Food pod stands on one closed, flared foot, as in the original. The first model stood on nine separate roots; they are ridges on the foot now. The foot is 17.6 units in radius at the ground, 13.5 at height 4 and 9.7 at height 13.4. A scan of standing positions found no way in from outside for hulls of radius 5, 17 or 21.
- Craft can still fly every leg they could before, in 56,155 sampled legs of 3 units past all five pods with those three hulls.
- Some legs that the old pods stopped now pass, because detail is cut into the old surface. The deepest goes 1.5 units inside it, and 38 of 1,230 go deeper than 1.

## What is left

- The far sides are inferred. No original picture shows them.

Until the lead removes the five old nodes from `organisms.glb`, the bake stops because their names exist twice.
