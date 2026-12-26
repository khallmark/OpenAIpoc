#!/bin/bash
# take.sh WORKTREE GROUP... : put finished groups into a worktree that has the alien-city/ground fix, drop the
# models they replace, bake, and compare. Run from the lead's repository. It commits nothing.
set -euo pipefail
R=/home/user/workspace/repo; W=$1; shift
D=$W/tools/city-explorer; A=$D/alien; B=$R/.amp/in/orb-backup; P=tools/city-explorer/alien
old=$(mktemp -d); cp -r $A $old/alien; cp $D/scenes/city-alien.bin $old/
[ -e $D/node_modules ] || [ -L $D/node_modules ] || ln -s $R/tools/city-explorer/node_modules $D/node_modules
mkdir -p $A/source
names() { python3 -I - "$1" "$2" <<'PY'
import json,re,struct,sys
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[12:16])[0]
print('\n'.join(x['name'] for x in json.loads(b[20:20+n])['nodes'] if re.match(sys.argv[2],x['name'])))
PY
}
drop() { [ -e "$A/models/$1" ] || { echo "no $1"; return; }; mapfile -t n < <(names "$A/models/$1" "$2"); [ ${#n[@]} -gt 0 ] || { echo "$1 has none of $2"; return; }; python3 -I $B/drop.py "$A/models/$1" "${n[@]}" || [ ! -e "$A/models/$1" ]; }
for g in "$@"; do
  echo "== $g $(git -C $R rev-parse --short origin/alien-city/$g)"
  case $g in
    gate-mushrooms) rm -f $A/models/mushrooms.glb; drop organisms.glb 'gate$';;
    food-sleeping) drop organisms.glb '(food|sleeping/)';;
    farm-maintenance) drop organisms.glb '(farm|maintenance)$';;
    incubator-spawning) drop organisms.glb '(incubator|spawning)$';;
    megapod|organic|control) drop organisms.glb "$g\$";;
    pillars-craters) drop stone.glb '(pillar/|crater/|pit$)';;
    moss-stones) drop stone.glb 'stone/'; drop flora.glb 'moss/';;
    flora) drop flora.glb 'flora/';;
  esac
  for f in $(git -C $R diff --name-only origin/develop...origin/alien-city/$g -- $P | grep -v '\.md$'); do
    mkdir -p "$(dirname $W/$f)"; git -C $R show origin/alien-city/$g:$f > $W/$f; echo "took $f"; done
done
out=$(mktemp -d); (cd $D && node alien/bake.mjs $R/tools/city-explorer/build/alien/map.bin $out)
rows=$(python3 -I -c "import gzip,struct,sys;print(struct.unpack('<2I',gzip.open(sys.argv[1]).read(8))[1]//4096)" $out/city-alien.bin)
echo "paint rows $rows of 4096; scene $(stat -c%s $old/city-alien.bin) -> $(stat -c%s $out/city-alien.bin) bytes"
timeout 20 node $B/same.mjs $old/alien $A || true
cp $out/city-alien.bin $D/scenes/city-alien.bin
ls $A/models
