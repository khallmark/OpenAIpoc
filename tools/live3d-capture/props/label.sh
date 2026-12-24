#!/bin/bash
# label.sh OUT LABEL IN [LABEL IN ...]: pictures side by side, each with a caption bar.
O=$1; shift; T=$(mktemp -d); n=0; L=()
while [ $# -gt 0 ]; do magick "$2" -background '#101418' -fill white -pointsize 20 -gravity center -size "$(identify -format %w "$2")x34" caption:"$1" +swap -append $T/$n.png; L+=($T/$n.png); n=$((n+1)); shift 2; done
magick "${L[@]}" +append "$O"; rm -r $T
