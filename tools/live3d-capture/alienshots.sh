cd /home/user/workspace/repo; B=.amp/in/orb-backup; S=~/private/runs/alien; H="python3 tools/oa_harness.py"
w(){ for i in $(seq 40); do $H "gs view3d" | grep -q active=1 && break; sleep 1; done; }
C=$B/alien/handoff/scripts/center.py
for s in alien wrecked settled damaged; do
 bash $B/look87.sh $S/$s.save; w; $H "gs view3d"; $H "screenshot $S/$s-3d-open.png"
 OA_MODS=base bash $B/look87.sh $S/$s.save; sleep 2; $H "screenshot $S/$s-classic-open.png"
done
bash $B/look87.sh $S/alien.save; w
echo "== gate"; python3 -u $B/gatecross.py 310 alien-gate 92.5 45.5 9.5 3 100 45 30 1.4; $H "gs interceptors" | cut -c1-260
echo SHOTSDONE
