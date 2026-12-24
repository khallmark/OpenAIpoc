#!/bin/bash
cd /home/user/workspace/repo; S="python3 -u .amp/in/orb-backup/see2.py"; rm -f /tmp/p9.done
$S start.save p9-valk 313 45,30,6 225,30,6 0,15,6 45,15,9
$S corner.save p9-corner 345 225,30,6 45,15,6 225,15,6 90,9,6
$S under.save p9-under 345 45,30,6 0,30,6 45,15,6 225,15,6
echo DONE > /tmp/p9.done; sleep 3
