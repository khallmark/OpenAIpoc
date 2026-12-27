#!/bin/bash
export OA_WHICH=base OA_MODS=$HOME/private/base/mods-diag; cd /home/user/workspace/repo
for s in corner ramp-down; do python3 -u .amp/in/orb-backup/agree.py $s.save 345 base-$s > /tmp/agree-base-$s.log 2>&1; done; echo finished
