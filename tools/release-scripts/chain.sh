#!/bin/bash
# One round on develop, then the 40SPAWN battle. Usage: chain.sh OUT
D=/home/user/workspace/repo/.amp/in/orb-backup
$D/round.sh $1
timeout 900 xvfb-run -a -s '-screen 0 1280x960x24' python3 $D/onemap.py live3d $1/spawn 40SPAWN > $1-spawn.log 2>&1; echo "exit $?" >> $1-spawn.log
