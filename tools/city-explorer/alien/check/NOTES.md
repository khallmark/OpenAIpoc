# Checking the remodeled Alien Dimension groups

Reviewer thread: T-01a2b211-4308-7616-af69-81c6f1d86f45. Lead: T-01a2b1e4-eb42-744d-af38-6ac5a9c97f2d.
The task and limits are in the modeling brief, artifact d72c0064-0bdb-4a5d-ad60-76e872ef4984. Read it again before each verdict.
This branch holds only the checker's tools. It is not meant to merge.

## Rules added after the brief

- A model may leave the old outline where the original sprite clearly shows a different one. Moss gets low cushions between its tufts.
- Judge outlines against the original first. A few newly passing flight legs are fine if the author reports them.
- Fail a group that closes a route craft can fly today, or that changes an outline without support from the original.
- Do not fix models, start threads or open a PR. Keep disc art, saves and extracted data out of Git and public links.

## Set up a fresh orb

1. `~/opt/models/setup`
2. `sudo apt-get update && sudo apt-get -y --no-install-recommends install cmake ninja-build libsdl2-dev libunwind-dev libboost-locale-dev libboost-filesystem-dev libboost-program-options-dev libvorbis-dev libegl-dev libgles-dev librsvg2-dev xvfb xdotool xauth libgl1-mesa-dri git-lfs`
3. `C=tools/city-explorer/alien/check; $C/build.sh; $C/data.sh` (logs in /tmp/logs; about 6 minutes on 4 cores).
4. From `tools/city-explorer`: `uv run alien/extract.py ~/private/ref/cd.iso`, `node alien/bake.mjs build/alien/map.bin /tmp/base`, `FULL_VIEWER=1 node pages.mjs scenes /tmp/site`.
5. Test save: `amp.download_thread_file`, thread T-01a2a55c-86b9-77bc-94be-f37374a99979, path `.amp/in/orb-backup/p3d-alien-saves-1.tgz`. Unpack into `~/private/kit/p3d-alien-saves-1`; `fly.save` opens in the Alien Dimension. Keep it private.

## Check a group

```sh
C=tools/city-explorer/alien/check
$C/variant.sh tubes /path/to/tubes.glb        # bakes /tmp/v/tubes/city-alien.bin
node $C/unchanged.mjs /tmp/base/city-alien.bin /tmp/v/tubes/city-alien.bin /tmp/v/tubes/ce tools/city-explorer/build/alien/map.bin /path/to/tubes.glb
node $C/spots.mjs /tmp/v/tubes/ce tools/city-explorer/build/alien/map.bin tube/
$C/game.sh ~/private/kit/p3d-alien-saves-1/fly.save /tmp/v/tubes/city-alien.bin [classic]
python3 tools/oa_harness.py "gs view3d"       # active=1 is live 3D, active=0 is Classic
python3 $C/goto.py X Y Z YAW PITCH ZOOM /path/outside/git.png
```

## State

- The game, the live3d module, data extraction and the 3D vehicle pack all built without errors.
- Baking the unchanged checkout gives the committed `city-alien.bin` byte for byte, 929 rows.
- Draft tubes: 929 to 1073 rows, +228,711 bytes, 509,168-byte GLB, 608 or 704 triangles per tube. Only the 232 tube placements changed. This was a draft, so there is no verdict.
- Not yet run: `game.sh` and `goto.py`. Live 3D has not been seen on this orb yet.

## Next

1. Run `game.sh`, confirm `active=1`, capture, and report to the lead.
2. Write the web captures (front, behind, sprites, normal fog and light) and the flight-leg comparison with `flightSpace` from `physics.js`, in both directions.
3. Wait for the lead to send the final tubes commit, then check it in full, including that the Blender script reproduces the GLB.
