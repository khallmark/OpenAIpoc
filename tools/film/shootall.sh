#!/bin/bash
# films every deep cuts session at full size, four games at a time
cd /Users/khallmark/Desktop/Code/OpenSource/OpenApoc/.amp/in/film4k
one(){ s=${1%%:*}; a=${1#*:}; [ "$a" = "$1" ] && a=; python3 .amp/in/deep.py $s $a > .amp/in/f-$s.log 2>&1; echo "$s done $(date +%T)"; }
export -f one
printf '%s\n' studio live scout guns craft fly dog brawl | xargs -P 4 -I{} bash -c 'one {}'
echo ALL DONE
