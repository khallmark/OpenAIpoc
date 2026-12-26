# Crystal clusters: work in progress

`crystals.py` builds all 40 `crystal/*` models into `../models/crystals.glb`. Run it from `tools/city-explorer`:

    blender --background --factory-startup --python-exit-code 1 --python alien/source/crystals.py

## What works

- The export has all 40 models and bakes. A full tile has 45 crystals and an edge tile has 29; the first version had 23 and 15.
- The big crystals stand where they did, and each keeps one corner at its old point. Extra crystals fill the gaps between them.
- The bake uses 993 paint rows, 64 more than before (limit 150). `city-alien.bin` grows by about 0.3 MB (limit 1 MB).
- Flight near the crystals, tested with the web viewer's own hull check on 300,000 random legs: 1 is newly blocked (hull 5, tile 626 at 47,11) and 1 newly passes (hull 17, tile 584 at 35,92). Both are grazes. The largest hull that fits changed by less than 0.006 units.
- Mean brightness from the front, unlit (original, first version, this one): violet 135, 128, 133; teal 180, 151, 154; green 176, 154, 168.

## What is left

- Nobody has looked at a picture of this shape and paint yet. Uploads were refused.
- Still to do: Enhanced look, normal fog and light, a flight past one cluster, and the two comparison sheets.

## Next step

Look at violet, teal and green beside the original, from the front and from behind, and correct what looks wrong.
