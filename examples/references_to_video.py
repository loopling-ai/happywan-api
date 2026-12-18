"""HappyWan from images, a video and audio it follows. Needs LOOPLING_API_KEY and the requests package.

Up to 50 images, 10 videos and 10 audio files, each a public http(s) URL.
Each reference clip or sound runs 2-45 s; videos 45 s in all, audio 45 s in all. A reference video's seconds bill at the clip's rate.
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
        "prompt": "The two travellers in the images meet on the platform in the clip and speak the lines in the recording",
        "reference_image_urls": ["https://example.com/traveller-1.png", "https://example.com/traveller-2.png"],
        "reference_video_urls": ["https://example.com/platform.mp4"],
        "reference_audio_urls": ["https://example.com/lines.mp3"],
        "aspect_ratio": "16:9",
        "resolution": "1080p",
        "duration": 20,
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

with open("platform.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
