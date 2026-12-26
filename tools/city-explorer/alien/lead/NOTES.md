# Alien Dimension models: how to pick this up

Working branch, never merge it. Brief, limits and owners:
https://ampcode.com/artifacts/alien-dimension-modeling-brief-d72c0064-0bdb-4a5d-ad60-76e872ef4984
Lead thread: https://ampcode.com/threads/T-01a2b1e4-eb42-744d-af38-6ac5a9c97f2d. Linear: AI-1698.

Each group saves its work on `alien-city/GROUP`, with its state in `alien/source/GROUP.md`.
The checker is on `alien-city/checker`. Nothing has been merged yet.

State on 26 December, 12:10 UTC. Every group has delivered. All twelve bake together: 2,625 of 4,096
paint rows, a 12.99 MB scene, and the old packs `organisms`, `stone`, `flora` and `mushrooms` are gone.

- `alien-city/ground` holds the fix that makes a fresh bake match the shipped lava. It must be the first commit of the first model PR.
- `take.sh WORKTREE GROUP...` does steps 3, 4, 6 and 7 below in a worktree based on that branch.
- Merge order: tubes first, then whichever groups pass.

| Group | Commit | Who checks it |
| --- | --- | --- |
| tubes | c18f650e passed except the skin; the author is repainting the net | checker |
| control | 217ef24c | checker |
| pillars-craters | 537093fa | organic orb |
| organic | 8652e234 | pillars orb |
| gate-mushrooms | a5771ba7 | flora orb |
| flora | 77b4d37e, unless a place gets cut off | gate orb |
| megapod | 82126f52 | crystals orb |
| crystals | 0bc6f632 | megapod orb |
| incubator-spawning | 304c7739 | control orb |
| food-sleeping | not handed over yet | incubator orb, not asked yet |
| moss-stones | not handed over yet | nobody yet |
| farm-maintenance | roots, eye color and factory color being changed | nobody yet |

- Rock and lava: `alien-city/ground-glb`, thread T-01a2b237-01a5-7679-978e-41922f8d3542. Its GLB must not be pushed
  until Kevin says whether the original tile pixels in its texture may go into Git.
- Kevin's other option: open the gap under the Control Chamber's shell. It stays closed for now.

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
