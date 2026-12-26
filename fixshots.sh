#!/bin/bash
# fixshots.sh: the vent at map 4 (40,3) and catwalk 209 in the City page, before and after, in daylight.
S=fix; O=$HOME/private/shots/fix
shot(){ agent-browser --session $S open "file://$HOME/private/web/$1.html?bench=1&map=4&view=$2" >/dev/null
 for i in $(seq 40); do sleep 1; [ "$(agent-browser --session $S eval 'document.getElementById("loading").hidden&&!!window.renderStudy' 2>/dev/null)" = true ] && break; done
 agent-browser --session $S eval 'renderStudy(13)' >/dev/null; sleep 2; agent-browser --session $S screenshot "$O/$3.png" >/dev/null; }
for p in 4c5fbfb77:old fix:new; do h=${p%:*}; n=${p#*:}
 shot $h 1296,112,76,0.785,0.45,11 $n-a; shot $h 1296,112,76,-0.785,0.45,11 $n-c
 shot $h 848,80,36,0.785,0.5,11 $n-w; done
cd $O; magick montage old-a.png old-c.png old-w.png new-a.png new-c.png new-w.png -tile 3x2 -geometry 700x+4+4 -quality 88 m2.jpg; echo SHOTS DONE
