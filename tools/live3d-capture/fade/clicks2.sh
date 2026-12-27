#!/bin/bash
# clicks2.sh: after clicks.sh. A car under the overpass, and orders from turned and low angles.
cd /home/user/workspace/repo; A=.amp/in/orb-backup; N=$HOME/private/ref/data/mods-diag; B=$HOME/private/base/mods-diag
while [ ! -f /tmp/clicks.done ]; do sleep 3; done
OA_MODS=$N python3 -u $A/agree.py under.save 345 new-under > /tmp/agree-new-under.log 2>&1
OA_WHICH=base OA_MODS=$B python3 -u $A/agree.py under.save 345 base-under > /tmp/agree-base-under.log 2>&1
OA_MODS=$N python3 -u $A/orders.py corner.save 345 > /tmp/orders-corner.log 2>&1
OA_MODS=$N python3 -u $A/orders.py ramp-down.save 345 > /tmp/orders-ramp.log 2>&1
echo ALLDONE > /tmp/clicks2.done
