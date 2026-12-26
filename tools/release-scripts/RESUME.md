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
