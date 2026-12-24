#!/bin/bash
# alook.sh SAVE [args]: play a save on the test display, wait for the city, pause.
cd /home/user/workspace/repo; H="python3 tools/oa_harness.py"
amp orb service stop oa-game >/dev/null 2>&1; sleep 1
amp orb service start oa-game --command "env ${FOGTIME:+FOGTIME=1} ${NOFOG:+NOFOG=1} OA_DISPLAY=:87 OA_FPS=${OA_FPS:-20} ${OA_MODS:+OA_MODS=$OA_MODS} $PWD/.amp/in/orb-backup/game.sh $*" >/dev/null 2>&1
for i in $(seq 50); do sleep 1; $H status 2>/dev/null | grep -q CityView && break; done
$H "control BUTTON_SPEED0 click" >/dev/null; $H "control BUTTON_TAB_2 click" >/dev/null
