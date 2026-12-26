#!/bin/bash
# merge-green.sh LIST: LIST holds one PR@SHA per line and may grow while this runs. It rebase-merges each listed pull request once every check on exactly that commit passed.
# PR@SHA:AFTER waits until pull request AFTER is merged.
# PR@SHA+draft marks a draft ready once its checks passed, then merges it.
# Stops trying one that is merged, closed, draft or has a newer commit. Run as a service so that it needs no agent.
R=khallmark/OpenAIpoc; declare -A done
while :; do
  left=0
  for a in $(cat "$1"); do
    n=${a%@*} want=${a#*@} after= draft=; [ "${done[$a]}" ] && continue
    [[ $want == *:* ]] && { after=${want#*:}; want=${want%:*}; }
    [[ $want == *+draft ]] && { draft=1; want=${want%+draft}; }
    if [ "$after" ] && [ "$(gh pr view $after -R $R --json state --jq .state)" != MERGED ]; then left=1; continue; fi
    j=$(gh pr view $n -R $R --json state,isDraft,headRefOid,mergeable,statusCheckRollup) || { left=1; continue; }
    s=$(jq -r --arg w $want --arg d "$draft" '
      [.statusCheckRollup[] | {n: "\(.workflowName)/\(.name)", s: (if (.conclusion // "") == "" then "PENDING" else .conclusion end)}] as $c |
      # A cancelled run counts only when no other run of the same check exists.
      ([$c[] | select(.s != "CANCELLED") | .n] | unique) as $other |
      [$c[] | select((.s == "CANCELLED" and (.n | IN($other[]))) | not)] as $c |
      if .state != "OPEN" then "GONE \(.state)" elif .isDraft and $d == "" then "GONE draft"
      elif (.headRefOid | startswith($w) | not) then "GONE newer commit \(.headRefOid[0:9])"
      elif any($c[]; .s == "PENDING") then "WAIT"
      elif any($c[]; .s != "SUCCESS" and .s != "SKIPPED") then "FAILED"
      elif ([$c[] | select(.s == "SUCCESS") | .n] | (any(startswith("CMake")) and any(startswith("Lint")) and any(startswith("Harness")))) | not then "WAIT"
      elif .mergeable == "CONFLICTING" then "FAILED conflict" elif .mergeable != "MERGEABLE" then "WAIT" else "MERGE" end' <<<"$j")
    case $s in
      WAIT*) left=1;;
      MERGE) echo "$(date -u +%T) $n merging"; [ "$draft" ] && gh pr ready $n -R $R; gh pr merge $n -R $R --rebase --match-head-commit $(jq -r .headRefOid <<<"$j") 2>&1 && done[$a]=1 || left=1; sleep 10;;
      *) echo "$(date -u +%T) $n $s"; done[$a]=1;;
    esac
  done
  :
  sleep 30
done
