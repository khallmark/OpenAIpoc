# Food and Sleeping Chamber pods

`food-sleeping.py` builds `../models/food-sleeping.glb`, which replaces `food`, `sleeping/2`, `sleeping/3`, `sleeping/4` and `sleeping/7` of `organisms.glb`:

    blender -b --factory-startup -P alien/source/food-sleeping.py

## What works

- All five models build, bake and show in the viewer. They add 208 rows to the paint sheet and 0.73 MB to `city-alien.bin`.
- The four Sleeping pods are one husk cut one map level apart, as in the original map. The original stands only the tallest, `sleeping/7`, on legs.
- In the viewer's own flight test no leg past a pod is newly blocked.

## What is left

- Count again the flight legs that newly pass, after the narrower creases on the Food pod.
- Look at the last paint in the viewer, in normal and enhanced light.
- Fly past one pod, make the comparison sheets and hand over to the lead.

Until the lead removes the five old nodes from `organisms.glb`, the bake stops because their names exist twice.
