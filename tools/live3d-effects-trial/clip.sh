#!/bin/bash
# clip.sh OUT TITLE SRC...: held frames 8 ticks (1/18 s) apart, side by side, at a third of game speed. SRC is like base-launch:cl:Classic
O=$1; T=$2; shift 2; W=/tmp/fx/clip; rm -rf $W; mkdir -p $W; cd /tmp/fx/shots
for t in $(seq -f %03g 0 8 200); do a=()
  for s in "$@"; do IFS=: read n k l <<<"$s"; p=$W/p-${#a[@]}.png; convert -background '#111' -fill '#ffd24a' -font DejaVu-Sans -pointsize 16 label:" $l " \( $n-$t-$k.png -crop 500x360+252+70 +repage \) -append $p; a+=($p); done
  convert -background '#111' -fill white -font DejaVu-Sans -pointsize 15 label:" $T   $(awk "BEGIN{printf \"%.2f\", $t/144}") s " \( "${a[@]}" -splice 4x0 +append \) -append $W/f-$t.png; done
i=0; for f in $W/f-*.png; do cp $f $W/$(printf 'g%03d.png' $i); i=$((i+1)); done
ffmpeg -loglevel error -y -framerate 6 -i $W/g%03d.png -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2,tpad=stop_mode=clone:stop_duration=1" -r 30 -c:v libx264 -pix_fmt yuv420p -crf 20 $O.mp4
ffmpeg -loglevel error -y -framerate 6 -i $W/g%03d.png -vf "split[a][b];[a]palettegen=max_colors=160[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" $O.gif
ls -la $O.*
