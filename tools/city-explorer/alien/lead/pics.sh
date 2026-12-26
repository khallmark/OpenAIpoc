#!/usr/bin/env bash
# pics.sh GROUP FILE... : push pictures to the branch alien-city-pictures/GROUP, which never merges, and print their links.
set -euo pipefail
g=$1; shift; r=alien-city-pictures/$g; export GIT_INDEX_FILE=$(mktemp -u)
export GIT_AUTHOR_NAME="Kevin Hallmark" GIT_COMMITTER_NAME="Kevin Hallmark" GIT_AUTHOR_EMAIL=khallmark@users.noreply.github.com GIT_COMMITTER_EMAIL=khallmark@users.noreply.github.com
p=(); if git fetch -q origin "$r" 2>/dev/null; then b=$(git rev-parse FETCH_HEAD); git read-tree "$b"; p=(-p "$b"); fi
for f; do git update-index --add --cacheinfo "100644,$(git hash-object -w "$f"),$(basename "$f")"; done
c=$(git commit-tree "$(git write-tree)" "${p[@]}" -m "pictures of $g, never merge [skip ci]"); git push -q origin "$c:refs/heads/$r"
for f; do echo "https://raw.githubusercontent.com/khallmark/OpenAIpoc/$c/$(basename "$f")"; done
