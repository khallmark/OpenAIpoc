# Alien Dimension models: how to pick this up

## Now (26 December, 18:05 UTC). This section wins over anything below.

- **The intact city is finished.** #584 and #593 are on develop (b4d0f75a2).
- **Damaged buildings in native live 3D are finished.** #610 is on develop (b79c75618). The merge thread follows the checks after the merge.
- **Optional polish:** cut faces stick out past the skin on pods and gates. Draft PR #618 (`alien-city/trim-cuts`, head
  1465d5ea6, one commit on develop 58e909e02) trims them, drawing only, no bake. T-01a2b1f3-0b93-708f-a4a6-bb093ff3f1f3
  checks it in the native game. The release thread T-01a2b1d6-17bc-733d-8f93-b5b3b0a7bd95 also
  playtests this exact head; tell it if the head changes. #615, #616 and #617 merge first. When both checks and CI pass: mark it ready, then send exact-head clearance to the merge thread
  T-01a2b23c-79bc-75e4-b60f-f202d4f6d8ff. Close it if it opens holes or slows the rebuild by over 0.5 s.

## To merge a group

1. Lava, PR #498, is merged. Rebase `alien-city/ground` on develop.
2. Have someone other than the author check it against the original sprites, in the web viewer and the native game.
3. On a branch from develop, take the group's GLB and script. Leave out its `.md` file.
4. Remove its old models with `drop.py PACK.glb NAME...`. `tubes.glb`, `crystals.glb` and `flora.glb`
   share a name with an old pack. `flora` must not drop the old `moss/*` models before `moss-stones` replaces them.
5. Allow `alien/source/*.py` in `tools/city-explorer/.gitignore`.
6. Run `same.mjs OLD_ALIEN NEW_ALIEN`: only this group's models may differ.
7. Bake, replace `scenes/city-alien.bin`, count the sheet rows (limit 4096), run `alien.test.mjs`.
8. Tell the release thread T-01a2b1d6-17bc-733d-8f93-b5b3b0a7bd95 before and after the merge. Rebase-merge, no squash.
   Last merge for New Year: 30 December, 17:00 UTC. Web limit: 20 MB in total.

## Still to do after the groups

- Rock and lava faces from `terrain.mjs` into one GLB, after lava lands. The baked file and the output of
  `lavaFlow` must be identical before and after. On develop: 3,997 shapes, 415,885 quads.
- Damaged spots in the native game: `AlienCity::build()` draws them from hit shapes with the original sprites.
  Branch `khallmark/review-repairs` also edits `alien.cpp`.

## Scripts

They hold paths of the lead's orb. `count.mjs` counts placements, `rows.mjs` sheet rows per group, `rock.mjs` the rock,
`damage.py` the damaged tiles, `clear.py` and `shots.py` capture the viewer, `tubecheck.mjs` compares tube bounds.
