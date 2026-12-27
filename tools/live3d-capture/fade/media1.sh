#!/bin/bash
# media1.sh: before and after pictures and clips of the walkway and the pause fix.
cd ~/private/runs; O=/home/user/workspace/repo/.amp/in/artifacts; A=${1:-pause-p1}
lab(){ echo "drawtext=text='$1':x=14:y=14:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=8"; }
W="crop=300:260:0:130,scale=900:780:flags=neighbor"; P="crop=440:240:584:274,scale=880:480:flags=neighbor"
ffmpeg -v error -y -framerate 15 -start_number 1 -i fall-walk-old/%03d.png -framerate 15 -start_number 1 -i fall-p1walk/%03d.png -frames:v 130 -filter_complex "[0]$W,$(lab Before)[a];[1]$W,$(lab After)[b];[a][b]hstack,format=yuv420p" -c:v libx264 -crf 20 -threads 1 $O/walkway-before-after.mp4
for d in pause-front-old $A; do t=/tmp/clip-$d; rm -rf $t; mkdir $t; n=0
 add(){ n=$((n+1)); ln -s $HOME/private/runs/$d/$1.png $t/$(printf %03d $n).png; }
 for i in $(seq 15); do add 000; done; for i in $(seq 15); do add hit; done; for i in $(seq 45); do add waited; done; for i in $(seq -f %03g 100); do add $i; done; for i in $(seq 20); do add 999; done; done
ffmpeg -v error -y -framerate 15 -i /tmp/clip-pause-front-old/%03d.png -framerate 15 -i /tmp/clip-$A/%03d.png -filter_complex "[0]$P,$(lab Before)[a];[1]$P,$(lab After)[b];[a][b]hstack,format=yuv420p" -c:v libx264 -crf 20 -threads 1 $O/pause-before-after.mp4
two(){ for v in "$1 Before" "$2 After"; do set -- $v; magick $1.png -crop $C +repage -background black -alpha remove -filter point -resize 300% -gravity northwest -pointsize 34 -fill white -undercolor '#000b' -annotate +14+14 " $2 " /tmp/_$2.png; done; magick /tmp/_Before.png /tmp/_After.png +append $OUT; }
C=300x260+0+130 OUT=$O/walkway-before-after.png; two fall-walk-old/060 fall-p1walk/060
C=300x170+724+345 OUT=$O/pause-before-after.png; two pause-front-old/waited $A/waited
rm -f $O/walkway-{before,after}.png $O/pause-{before,after}.png
