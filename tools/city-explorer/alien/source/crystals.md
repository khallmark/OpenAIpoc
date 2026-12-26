# Crystal clusters: work in progress

`crystals.py` builds all 40 `crystal/*` models into `../models/crystals.glb`. Run it from `tools/city-explorer`:

    blender --background --factory-startup --python-exit-code 1 --python alien/source/crystals.py

## What works

- The export has all 40 models and bakes. A full tile has 45 crystals and an edge tile has 29; the first version had 23 and 15.
- The big crystals stand where they did, and each keeps one corner at its old point. Extra crystals fill the gaps between them.
- The bake uses 993 paint rows, 64 more than before (limit 150). `city-alien.bin` grows by about 0.3 MB (limit 1 MB).
- The build before this one changed 1 of 180,000 random flight legs near the crystals: it was newly blocked. None newly passed.

## What is left

- This build moves the extra crystals further from open air to clear that leg, and has brighter paint. Its flight test and its brightness against the original are not checked yet.
- Nobody has looked at a picture of this shape and paint yet. Uploads were refused.
- Still to do: Enhanced look, normal fog and light, a flight past one cluster, and the two comparison sheets.

## Next step

Finish the flight test on this build, then compare violet, teal and green with the original from the front and from behind.
