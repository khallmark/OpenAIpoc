#!/bin/bash
# Usage: campaign.sh <pin-dir> <out-dir> <seed> [extra oa_victory args]
# One campaign on a pinned checkout, on the Xvfb display, with one restart-safe output folder.
P=$1 OUT=$2 SEED=$3; shift 3
export DISPLAY=${CAMPAIGN_DISPLAY:-:99} LIBGL_ALWAYS_SOFTWARE=1 SDL_VIDEODRIVER=x11 OA_RENDER_FPS=${OA_RENDER_FPS:-2}
mkdir -p "$OUT"; cd "$P"
exec python3 -u tools/oa_victory.py --repo "$P" --out "$OUT" --difficulty 1 --seed "$SEED" --single-campaign --hours 48 "$@"
