**Unfinished:** the vein and farm wall fixes are in and pass the flight test, but the search for places cut off round the farms must be repeated (its numbers below are from `c21b9414`), and the Food and Sleeping orb must recheck the veins and wall. The last checked commit is `c21b9414`.

# Alien Farm and Maintenance Factory

`farm-maintenance.py` builds `../models/farm-maintenance.glb` in Blender 5.3. `farm-maintenance.json` holds the outline of the first models, measured from `organisms.glb`; the script keeps the new surfaces inside it, to within 0.5 units. The farm's seven forked roots are the exception: the original has a few thick roots where the first model had 24 thin claws, so they lie up to 11 units from the old surface, low on the ground.

Two things are not from the original, whose sprite shows only the near side. The roots on the farm's far side are inferred. The back of both bodies repeats the paint and the small surface detail of the front.

```sh
blender --background --factory-startup --python-exit-code 1 --python alien/source/farm-maintenance.py
```

The farm has 17,440 triangles and the factory 19,744. They share one 1024×1024 texture, and the GLB is 2.0 MB. Baked in place of the old two, they add 200 rows to the paint sheet and 0.34 MB to `city-alien.bin`.

The outline test used 6,000 random flight legs for each building and hull:

| Building | Hull radius | Newly blocked | Newly passing |
| --- | --- | --- | --- |
| Farm | 5 | 3 | 62 |
| Farm | 17 | 0 | 51 |
| Farm | 21 | 1 | 50 |
| Factory | 5 | 0 | 114 |
| Factory | 17 | 0 | 94 |
| Factory | 21 | 0 | 94 |

Around the farms, a search on an 8-unit grid found no place that a craft could reach before and is now free but cut off. The new surfaces themselves fill 62 of 28,981 places for radius 5, 20 of 25,360 for radius 17 and 12 of 24,561 for radius 21.

## Before it is used

`organisms.glb` must lose its nodes `farm` and `maintenance`, because the loader rejects duplicate names.
