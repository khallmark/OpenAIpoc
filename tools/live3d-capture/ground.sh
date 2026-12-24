#!/bin/bash
# ground.sh SITE: a still of three tilesets in the native ground preview.
export DISPLAY=:0 SDL_VIDEODRIVER=x11 LIBGL_ALWAYS_SOFTWARE=1; i=0
for p in 'ground/#01' 'ground/#08' 'ground/#40'; do i=$((i+1)); f=~/private/runs/ground$i
 timeout -k 2 40 ~/oa-build/bin/OpenApoc_Explorer $1 1 "$p" > /tmp/ex$i.log 2>&1 & 
 sleep 22; w=$(xdotool search --onlyvisible --name "" 2>/dev/null | while read x; do n=$(xdotool getwindowname $x); [ -n "$n" ] && echo "$x $n"; done | tail -1); echo "$p window: $w"
 import -window ${w%% *} $f.png; wait; echo "exit $?"; tail -2 /tmp/ex$i.log
done; echo GROUNDDONE
