#!/bin/bash
# runall.sh : every held-frame capture, one game at a time. Stays alive at the end: orb services restart when their command exits.
B=/home/user/workspace/repo/.amp/in/orb-backup; cd $B/../../..
run() { # BUILD NAME SCRIPT
  BUILD=oa-$1 timeout 900 python3 $B/livefx.py $B/police-line.save 17321 $B/$3 > /tmp/r_$2.log 2>&1; echo "$2 $? $(grep -c '^OK active=1' /tmp/r_$2.log)" >> /tmp/runall.log; cp /tmp/oa-fx-${3%.py}.log /tmp/r_$2.game.log; }
: > /tmp/runall.log
for v in base trial; do
  TAG=$v run $v shots-$v l_shots.py
  for w in "HEAVY_LAUNCHER_HE_MISSILE launch" "MEGAPOL_SMOKE_GRENADE smoke"; do set -- $w
    WEAPON=$1 NAME=$v-$2 SPOT=22,27,1 DT=8 END=200 NOCL=$([ $v = trial ] && echo 1) run $v $v-$2 l_step.py; done
done
touch /tmp/runall.done; sleep infinity
