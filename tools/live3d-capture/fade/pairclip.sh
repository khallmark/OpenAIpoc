#!/bin/bash
# pairclip.sh DIR_A DIR_B FPS OUT [STILL]: labelled side by side clip of develop and the fade, with one still.
O=/home/user/workspace/repo/.amp/in/artifacts; R=~/private/runs
lab(){ echo "drawtext=text='$1':x=14:y=14:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=8"; }
V="format=rgb24,crop=1024:500:0:0"
nice ffmpeg -v error -y -framerate $3 -i $R/$1/%03d.png -framerate $3 -i $R/$2/%03d.png -filter_complex "[0]$V,$(lab 'Without fade')[a];[1]$V,$(lab 'With fade')[b];[a][b]hstack,format=yuv420p" -c:v libx264 -crf 22 -threads 1 -movflags +faststart $O/$4.mp4
if [ -n "$5" ]; then for p in "$1|Without fade|a" "$2|With fade|b"; do IFS='|' read d l k <<<"$p"; magick $R/$d/$5.png -alpha off -crop 1024x500+0+0 +repage -gravity northwest -pointsize 32 -fill white -undercolor '#000b' -annotate +14+14 " $l " /tmp/_pc$k.png; done; magick /tmp/_pca.png /tmp/_pcb.png +append -depth 8 $O/$4.png; fi
ls -la $O/$4.*
