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
node $C/skin.mjs /tmp/gbase/city-alien.bin /tmp/v/control/city-alien.bin 952,1539,16                        # large model: outline, heights
node $C/cracks.mjs /tmp/v/control/city-alien.bin 952,1539,16                                                 # open edges
node $C/reach.mjs /tmp/gbase/city-alien.bin /tmp/v/control/city-alien.bin 952,1539,16 5                      # building: legs closed in reachable space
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

### tubes, repainted commit 707a4ee6 (PASS sent; the same GLB and script are in PR #538 at 7912d88a)

### control, final commit bce143f3 on alien-city/control (26 December: PASS)

- Both slits are closed. `seethrough.mjs` (17 views, 12 samples per unit) finds 7 single stray samples in about 60 million, like the shipped model's 11; 217ef24c had 70 to 308 per view, in clusters along the slits.
- 929 to 1,081 rows, +562,860 bytes, GLB 1,880,068 bytes, 36,304 triangles. Only the `control` placement changed. The script reproduces the GLB byte for byte. Only the shell near the repaired holes differs from 217ef24c.
- Flight: `reach.mjs` closes no reachable leg for hulls 5, 17 and 21. The larger `rim.mjs` run finds 2 closed legs outside the model in about 65,500 open ones, both for hull 17 and short by under 0.1 unit. No route closes.
- Web (also Enhanced) and native pictures (active=1), front, behind and at both repaired places: no slit.

### control, earlier commit 217ef24c (not a pass, only because of the open slits)

- 929 to 1,081 rows (+152 of 260), +557,944 bytes, GLB 1,874,356 bytes, one 1024 x 1024 texture, 36,192 triangles.
- Only the one `control` placement changed. The script reproduces the GLB byte for byte.
- **Problem:** two see-through slits on top of the shell, 52 to 53 units from the center (952, 1539). 0 to 16.5 degrees, up to 0.31 high; 315 to 337 degrees, up to 0.18 high. From straight above, four spots there drop 44 to 48 units through the shell.
- Flight: `legs.mjs` counts 282 newly blocked of 48,000, and no leg that differs by direction. `reach.mjs` sampled again and sorted by reach: all 249 newly blocked legs lie in space sealed inside the old model, and none of the reachable open legs closes (hull 5: 9,243 and 2,760; hull 17: 2,582; hull 21: 2,549). 218 of 9,104 blocked legs newly pass for hull 5 (4-unit grid), 62 of 3,307 for 17, 64 of 3,361 for 21.
- Outline: nothing outside the old silhouette from above, top at most 0.17 above the old one. The surface sits inside the old one by a median of 0.85, at most 5.50. The underside's 1.19 is the closed inner ceiling at the center.
- control.md says the shell "stays within 0.25 units of the old surface". That holds only for how far it sticks out.

Not checked: the native game's own flight mode, flicker in motion, a view from directly below (the camera stops above the ground).

### gate-mushrooms, commit c3623121 on alien-city/gate-mushrooms (26 December: PASS, with one small defect reported)

- Both likeness errors of a5771ba7 are fixed: a tall spire with a separate finger in front of it, and an upright tube with a pink mouth and a floor.
- The script reproduces the GLB byte for byte. Only the 3 gates differ from a5771ba7. 929 to 1,185 rows (+256 of 260), +459,869 bytes.
- `gateflight.mjs` (8-unit grid, all models near the gates): no place is cut off for hulls 5, 17 and 21. All three portal middles (z 136) can be reached. The widest hull that fits there is 23 (37 before).
- Defect: the open foot of the rear tube sticks up to 1.5 units out of the head at its back (`feetgap.mjs`). It shows only from below, in Fly mode. Normal cameras stop at 9 degrees above the horizon.
- `flyview.mjs` takes pictures in Fly mode. Its site needs a `window.__fly(eye,target)` hook before `function enterFlight(){` that sets rider.x, y, z, angle and tilt, then calls refreshFlight().

### gate-mushrooms, commit d61ad704d (26 December: PASS, replaces c36231218)

- The rear tube's open foot now ends inside the head all round, at least 0.39 model units deep (nearest skin; the author says 0.53). It stood 1.41 outside before. No dark lip in Fly mode on any of the three gates.
- Only the 24 triangles of the tube's lowest ring moved, 2.5 units down. Texture, coordinates and all mushroom nodes are identical. Rows stay at 1,185. The script reproduces the GLB byte for byte.
- 40,000 legs per hull near the tubes, both ways: nothing newly blocked for 17 and 21, 14 for hull 5 (7 legs, both ways). `footlegs.mjs` shows that all their ends lie inside the closed head, so none is in air a craft can reach. The reachable grid is the same, cell for cell in number, and the portals are unchanged.

## Next

1. Send sheets as private attachments. Never push pictures to GitHub.
2. Check the next group that the lead sends.
