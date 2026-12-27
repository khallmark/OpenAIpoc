#!/bin/bash
# variant.sh NAME SED: a throwaway module in the diag build tree whose baked shader has one change. Installed in ~/private/ref/data/mods-NAME. Never commit it.
cd /home/user/workspace/repo; export PATH="$HOME/.local/bin:$PATH"; B=~/oa-build-diag; T=$HOME/private/ref/data/mods-$1
rm -f $B/game/ui/live3d/*.h; cmake --build $B --target OpenApoc_Live3d -j3 | tail -1
cp $B/game/ui/live3d/cityshaders.h /tmp/c.h; sed -i "$2" $B/game/ui/live3d/cityshaders.h; echo "changed lines $(diff /tmp/c.h $B/game/ui/live3d/cityshaders.h | grep -c '^>')"
cmake --build $B --target OpenApoc_Live3d -j3 | tail -1
mkdir -p $T; cp -rn ~/private/ref/data/mods/. $T/; cp $B/mods/live3d/tiles.so $T/live3d/
