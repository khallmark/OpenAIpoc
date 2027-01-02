#!/bin/bash
# Build only from repository assets, without inspecting any mounted or local disc.
set -euo pipefail
out=$1
ground=tools/city-explorer/ground
uv run tools/bake_apple_props.py "$out"
npx --yes esbuild@0.28.2 "$ground/apple.js" --bundle --format=iife --target=safari16 \
    --define:import.meta.url=undefined --outfile="$out/battle.js"
node "$ground/stamps.mjs" header "$out/stamps.h"
sed -nE 's/^    "([a-f0-9]+)",/\1/p' "$out/stamps.h" > "$out/stamps.txt"
[[ $(wc -l < "$out/stamps.txt") -eq 100 ]]
# Invalidate cached maps when the disc reader, material inputs or bundled code change.
cat "$out/battle.js" "$out/pictures.json" "$out/patches.json" | shasum -a 256 | cut -d' ' -f1 >> "$out/stamps.txt"
