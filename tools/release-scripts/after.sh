#!/bin/bash
# After a round: the city at night, three battle maps, then a full battle in 3D and Classic. Usage: after.sh OUT (waits for OUT-collapse-done)
D=/home/user/workspace/repo/.amp/in/orb-backup
until [ -f $1-collapse-done ]; do grep -qs BUILD_FAILED $1-done && exit; sleep 5; done
X() { local t=$1 log=$2; shift 2; timeout $t xvfb-run -a -s '-screen 0 1280x960x24' python3 "$@" > $log 2>&1; echo "exit $?" >> $log; }
X 900 $1-night.log $D/night.py live3d $1/night $1/live3d/city.save
for w in 40SPAWN 57UFO7 08PORT 51UFO1; do X 900 $1-map-$w.log $D/onemap.py live3d $1/map-$w $w; done
for m in live3d classic; do X 1500 $1-fight-$m.log $D/fight.py $m $1/fight-$m 0 1300; done
echo DONE > $1-after-done
