# Alien Dimension models: how to pick this up

Working branch, never merge it. Brief, limits and owners:
https://ampcode.com/artifacts/alien-dimension-modeling-brief-d72c0064-0bdb-4a5d-ad60-76e872ef4984
Lead thread: https://ampcode.com/threads/T-01a2b1e4-eb42-744d-af38-6ac5a9c97f2d. Linear: AI-1698.

Each group saves its work on `alien-city/GROUP`, with its state in `alien/source/GROUP.md`.
The checker is on `alien-city/checker`. Nothing has been merged yet.

State on 26 December, 12:48 UTC.

- **Tubes:** PR #538, branch `alien-city/first-models`, commit 7912d88a. It also holds the fix that makes a fresh bake
  match the shipped lava. The checker passed it. Its viewer build failed once on `ground/library.test.mjs`, a flaky Battlescape test
  that also failed on `khallmark/ci-once`. The job was restarted (run 51947144829, attempt 2).
- **Merging:** do not merge yourself. When CI is green and the check has passed, send the PR number, commit and check result to
  T-01a2b23c-79bc-75e4-b60f-f202d4f6d8ff, which does every merge.
- **Second PR:** branch `alien-city/more-models` exists only in the lead's orb, on top of the tubes. To rebuild it, run
  `take.sh` for every group marked "passed". Commit each group without `scenes/city-alien.bin`, then add one last commit
  with the freshly baked scene, so Git history does not grow by 9 MB per group.
- **In the second PR so far:** megapod, ground, pillars-craters, flora, and a fix that makes that flaky test wait for the clock
  to redraw (`fightloop.sh WORKTREE COUNT LOAD` repeats it).
- **Later groups:** put them into one or two PRs. The release thread asked for as few as possible.
- `take.sh WORKTREE GROUP...` does steps 3, 4, 6 and 7 below. `viewertests.sh WORKTREE` runs the viewer tests.
  `pair.py` takes before and after pictures. Publish those with
  `amp.thread_file_url({public:true})`. Every PR also gets its sprite comparisons this way; the Space allowed it. Push no
  pictures to GitHub branches until Kevin answers. Pictures must not hold up a merge.
- develop at 93712e12 needs `-DUSE_PCH=ON` to compile the native game.

| Group | Commit | Who checks it |
| --- | --- | --- |
| tubes | 707a4ee6 passed; the merge thread has PR #538 and waits for green CI | done |
| control | bce143f3, both slits closed | checker, slits only |
| pillars-craters | e13eb3c9 passed; in the second PR | done |
| organic | 38626d66, reshaped | pillars orb |
| gate-mushrooms | a5771ba7 needs two fingers and an open pink tube on the gate; author has both | flora orb, next commit |
| flora | bf2ec764 passed; in the second PR | done |
| megapod | 82126f52 passed, native too; in the second PR | done |
| crystals | 0bc6f632 | megapod orb |
| incubator-spawning | 304c7739 | control orb |
| food-sleeping | 0d35e02a | moss-stones orb |
| moss-stones | 164c109d | tubes orb |
| farm-maintenance | c21b9414 | food-sleeping orb |

- Rock and lava: done, `alien-city/ground-glb` ba61ded3. The lead rebuilt it: the scene is byte-identical and the GLB holds no
  picture. It goes into the second PR, which also removes the `REBUILT` exception from `tools/check_model_sources.py`,
  its test and one sentence of `docs/glb-migration.md`. Run the unit test and that check before pushing.
- Follow-up after the ground lands: the level moss tiles round each plant field are painted by `terrain.mjs` and look coarser
  than the new mats, so a straight seam shows close up. Accepted for New Year. List it as a leftover.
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
