#!/bin/bash
set -euo pipefail
[[ $GITHUB_REPOSITORY == khallmark/OpenAIpoc && $GITHUB_REF == refs/heads/develop ]]
[[ $BUILD_NUMBER =~ ^[0-9]{8}\.[0-9]{4}\.[0-9]{2}$ && $GITHUB_RUN_ID =~ ^[0-9]+$ ]]
[[ $GITHUB_SHA =~ ^[0-9a-f]{40}$ && -s OpenApoc-macOS.zip ]]
tag="apple-$BUILD_NUMBER-$GITHUB_RUN_ID"
notes="Download **OpenApoc-macOS.zip** for Apple silicon. The app is signed and notarized. Unzip it and move OpenApoc to Applications.

You need your own copy of X-COM: Apocalypse. Choose your original cd.iso at first launch.

Build $BUILD_NUMBER UTC · Commit $GITHUB_SHA"
if [[ ${TESTFLIGHT_URL:-} =~ ^https://testflight\.apple\.com/join/[A-Za-z0-9]+$ ]]; then
    notes+=$'\n\n'"[Join TestFlight for iPhone and iPad]($TESTFLIGHT_URL)"
fi

# Retries use the same tag. Never replace an already published binary.
repo=$GITHUB_REPOSITORY
if existing=$(gh release view "$tag" -R "$repo" --json isDraft,targetCommitish --jq '[.isDraft,.targetCommitish]|@tsv' 2>/dev/null); then
    [[ ${existing#*$'\t'} == "$GITHUB_SHA" ]]
    if [[ $existing == true* ]]; then
        gh release upload "$tag" OpenApoc-macOS.zip -R "$repo" --clobber
        gh release edit "$tag" -R "$repo" --draft=false --latest=false
    fi
else
    gh release create "$tag" OpenApoc-macOS.zip -R "$repo" --target "$GITHUB_SHA" \
        --title "OpenAIpoc $BUILD_NUMBER UTC" --notes "$notes" --latest=false
fi
# A slower notarization for an earlier push must not displace a newer build.
newest=$(gh api --paginate "repos/$repo/releases?per_page=100" \
    --jq '.[] | select(.draft == false and .prerelease == false) | .tag_name' |
    grep -E '^apple-[0-9]{8}\.[0-9]{4}\.[0-9]{2}-[0-9]+$' | LC_ALL=C sort | tail -1)
gh release edit "$newest" -R "$repo" --latest
