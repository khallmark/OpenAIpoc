#!/bin/bash
# p11.sh: rebuild the shaders, then pictures, a collapse, reuse and the clip.
cd /home/user/workspace/repo; export PATH="$HOME/.local/bin:$PATH"; A=.amp/in/orb-backup; rm -f /tmp/p11.done
$A/b.sh; tail -1 /tmp/oa-build-b.log; $A/diag.sh > /tmp/diag.log 2>&1; grep 'model hook' /tmp/diag.log | cut -c1-14
python3 -u $A/collapse.py
python3 -u $A/reuse.py
V="45,30,6 225,30,6 0,15,6 45,15,9"; C="225,30,6 45,15,6 225,15,6 135,30,6"
python3 -u $A/see2.py launch-1.save a-fly 313 $V; OA_WHICH=base python3 -u $A/see2.py launch-1.save b-fly 313 $V
python3 -u $A/see2.py corner.save a-corner 345 $C; OA_WHICH=base python3 -u $A/see2.py corner.save b-corner 345 $C
python3 -u $A/see2.py under.save a-under 345 45,30,6 0,30,6 45,15,6 225,15,6
python3 -u $A/motion.py corner.save 345 corner
echo DONE > /tmp/p11.done; sleep infinity
