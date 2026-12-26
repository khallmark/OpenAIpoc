# Pillars, craters and pit

`pillars-craters.py` builds `../models/pillars-craters.glb`: 17 pillars, 4 craters
and the pit. All paint is made in the script.

Works:

- The models bake and show in the viewer. They add 40 rows to the paint sheet
  and about 0.22 MB to `city-alien.bin`.
- Pillars keep their column plan, heights and tube passage. Lava craters keep
  their funnels and the `lava` material.
- Two outlines follow the original picture: the bare crater `crater/25/rock` is
  a cone with a small mouth, and the pit runs out to the tile's front edges.
- Legs flown past the bare crater and the pit from side to side are never newly
  blocked. Legs that end inside the old, wider crater bowl are.

Left:

- Look at the new cone, the pit and the softer pillar joints in the viewer.
- Check them with fog, with the Enhanced look and on the lava branch (#465).
- Make the two labeled sheets and hand over to the lead.

To test, remove the nodes `pillar/*`, `crater/*` and `pit` from `stone.glb` in
your own checkout first, because the loader rejects duplicate names. Then run the
script and `node alien/bake.mjs build/alien/map.bin /tmp/scenes`.
