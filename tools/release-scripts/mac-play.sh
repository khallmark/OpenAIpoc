#!/bin/bash
# Mac: mac-play.sh N. Unpacks the served Mac download into ~/tryN, prepares 3D battles, plays 3D and Classic, then the collapse step.
T=$HOME/try$1; rm -rf $T; mkdir -p $T/h; cd $T
curl -fsS localhost:8765/mac.zip -o mac.zip && ditto -x -k mac.zip . && rm mac.zip
cp -R $HOME/try3/h/tools h/; for f in play.py collapse.py city.save; do curl -fsS localhost:8765/$f -o h/$f; done
P=$T/OpenApoc-Mac; cat $P/REVISION.txt; ls -la $P
cp $HOME/try2/cd.iso $P/OpenApoc.app/Contents/Resources/data/cd.iso; codesign --force --deep -s - $P/OpenApoc.app
time "$P/Prepare 3D battles.command" $HOME/try2/cd.iso < /dev/null > prepare.log 2>&1; tail -n 2 prepare.log
cd h; export REPO=$PWD PKG=$P
for m in live3d classic; do python3 play.py $m out/$m > $m.log 2>&1; echo "$m exit $?"; done
python3 collapse.py live3d out/collapse city.save > collapse.log 2>&1; echo "collapse exit $?"
echo MAC_DONE
