#!/bin/bash
export HOME=/tmp/dry-home; D=/home/user/workspace/repo/.amp/in/orb-backup; rm -rf /tmp/dry-collapse
PKG=/tmp/linpkg/OpenApoc-Linux timeout 1500 xvfb-run -a -s '-screen 0 1280x960x24' python3 $D/collapse.py live3d /tmp/dry-collapse $D/saves/r7/city.save > /tmp/dry-collapse.log 2>&1; echo "exit $?" >> /tmp/dry-collapse.log; sleep infinity
