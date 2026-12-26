# Organic Factory: state of the work

Finished and ready for a second orb to check. `organic.py` builds
`../models/organic.glb`: 34,900 triangles, 1.37 MB, one 1024 x 1024 texture.
All paint is computed; no original art enters the file.

- Baked alone, the scene takes 1,185 rows of paint (929 before, 873 without the
  old model), and `city-alien.bin` grows by 0.56 MB.
- The tent follows the sprite, not the first model. It is wider than the first
  model below a height of 40 and narrower above. Its crown is open on
  a floor at height 52, under the bulbs.
- The tent swells round both tube ends, which stop at x = -32.4 and 32.4. If the
  tubes move, change `TUBE`.
- Eleven eggs stay within 0.06 units of the old outline. Egg 2 is narrower
  (radius 9.0, was 10.5), and eggs 4 and 12 are taller (34.0, was 26.1; 31.0,
  was 25.7), because the sprite shows them so.
- The ring keeps the old 14 eggs. The sprite shows ten, some up to 16 units away
  from ours on the picture.
- The scene reserves a quad's paint with a border of 2 texels, in heights of 8,
  16, 32 and so on. Quads 4 texels high therefore cost least.

To rebuild: remove the node `organic` from `../models/organisms.glb`, which the
loader needs because it rejects duplicate names, then run
`blender --background --factory-startup --python-exit-code 1 --python alien/source/organic.py`
and `node alien/bake.mjs build/alien/map.bin /tmp/scenes`.
