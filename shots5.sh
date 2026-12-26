#!/bin/bash
# shots5.sh DIR: native views of city 5 where the new parts are densest.
B=/home/user/workspace/repo/.amp/in/orb-backup; O=$HOME/private/shots/$1; mkdir -p $O
bash $B/look87.sh $HOME/private/ref/city5.save; sleep 6
python3 /home/user/workspace/repo/tools/oa_harness.py "gs view3d"
while read n x y z yaw; do timeout 100 python3 $B/goto.py $x $y $z $yaw 30 5 $O/$n.png; done <<'L'
rubble 70.5 75.5 1 45
heaps 56.5 69.5 1 45
sheds 36.5 91.5 1 45
supports 57.5 47.5 1 45
arches 92.5 37.5 5 45
flyovers 103.5 47.5 4 45
bridges 35.5 47.5 4 45
streets 32.5 31.5 1 45
hills 111.5 83.5 1 45
L
echo SHOTSDONE
