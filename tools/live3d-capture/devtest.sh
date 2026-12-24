#!/bin/bash
# Build and run develop's ambient traffic test: devtest.sh LOG [targets]
L=$1; shift
cmake --build ~/oa-build-dev --target ${@:-test_ambient_traffic_lifecycle} -j8 > $L 2>&1; echo "build exit $?" >> $L
D=$HOME/private/ref/data/mods/base
cd ~/oa-develop && ~/oa-build-dev/bin/test_ambient_traffic_lifecycle --Framework.Data=$HOME/private/ref/data --Framework.CD=$HOME/private/ref/cd.iso $D/data/submods/org.openapoc.base/difficulty0 $D/base_gamestate >> $L 2>&1; echo "test exit $?" >> $L
