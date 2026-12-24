set -eu
B=$PWD/.amp/in/orb-backup
export SDL_AUDIODRIVER=dummy LIBGL_ALWAYS_SOFTWARE=1 EGL_PLATFORM=surfaceless
view=$1
mode=$2
args=(--Game.Mods=base)
if [ "$mode" = mod ]; then args=(--Game.Mods=base:live3d --Game.TileRenderer=live3d); fi
: >log.txt
xdotool mousemove 450 250
"$B/build/bin/OpenApoc" --Framework.Data="$PWD/data" --Framework.CD="$PWD/data/cd.iso" --Framework.Screen.Width=960 --Framework.Screen.Height=600 --Game.SkipIntro=true --Game.ModPath="$PWD/data/mods" --Game.Load="$B/$view.save" --Config.Read=false --Config.Save=false --Logger.dialogLevel=0 "${args[@]}" > /tmp/$view-$mode.log 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || :; wait "$pid" || :; cp log.txt /tmp/host-$view-$mode.log' EXIT
for i in {1..90}; do
  kill -0 "$pid" || exit 1
  if [ "$mode" = mod ]; then grep -qi 'renderer returned' log.txt && break; else [ $i -ge 30 ] && break; fi
  sleep .5
done
sleep 3
import -window root "$B/$view-$mode.png"
grep -Ei 'renderer returned|using the classic|Loaded v4|cannot load tile' log.txt | tail -6
if [ "$mode" = mod ]; then
  key=q; if [ "$view" = battle ]; then key=x; fi
  ffmpeg -loglevel error -y -f x11grab -framerate 12 -video_size 960x600 -i "$DISPLAY" -t 11 -c:v libx264 -preset ultrafast -crf 18 -pix_fmt yuv420p "$B/$view.mp4" &
  recorder=$!
  sleep .5; xdotool key g; sleep 1.4; xdotool key g; sleep 1.7; xdotool keydown "$key"; sleep 1.5; xdotool keyup "$key"; sleep .5; xdotool click --repeat 2 4; sleep .9; xdotool keydown r; sleep .5; xdotool keyup r; sleep .6; xdotool key t; sleep .7; xdotool keydown Right; sleep .45; xdotool keyup Right; wait $recorder
  import -window root "$B/$view-turned.png"
fi
