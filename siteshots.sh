#!/bin/bash
# siteshots.sh: published viewer before and after, tubes at 21:00 and grass banks by day. Sites in ~/private/site-{old,new}.
S=site; O=$HOME/private/shots/site; mkdir -p $O; cd $HOME/private
python3 -m http.server 8123 --bind 127.0.0.1 >/dev/null 2>&1 & W=$!; sleep 1
shot(){ agent-browser --session $S open "http://127.0.0.1:8123/site-$1/?bench=1&map=$2&view=$3" >/dev/null; agent-browser --session $S set viewport 1000 700 1 >/dev/null
 for i in $(seq 40); do sleep 1; [ "$(agent-browser --session $S eval 'document.getElementById("loading").hidden&&!!window.renderStudy' 2>/dev/null)" = true ] && break; done
 agent-browser --session $S eval "renderStudy($4)" >/dev/null; sleep 2; agent-browser --session $S screenshot "$O/$1-$5.png" >/dev/null; }
for v in old new; do
 shot $v 1 2512,976,40,0.785,0.5,5 21 tubes1; shot $v 5 640,2336,40,0.785,0.5,5 21 tubes5
 shot $v 1 1408,960,16,0.785,0.5236,2.8 13 hills; done
agent-browser --session $S close >/dev/null; kill $W
cd $O; magick montage old-tubes1.png old-tubes5.png old-hills.png new-tubes1.png new-tubes5.png new-hills.png -tile 3x2 -geometry 700x+4+4 -quality 88 site.jpg; echo SITEDONE
