#!/bin/bash
# Usage: skirm.sh <out> <port> <map-row> [oa_skirmish args]   (runs the working tree)
R=$(cd "$(dirname "$0")/../.." && pwd) OUT=$1 PORT=$2 ROW=$3; shift 3
export DISPLAY=:99 LIBGL_ALWAYS_SOFTWARE=1 SDL_VIDEODRIVER=x11 OA_RENDER_FPS=${OA_RENDER_FPS:-1}
mkdir -p "$OUT"; cd $R
exec python3 -u tools/oa_skirmish.py --repo $R --out "$OUT" --port $PORT --map-row $ROW --cold-main-menu "$@"
