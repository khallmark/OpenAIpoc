#!/bin/bash
# void.sh: does anything lie under each building? A private module that leaves out all scenery above the street.
B=~/oa-build-diag; export PATH="$HOME/.local/bin:$PATH"; cd /home/user/workspace/repo
cmake --build $B --target OpenApoc_Live3d -j3 >/dev/null; node ~/private/tools/bake_viewer_shaders.mjs $PWD/tools/city-explorer/renderer.js $B/game/ui/live3d/cityshaders.h live
python3 - $B/game/ui/live3d/cityshaders.h <<'PY'
import sys; p=sys.argv[1]; s=open(p).read(); a='void main(){\n if(casting)return;'; print(s.count(a)); i=s.index('float beyond='); print(s[i-60:i+40])
s=s[:i]+' if(!casting&&world.z>24.)discard;float unused='+s[i+13:].replace('if(beyond<1.','if(false&&unused<1.',1).replace('beyond<fract','unused<fract',1)
open(p,'w').write(s)
PY
cmake --build $B --target OpenApoc_Live3d -j3 | tail -3; mkdir -p ~/private/mods-void; cp -rn ~/private/ref/data/mods/. ~/private/mods-void/; cp $B/mods/live3d/tiles.so ~/private/mods-void/live3d/
