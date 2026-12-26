# Toronto: where the work stands, 26 December 2026

These are trial scripts from one Amp orb (Debian, 4 cores, 8 GB). Their paths are fixed to
`/home/user`. Delete this folder before this branch merges.

## Branches

| Branch | State |
| --- | --- |
| `khallmark/toronto-railway`, PR #491 | Finished and reviewed. 2,179 railway cars on real tracks. Merge once CI is green. |
| `khallmark/toronto-roofs-gardiner`, on top of #491 | One commit, only `wasteland.js`: roofs, streets, Gardiner, stadium. Roofs, Gardiner and stadium were looked at in both viewers or the web viewer. The last change, which makes local streets show, has not been looked at. Not reviewed. |
| `khallmark/toronto-streets`, on top of that | Unfinished, see below. |

## What `toronto-streets` adds

- `corner_codes()` averages the offset of a wall's corners over nine floors, so straight concrete no
  longer ripples. Tried on the squares of the CN Tower and the stadium, where it looks right.
- `trains()` breaks more trains, leaves gaps and gives cars on their side more room. Looked at in the
  native view: the yard looks wrecked.
- `streets()`, `traffic()` and `vehicle()` leave cars, vans, trucks and buses on the City's street
  centrelines, most of them near the city. They use the kind of trains (9) with paints 4 to 9, so the
  native reader and the web's solids need no change. The first try, 3,183 vehicles, was too sparse to
  notice. The second, 4,725, has been drawn but not looked at.

**`scenes/toronto.bin` and `models/toronto/*.glb` on this branch are still those of #491.** `main()` with
these changes has not run to its end. `splice.py` ran the same functions on #491's cells.

## What comes next

1. Bake: `bake_small.py REPO SOURCES OUT`, then `bake_web.sh OUT BLOCKS WEB_DIR with-block`. Copy the
   results to `scenes/toronto.bin` and `models/toronto/`.
2. Look at the vehicles and streets on all five maps, by day and at night. Only map 1 was looked at,
   and at night only before the roofs, streets and vehicles were done.
3. Run `check_trains.py`, `test_tile_renderer` and `test_city_ruins`. Time frames and hits before and
   after with `native_view`. A real GPU has timed nothing yet.
4. Tell the web destruction thread, T-01a2b1d9-9b12-7642-acd3-ea3b9a19e094, that kind 9 now also
   means vehicles. The layout of TOR2 is unchanged.
5. Still untouched: Union Station itself, rubble at the foot of buildings, houses, the lakeshore, and
   the empty land in the north. The trailer clip has not been recorded.

## Rebuilding

- `fetch.sh` gets the City's files. The four laser tiles are
  `ON_TRCA2023_20230511_NAD83CSRS_UTMZ17_1km_{E6290,E6300}_{N48320,N48330}_CLASS.copc.laz` below
  `pointclouds_nuagespoints/TRCA/GTA_2023/` of the bucket `canelevation-lidar-point-clouds`
  (`s3.ca-central-1.amazonaws.com`).
- Overpass did not answer, so `osm.py` makes `transport.json` from Geofabrik's `ontario-latest.osm.pbf`.
- `bake_toronto.py` runs out of memory with its eight workers on 8 GB. `bake_small.py` runs light
  squares in pairs and heavy ones alone, and keeps what is done. It takes about 25 minutes there.
- `open_layouts.py` needs the disc image that `cmake.yml` downloads. `new` is the rule for open land
  that the unpushed fix of `Toronto::openLand()` uses (169 to 174), and the web files follow it.
- With the old rule and the old scene, `bake_web.sh` gave all 432 groups of the GLBs then on `develop`,
  within 26 triangles a file. Seven squares baked here matched the committed cells but for 14 of 10.2
  million values.
