#!/bin/bash
R=$(cd "$(dirname "$0")/../.." && pwd)
export DISPLAY=:99 LIBGL_ALWAYS_SOFTWARE=1 SDL_VIDEODRIVER=x11 OA_RENDER_FPS=${OA_RENDER_FPS:-1}
exec python3 -u $R/tools/campaign/rehearse.py "$@"
