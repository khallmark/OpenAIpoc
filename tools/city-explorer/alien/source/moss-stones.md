# Moss and loose stones

`moss-stones.py` builds the 16 `stone/*` and 24 `moss/*` models of `../models/moss-stones.glb`.

From `tools/city-explorer`:

```sh
uv run alien/extract.py /path/to/cd.iso
blender -b --factory-startup -P alien/source/moss-stones.py
```

**The bake stops until `stone/*` leaves `models/stone.glb` and `moss/*` leaves `models/flora.glb`**, because it rejects a name that exists twice. The lead makes that change.

Works:

- Stones are basalt columns inside the outline of the first models, which `moss-stones.json` holds. The foot of each one lies in the rock at all 468 places.
- Moss has the first models' tufts, repainted, with low cushions between them. The script keeps each cushion below the lowest place that a craft can touch.
- The scene grows by 32 rows of paint and 48 KB.

Flight, compared with the first models through the web viewer's own `flightSpace`, for hulls of radius 5, 17 and 21 round every placement:

- Moss: no difference in 1.2 million legs.
- Stones: no leg newly blocked. Of 1.6 million legs, all starting within 0.6 units of touching something, 1.6% newly pass, because of the cracks and the broken crowns. A hull can stand at most 2.6 units lower than before.

Clicks and weapon preview shots land on the cushions, the tallest of which is 2.07 units high. In sampled shots 8% moved, by up to 1.5 units from straight above, 3.6 at 30 degrees and 7.6 at 15 degrees.

In progress: the lead asked for the large stones of tiles 31, 32 and 34 to stand where the original shows them. `ORIGINAL` in the script does that. **The numbers above for the stones are from c26d054b, before that change.** Next: compare the pictures, repeat the flight comparison, and check that no open place is cut off.
