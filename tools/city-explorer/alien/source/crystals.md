# Crystal clusters: work in progress

`crystals.py` builds all 40 `crystal/*` models into `../models/crystals.glb`. Run it from `tools/city-explorer`:

    blender --background --factory-startup --python-exit-code 1 --python alien/source/crystals.py

## What works

- The export has all 40 models and bakes. A full tile has 45 crystals and an edge tile has 29; the first version had 23 and 15.
- The big crystals stand where they did, and each keeps one corner at its old point. Extra crystals fill the gaps between them.
- The bake uses 993 paint rows, 64 more than before (limit 150). `city-alien.bin` grows by about 0.3 MB (limit 1 MB).
- Flight near the crystals, tested with the web viewer's own hull check on 300,000 random legs: 1 is newly blocked (hull 5, tile 626 at 47,11) and 1 newly passes (hull 17, tile 584 at 35,92). Both are grazes. The largest hull that fits changed by less than 0.006 units.
- Mean brightness from the front, unlit (original, first version, this one): violet 135, 128, 137; green 176, 154, 176. Teal was 179, 159, 181 one small paint step ago, and a little paler than the original.
- Height is unchanged. The widest cluster reaches 2.9 map units further out than before (a tile is 32).

## What is left

- The last picture check was one build ago: the gaps were filled and the shape read well from both sides. Look again at the final paint, above all teal.
- Capture before and after with the normal fog and light, Vanilla and Enhanced.

## Next step

Compare teal with the original sprite, then hand the private sheets to the lead.
