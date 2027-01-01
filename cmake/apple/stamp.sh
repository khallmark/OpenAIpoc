#!/bin/bash
# Use the same UTC workflow creation time on both platforms, including on retries.
set -euo pipefail
utc=$1
plist=$2
[[ $utc =~ ^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z$ ]]
version="${BASH_REMATCH[1]}${BASH_REMATCH[2]}${BASH_REMATCH[3]}.${BASH_REMATCH[4]}${BASH_REMATCH[5]}.${BASH_REMATCH[6]}"
plutil -replace CFBundleVersion -string "$version" "$plist"
plutil -replace OpenAIpocBuildUTC -string "$utc" "$plist"
[[ $(plutil -extract CFBundleVersion raw "$plist") == "$version" ]]
echo "$version"
