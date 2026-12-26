#!/bin/bash
# After a round: fight a battle in 3D and Classic, then open the 40SPAWN map. Usage: after.sh OUT (waits for OUT-collapse-done)
D=/home/user/workspace/repo/.amp/in/orb-backup
until [ -f $1-collapse-done ]; do grep -qs BUILD_FAILED $1-done && exit; sleep 5; done
timeout 900 xvfb-run -a -s "-screen 0 1280x960x24" python3 $D/night.py live3d $1/night $1/live3d/city.save > $1-night.log 2>&1; echo "exit $?" >> $1-night.log
for m in live3d classic; do timeout 1500 xvfb-run -a -s '-screen 0 1280x960x24' python3 $D/fight.py $m $1/fight-$m 0 1300 > $1-fight-$m.log 2>&1; echo "exit $?" >> $1-fight-$m.log; done
timeout 900 xvfb-run -a -s '-screen 0 1280x960x24' python3 $D/onemap.py live3d $1/spawn 40SPAWN > $1-spawn.log 2>&1; echo "exit $?" >> $1-spawn.log
echo DONE > $1-after-done
