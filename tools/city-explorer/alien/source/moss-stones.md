# Moss and loose stones

`moss-stones.py` builds the 16 `stone/*` and 24 `moss/*` models of `../models/moss-stones.glb`.

From `tools/city-explorer`:

```sh
uv run alien/extract.py /path/to/cd.iso
blender -b --factory-startup -P alien/source/moss-stones.py
```

**The bake stops until `stone/*` leaves `models/stone.glb` and `moss/*` leaves `models/flora.glb`**, because it rejects a name that exists twice. The lead makes that change.

What it builds:

- The large stones of tiles 31, 32 and 34 stand where the original shows them. `ORIGINAL` in the script holds their places in sprite pixels.
- The low stones of tile 33 and the small ones beside the large ones stay inside the outline of the first models, which `moss-stones.json` holds.
- Moss has the first models' tufts, repainted, with low cushions between them. The script keeps each cushion below the lowest place that a craft can touch.
- The foot of every stone lies in the rock at all 468 places. The scene grows by 32 rows of paint and 43 KB.

Flight was compared with the first models through the web viewer's own `flightSpace`, for hulls of radius 5, 17 and 21 round every placement:

- Moss: no difference in 1.2 million legs.
- Stones: of 1.6 million legs that start within 0.6 units of touching something, 10.0% are newly blocked and 5.4% newly pass, because the large stones moved.
- For a hull of radius 5, eight small pockets beside `stone/32/1`, `stone/32/2`, `stone/32/3` and `stone/34/1` are now sealed. The largest holds hull centers in a space of 1.88 x 2.88 x 3.12 units. A craft cannot enter a sealed pocket, so no route closes. A search in 0.5 unit steps found none for radius 17 or 21.

Clicks and weapon preview shots land on the cushions, the tallest of which is 2.07 units high. In sampled shots 8% moved, by up to 1.5 units from straight above, 3.6 at 30 degrees and 7.6 at 15 degrees.
