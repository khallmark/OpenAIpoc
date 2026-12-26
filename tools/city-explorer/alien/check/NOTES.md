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
3. `C=tools/city-explorer/alien/check; $C/ground.sh; $C/build.sh; $C/data.sh` (logs in /tmp/logs). This builds from branch `alien-city/ground`, which every bake must use: its lava matches the shipped scene.
4. In `~/ground/tools/city-explorer`: `uv run alien/extract.py ~/private/ref/cd.iso`, `mkdir -p /tmp/gbase; node alien/bake.mjs build/alien/map.bin /tmp/gbase`, `FULL_VIEWER=1 node pages.mjs scenes /tmp/gsite`. Copy it to /tmp/gsite-clear and remove the fog as the brief says.
5. Test save: `amp.download_thread_file`, thread T-01a2a55c-86b9-77bc-94be-f37374a99979, path `.amp/in/orb-backup/p3d-alien-saves-1.tgz`. Unpack into `~/private/kit/p3d-alien-saves-1`; `fly.save` opens in the Alien Dimension. Keep it private.

## Check a group

```sh
C=tools/city-explorer/alien/check
$C/variant.sh tubes /path/to/tubes.glb        # bakes /tmp/v/tubes/city-alien.bin
node $C/unchanged.mjs /tmp/gbase/city-alien.bin /tmp/v/tubes/city-alien.bin /tmp/v/tubes/ce ~/ground/tools/city-explorer/build/alien/map.bin /path/to/tubes.glb
node $C/spots.mjs /tmp/v/tubes/ce ~/ground/tools/city-explorer/build/alien/map.bin tube/
$C/game.sh ~/private/kit/p3d-alien-saves-1/fly.save /tmp/v/tubes/city-alien.bin [classic]
python3 tools/oa_harness.py "gs view3d"       # active=1 is live 3D, active=0 is Classic
python3 $C/shoot.py ~/private/runs/new- bend:78.5,42.5,4.5,45,30,4   # NAME:X,Y,Z,YAW,PITCH,ZOOM in game tiles; 28 s each
node $C/joins.mjs /tmp/v/tubes/city-alien.bin /tmp/v/tubes/ce ~/ground/tools/city-explorer/build/alien/map.bin tube/   # tubes only
node $C/outline.mjs /tmp/gbase/city-alien.bin /tmp/v/tubes/city-alien.bin 1872,720,48                       # skin distance at one placement
node $C/web.mjs /tmp/gsite-clear /tmp/v/tubes/city-alien.bin ~/private/runs/web-new- bend:1872,720,56,45,30,6,lighting=0
node $C/legs.mjs /tmp/gbase/city-alien.bin /tmp/v/tubes/city-alien.bin /tmp/v/tubes/ce ~/ground/tools/city-explorer/build/alien/map.bin tube/
```

## State

- **Native live 3D works on this orb.** `game.sh` starts the display and the game, installs the given scene, and waits for `active=1`.
- Baking the unchanged checkout gives the committed `city-alien.bin` byte for byte, 929 rows.
- `goto.py` never settles at high zoom, because one slow frame pans about 120 pixels. `shoot.py` aims with the wheel instead.
- `amp orb service status` reports success for a service that does not exist, so `game.sh` looks for the display's socket.

### tubes, final commit c18f650e on alien-city/tubes (verdict sent 26 December, 11:58 UTC: not a pass yet, only because of the skin detail)

- 929 to 1073 rows (+144 of 150), +228,819 bytes, GLB 509,168 bytes, one 1024 x 512 RGB texture.
- 608 triangles for a straight tube (was 192) and 704 for a bend (was 320).
- Only the 232 tube placements changed, all at the same spots. Every other placement keeps its shape and paint.
- The Blender script reproduces the GLB byte for byte.
- Joins: every tube-to-tube join shares all its corners, and only the 12 rims at the 6 organism ends stay open. In the old scene 62 tubes had an end that did not match its neighbour.
- Paint against the sprites: middle green 34,102,85 (original 28,105,89, old model 17,85,68). Yellow covers 16.9% (original 17.2%, old model 31.3%).
- Skin: nowhere outside the old one, on straight tubes or bends (sampled round each tube's axis). At most about 0.56 from any old surface point, on `tube/52`. The creases are 0.4 deep.
- Flight, both directions, hull radii 5, 17 and 21. Grid of 912,600 legs: no difference. 180,000 random legs (`RANDOM=1 LEGS=30000`): none newly blocked, 210 of 42,790 newly pass (0.5%). Control: the author's slimmer first version (2f212643) lets 1,630 pass.
- Web and native pictures, front and behind: paths, bends, hoops and joins are right in both, with no gaps seen. Native reported active=1 for every picture.
- The dark mouth of `tube/end` shows from behind the Incubator, with the same gap as in the old scene.
- **Problem:** the sprites show an irregular net of pale lines and no rings. The new tubes have regular ring creases and only a faint net. The final handover and tubes.md do not say that the rings are inferred.

Not checked: the native game's own flight mode, flicker in motion, the Enhanced look, `alien.test.mjs`.

## Next

1. Send the lead the sheets as private attachments, if the upload limit refused them before. Never push pictures to GitHub.
2. If the tubes come back repainted, repeat `variant.sh`, `unchanged.mjs`, `outline.mjs`, `RANDOM=1 LEGS=30000 legs.mjs`, and the web and native pictures.
3. Check the next group that the lead sends.
