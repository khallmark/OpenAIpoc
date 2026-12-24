#!/bin/bash
# lit.sh SAVE NAME: capture classic angle (rain), clear, plain, and close views of one paused save.
cd /home/user/workspace/repo; H="python3 tools/oa_harness.py"; O=~/private/runs/lit; mkdir -p $O
OA_FPS=10 .amp/in/orb-backup/look.sh $1
for i in $(seq 60); do $H "gs view3d" | grep -q active=1 && break; sleep 1; done
$H "move 511 320" >/dev/null; k(){ $H "keydown $1" >/dev/null; $H "keyup $1" >/dev/null; sleep ${2:-2.5}; }
s(){ $H "screenshot $O/$2-$1.png" >/dev/null; }
sleep 3; $H "gs view3d"; $H "gs time"; s rain $2
k K; k K; s clear $2; k L; s plain $2; k L; k K
$H "gs centre_on_selected" >/dev/null; for i in 1 2 3 4; do $H "scroll 511 320 1" >/dev/null; sleep .4; done; sleep 3; s near $2
$H "keydown F" >/dev/null; sleep 4; $H "keyup F" >/dev/null; sleep 2; s street $2; $H "gs view3d"
grep -i "live 3d\|shader" $(ls -t ~/.local/share/OpenApoc/*.log /tmp/oa*.log 2>/dev/null | head -2) | tail -3
