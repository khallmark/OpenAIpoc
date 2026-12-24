#!/bin/bash
# close.sh SAVE OUT [turn seconds]: selected car close up, paused.
cd /home/user/workspace/repo; H="python3 tools/oa_harness.py"
OA_FPS=10 .amp/in/orb-backup/look.sh $1
for i in $(seq 60); do $H "gs view3d" 2>/dev/null| grep -q active=1 && break; sleep 1; done
$H "move 511 260" >/dev/null; $H "click 345 568" >/dev/null; $H "gs centre_on_selected" >/dev/null
for i in 1 2 3 4 5 6 7; do $H "scroll 511 320 1" >/dev/null; sleep .3; done; $H "gs centre_on_selected" >/dev/null; sleep 4
[ -n "$3" ] && { $H "keydown E" >/dev/null; sleep $3; $H "keyup E">/dev/null; sleep 3; }
$H "screenshot $HOME/private/runs/$2.png" >/dev/null; $H "gs view3d"
