#!/bin/bash
cd /home/user/workspace/repo; OA_FPS=2 .amp/in/orb-backup/look.sh ~/private/ref/corner.save
for i in $(seq 40); do sleep 1; python3 tools/oa_harness.py "gs view3d" | grep -q active=1 && break; done
python3 .amp/in/orb-backup/pick2.py > /tmp/pick2.log 2>&1
