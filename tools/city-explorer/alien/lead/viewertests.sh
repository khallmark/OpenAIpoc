#!/bin/bash
# viewertests.sh WORKTREE: the checks of pages.yml that the alien scene can affect.
cd $1/tools/city-explorer; export CHROMIUM=/usr/bin/google-chrome
(cd models && node validate.mjs) && node pages.mjs scenes _site && node --test flight.test.mjs scene-light.test.mjs portals.test.mjs alien.test.mjs trace.test.mjs audit/perf.test.mjs audit/surfaces.test.mjs
echo "finished $?"
