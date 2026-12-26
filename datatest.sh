#!/bin/bash
# datatest.sh: extract the game data (gitignored) with this build, then run the full native suite.
cd /home/user/workspace/repo; R=$HOME/private/ref
cmake --build ~/oa-build -j4 >/tmp/dt-build.log 2>&1; echo "build $?"
~/oa-build/bin/OpenApoc_DataExtractor --Framework.CD=$R/cd.iso --Framework.Data=$PWD/data --Extractor.output=$PWD/data --Extractor.extract=all --Config.Save=0 --Logger.dialogLevel=0 >/tmp/dt-extract.log 2>&1; echo "extract $?"
cd ~/oa-build && ctest -j2 --output-on-failure >/tmp/dt-test.log 2>&1; echo "ctest $?"; sed -n '/tests passed/,$p' /tmp/dt-test.log; echo DATATEST DONE
