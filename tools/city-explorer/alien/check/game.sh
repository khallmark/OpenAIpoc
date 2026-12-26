#!/bin/bash
# game.sh SAVE CITY_ALIEN_BIN [classic]: start the game on :87, install that scene, wait until 3D is active, pause.
cd /home/user/workspace/repo; H="python3 tools/oa_harness.py"; G=$HOME/private/game; M=$G/data/mods/live3d
SAVE=$1; BIN=$2; MODE=${3:-live3d}
amp orb service stop oa-game >/dev/null 2>&1; sleep 1
[ "$MODE" = live3d ] && { cp ${GAME:-$HOME/g-build}-o2/mods/live3d/{tiles.so,modinfo.xml,toronto.bin} $M/; cp "$BIN" $M/city-alien.bin; sha256sum "$BIN" $M/city-alien.bin; }
MODS=base:live3d; R=--Game.TileRenderer=live3d; [ "$MODE" = classic ] && { MODS=base; R=; }
[ -S /tmp/.X11-unix/X87 ] || { amp orb service start oa-display --command 'Xvfb :87 -screen 0 1024x640x24' >/dev/null; sleep 2; }
sleep 1
amp orb service start oa-game --command "env DISPLAY=:87 SDL_VIDEODRIVER=x11 LIBGL_ALWAYS_SOFTWARE=1 MALLOC_ARENA_MAX=2 ${GAME:-$HOME/g-build}/bin/OpenApoc --Framework.Data=$G/data --Framework.CD=$HOME/private/ref/cd.iso --Game.ModPath=$G/data/mods --Game.Mods=$MODS $R --Game.Load=$SAVE --Config.Save=0 --Config.Read=0 --Game.SkipIntro=1 --Framework.AudioBackends=null --Framework.Screen.Mode=windowed --Framework.Screen.Width=1024 --Framework.Screen.Height=640 --Framework.Harness.Enable=1 --Framework.Harness.Port=17321 --Logger.dialogLevel=0 --Framework.RenderFPS=20 --Logger.FileLevel=3" >/dev/null 2>&1
for i in $(seq 90); do sleep 1; $H status 2>/dev/null | grep -q CityView && break; done
$H "control BUTTON_SPEED0 click"; $H "control BUTTON_TAB_2 click"
want=1; [ "$MODE" = classic ] && want=0
for i in $(seq 60); do $H "gs view3d" 2>/dev/null | grep -q "active=$want" && break; sleep 1; done
echo "after $i polls: $($H 'gs view3d')"; $H status
