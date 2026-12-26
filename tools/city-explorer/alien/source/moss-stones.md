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

Flight, compared with the first models through the viewer's own `flightSpace`, for hulls of radius 5, 17 and 21 at every placement:

- Moss: no difference in 1.2 million legs.
- Stones: no leg newly blocked. Of 1.6 million legs within 0.6 units of touching, 1.6% newly pass, because of the cracks and the broken crowns.

Left: look at the final pictures, then fly past a stone in the viewer.
