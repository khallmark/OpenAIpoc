# Alien Dimension models: how to pick this up

## Now (26 December, 14:45 UTC). This section wins over anything below.

- **#584** waits for its last build, then for merge thread T-01a2b23c-79bc-75e4-b60f-f202d4f6d8ff.
- **Follow-up PR, once #584 is on develop.** Do not let the gate hold it. Cherry-pick the commits after 06589059 from ONE of
  these onto a new branch from develop. Do not force-push. Bake again and compare the sha256 of the unpacked scene.
  - Gate foot passed: `alien-city/follow-up` (bb9114a75), text `pr5.md` with GATEFLIGHT filled in, sha256 663a208d...
  - Not settled or failed: `alien-city/follow-up-no-gate` (19d9aae52), text `pr5-no-gate.md`, sha256 64062507...
    Its viewer tests were still running when this was written.
  The open question: checker T-01a2b211-4308-7616-af69-81c6f1d86f45 found 14 newly blocked legs for hull 5 at d61ad704d; the
  author found none outside the sealed heads. The Food pod and the Farm's eyes have passed.
- **Damaged buildings in native live 3D:** branch `alien-city/damage`, by T-01a2b1f3-8e3f-70c7-9d7c-e9d3c8f7c91a. It replaces the
  original sprites on cut surfaces with GLB paint. Its state, plan and native test steps are in `alien/source/cuts.md` there.
  - **State:** 48364a8e holds only that plan. No paint is replaced yet.
  - **Left:** `cuts.glb` and its Blender script; painting faces from `CityMesh::expose()` with it instead of `unroll()`'s sprites;
    a check by T-01a2b1f3-0b93-708f-a4a6-bb093ff3f1f3; bake last; PR.
  - **Test:** in the native game with live 3D, break parts of a building, a tube, rock and a plant. No original sprite may show,
    whole, damaged or falling. Hit shapes, falls, the intact city, the human city and Classic must not change.
  - **Order:** the fix by T-01a2b1d9-e0ea-73d2-bc3d-0303b6ba47fb for city buildings that vanish instead of falling, where
    `tileplugin.cpp` collects falling pieces, lands first. Then update this branch and check that damaged alien buildings
    still fall in 3D. #590 (draft) only adds a copy of the renderer under `mods/live3d`.
- **Leftover to report:** `ground.glb` holds shapes only. The intact ground's paint comes from the original sprites on the player's
  disc, like the human city's. The lead chose this to keep original art out of Git and told Kevin.
- **No orb may run `sudo`.** Kevin's permission guard stops the thread until he answers in person.

Working branch, never merge it. Brief, limits and owners:
https://ampcode.com/artifacts/alien-dimension-modeling-brief-d72c0064-0bdb-4a5d-ad60-76e872ef4984
Lead thread: https://ampcode.com/threads/T-01a2b1e4-eb42-744d-af38-6ac5a9c97f2d. Linear: AI-1698.

Each group saves its work on `alien-city/GROUP`, with its state in `alien/source/GROUP.md`.
The checker is on `alien-city/checker`. Nothing has been merged yet.

State on 26 December, 14:02 UTC.

- **Merged:** #561 (develop f07b74468): tubes, megapod, ground, pillars-craters, flora.
- **Merged:** #573 (develop 4b5a88b5c): crystals, moss-stones, organic, control, incubator-spawning.
- **PR #584**, branch `alien-city/last-models` (06589059): gate-mushrooms, the Sleeping pods at fea7b394, farm-maintenance and the
  baked scene. The merge thread merges it when its checks pass.
- **Follow-up PR, after #584:** three small changes, each with its own checker. Take each group's GLB and script onto a new branch
  from develop, bake last, run `viewertests.sh`. Leave out any that has not passed.
  1. Food pod, aa2a0e2f or later, checked by the stones orb. Take the whole `food-sleeping.glb` and remove `food` from
     `organisms.glb`, which empties and deletes it.
  2. Gate: the rear tube's foot, sunk into the head. Author T-01a2b1f3-4869-70e5-8c1c-7575a93ee1b9, checked by
     T-01a2b211-4308-7616-af69-81c6f1d86f45.
  3. Farm: eyes repainted to the sprite's pinkish violet. Author T-01a2b1f3-3d99-7401-b933-95a3b3d09714, checked by the food orb
     T-01a2b1f3-2d8f-7218-b491-38aed31a6959.
- The release thread T-01a2b1d6-17bc-733d-8f93-b5b3b0a7bd95 fixes the flaky `ground/library.test.mjs`. It explained the native
  crash: the test orb copied a new `tiles.so` over the one the running game used. Stop the game before copying a module.
- **Pictures:** `pair.py` takes before and after pictures. Publish with `amp.thread_file_url({public:true})`. Push no pictures to
  GitHub branches until Kevin answers.
- develop at 93712e12 needed `-DUSE_PCH=ON` to compile the native game.

| Group | Commit | What is left |
| --- | --- | --- |
| tubes, megapod, ground, pillars-craters, flora | merged in #561 | nothing |
| crystals | 0bc6f632 merged in #573 | nothing |
| moss-stones | 164c109d merged in #573 | nothing |
| organic | 38626d66 merged in #573 | nothing |
| control | bce143f3 merged in #573 | nothing |
| incubator-spawning | 304c7739 merged in #573 | optional: turn the faces outward, invisible in both games |
| gate-mushrooms | c3623121 passed; in #584 | follow-up: the tube's foot |
| food-sleeping | Sleeping pods in #584; Food pod aa2a0e2f passed, native too | on `alien-city/follow-up`, which sits on #584 |
| farm-maintenance | 3ff24b55 passed; in #584 | follow-up: eye color; unseen in native live 3D |

## Food pod: bring it closer to its sprite

The Space asked for this on 26 December. The `food` model at fea7b394 differs from the city sprite:

- Its crown is matte. The sprite's is smooth and shiny. Change it.
- Its pores are a patch on the left. The sprite's dark pitted band runs right across the crown. Change it.
- In flat light its hide is paler than the sprite's brown-grey. Change it.
- It has red veins and a crease, which is also the dark line down the front. The sprite shows neither, but the UFOpaedia
  picture (`XCOM3/UFOPAEDI/02FDCHMB.PCX`) clearly shows both. Keep them, quieter, and say so on the PR.

For the crown and band, look at the old model (`food` in `organisms.glb`). The author, T-01a2b1f3-2d8f-7218-b491-38aed31a6959, has
this list, and T-01a2b1f3-8e3f-70c7-9d7c-e9d3c8f7c91a checks the result.

The Food pod did not make #584, so the city keeps its older one until the follow-up PR.

## Gate: decided by the Space, open to Kevin's veto

#584 has the gate at c3623121, which matches the sprite, and this table, so Kevin can veto it:

3,000 straight flights through the three portals, from every side. Every hull still fits in the middle of every portal and can reach it.

| Hull (radius) | Clear right through, old model | New | Clear on the way in, old model | New |
| --- | --- | --- | --- | --- |
| 5 | 1,932 | 1,781 | 2,421 | 2,344 |
| 17 | 1,163 | 633 | 1,936 | 1,594 |
| 21 | 843 | 276 | 1,741 | 1,254 |

The sprite places the spire and tube nearer the portals. To undo it, move them back out. The spacing in depth is inferred, and the native game's own flight mode is unchecked.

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
