#!/bin/bash
# Needs LOOPLING_API_KEY, curl and jq.
R=$(curl -sS https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "happywan",
    "prompt": "One take through a night market in the rain: the camera follows a cook from stall to stall as the crowd hums",
    "aspect_ratio": "16:9",
    "resolution": "1080p",
    "duration": 5
  }')
ID=$(printf '%s' "$R" | jq -r '.id // empty')
echo "${ID:-$R}"

s=${ID:+queued}
while [ "$s" = queued ] || [ "$s" = running ]; do
  sleep 5
  R=$(curl -sS -w '%{http_code}' https://loopling.ai/v1/video/generations/$ID \
    -H "Authorization: Bearer $LOOPLING_API_KEY")
  case "$R" in *429|*5??) continue ;; esac
  s=$(printf '%s' "${R%???}" | jq -r '.error.message // .status')
  s=${s:-running}
done

[ "$s" = succeeded ] && curl -fL https://loopling.ai/v1/video/generations/$ID/content \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -o market.mp4
[ -z "$ID" ] || [ "$s" = succeeded ] || echo "Generation $ID ended: $s"
