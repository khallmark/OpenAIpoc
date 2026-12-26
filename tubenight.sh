#!/bin/bash
# tubenight.sh: people tubes at 21:00 in the native game, with the module before and after the fix. Then the web viewer.
cd /home/user/workspace/repo; B=.amp/in/orb-backup; M=$HOME/private/ref/data/mods/live3d; O=$HOME/private/shots/tubes; mkdir -p $O
for v in before new; do
 amp orb service stop oa-game >/dev/null 2>&1; cp $HOME/private/mods-$v/* $M/
 bash $B/look87.sh $HOME/private/ref/city5-night.save
 for i in $(seq 40); do python3 tools/oa_harness.py "gs view3d" | grep -q active=1 && break; sleep 1; done
 timeout 150 python3 $B/goto.py 40.5 93.5 2 45 25 4 $O/$v.png </dev/null
done
amp orb service stop oa-game >/dev/null 2>&1; echo GAMEDONE
bash $B/siteshots.sh
