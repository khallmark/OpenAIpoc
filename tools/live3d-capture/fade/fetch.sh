#!/bin/bash
# RESTORE.md step 1: the private game data, kept outside the repository.
exec > /tmp/fetch.log 2>&1; set -x
mkdir -p ~/private/ref
[ -d ~/private/sources ] || GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/khallmark/openapoc-private-files.git ~/private/sources
cd ~/private/sources && git lfs install --local && git lfs pull --include='originals/depot_7661.zip'
unzip -qoj originals/depot_7661.zip depot_7661/cd.iso -d ~/private/ref && echo FETCHED
