#!/bin/bash
# game.sh SAVE [game args...]: run the game on the orb desktop, 3D mod on by default.
REF=$HOME/private/ref; SAVE=$1; shift
export DISPLAY=${OA_DISPLAY:-:0} SDL_VIDEODRIVER=x11 LIBGL_ALWAYS_SOFTWARE=1 MALLOC_ARENA_MAX=2
cd /home/user/workspace/repo/.amp/in/orb-backup
exec ./build/bin/OpenApoc --Framework.Data=$REF/data --Framework.CD=$REF/cd.iso --Game.ModPath=$REF/data/mods \
 --Game.Mods=${OA_MODS:-base:live3d} $([ -n "$OA_MODS" ] || echo --Game.TileRenderer=live3d) --Game.Load=$SAVE --Config.Save=0 --Config.Read=0 --Game.SkipIntro=1 \
 --Framework.AudioBackends=null --Framework.Screen.Mode=windowed --Framework.Screen.Width=1024 --Framework.Screen.Height=640 \
 --Framework.Harness.Enable=1 --Framework.Harness.Port=${OA_PORT:-17321} --Logger.dialogLevel=0 --Framework.RenderFPS=${OA_FPS:-20} \
 --Framework.ProfileFrames=60 --Logger.FileLevel=3 "$@"
