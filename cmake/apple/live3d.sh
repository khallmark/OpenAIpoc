#!/bin/bash
# Package only the authored assets. The player's battle tilesets stay outside the app.
set -euo pipefail
platform=$1 build=$2 app=$3 packs=$4
source_dir="$build/mods/live3d"
case "$platform" in
    macOS)
        dest="$app/Contents/Resources/data/mods/live3d"
        modules=("$source_dir"/tiles.*)
        [[ ${#modules[@]} == 1 && -s ${modules[0]} ]]
        renderer=${modules[0]}
        ;;
    iOS)
        dest="$app/data/mods/live3d"
        renderer="$app/OpenApoc"
        ;;
    *) exit 1 ;;
esac
# Verify the exported entry points used by SDL, including the static iOS renderer.
exports=$(nm -gUj "$renderer")
for entry in metal_frame_v1 tile_renderer_v5 battle_renderer_v4 model_preview_v1 tile_fire_v1; do
    grep -Fxq "_openapoc_$entry" <<< "$exports" || { echo "Missing $entry" >&2; exit 1; }
done
test -d "$(dirname "$dest")"
mkdir "$dest" "$dest/battle"
for file in modinfo.xml city-alien.bin toronto.bin; do
    test -s "$source_dir/$file"
    cp "$source_dir/$file" "$dest/"
done
for file in models.dat battle/models.dat battle/debris.dat; do
    test -s "$packs/$file"
    cp "$packs/$file" "$dest/$file"
done
mkdir "$dest/baker" "$dest/baker/models"
for file in battle.js pictures.json patches.json stamps.txt; do
    test -s "$packs/baker/$file"
    cp "$packs/baker/$file" "$dest/baker/"
done
cp "$packs"/baker/models/*.glb "$dest/baker/models/"
if [[ $platform == macOS ]]; then
    cp "$renderer" "$dest/"
fi
du -h "$dest"
