# Food and Sleeping Chamber pods

`food-sleeping.py` builds `../models/food-sleeping.glb`, which replaces `food`, `sleeping/2`, `sleeping/3`, `sleeping/4` and `sleeping/7` of `organisms.glb`:

    blender -b --factory-startup -P alien/source/food-sleeping.py

## What works

- All five models build, bake and show in the viewer. They add 208 rows to the paint sheet and 0.73 MB to `city-alien.bin`.
- The four Sleeping pods are one husk cut one map level apart, as in the original map. The original stands only the tallest, `sleeping/7`, on legs.
- In the viewer's own flight test no sampled leg past a pod is newly blocked. Some that grazed the old surface now pass, because detail is cut into it.

## What is left

- Look at the last build in the viewer, in normal and enhanced light, and compare its hide color with the original.
- Hand over to the lead.

Until the lead removes the five old nodes from `organisms.glb`, the bake stops because their names exist twice.
