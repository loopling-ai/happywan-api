"""Needs LOOPLING_API_KEY and the requests package."""
import os
import time

import requests

API = "https://loopling.ai/v1/video/generations"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}

# 1. Submit. HappyWan has no default length: always send duration.
res = requests.post(
    API,
    headers=HEADERS,
    json={
        "model": "happywan",
        "prompt": "One take through a night market in the rain: the camera follows a cook from stall to stall as the crowd hums",
        "aspect_ratio": "16:9",
        "resolution": "1080p",
        "duration": 10,
    },
)
res.raise_for_status()
generation_id = res.json()["id"]

# 2. Poll
while True:
    poll = requests.get(f"{API}/{generation_id}", headers=HEADERS)
    poll.raise_for_status()
    gen = poll.json()
    if gen["status"] == "succeeded":
        break
    if gen["status"] in ("failed", "cancelled"):
        raise RuntimeError((gen.get("error") or {}).get("message", gen["status"]))
    time.sleep(5)

# 3. Download. The link is signed for 15 minutes.
with open("market.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
