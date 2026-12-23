#!/bin/bash
# typesheet.sh AGE OUT: Classic over live 3D, one column per impact picture, enlarged 2x from the held frames.
cd /tmp/fx/shots; A=$1; rm -rf ts; mkdir ts; n=10
cell() { # set index label
  read i x y < <(sed -n "$2p" set-$1.txt)
  for k in cl 3d; do convert set-$1-$A-$k.png -crop 76x76+$((x-38))+$((y-46)) +repage -filter point -resize 200% ts/$n-$k.png; done
  convert -background '#111' -fill white -font DejaVu-Sans -pointsize 15 -size 152x26 -gravity center caption:"$3" ts/$n-t.png
  convert ts/$n-t.png ts/$n-cl.png ts/$n-3d.png -background '#111' -splice 0x4 -append ts/c$n.png; n=$((n+1)); }
cell a 1 "Bullet"; cell a 2 Laser; cell a 3 Plasma; cell a 4 Disruptor; cell a 5 Devastator; cell a 7 "Shield hit"; cell a 8 Enzyme; cell a 9 "Broken wall"; cell b 7 "Stun hit"; cell b 2 "Smoke"; cell b 3 "Alien gas"; cell b 4 "Stun gas"
convert ts/c1[0-5].png -background '#111' -splice 4x0 +append ts/r1.png; convert ts/c1[6-9].png ts/c2?.png -background '#111' -splice 4x0 +append ts/r2.png
convert ts/r1.png ts/r2.png -background '#111' -append ts/all.png
convert -background '#111' -fill '#ffd24a' -font DejaVu-Sans -pointsize 18 label:" Same game moment. Top of each pair: Classic. Bottom: live 3D today. " ts/h.png
convert ts/h.png ts/all.png -background '#111' -append $2
