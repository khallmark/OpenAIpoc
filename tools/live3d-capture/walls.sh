cd /home/user/workspace/repo; M=~/private/ref/data/mods/live3d
for v in openwalls new; do cp /tmp/tiles-$v.so $M/tiles.so
OA_FPS=20 .amp/in/orb-backup/look.sh ~/private/runs/demo-6223218.save; for i in $(seq 60); do python3 tools/oa_harness.py "gs view3d" | grep -q active=1 && break; sleep .5; done
sed "s/WW/$v-/g" .amp/in/orb-backup/street_fall2.py > .amp/in/orb-backup/sf_$v.py; timeout 200 python3 .amp/in/orb-backup/sf_$v.py; done; echo WALLSDONE
