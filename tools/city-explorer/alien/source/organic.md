# Organic Factory: state of the work

Draft. `organic.py` builds `../models/organic.glb` (28,048 triangles, one
1024 x 1024 texture, all paint computed, no original art).

Works: the model loads and bakes with 1,129 rows of paint in all (929 before,
873 without the old model) and stays within 0.14 units of the old outline.
Flight legs round the site: none newly blocked, a few newly open along the
upper body, where the new surface lies up to about 1 unit further in.

Left: judge the shape and paint in the viewer against the original from front
and back, tune them, recheck flight, and make the comparison sheets.

Next step: remove the node `organic` from `../models/organisms.glb` (the loader
rejects duplicate names; that change is not in this commit), run
`blender --background --factory-startup --python-exit-code 1 --python alien/source/organic.py`
and `node alien/bake.mjs build/alien/map.bin /tmp/scenes`, and look at
`?map=alien` round tile 45, 25.
