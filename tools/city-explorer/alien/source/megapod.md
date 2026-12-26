# Megapod Chamber model

`megapod.py` builds `alien/models/megapod.glb` in Blender 5.3. From `tools/city-explorer`:

```sh
blender --background --factory-startup --python-exit-code 1 --python alien/source/megapod.py
```

**State: finished and ready for an independent check.**

## Before merging

`organisms.glb` still holds the old `megapod`, and the loader rejects two models with one name. Remove the old node, then bake.

## Limits

15,786 triangles and one 1024 by 1024 RGB texture. Baked alone, it adds 240 rows of paint and 0.54 MB to `city-alien.bin`.

## Outline

The body and thighs keep the old outline. The shins, ankles and toes follow the original picture, which shows them thinner. Compared with the old model, a few tight squeezes close in open air for the smallest craft (hull 5): paths it cleared by less than 0.3 units now fit a hull of 4.6 to 4.99. No tested path in open air closes for hulls of 17 and 21. Some legs near the shins, feet and flanks now open. A stray sliver under the old belly is gone.

## What is inferred

The original picture shows the body and three legs from one side. The fourth leg (behind, at x 5, y -62), the back, the underside, the veins on those sides and the second vein on each leg are inferred.
