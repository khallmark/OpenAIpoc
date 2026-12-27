#!/bin/bash
# pairs.sh: same place and hour in the game and the web viewer. Outputs ~/private/runs/lit/{game,web}HOUR.png
cd /home/user/workspace/repo; R=~/private/runs/lit; H="python3 tools/oa_harness.py"
for h in 12 18.5 21; do
 OA_FPS=10 .amp/in/orb-backup/look.sh $R/h$h.save
 for i in $(seq 40); do $H "gs view3d" | grep -q active=1 && break; sleep 1; done
 $H "move 20 20" >/dev/null; sleep 3; $H "screenshot $R/game$h.png" >/dev/null
 $H "keydown L" >/dev/null; $H "keyup L" >/dev/null; sleep 3; $H "screenshot $R/off$h.png" >/dev/null
 agent-browser open "http://localhost:8899/?map=1&view=1995.5,2288,32,0.785398,0.523599,1.41421&hour=$h&weather=1&storm=0&fixed=0" >/dev/null
 sleep 9
 agent-browser eval "for(const e of document.body.children)if(!e.querySelector('canvas')&&e.tagName!='CANVAS'||e.id=='nav')e.style.visibility='hidden';for(const q of ['#map','header','footer','#study','#nav','#camera','aside'])document.querySelectorAll(q).forEach(e=>e.style.visibility='hidden')" >/dev/null
 sleep 1; agent-browser screenshot $R/web$h.png >/dev/null; echo done $h
done
echo ALL
