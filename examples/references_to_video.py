"""HappyWan from images, a video and audio it follows. Needs LOOPLING_API_KEY and the requests package.

Up to 50 images, 10 videos and 10 audio files, each a public http(s) URL.
Each reference clip or sound runs 2-45 s; videos 45 s in all, audio 45 s in all. A reference video's seconds bill at the clip's rate.
The files here are ones we host (two images, a 4-second clip and its sound): put your own links in their place.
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
        "prompt": "The girl in the second image watches the hot-air balloon in the first drift past her cliff, with the camera move of the clip and the burner and gulls of the recording",
        "reference_image_urls": [
            "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp",
            "https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/sea-cliff.webp",
        ],
        "reference_video_urls": ["https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.mp4"],
        "reference_audio_urls": ["https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/burner-and-gulls.mp3"],
        "aspect_ratio": "16:9",
        "resolution": "480p",
        "duration": 5,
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

with open("balloon.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
