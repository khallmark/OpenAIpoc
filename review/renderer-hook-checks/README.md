# Renderer hook checks for #442

These are the manual Linux checks and results from [the fork review](https://github.com/khallmark/OpenApoc/pull/442). Nothing here runs in the game or in CI. The review branch already contains the host, adapter, perspective example and matched Classic/Live3D recordings.

## Classic matched in nine comparisons

The left column is the unmodified host at `f2c6c5e7`. The right column is `8074f706` with only `base` enabled. The rows show City after recentering, Battle on hover and Battle after a wheel step. ImageMagick reported zero differing pixels in each original 960 × 600 pair: start, hover, repeat and middle-click recenter in both views, plus the Battle wheel step.

![Classic, base versus review](classic-base-vs-pr.png)

## Switching back to Classic left a stale Battle selection

The [recording](selection-transition.mp4) shows the rotated view, the first Classic selection and the selection after moving one pixel right and back. At (509, 298), the tile changed from (1, 16, 1) to (2, 13, 1). F1 displays the tile. This checks selection, not order dispatch. Rotation is timed, so the exact coordinates can vary.

![Rotated, stale and refreshed Battle selections](battle-selection-comparison.png)

## Reproducing the original checks

Use a disposable checkout of the [review head](https://github.com/khallmark/OpenApoc/commit/8074f706f53e775d1a1ce50ef59508a7aa0cff9a) and copy this directory into it. Run from that checkout's root. These scripts use fixed paths, overwrite local captures and logs, send input and capture the entire display. **Use a dedicated, empty 960 × 600 X11 display** with no other windows. The scripts need Bash, xdotool, ImageMagick, FFmpeg, software GL and the user's own extracted game data and disc image.

1. Put the review build in `.amp/in/orb-backup/build` and a separate unmodified `f2c6c5e7` build in `.amp/in/orb-backup/ab/build`. Both need `bin/OpenApoc`. Use the same `data/` for both.
2. Follow `review/native-renderer/README.md` in the review checkout for the adapter and diagnostic. The saved `live3d-build.patch` is the exact one-line CMake change for the separate `134aef17` Live3D checkout. Apply it there with `git apply --unidiff-zero` after copying the adapter. For `probe.sh`, use `.amp/in/orb-backup/probemods` as the mod directory with `base` and `probe` inside.
3. `fixture-source.sh` emits the original fixture from the existing `test_gravlift_ai_battle.cpp` harness. Build its output in place of that test source in a disposable tests-enabled build, using the same includes and linked libraries. Save the executable as `.amp/in/orb-backup/fixture`. It writes both saves locally using the harness's default seed 424242.

```bash
R=review/renderer-hook-checks
B=.amp/in/orb-backup
bash "$R/fixture-source.sh" > "$B/fixture.cpp"
# Compile the fixture as described above before continuing.
"$B/fixture" data/mods/base/data/submods/org.openapoc.base/difficulty0 \
  data/mods/base/base_gamestate --Framework.CD="$PWD/data/cd.iso" \
  --Framework.Data="$PWD/data" --Game.Mods=base --Config.Read=false \
  --Config.Save=false --Logger.dialogLevel=0
for view in city battle; do
  for mode in base pr toggle; do
    bash "$R/capture.sh" "$view" "$mode"
  done
done
for image in "$B"/ab/{city,battle}-base-*.png; do
  magick compare -metric AE "$image" "${image/-base-/-pr-}" null:
done
```

`control-check.sh city mod` and `control-check.sh battle mod` replay the Live3D controls. `probe.sh battle mod` exercises perspective. Run each with Bash. The scripts preserve the original timing and filenames, so move aside previous outputs before reusing a name. A successful module run must log `renderer returned`; seeing the game window alone does not establish that the module drew a frame.
