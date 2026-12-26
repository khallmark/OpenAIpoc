#!/bin/bash
# ground.sh: put branch alien-city/ground, the base for every bake and build, in ~/ground, with the submodules of this checkout.
set -e
cd /home/user/workspace/repo; git submodule update --init -q; git fetch -q origin alien-city/ground
[ -d ~/ground ] || git worktree add -q --detach ~/ground origin/alien-city/ground
for d in $(git config -f .gitmodules --get-regexp path | awk '{print $2}'); do rm -rf ~/ground/$d; cp -r $d ~/ground/$d; rm -f ~/ground/$d/.git; done
git -C ~/ground log -1 --oneline
