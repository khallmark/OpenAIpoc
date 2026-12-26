#!/bin/bash
# Build the tests and run them on the private data; log /tmp/oa-tests.log ends with "tests done".
cmake --build ~/oa-build -j5 > /tmp/oa-tests-build.log 2>&1; echo "build $?" > /tmp/oa-tests.log
mkdir -p /tmp/ct; sed "s|/home/user/workspace/repo/data/cd.iso|$HOME/private/ref/cd.iso|g; s|/home/user/workspace/repo/data|$HOME/private/ref/data|g" ~/oa-build/tests/CTestTestfile.cmake > /tmp/ct/CTestTestfile.cmake
cd /tmp/ct; ctest --output-on-failure -j4 >> /tmp/oa-tests.log 2>&1; echo "tests done" >> /tmp/oa-tests.log; sleep infinity
