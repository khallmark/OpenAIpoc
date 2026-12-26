#!/bin/bash
# waitjob.sh JOB...: returns when one of the jobs finishes.
while :; do for j in "$@"; do s=$(gh api repos/khallmark/OpenAIpoc/actions/jobs/$j --jq '"\(.id) \(.name) \(.status) \(.conclusion)"'); case $s in *completed*) echo "$s"; exit;; esac; done; sleep 15; done
