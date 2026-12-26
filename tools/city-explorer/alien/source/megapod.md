# Megapod Chamber model

`megapod.py` builds `alien/models/megapod.glb` in Blender 5.3. From `tools/city-explorer`:

```sh
blender --background --factory-startup --python-exit-code 1 --python alien/source/megapod.py
```

**State: work in progress.** The shape, skin, veins, slim ankles and claws are done, and the bake fits the group's limits.

## Before merging

`organisms.glb` still holds the old `megapod`, and the loader rejects two models with one name. Remove the old node, then bake.

## What is inferred

The original picture shows the body and three legs from one side. The fourth leg (behind, at x 5, y -62), the back, the underside and the veins on those sides are inferred.

## What is left

1. Fly past the model: no route that is open today may close. Compare legs with the old model in both directions.
2. Check it in the web viewer: plain, `look=enhanced`, and with the normal fog and light.
3. Make the comparison sheets and hand over to the lead.
