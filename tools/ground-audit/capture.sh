#!/usr/bin/env bash
# The loopback root contains probes.js, renderer.js, decode.js and full/*.bin.
set -euo pipefail
here=$(dirname "$0")
out=$2
mkdir "$out"
mkdir "$out/masks"
ab=(agent-browser --session "audit$$")
trap '"${ab[@]}" close >/dev/null' EXIT
"${ab[@]}" open "http://127.0.0.1:$1/"
"${ab[@]}" set viewport 1280 720 2
probe() {
    "${ab[@]}" eval "import(location.origin+'/probes.js').then(m=>m.$1)"
}
probe 'objects()' > "$out/objects.json"
for id in $(jq -r 'keys[] | .[0:2]' "$3"); do
    probe "sweep('$id','full',true)" > "$out/masks/$id.json"
done
for key in $(jq -r 'keys[]' "$here/views.json"); do
    view=$(jq -c --arg k "$key" '.[$k]' "$here/views.json")
    probe "strip($view)" | jq -er . | base64 -d > "$out/$key.png"
done
