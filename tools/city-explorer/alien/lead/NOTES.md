# Alien Dimension models: how to pick this up

Working branch, never merge it. Brief, limits and owners:
https://ampcode.com/artifacts/alien-dimension-modeling-brief-d72c0064-0bdb-4a5d-ad60-76e872ef4984
Lead thread: https://ampcode.com/threads/T-01a2b1e4-eb42-744d-af38-6ac5a9c97f2d. Linear: AI-1698.

Each group saves its work on `alien-city/GROUP`, with its state in `alien/source/GROUP.md`.
The checker is on `alien-city/checker`. Nothing has been merged yet.

State on 26 December, 13:10 UTC.

- **PR #561** (branch `alien-city/tubes-and-four-groups`, head d4e97f2f): tubes, megapod, ground, pillars-craters, flora. It
  replaces #538, whose commits were unsigned. It needs no other PR first. The merge thread
  T-01a2b23c-79bc-75e4-b60f-f202d4f6d8ff merges it when its checks pass. Unpacked scene, sha256: fbb4f801...ec37.
- **Third PR, not opened:** branch `alien-city/third-models` (ff3ca29b, signed) sits on #561's head and holds crystals,
  moss-stones, organic, control and incubator-spawning. It has no baked scene yet, and the viewer tests have not run on it. To finish it:
  1. After #561 merges, make a new branch from develop and cherry-pick the five commits d4e97f2f..ff3ca29b.
  2. Add the last groups once they pass, with `take.sh`.
  3. Bake, commit `scenes/city-alien.bin` last, and run `viewertests.sh`. With only these five groups, on the baker at
     d4e97f2f, the bake has 1,953 paint rows and 11,429,575 bytes; unpacked sha256 88187aa0...a254.
  4. Push with `signpush.py NEW_BRANCH`: every commit must be signed. Never force-push. Then open the PR.
- The release thread T-01a2b1d6-17bc-733d-8f93-b5b3b0a7bd95 fixes the flaky `ground/library.test.mjs` and has the native crash
  report.
- **Pictures:** `pair.py` takes before and after pictures. Publish with `amp.thread_file_url({public:true})`. Push no pictures to
  GitHub branches until Kevin answers.
- develop at 93712e12 needed `-DUSE_PCH=ON` to compile the native game.

| Group | Commit | What is left |
| --- | --- | --- |
| tubes, megapod, ground, pillars-craters, flora | in #561 | merge |
| crystals | 0bc6f632 passed; in third-models | nothing |
| moss-stones | 164c109d passed; in third-models | nothing |
| organic | 38626d66 passed; in third-models | nothing |
| control | bce143f3 passed; in third-models | nothing |
| incubator-spawning | 304c7739 passed; in third-models | optional: turn the faces outward, invisible in both games |
| gate-mushrooms | c3623121; mushrooms passed | Kevin decides on the narrower portals, then the flora orb rechecks the gate |
| food-sleeping | d2d02cfd, unfinished | tune the Sleeping bulbs' grooves, fly them again, check the pores and colors; stones orb rechecks |
| farm-maintenance | d090030e, being tested; c21b9414 is the last checked one | flight test of the vein and wall fix; food orb rechecks |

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
