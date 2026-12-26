#!/bin/bash
# nightshots.sh DIR: galleries at 21:00 in the running native game. Its tiles are those of CITYMAP5 plus 20.
O=$HOME/private/shots/$1; mkdir -p $O; cd /home/user/workspace/repo
while read n x y z yaw zoom; do timeout 150 python3 .amp/in/orb-backup/goto.py $x $y $z $yaw 25 $zoom $O/$n.png </dev/null; done <<'L'
g45 112.5 99.5 3 45 3
g225 78.5 26.5 3 225 3
L
echo NIGHTDONE
