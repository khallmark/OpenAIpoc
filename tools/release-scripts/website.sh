#!/bin/bash
# Open the live web viewer's pages, keep a picture and the page errors of each. Usage: website.sh OUT
export AGENT_BROWSER_NAMESPACE=site; mkdir -p "$1"; B=https://khallmark.github.io/OpenAIpoc
trap 'agent-browser --session site close >/dev/null 2>&1' EXIT
for p in ":city" "ground/:ground" "characters/:characters" "models/:models"; do
  path=${p%%:*}; name=${p##*:}; code=$(curl -s -o /dev/null -w '%{http_code}' "$B/$path"); echo "== $name $path HTTP $code"; [ "$code" = 200 ] || continue
  timeout 60 agent-browser --session site open "$B/$path" >/dev/null 2>&1; agent-browser --session site set viewport 1280 720 2 >/dev/null
  sleep ${2:-35}; agent-browser --session site get title; agent-browser --session site errors 2>&1 | head -5
  timeout 60 agent-browser --session site screenshot "$1/$name.png" >/dev/null && magick "$1/$name.png" -resize 1280x -quality 85 "$1/$name.jpg"
done; echo WEBSITE_DONE
