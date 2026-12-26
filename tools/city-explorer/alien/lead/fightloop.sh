#!/bin/bash
# fightloop.sh WORKTREE COUNT [LOAD] : repeat the Battlescape loading test, optionally with busy loops beside it.
cd $1/tools/city-explorer; export CHROMIUM=/usr/bin/google-chrome
[ -d _site/ground ] || node pages.mjs scenes _site >/dev/null
for ((i=0;i<${3:-0};i++)); do (while :; do :; done) & done
trap 'kill $(jobs -p) 2>/dev/null' EXIT
for ((i=1;i<=$2;i++)); do if node ground/library.test.mjs >/tmp/fight.$i.log 2>&1; then echo "$i ok"; else echo "$i FAIL $(grep -m1 Error /tmp/fight.$i.log)"; fi; done
echo finished
