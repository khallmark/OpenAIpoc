#!/bin/bash
# fit.sh NAME SAVE: close view of the selected Stormdog at the classic angle and from behind.
cd /home/user/workspace/repo; H="python3 tools/oa_harness.py"
.amp/in/orb-backup/look.sh $2
for i in $(seq 40); do $H "gs view3d" | grep -q active=1 && break; sleep 1; done
$H "gs centre_on_selected"; for i in 1 2 3 4; do $H "scroll 512 320 3" >/dev/null; sleep .5; done
$H "gs centre_on_selected"; sleep .5; $H "gs view3d"; $H "screenshot /tmp/fit-$1.png"
