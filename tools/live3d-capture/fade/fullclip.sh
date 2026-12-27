#!/bin/bash
# fullclip.sh SCENE FPS [STILL]: labelled develop/rollback clip and one still from film.py's pictures.
cd ~/private/runs; O=/home/user/workspace/repo/.amp/in/artifacts; s=$1; O2=full-$s
lab(){ echo "drawtext=text='$1':x=14:y=14:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=8"; }
V="format=rgb24,crop=1024:500:0:0"
nice ffmpeg -v error -y -framerate $2 -i film-$s-${4:-dev}/%03d.png -framerate $2 -i film-$s-${5:-new}/%03d.png -filter_complex "[0]$V,$(lab Before)[a];[1]$V,$(lab After)[b];[a][b]hstack,format=yuv420p" -c:v libx264 -crf 22 -threads 1 -movflags +faststart $O/$O2.mp4
[ -n "$3" ] && /home/user/workspace/repo/.amp/in/orb-backup/pair.sh film-$s-${4:-dev}/$3.png film-$s-${5:-new}/$3.png $O/$O2.png
ls -la $O/$O2.*
