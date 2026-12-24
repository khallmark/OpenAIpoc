#!/bin/bash
# fix.sh: the two collapses, in front of and behind the cutaway.
cd /home/user/workspace/repo; A=.amp/in/orb-backup; export PATH="$HOME/.local/bin:$PATH"; [ -f /tmp/fix.done ] && sleep infinity
python3 -u $A/fall2.py front 45 15 6 790 478 > /tmp/fix-front.log 2>&1
python3 -u $A/fall2.py behind 225 15 6 101.5,88.5,3.5 > /tmp/fix-behind.log 2>&1
echo done > /tmp/fix.done; sleep infinity
