#!/bin/bash
cd /home/user/workspace/repo; A=.amp/in/orb-backup; export PATH="$HOME/.local/bin:$PATH"; [ -f /tmp/before.done ] && sleep infinity
$A/b.sh
python3 -u $A/fall2.py front-old 45 15 6 790 478 > /tmp/bf-front.log 2>&1
python3 -u $A/fall2.py behind-old 225 15 6 101.5,88.5,3.5 > /tmp/bf-behind.log 2>&1
echo done > /tmp/before.done; sleep infinity
