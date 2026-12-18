"""Edit a clip with HappyWan. Needs LOOPLING_API_KEY and the requests package.

The source is a public http(s) MP4 or MOV of 2-45 s. The result runs as long as the source, in its frame:
leave duration and aspect_ratio out, and send no frames or references with an edit.
"""
import os
import time

import requests

API = "https://loopling.ai/v1/video/generations"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}

res = requests.post(
    API,
    headers=HEADERS,
    json={
        "model": "happywan",
        "task": "edit",
        "video_url": "https://example.com/street.mp4",
        "prompt": "Make it night after rain: wet asphalt, lit windows, the same camera move",
        "resolution": "1080p",
    },
)
res.raise_for_status()
generation_id = res.json()["id"]

while True:
    poll = requests.get(f"{API}/{generation_id}", headers=HEADERS)
    poll.raise_for_status()
    gen = poll.json()
    if gen["status"] == "succeeded":
        break
    if gen["status"] in ("failed", "cancelled"):
        raise RuntimeError((gen.get("error") or {}).get("message", gen["status"]))
    time.sleep(5)

with open("street-night.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
