# Alien Dimension models: how to pick this up

Working branch, never merge it. Brief, limits and owners:
https://ampcode.com/artifacts/alien-dimension-modeling-brief-d72c0064-0bdb-4a5d-ad60-76e872ef4984
Lead thread: https://ampcode.com/threads/T-01a2b1e4-eb42-744d-af38-6ac5a9c97f2d. Linear: AI-1698.

Each group saves its work on `alien-city/GROUP`, with its state in `alien/source/GROUP.md`.
The checker is on `alien-city/checker`. Nothing has been merged yet.

State on 26 December, 13:16 UTC.

- **PR #561** (branch `alien-city/tubes-and-four-groups`, head d4e97f2f): tubes, megapod, ground, pillars-craters, flora. It
  replaces #538, whose commits were unsigned. It needs no other PR first. The merge thread
  T-01a2b23c-79bc-75e4-b60f-f202d4f6d8ff merges it when its checks pass. Unpacked scene, sha256: fbb4f801...ec37.
- **Third PR: draft #565**, branch `alien-city/third-models` (5e596c99) on #561's head: crystals, moss-stones, organic,
  control, incubator-spawning and the baked scene. All 36 viewer tests pass there. Its text has the steps, commands and expected results. After #561
  merges it conflicts, so cherry-pick it onto a new branch; never force-push. Signed commits are not required.
- **Later PR:** gate-mushrooms, food-sleeping and farm-maintenance. Add them with `take.sh`, bake last, run `viewertests.sh`.
- The release thread T-01a2b1d6-17bc-733d-8f93-b5b3b0a7bd95 fixes the flaky `ground/library.test.mjs`. It explained the native
  crash: the test orb copied a new `tiles.so` over the one the running game used. Stop the game before copying a module.
- **Pictures:** `pair.py` takes before and after pictures. Publish with `amp.thread_file_url({public:true})`. Push no pictures to
  GitHub branches until Kevin answers.
- develop at 93712e12 needed `-DUSE_PCH=ON` to compile the native game.

| Group | Commit | What is left |
| --- | --- | --- |
| tubes, megapod, ground, pillars-craters, flora | in #561 | merge |
| crystals | 0bc6f632 passed; in #565 | nothing |
| moss-stones | 164c109d passed; in #565 | nothing |
| organic | 38626d66 passed; in #565 | nothing |
| control | bce143f3 passed; in #565 | nothing |
| incubator-spawning | 304c7739 passed; in #565 | optional: turn the faces outward, invisible in both games |
| gate-mushrooms | c3623121; mushrooms passed | flora orb rechecks the gate's fingers and tube |
| food-sleeping | fea7b394: Sleeping pods passed; the Food pod is being reworked, see below | later PR, with or without the Food pod |
| farm-maintenance | 3ff24b55, same model as d090030e, which passed | later PR; unseen in native live 3D and fog |

## Food pod: bring it closer to its sprite

The Space asked for this on 26 December. The `food` model at fea7b394 differs from the city sprite:

- Its crown is matte. The sprite's is smooth and shiny. Change it.
- Its pores are a patch on the left. The sprite's dark pitted band runs right across the crown. Change it.
- In flat light its hide is paler than the sprite's brown-grey. Change it.
- It has red veins and a crease, which is also the dark line down the front. The sprite shows neither, but the UFOpaedia
  picture (`XCOM3/UFOPAEDI/02FDCHMB.PCX`) clearly shows both. Keep them, quieter, and say so on the PR.

For the crown and band, look at the old model (`food` in `organisms.glb`). The author, T-01a2b1f3-2d8f-7218-b491-38aed31a6959, has
this list, and T-01a2b1f3-8e3f-70c7-9d7c-e9d3c8f7c91a checks the result.

Do not hold the later PR for it. If the gate passes first, ship without the new Food pod: remove the node `food` from
`food-sleeping.glb` with `drop.py`, and keep the old `food` in `organisms.glb`. Remove only `sleeping/*` there. `take.sh` removes both,
so do this group by hand.

## Gate: decided by the Space, open to Kevin's veto

Build the later PR with the gate at c3623121, which matches the sprite. Put this table in its text, so Kevin can veto it:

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
