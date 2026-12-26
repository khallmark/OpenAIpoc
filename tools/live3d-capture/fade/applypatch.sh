cd /home/user/workspace/repo
git apply --3way --check .amp/in/live3d-macos-863364e6.patch 2>&1 | tail -3
git apply --reject .amp/in/live3d-macos-863364e6.patch 2>&1 | tail -12
find game tools docs -name '*.rej' -print -exec cat {} \;
