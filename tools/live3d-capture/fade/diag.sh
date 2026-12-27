#!/bin/bash
# diag.sh: a private module whose plain light (key L) paints what each pixel shows, for see-versus-click tests.
# Scenery: red tile x, green tile y, blue drawn height in voxels; a vehicle model is 255,0,255. Never commit it.
cd /home/user/workspace/repo; export PATH="$HOME/.local/bin:$PATH"; B=~/oa-build-diag; S=${1:-/home/user/workspace/repo}; T=${2:-$HOME/private/ref/data/mods-diag}
[ -d $B ] || cmake -S . -B $B -G Ninja -DUSE_PCH=ON -DBUILD_LAUNCHER=OFF -DEXTRACT_DATA=OFF -DBUILD_IMAGEDUMP=OFF -DBUILD_SERIALIZATIONTOOL=OFF -DCITY_RENDERER_JS=$PWD/tools/city-explorer/renderer.js -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE='-O2 -DNDEBUG' -DENABLE_TESTS=OFF
rm -f $B/game/ui/live3d/*.h; cmake --build $B --target OpenApoc_Live3d -j3 | tail -2
node $S/tools/bake_viewer_shaders.mjs $PWD/tools/city-explorer/renderer.js $B/game/ui/live3d/cityshaders.h live
python3 - $B/game/ui/live3d <<'PY'
import sys, re, pathlib
d = pathlib.Path(sys.argv[1])
c = d/'cityshaders.h'; s = c.read_text(); shown = '(world.z-sunk)' if 'in float sunk' in s else 'world.z'
a = ' color=vec4(rgb,1.);'; assert s.count(a) == 1
faint = ' if(evening<0. && inMotion)discard;' if 'uniform bool inMotion' in s else ''  # what has faded is not drawn at all
c.write_text(s.replace(a, f'{faint} color=evening<0.?vec4(floor(world.xy/32.)/255.,clamp({shown},0.,250.)/255.,1.):vec4(rgb,1.);'))
s = c.read_text(); i = s.find('cityFallen[]'); k = s.find('uniform uint wanted;\nvoid main(){', i); assert i > 0 and k > 0
k += len('uniform uint wanted;\nvoid main(){')
if 'uniform float drop' in s: c.write_text(s[:k]+'\n if(drop==0.)discard; // what has faded is not drawn at all'+s[k:])
m = d/'modelshaders.h'; s = m.read_text(); a = '  result=vec4(seen,paint.a);'; print('model hook', s.count(a), re.findall(r'.*evening.*', s)[:3])
m.write_text(s.replace(a, '  result=evening<0.?vec4(1.,0.,1.,1.):vec4(seen,paint.a);'))
PY
cmake --build $B --target OpenApoc_Live3d -j3 | tail -2
mkdir -p $T; cp -rn ~/private/ref/data/mods/. $T/; cp $B/mods/live3d/tiles.so $T/live3d/
