#!/bin/bash
# pair.sh OLD.png NEW.png OUT.png [CROP]: labelled before and after side by side.
C=${4:-1024x500+0+0}; for v in "$1|Before" "$2|After"; do f=${v%|*}; l=${v#*|}; magick "$f" -background black -alpha remove -crop $C +repage -gravity northwest -pointsize 32 -fill white -undercolor '#000b' -annotate +14+14 " $l " /tmp/_p$l.png; done; magick /tmp/_pBefore.png /tmp/_pAfter.png +append -depth 8 $3
