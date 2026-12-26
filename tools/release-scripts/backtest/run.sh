#!/bin/bash
# The Back button fix: new test on the old code (must fail), then on the fix, with and without Chrome's page cache.
B=/home/user/workspace/repo/.amp/in/orb-backup/backtest; cd /home/user/workspace/vtest/tools/city-explorer
site(){ rm -rf _site; node pages.mjs scenes _site > /tmp/back-site.log 2>&1 || echo SITE_FAILED; }
t(){ echo "== $1"; shift; "$@" 2>&1 | grep "^✔\|^✖\|^ℹ fail\|^ℹ pass"; }
git stash push -q tour/tour.js camera.js; site
t 'old code, page cache on' env CHROMIUM=/usr/bin/google-chrome node --test --test-name-pattern='tour behind' audit/perf.test.mjs
git stash pop -q; site
t 'fix, page cache on' env CHROMIUM=/usr/bin/google-chrome node --test --test-name-pattern='behind the Back' audit/perf.test.mjs
t 'fix, page cache off' env CHROMIUM=$B/chrome-nobfcache.sh node --test --test-name-pattern='tour behind' audit/perf.test.mjs
t 'tour tests' env CHROMIUM=/usr/bin/google-chrome node --test tour/city.test.mjs tour/ground.test.mjs
echo DONE
