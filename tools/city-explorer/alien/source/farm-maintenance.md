# Alien Farm and Maintenance Factory

`farm-maintenance.py` builds `../models/farm-maintenance.glb` in Blender 5.3. `farm-maintenance.json` holds the outline of the first models, measured from `organisms.glb`; the script keeps the new surfaces inside it, to within 0.4 units.

```sh
blender --background --factory-startup --python-exit-code 1 --python alien/source/farm-maintenance.py
```

The farm has 18,240 triangles and the factory 21,300. They share one 1024×1024 texture, and the GLB is 2.2 MB. Baked in place of the old two, they add 200 rows to the paint sheet and 0.39 MB to `city-alien.bin`.

The outline test used 6,000 random flight legs for each building and hull:

| Building | Hull radius | Newly blocked | Newly passing |
| --- | --- | --- | --- |
| Farm | 5 | 1 | 58 |
| Farm | 17 | 0 | 52 |
| Farm | 21 | 0 | 50 |
| Factory | 5 | 0 | 110 |
| Factory | 17 | 0 | 92 |
| Factory | 21 | 0 | 94 |

## Before it is used

`organisms.glb` must lose its nodes `farm` and `maintenance`, because the loader rejects duplicate names. A pilot's flight past the farm in the viewer has not been recorded yet.
