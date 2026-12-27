#!/bin/bash
# clicks.sh: see-versus-click runs, one game at a time. Results in /tmp/agree-*.log
cd /home/user/workspace/repo; A=.amp/in/orb-backup/agree.py; N=$HOME/private/ref/data/mods-diag; B=$HOME/private/base/mods-diag
OA_MODS=$N python3 -u $A corner.save 345 new-corner > /tmp/agree-new-corner.log 2>&1
OA_MODS=$N python3 -u $A ramp-down.save 345 new-ramp > /tmp/agree-new-ramp.log 2>&1
OA_MODS=$N python3 -u $A launch-1.save 313 new-fly > /tmp/agree-new-fly.log 2>&1
OA_WHICH=base OA_MODS=$B python3 -u $A ramp-down.save 345 base-ramp > /tmp/agree-base-ramp.log 2>&1
OA_WHICH=base OA_MODS=$B python3 -u $A launch-1.save 313 base-fly > /tmp/agree-base-fly.log 2>&1
echo ALLDONE > /tmp/clicks.done
