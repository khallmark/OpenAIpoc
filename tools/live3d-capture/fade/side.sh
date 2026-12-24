#!/bin/bash
cd /home/user/workspace/repo; A=.amp/in/orb-backup; [ -f /tmp/side.done ] && sleep infinity
python3 -u $A/fall3.py side-old 0 15 6 100 500 > /tmp/side.log 2>&1; echo done > /tmp/side.done; sleep infinity
