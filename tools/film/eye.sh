#!/bin/bash
# eye.sh "question" image...: ask Codex what a picture shows
q=$1; shift; a=(); for i in "$@"; do a+=(-i "$(realpath "$i")"); done; o=$(mktemp)
cd /tmp && timeout 240 codex exec --skip-git-repo-check -s read-only --ephemeral -o "$o" "${a[@]}" -- "Look only at the attached image(s); run no commands. $q" </dev/null >/tmp/eye.$$.log 2>&1; cat "$o"; [ -s "$o" ] || tail -5 /tmp/eye.$$.log; rm -f "$o"
