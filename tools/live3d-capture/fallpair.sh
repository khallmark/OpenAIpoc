#!/bin/bash
# Same collapse in 3D and in Classic: ~/private/runs/col3d.* and colcl.*
cd /home/user/workspace/repo; S=~/private/runs/demo-6223218.save; H="python3 tools/oa_harness.py"
OA_FPS=20 .amp/in/orb-backup/look.sh $S; for i in $(seq 60); do $H "gs view3d" | grep -q active=1 && break; sleep 1; done
python3 .amp/in/orb-backup/collapse.py col3d 470 440 25
OA_MODS=base OA_FPS=20 .amp/in/orb-backup/look.sh $S; sleep 2
python3 .amp/in/orb-backup/collapse.py colcl 470 440 25
cd ~/private/runs; python3 ~/workspace/repo/tools/oa_city_compare.py traces colcl.trace col3d.trace; python3 ~/workspace/repo/tools/oa_city_compare.py saves colcl.save col3d.save; echo PAIRDONE
