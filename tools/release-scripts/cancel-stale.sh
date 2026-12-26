#!/bin/bash
# Cancels queued runs only for commits that are no longer the tip of any branch and not the head of any open pull request,
# plus runs of the scratch branch khallmark/release-scripts. Never touches develop, main or running jobs.
R=khallmark/OpenAIpoc; n=0
gh api --paginate "repos/$R/actions/runs?status=queued&per_page=100" --jq '.workflow_runs[]|"\(.id) \(.head_branch) \(.head_sha) \(.event) \(.name)"' > /tmp/q
# Read the tips after the runs, so that a commit pushed meanwhile counts as live.
{ git ls-remote https://github.com/$R 'refs/heads/*' | cut -f1; gh pr list -R $R --state open --limit 200 --json headRefOid --jq '.[].headRefOid'; } | sort -u > /tmp/live
[ $(wc -l < /tmp/live) -gt 20 ] || { echo "too few live commits, stopping"; exit 1; }
while read id b sha ev name; do
  case $b in develop|main|master) continue;; esac
  if [ $b != khallmark/release-scripts ] && grep -q $sha /tmp/live; then continue; fi
  gh run cancel $id -R $R >/dev/null 2>&1 && { n=$((n+1)); echo "$b ${sha:0:9} $ev $name"; }
done < /tmp/q
echo "cancelled $n of $(wc -l < /tmp/q)"
