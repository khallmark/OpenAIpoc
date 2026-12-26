# Crystal clusters

`crystals.py` builds all 40 `crystal/*` models into `../models/crystals.glb`. Run it from `tools/city-explorer`:

    blender --background --factory-startup --python-exit-code 1 --python alien/source/crystals.py

**State: finished and ready for an independent check.** `crystals.glb` replaces the older pack of the same name, so no node has to be removed first.

## Shape and limits

- A full tile has 45 crystals and 1,035 triangles, an edge tile 29 and 667. The first version had 23 and 345, and 15 and 225.
- The big crystals stand where they did, and each keeps one corner at its old point. The `FILL` crystals close the gaps between them.
- The bake adds 64 paint rows (929 to 993) and 0.29 MB to `city-alien.bin`.
- Height is unchanged. The widest cluster reaches 2.9 map units further from its centre (a tile is 32).

## Flight

Compared with the first version, in both directions, with the web viewer's hull check on 40,000 random paths near the crystals for each hull size: one path closes for hull 5 (tile 626 at 47,11), none for hulls 17 and 21. It is a graze: the largest hull that fits went from 5.0000 to 4.9984. Check flight again after moving any crystal.

## Color

Mean brightness from the front, unlit (original, first version, this one): violet 135, 128, 137; teal 179, 159, 177; green 176, 154, 176.

## What is inferred

The original shows the clusters from one side only. The other sides are inferred.
