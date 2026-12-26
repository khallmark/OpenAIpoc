set -eu
B=$PWD/.amp/in/orb-backup
export SDL_AUDIODRIVER=dummy LIBGL_ALWAYS_SOFTWARE=1 EGL_PLATFORM=surfaceless
v=$1
rev=$2
out=$B/ab/$v-$rev
bin=$B/build/bin/OpenApoc
args=(--Game.Mods=base)
if [ "$rev" = base ]; then bin=$B/ab/build/bin/OpenApoc; fi
if [ "$rev" = toggle ]; then args=(--Game.Mods=base:live3d --Game.TileRenderer=live3d); fi
xdotool mousemove 450 250
"$bin" --Framework.Data="$PWD/data" --Framework.CD="$PWD/data/cd.iso" --Framework.Screen.Width=960 --Framework.Screen.Height=600 --Game.SkipIntro=true --Game.ModPath="$PWD/data/mods" --Game.Load="$B/$v.save" --Config.Read=false --Config.Save=false --Logger.dialogLevel=0 --OpenApoc.NewFeature.BattlescapeVertScroll=true "${args[@]}" > /tmp/ab-$v-$rev.log 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || :; wait "$pid" || :; cp log.txt /tmp/ab-host-$v-$rev.log' EXIT
sleep 16
capture(){ kill -0 "$pid"; import -window root "$out-$1.png"; }
if [ "$rev" = toggle ]; then
  for i in {1..90}; do grep -q 'renderer returned' log.txt && break; sleep .5; done
  sleep 2
fi
capture start
xdotool mousemove 455 275
sleep 1
capture hover
sleep .4
capture repeat
if [ "$rev" = toggle ]; then
  grep 'renderer returned' log.txt
  if [ "$v" = battle ]; then
    ffmpeg -v error -y -f x11grab -framerate 12 -video_size 960x600 -i "$DISPLAY" -t 9 -c:v libx264 -crf 16 -preset ultrafast -pix_fmt yuv420p "$B/ab/transition.mp4" &
    recorder=$!
    sleep .6
    xdotool mousemove 509 298; xdotool keydown x; sleep 1.2; xdotool keyup x; sleep .6; capture rotated
    xdotool key F1; sleep 1; capture coords; xdotool key F1; sleep .3; xdotool key g; sleep .6; xdotool key F1; sleep .7; capture stale
    xdotool getmouselocation
    sleep 1; xdotool mousemove 510 298; sleep .3; xdotool mousemove 509 298; sleep .8; capture corrected
    xdotool getmouselocation
    wait $recorder
    exit 0
  fi
  xdotool key g; sleep 1.2; capture disabled
  xdotool mousemove_relative -- 1 0; sleep .6; capture moved
fi
if [ "$v" = battle ]; then
  xdotool click 4; sleep 1; capture wheel
fi
xdotool mousemove 538 229; xdotool click 2; sleep 1; capture center
