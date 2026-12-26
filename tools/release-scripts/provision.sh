#!/bin/bash
# sudo stops the whole thread until Kevin answers in person. Run this only after he agreed.
[ "$ALLOW_SUDO" = yes ] || { echo "Needs sudo: ask Kevin first."; exit 1; }
# Prepare a fresh orb to build and play the combined game.
set -ex
cd /home/user/workspace/repo
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libsdl2-dev build-essential libunwind-dev libboost-locale-dev libboost-filesystem-dev libboost-program-options-dev qt6-base-dev libvorbis-dev ninja-build libegl-dev libgles-dev librsvg2-dev zlib1g-dev ccache xvfb xdotool pkg-config
git submodule update --init --recursive
if [ ! -f data/cd.iso ]; then
  curl -fsS http://s2.jonnyh.net/pub/cd_minimal.iso.xz -o /tmp/cd.iso.xz
  echo "4e0e93a4110c2e52778d1468b96d02bd062324121773c345913ebf6852000631  /tmp/cd.iso.xz" | sha256sum -c -
  xz -dc /tmp/cd.iso.xz > data/cd.iso
fi
uv tool install 'cmake>=3.30' || true
echo PROVISIONED
