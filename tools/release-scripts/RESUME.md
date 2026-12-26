# Resume the New Year release (thread T-01a2b1d6-17bc-733d-8f93-b5b3b0a7bd95)
State: release page https://ampcode.com/artifacts/new-year-release-5dc35af7-b11b-4aea-8fab-0c38997d4171
1. Fresh orb: provision.sh. Round = build develop, load old saves, play 3D and Classic:
   amp orb service start release-play --command '/bin/bash -c "$PWD/.amp/in/orb-backup/round.sh /tmp/playN; sleep infinity"'
   Results: /tmp/playN-{build,old,live3d,classic}.log, /tmp/playN-done. Update played.txt and saves/rN.
2. Downloads: PR #494, branch khallmark/downloads (worktree ~/workspace/dl). Artifacts OpenApoc-{Linux,Mac,Windows} on its "Downloads" run:
   gh run download RUN -R khallmark/OpenAIpoc -n OpenApoc-Linux -D NEW_EMPTY_DIR
3. Linux package: pkg.sh UNPACKED_DIR /tmp/linN
4. Mac package: mac_sidecar start with forward_ports ["8765"]; serve zip, cd.iso, play.py and tools/oa_*.py from /tmp/serve on 8765.
   On the Mac: unzip with ditto, run "Prepare 3D battles.command" cd.iso, copy cd.iso to OpenApoc.app/Contents/Resources/data/,
   then REPO=<dir holding tools/> PKG=<OpenApoc-Mac> python3 play.py live3d|classic OUT
   First question: does the base battle still crash with "unordered_map::at: key not found"? (#490 is the suspected fix.)
5. Web viewer batch check: web-tour-check.md (needs #495).
6. Needs Kevin's yes: publishing the release, force-pushes, anything to OpenApoc/OpenApoc.
7. After #492 (or the PR that replaces it) lands: load saves/r1 and r2, both made before it. It must repair agent types on load
   (hitLayout, swapped alien head and leg armour). oldsaves.py only checks that saves open, so also look at an alien's armour.

## Battle rules stack (26 Dec 11:52 UTC)
Merge order: #511, #514, #519, then a fourth PR (bleeding, medi-kits, turn-based recovery; touches battle.cpp updateTBBegin/endTurn, aequipment.cpp, equipment extractor).
HOLD #519 until thread T-01a2b1d9-2472-74d9-9a62-27e6ab1bd558 reports the full suite over all three. Never add stacked PRs to merge-list.txt before their base is develop.

## City models (26 Dec 11:56 UTC)
Merge in this order, each stacked on the one before: #501@8deddb3e5 (in merge-list.txt), then #517, then #520. If GitHub refuses the rebase, rebase the branch on develop; only duplicate commits should drop. Thread T-01a2b1e4-0f5a-73ea-86ca-0bb03028e618 merges them itself while it is alive. A fourth batch is on khallmark/city-ground-heaps, under review, no PR.
Order: #511 before #510 (conflict in tests/test_battle_original_rules.cpp) and before #512 (conflict in 04-engine-fidelity.md and evidence/resolved-facts.md); rebase those two after it.

## 11:58 UTC
#509 is ready, its thread asked for it on merge-list.txt. #495 (demo tour) rebases after #509 (mainmenu.form) and #505 (playground/controls.js). #505 (web Toronto ruins) is merged by its thread; khallmark/toronto-traffic follows it.
Release note: after a player turns on the 3D mod, the city opens in Classic while 3D prepares, then changes by itself (up to 90 s without a graphics card).

## 12:02 UTC
City order #501, #517, #520, #526. Merge only #501 and #517 until T-01a2b1e4-0f5a-73ea-86ca-0bb03028e618 writes again (#520 failed Lint, both heads will change).
#495 at 2c25a022d: DO NOT MERGE. Rebase after #509 and #505. In mainmenu.form keep both buttons (BUTTON_DEMO is the tour's). Its thread asked Kevin for permission to force-push. Unproven: the "battles are skipped" test, native CI, all 66 native shots, 99 of 108 web shots, comparison with develop.
#521 landed (validate.mjs crash fixed; merged before its CI, approved by the Space).

## About 12:00 UTC
#504 (surfaces, draft): the Space asked me to watch, mark ready and merge it when every check passes; it is on merge-list.txt. AFTER IT LANDS rebuild battle packs and the 3D module together.
Raid crash fixes: branch fix/battle-crashes-after-511 (on #511's head 4e71a2e61): f97afe0ba = #510 rebased, 61b9af261 = #525 (AI uses an item it no longer holds). After #511 lands: cherry-pick both onto develop through one PR, run ctest, merge, close #510 and #525 as replaced. #514 matters: with it, raid rehearsals disabled alien buildings for the first time.
Campaign driver: campaign/battle-command at cc7463c3f, no PR.

## About 12:00 UTC
Battle order: #511, #514, #519, #524. HOLD #519 and #524 until T-01a2b1d9-2472-74d9-9a62-27e6ab1bd558 sends its combined test result. The raid fixes (#510, #525) conflict only in tests/test_battle_original_rules.cpp; keep both sets of tests.
#517 conflicts with develop since #501 landed; rebase in worktree /home/user/workspace/city517.

## About 12:00 UTC
#528@bd3f9e47 replaces #517, #520, #526 (closed). Its reviews passed; on merge-list.txt.

## About 12:00 UTC
Hold on #519 and #524 lifted: 87 of 87 tests pass on 40587308 (all four battle PRs together). After #511 lands, build ONE branch from develop with the commits of #514, #519, #524, then f97afe0ba and 61b9af261, then #512; run ctest; one PR replaces them all.

## Windows, about 12:00 UTC
The untouched package on a GitHub machine ends with "No functional renderer found": expected, that machine has no OpenGL driver and the game window needs desktop OpenGL (ANGLE is only for the 3D module). Comparing Mesa drivers in the Try Windows run.

## 26 Dec, 12:05 UTC: MERGING HANDED OVER
Thread T-01a2b23c-79bc-75e4-b60f-f202d4f6d8ff merges now. Do not start merge-green here again until merging is handed back.

Do not merge branch fix/mod-list-copies: it waits for a decision by Kevin.
0103ee23b: no CI subscription (I deleted the automatic one for this branch); check with: gh run list --branch khallmark/downloads

Windows, 12:22 UTC: the download from run 51939626023 passed Classic and 3D with GALLIUM_DRIVER=llvmpipe. Mesa default driver calls exit() in SwapBuffers, not our bug. TODO in the README of the downloads (with the next push of #494): needs an OpenGL driver; 3D switch under Mods.
Worktree trywin has local edits (no debugger step, patient keyup). Push it with a new run ID in tools/try_run.txt to test the next Windows package.
Overspawn PR (alien growth thread) adds a vehicle type: extract the data again after it lands; the Downloads workflow does so by itself.
Sliding doors swing in live 3D: groundgl.cpp spin reset comes after map.loose. Owner of the fix: T-01a2b1e4-7700. #536 landed 12:40 (aeebf84fa). #541 duplicates it. Round 5 passed at 93712e122 + #536; Mods switch passed (modswitch.py classic OUT 354,258). Testing packages of Downloads run 51947467597 (f7690e353).
#505 landed 12:41 (fb352fcc1); #495 can rebase now (conflict in playground/controls.js), its thread does it on a new branch. #540 green, waits for #530.
#504 landed 12:42:57 (bd9258dfd), #515 and #518 too. #528: the merger rebuilds it on a new branch. Round 6 (/tmp/play6) starts by itself after /tmp/lin2out-done. Mac package of run 51947467597 to test on the Mac satellite.
#531, #539, #532 landed. #534 needs a new branch (its thread). #495 replaced by draft #542, held until its thread marks it ready. ground/library.test.mjs fails now and then with clock 14.3 instead of 0 (runs 51941024223, 51947144829 attempt 1): real race, being traced in ground/viewer.js.
#494 rebased onto 355ff2771 and pushed; packages of f7690e353 passed on Linux, Mac and Windows, 3D and Classic. CRASH REPORT: segfault in native live 3D Alien Dimension after minutes of camera moves, see T-01a2b1f3-7a5e-7023-a5b7-bdff112f6649; the release thread took it.

## Data must be extracted again after #557 (Overspawn)
#557 (head 92e55af3, with the backup merger) adds a vehicle type to the extracted data. With old data there is no
Overspawn, and Motherships on that mission go home. After it merges: extract again in every round and package, then
check that the vehicle is in the extracted data. #530 needs the same for its tilesets. Its thread
(T-01a2b1d8-4ea6-7279-88d4-ccf561550709) says older saves still load; play them again to confirm.
Touches gamestate.cpp, vehicle.cpp, vehiclemission.cpp, gamestate_serialize.xml, tileplugin.cpp, vehicle extractor.

## State at 13:30 UTC, 26 December
- Round 6 (355ff2771) passed. Round 7 is develop with #551, #557, #544, #545; out /tmp/play7.
- The Alien Dimension crash was a copy of tiles.so over a running game. overwrite.sh proves it (inplace crashes, rename does not).
- Mac: 72 views without a crash. Memory grows only with screenshots, about 10 MB each (~/ac/mem2.sh).
- #567 (downloads) and #564 (slider test) merged.
- After #567's packages build: check that the .command and .sh files in them are executable.
- Extraction and packs are fresh in every round (build.sh) and in every Downloads run.
- Alien Dimension: #561 landed (f07b74468), after round 7's revision. #573 is next (city-alien.bin 9.72 to 11.43 MB), then one last PR. Look at the Alien Dimension in 3D once they are in; fly.save in aliencrash/x opens it.
- #570 changes the save format. Round 8 must include it and load all saves in saves/r1 to r7. Release notes collect in RELEASE_NOTES_DRAFT.md.
- #574 (city collapse) adds save fields. After it lands: load all older saves, and shoot down a city building in 3D and in Classic, with OriginalCollapse on and off.
- Build downloads of develop: gh workflow run downloads.yml --ref develop. Then play all three packages.
- #578 (enemy craft and alien attacks fire from the right place) needs both live3d models.dat packs baked after it. The game does not warn about an old craft pack. After it lands, compare the craft pack in the final packages with a fresh `uv run tools/bake_live3d.py` from the same commit (sha256).
- City buildings: draft #546 (never merge it) becomes new PRs after #556, from T-01a2b1e4-0f5a-73ea-86ca-0bb03028e618. Tell that thread if another PR changes toronto.bin, models/toronto or scenes/city-*.bin before then; it must export them again. At 13:42 no other mergeable PR did, except #556 itself.
- Before the final downloads: change tools/downloads/README.txt from 'Run "Prepare 3D battles" once' to say it must run again after every update. The prepared packs live in the player's settings folder and stay there from an older build; the game then says "3D battle packs are outdated". Put it in one pull request with any other README changes, because each change there builds all three packages.
- Materials: #504 and #550 merged; #553 is the last, after #556.
- #579 replaces #572. Merger guards the city files for the joined PRs.
- Round 7 (64069639e) passed. Round 8 is out /tmp/play8. Linux package of run 51955188295 (67767468c) plays into /tmp/lin8.

## City collapse step (asked for by the Space, 13:50 UTC)
Nobody has watched #574's city collapse in native live 3D. Once on a build with #574 (round 8, 8b99c24b5), and again on the
first build that also has #553: damage a city building in live 3D until part of it falls. Look at the falling columns, the
rubble and the walls behind, and check that the game keeps running. Take pictures before, during and after, and compare with
Classic. Saving in the middle of a collapse is already tested on #574. Do not hold the downloads for it.
- Round 9 (first with #575, d73d6575d): also open a 3D battle on 40SPAWN, the Spawning Chamber, and look at the fence of energy bars. Paler than the sprites is known.
- #553, #556, #575 and #578 are in c6abdcfff. Round 9 must be at least that: collapse step with #553, 40SPAWN energy bars, both model packs fresh.
- Craft pack check after #578: `grep -ac '^port ' models.dat` is 30 (0 before #578). Expected for c6abdcfff: craft sha256 896bb66ae4791dac5065a2bdde92737f953d919f2522c9c125d949c910144161, battle 10e6d06cea8e3fda93d57067765a649443e0db7de9f9f71396c9df18f6880674. Check the packs inside the final packages the same way. build.sh stops on an old craft pack.
- Linux and Mac packages of run 51955188295 (67767468c) passed 3D and Classic. Windows run 51957006012.
- Untested by the materials thread: real graphics card, frame times, fresh city damage with #553.
- On the Mac the collapse click did not reach the building (nothing fell). Find out why (Retina scale?) before relying on it there.
- #571 merged (a38a37dfa). Round 9 should include it, and #585 if it has landed.
- Round 8 (8b99c24b5) passed. Collapse step FAILED in live 3D: falling columns are not drawn, because tileplugin.cpp reads City::activeScenery and #574 keeps them in City::fallingColumns. Sent to the destruction thread T-01a2b1d9-e0ea-73d2-bc3d-0303b6ba47fb with pictures. Repeat collapse.sh when the fix lands; "3D view saw falling parts" must pass.
- Round 9 runs by chain.sh: round, collapse step, then onemap.py 40SPAWN (/tmp/play9-spawn.log).
- Kevin sees two rule changes he can veto: #580 incursions (merged; undoing needs a revert) and, when ready, #587 ten battle rules.

## Never run sudo
Kevin's permission guard stops the thread until he answers in person. That includes `sudo dmesg`.
For memory use `free -m` and the log of the process. `provision.sh` needs sudo, so ask first.

## Size of the web viewer (GitHub Pages allows 1 GB)
The size GitHub shows for the github-pages artifact is compressed. Real size: download the artifact and sum `tar -tv` of artifact.tar.
b0774e4f0 = 843 MB. Keep it under 970 MB (Space lead). The merger enforces it. Order: joined city PR (city-wip/land, about +13 MB), then #595 rebased without its City commit (about +100 MB).
models/first (112 MB) holds earlier model versions for the Models page. Only Kevin may drop it.
Free disk before a round: old /tmp/playN folders are safe to delete once their saves are in saves/.

## Rounds from 11 on
`round-at.sh OUT REF && collapse.sh OUT`, and `after.sh OUT` in a second service: it waits, then fights a skirmish to the end (`fight.py`, 3D and Classic) and opens 40SPAWN (`onemap.py`). In 3D without a graphics card a fight needs about 20 minutes.
Round 11 was #599 at bd261c84c: all passed; the 3D fight ran out of time with one alien hiding. #599 gets a new head (with #604 inside) and must be played again.
Merge order agreed 15:50 UTC 26 Dec: #603, #605, #606 (packs the web models, 843 to 774 MB), #599 new head, #595 rebased.
- Round 13 must hold #608 (f89436e45): in the 3D fight, compare the smoke and the frame rate with round 12, which still has the old smoke. Same alien force.
- Linux, Mac and Windows packages of run 52002645588 (ee46b212c) passed 3D and Classic; the collapse passed on the Mac too. Windows run 52006768857. SDL calls Alt 'Left Option' on a Mac: that is why the collapse test failed there before. A fresh Mac needs nothing but mac-play.sh.
