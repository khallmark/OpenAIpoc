#!/bin/bash
# media2.sh: labelled before and after stills and clips of the follow fade.
cd ~/private/runs; O=/home/user/workspace/repo/.amp/in/artifacts
lab(){ echo "drawtext=text='$1':x=14:y=14:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=8"; }
V="format=rgb24,crop=1024:500:0:0"
clip(){ nice ffmpeg -v error -y -framerate $4 -i $1/%03d.png -framerate $4 -i $2/%03d.png -filter_complex "[0]$V,$(lab Before)[a];[1]$V,$(lab After)[b];[a][b]hstack,format=yuv420p" -c:v libx264 -crf 21 -threads 1 -movflags +faststart $O/$3.mp4; }
still(){ local a; for v in "$1/$4 Before" "$2/$4 After"; do set -- "$1" "$2" "$3" "$4"; a=($v); magick ${a[0]}.png -background black -alpha remove -crop 1024x500+0+0 +repage -gravity northwest -pointsize 32 -fill white -undercolor '#000b' -annotate +14+14 " ${a[1]} " /tmp/_${a[1]}.png; done; magick /tmp/_Before.png /tmp/_After.png +append -depth 8 $O/$3.png; }
case $1 in
route) clip follow-before follow-after follow-route 12; still follow-before follow-after follow-building 030; still follow-before follow-after follow-tube 100;;
gate) clip follow-gate-before follow-gate follow-gate 6; still follow-gate-before follow-gate follow-gate 004;;
esac
case $1 in
hall) still hall-base hall-after follow-hall 45-30;;
walk) for d in before after; do magick follow-$d/086.png -background black -alpha remove -crop 480x260+330+170 +repage -filter point -resize 200% -gravity northwest -pointsize 32 -fill white -undercolor '#000b' -annotate +14+14 " ${d^} " /tmp/_w$d.png; done; magick /tmp/_wbefore.png /tmp/_wafter.png +append -depth 8 $O/follow-walkway.png;;
esac
