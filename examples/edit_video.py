"""Edit a clip with HappyWan. Needs LOOPLING_API_KEY and the requests package.

The source is a public http(s) MP4 or MOV of 2-45 s. The result runs as long as the source, in its frame:
leave duration and aspect_ratio out, and send no frames or references with an edit.
The source here is a 4-second clip we host: put your own link in its place.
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
        "video_url": "https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.mp4",
        "prompt": "Make it night: stars over the sea and the burner the only light, the same camera move",
        "resolution": "480p",
    },
)
res.raise_for_status()
generation_id = res.json()["id"]
print("Submitted", generation_id)

while True:
    poll = requests.get(f"{API}/{generation_id}", headers=HEADERS)
    if poll.status_code >= 429:  # on a 429 or a 5xx, read again
        time.sleep(5)
        continue
    poll.raise_for_status()
    gen = poll.json()
    if gen["status"] == "succeeded":
        break
    if gen["status"] in ("failed", "cancelled"):
        raise RuntimeError((gen.get("error") or {}).get("message", gen["status"]))
    time.sleep(5)

with open("balloon-night.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
