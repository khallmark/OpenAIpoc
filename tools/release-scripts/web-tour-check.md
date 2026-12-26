Check a batch of merges in the web viewer (demo tour, PR #495, from thread T-01a2b1df). Run in tools/city-explorer:
  export CHROMIUM=/usr/bin/google-chrome
  FULL_VIEWER=1 node pages.mjs scenes _site          # on develop before the batch
  node audit/tour.mjs sheet before mode=3d SHOTS...
  rm -rf _site && FULL_VIEWER=1 node pages.mjs scenes _site   # after the batch
  node audit/tour.mjs sheet after mode=3d SHOTS...
  node audit/tour.mjs compare before after           # changed pictures framed in red
Name shots (02police thrown-1 gate): the full tour takes over an hour per sheet. `check 02police gate` tests repeatability.
If a pack's folder already exists in build/, pass the folders as arguments (usage line in pages.mjs). Open one shot: ?tour=02police
Do not merge #495 until its thread says it is ready. `sheet` was not run end to end when this was written.
