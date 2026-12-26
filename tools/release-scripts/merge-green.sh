#!/bin/bash
# merge-green.sh PR@SHA...: rebase-merges each listed pull request once every check on exactly that commit passed.
# Stops trying one that is merged, closed, draft or has a newer commit. Run as a service so that it needs no agent.
R=khallmark/OpenAIpoc; declare -A done
while :; do
  left=0
  for a in "$@"; do
    n=${a%@*} want=${a#*@}; [ "${done[$n]}" ] && continue
    j=$(gh pr view $n -R $R --json state,isDraft,headRefOid,mergeable,statusCheckRollup) || { left=1; continue; }
    s=$(jq -r --arg w $want '
      [.statusCheckRollup[] | {n: "\(.workflowName)/\(.name)", s: (if (.conclusion // "") == "" then "PENDING" else .conclusion end)}] as $c |
      if .state != "OPEN" then "GONE \(.state)" elif .isDraft then "GONE draft"
      elif (.headRefOid | startswith($w) | not) then "GONE newer commit \(.headRefOid[0:9])"
      elif any($c[]; .s == "PENDING") then "WAIT"
      elif any($c[]; .s != "SUCCESS" and .s != "SKIPPED") then "FAILED"
      elif ([$c[] | select(.s == "SUCCESS") | .n] | (any(startswith("CMake")) and any(startswith("Lint")) and any(startswith("Harness")))) | not then "WAIT"
      elif .mergeable == "CONFLICTING" then "FAILED conflict" elif .mergeable != "MERGEABLE" then "WAIT" else "MERGE" end' <<<"$j")
    case $s in
      WAIT*) left=1;;
      MERGE) echo "$(date -u +%T) $n merging"; gh pr merge $n -R $R --rebase --match-head-commit $(jq -r .headRefOid <<<"$j") 2>&1 && done[$n]=1 || left=1; sleep 10;;
      *) echo "$(date -u +%T) $n $s"; done[$n]=1;;
    esac
  done
  [ $left = 0 ] && { echo "$(date -u +%T) finished"; exec sleep infinity; }
  sleep 30
done
