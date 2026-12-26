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
  blocked. Legs that end low inside the old, wider bowl of that crater are.
- Checked in the web viewer with fog, with the Enhanced look and on the lava
  branch (#465).
- The pillars and lava craters also draw correctly in the native live 3D city.
  Fog hid the pit there.

The lead accepted both outline changes. Left: remove the old copies from
`stone.glb` when this group merges.

To test, remove the nodes `pillar/*`, `crater/*` and `pit` from `stone.glb` in
your own checkout first, because the loader rejects duplicate names. Then run the
script and `node alien/bake.mjs build/alien/map.bin /tmp/scenes`.
