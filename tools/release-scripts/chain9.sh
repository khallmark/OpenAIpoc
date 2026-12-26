#!/bin/bash
while [ ! -f /tmp/play8-collapse-done ]; do sleep 5; done
nice -n 5 /home/user/workspace/repo/.amp/in/orb-backup/round.sh /tmp/play9
xvfb-run -a -s '-screen 0 1280x960x24' python3 /home/user/workspace/repo/.amp/in/orb-backup/onemap.py live3d /tmp/play9/spawn 40SPAWN > /tmp/play9-spawn.log 2>&1; echo "exit $?" >> /tmp/play9-spawn.log
sleep infinity
