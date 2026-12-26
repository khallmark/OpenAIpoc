#!/bin/bash
# shots.sh BASE_URL OUT_DIR HOUR MAP NAME:X,Y,Z,YAW_DEG,TILT_DEG,SCALE ...
# Same camera for before and after. Waits until old Toronto has loaded (#credit).
base=$1 out=$2 hour=$3 map=$4; shift 4
mkdir -p "$out"
export AGENT_BROWSER_SESSION=toronto-shots
agent-browser set viewport 1280 720 1 >/dev/null
for shot in "$@"; do
  name=${shot%%:*}; IFS=, read -r x y z yaw tilt s <<<"${shot#*:}"
  view=$(python3 -c "import math,sys;a=list(map(float,sys.argv[1:]));print(','.join(map(str,[a[0],a[1],a[2],math.radians(a[3]),math.radians(a[4]),a[5]])))" $x $y $z $yaw $tilt $s)
  agent-browser open "$base/?map=$map&hour=$hour&weather=0&view=$view" >/dev/null
  if agent-browser wait --timeout 25000 '#credit' >/dev/null 2>&1; then ok=loaded; else echo "$name NO-TORONTO"; agent-browser console 2>&1 | tail -5 | cut -c1-500; exit 1; fi
  agent-browser eval "document.head.insertAdjacentHTML(\"beforeend\",\"<style>body>*:not(canvas):not(main),header,footer,nav,#study,#credit,aside,#open-lab{visibility:hidden!important}canvas{visibility:visible!important}#rain{display:none}</style>\")" >/dev/null
  agent-browser wait 1500 >/dev/null
  agent-browser screenshot "$out/$name-m$map-h$hour.png" >/dev/null
  echo "$name $ok $out/$name-m$map-h$hour.png"
done
