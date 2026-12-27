#!/bin/bash
# cmp271.sh: same saves and views in our build (twice, as a control) and the merged #271 build. Clear weather, so pixels can match.
cd /home/user/workspace/repo; H="python3 tools/oa_harness.py --port 17322"; R=~/private/runs/271; mkdir -p $R
M=~/private/mods271; rm -rf $M; mkdir -p $M; cp -as ~/private/ref/data/mods/. $M/; rm $M/live3d/tiles.so; cp ~/oa-271-o2/mods/live3d/tiles.so $M/live3d/
run(){ # NAME GAME MODS HOUR
 sed "s#Port=17321#Port=17322#; s#ModPath=\$REF/data/mods#ModPath=$3#; s#./build/bin/OpenApoc#$2/bin/OpenApoc#" .amp/in/orb-backup/game.sh > /tmp/game271.sh; chmod +x /tmp/game271.sh
 amp orb service stop oa-271 >/dev/null 2>&1; sleep 1
 amp orb service start oa-271 --command "env OA_DISPLAY=:87 OA_FPS=10 /tmp/game271.sh $HOME/private/runs/lit/h$4.save" >/dev/null 2>&1
 for i in $(seq 60); do sleep 1; $H status 2>/dev/null | grep -q CityView && break; done
 $H "control BUTTON_SPEED0 click" >/dev/null; $H "control BUTTON_TAB_2 click" >/dev/null
 for i in $(seq 60); do $H "gs view3d" | grep -q active=1 && break; sleep 1; done
 key(){ $H "keydown $1" >/dev/null; $H "keyup $1" >/dev/null; sleep 1; }
 $H "move 20 20" >/dev/null; sleep 2; $H "screenshot $R/$1-$4-rain.png" >/dev/null
 key K; key K; sleep 3; $H "screenshot $R/$1-$4-wide.png" >/dev/null
 key L; sleep 2; $H "screenshot $R/$1-$4-off.png" >/dev/null; key L
 $H "gs centre_on_selected" >/dev/null; for i in 1 2 3 4; do $H "scroll 511 320 1" >/dev/null; sleep .3; done; $H "move 20 20" >/dev/null; sleep 4; $H "screenshot $R/$1-$4-near.png" >/dev/null
 echo "$1 $4 $($H 'gs view3d')"
 P=$(pgrep -f "$2/bin/OpenApoc" | tail -1); grep -o '[^ ]*live3d/tiles.so' /proc/$P/maps | sort -u
}
for h in 12 18.5 21; do run a ~/oa-build ~/private/ref/data/mods $h; run b ~/oa-build ~/private/ref/data/mods $h; run new ~/oa-271-build $M $h; done
amp orb service stop oa-271 >/dev/null
for h in 12 18.5 21; do for v in wide off near; do echo "$h $v control=$(magick compare -metric AE $R/a-$h-$v.png $R/b-$h-$v.png null: 2>&1) new=$(magick compare -metric AE $R/a-$h-$v.png $R/new-$h-$v.png null: 2>&1)"; done; done
echo COMPARED
