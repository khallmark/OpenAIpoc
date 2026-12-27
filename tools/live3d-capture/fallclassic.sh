#!/bin/bash
cd /home/user/workspace/repo; rm -f ~/private/runs/colcl*
OA_MODS=base OA_FPS=20 .amp/in/orb-backup/look.sh ~/private/runs/demo-6223218.save; sleep 2
python3 .amp/in/orb-backup/collapse.py colcl 470 440 25
cd ~/private/runs; python3 ~/workspace/repo/tools/oa_city_compare.py traces colcl.trace col3d.trace; python3 ~/workspace/repo/tools/oa_city_compare.py saves colcl.save col3d.save; echo PAIRDONE
