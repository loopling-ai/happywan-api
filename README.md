# HappyWan API

HappyWan costs <!-- prices:start line model=happywan -->$0.0385 a second at 480p, $0.0770 at 720p and $0.1540 at 1080p<!-- prices:end -->, pay as you go, sound on or off at the same price. 23% below official pay as you go, 29% from $5,000 of top-ups in 30 days.

**One take, up to 45 seconds. Up to 70 references.**
HappyWan by REST API: text, frames, or images, videos and audio it follows, in; an MP4 with sound out. It also edits a clip of yours in words.

[Get a key](https://loopling.ai/developers/keys) · [Model page](https://loopling.ai/developers/models/happywan) · [Every price](https://loopling.ai/developers/pricing) · [API docs](https://loopling.ai/developers/docs/create-video-generation)

## Made with HappyWan

<a href="https://loopling.ai/developers/models/happywan"><img src="assets/happywan-dragon.webp" width="640" alt="A dragon at war. Made with HappyWan. Footage: Alibaba"></a>

**A dragon at war.** Made with HappyWan. Footage: Alibaba. It plays on the [HappyWan page](https://loopling.ai/developers/models/happywan). Alibaba published no prompt for it, so none is shown here. The still is Alibaba's and is not covered by this repository's MIT license.

## HappyWan API price per second

<!-- prices:start table models=happywan -->
| Model | `model` | 480p | 720p | 1080p | Length |
| --- | --- | ---: | ---: | ---: | --- |
| HappyWan | `happywan` | $0.0385 | $0.0770 | $0.1540 | 2–45 s |

US dollars per second of video, pay as you go, audio included. From [`/v1/models`](https://loopling.ai/v1/models), read on December 25, 2026.
<!-- prices:end -->

A 5-second clip: <!-- prices:start clip5 model=happywan -->$0.20 at 480p, $0.39 at 720p and $0.77 at 1080p<!-- prices:end -->.
A reference video, or an edit's source clip, adds its seconds at the clip's own rate. An image or a sound adds nothing.

<!-- prices:start volume model=happywan -->
| Paid top-ups in the last 30 days | Below list | 480p | 720p | 1080p |
| --- | ---: | ---: | ---: | ---: |
| Pay as you go | 23% | $0.0385 | $0.0770 | $0.1540 |
| From $1,000 | 26% | $0.0370 | $0.0740 | $0.1480 |
| From $5,000 | 29% | $0.0355 | $0.0710 | $0.1420 |

HappyWan, US dollars per second. Rates by what the account paid in top-ups in the 30 days before each request, applied from the next request and stepping back when the sum falls under a line. From $20,000 a month: custom pricing, quoted in writing by email. From [`/v1/models`](https://loopling.ai/v1/models), read on December 25, 2026.
<!-- prices:end -->

What a video costs, from 5 seconds to a minute, and the official price per second beside ours: [HappyWan API pricing](https://loopling.ai/developers/guides/happywan-api-pricing).

## At a glance

| | HappyWan |
| --- | --- |
| `model` | `happywan` |
| Length | 2–45 s, whole seconds. No default: send `duration` |
| Resolution | `480p`, `720p` or `1080p` |
| Frame | 24 fps |
| Aspect ratio | `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16`, `adaptive` |
| Starts from | Text, a first frame, a first and a last frame, or references |
| References | Up to 70: 50 images, 10 videos, 10 audio. Each clip or sound 2–45 s; videos 45 s in all, audio 45 s in all |
| Edit | `task: "edit"` on a clip of yours, 2–45 s |
| Prompt | Always required, up to <!-- prices:start chars model=happywan -->25,000<!-- prices:end --> characters |
| Sound | On, unless you send `generate_audio: false`. Same price either way |

## What it does not take

- **No extend.** `task: "extend"` answers `unsupported_task`. HappyWan edits a clip; it does not continue one.
- **No frames and references together.** Send one or the other (`conflicting_references`).
- **Nothing beside an edit's source.** An edit takes no frames and no references, and keeps the source's own frame (`adaptive` only).
- **No 4K.** `1080p` at most.
- **No `draft`.**
- **No prompt-free clip.** A prompt is always required.

## Quickstart

You need a loopling account with one completed top-up, then a key from [API keys](https://loopling.ai/developers/keys). Set it as `LOOPLING_API_KEY`.

### curl

```bash
# 1. Submit and keep the id (jq reads the JSON).
R=$(curl -s https://loopling.ai/v1/video/generations \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "happywan",
    "prompt": "One take through a night market in the rain: the camera follows a cook from stall to stall as the crowd hums",
    "aspect_ratio": "16:9",
    "resolution": "1080p",
    "duration": 5
  }')
ID=$(echo "$R" | jq -r '.id // empty')
[ -n "$ID" ] || echo "$R"

# 2. Poll every 5 seconds while it is queued or running.
s=${ID:+queued}
while [ "$s" = queued ] || [ "$s" = running ]; do
  sleep 5
  s=$(curl -s https://loopling.ai/v1/video/generations/$ID \
    -H "Authorization: Bearer $LOOPLING_API_KEY" | jq -r '.status // .error.message')
done

# 3. Download the MP4, or say how it ended.
[ "$s" = succeeded ] && curl -fL https://loopling.ai/v1/video/generations/$ID/content \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -o market.mp4
[ -z "$ID" ] || [ "$s" = succeeded ] || echo "Generation $ID ended: $s"
```

### Python

```python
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
        "duration": 5,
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

# 3. Download. The link is valid for 7 days.
with open("market.mp4", "wb") as f:
    f.write(requests.get(gen["video"]["url"]).content)
```

### Node

Node 18 or later. No package to install.

```javascript
import fs from 'node:fs'

const API = 'https://loopling.ai/v1/video/generations'
const key = process.env.LOOPLING_API_KEY
if (!key) throw new Error('Set LOOPLING_API_KEY first.')
const headers = { Authorization: `Bearer ${key}` }

// 1. Submit. HappyWan has no default length: always send duration.
const res = await fetch(API, {
  method: 'POST',
  headers: { ...headers, 'Content-Type': 'application/json' },
  body: JSON.stringify({
    model: 'happywan',
    prompt: 'One take through a night market in the rain: the camera follows a cook from stall to stall as the crowd hums',
    aspect_ratio: '16:9',
    resolution: '1080p',
    duration: 5,
  }),
})
const generation = await res.json()
if (!res.ok) throw new Error(generation.error?.message ?? `HTTP ${res.status}`)

// 2. Poll
let gen
for (;;) {
  const poll = await fetch(`${API}/${generation.id}`, { headers })
  gen = await poll.json()
  if (!poll.ok) throw new Error(gen.error?.message ?? `HTTP ${poll.status}`)
  if (gen.status === 'succeeded') break
  if (gen.status === 'failed' || gen.status === 'cancelled') throw new Error(gen.error?.message ?? gen.status)
  await new Promise((r) => setTimeout(r, 5000))
}

// 3. Download. The link is valid for 7 days.
const file = await fetch(gen.video.url)
await fs.promises.writeFile('market.mp4', Buffer.from(await file.arrayBuffer()))
```

### References, in Python

Images set who and what, a video sets the motion, audio sets the sound. Each is a public `http` or `https` URL.

```python
import os

import requests

res = requests.post(
    "https://loopling.ai/v1/video/generations",
    headers={"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"},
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
print(res.json()["id"])  # poll it as in the quickstart
```

As pasted, 5 seconds at 480p beside a 4-second reference clip, whose seconds bill at the clip's rate: <!-- prices:start cost model=happywan resolution=480p seconds=9 -->$0.35<!-- prices:end -->. The two images, the clip and its sound are files we host; put your own links in their place.

### Edit a clip, in Python

Send your clip as `video_url` and say what changes. Leave `duration` and `aspect_ratio` out: the result runs as long as the source, in its frame.

```python
import os

import requests

res = requests.post(
    "https://loopling.ai/v1/video/generations",
    headers={"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"},
    json={
        "model": "happywan",
        "task": "edit",
        "video_url": "https://raw.githubusercontent.com/loopling-ai/muse-video-2-api/main/assets/muse-video-2-balloon-sea-cliff.mp4",
        "prompt": "Make it night: stars over the sea and the burner the only light, the same camera move",
        "resolution": "480p",
    },
)
res.raise_for_status()
print(res.json()["id"])  # poll it as in the quickstart
```

An edit bills the source's seconds plus the result's, every one at the clip's rate: about twice the source. As pasted, a 4-second source edited at 480p: <!-- prices:start cost model=happywan resolution=480p seconds=8 -->$0.31<!-- prices:end -->.

## Examples

The same code as files: [`quickstart.sh`](examples/quickstart.sh), [`quickstart.py`](examples/quickstart.py), [`quickstart.mjs`](examples/quickstart.mjs), [`references_to_video.py`](examples/references_to_video.py) and [`edit_video.py`](examples/edit_video.py).

## Questions

### What is HappyWan?

HappyWan is Alibaba's video model. It turns text, a first frame, a first and a last frame, or up to 70 references into one take of 2–45 seconds at up to 1080p, with sound on or off, and edits a clip of yours in words. On the loopling API, its model id is `happywan`.

### What does the HappyWan API cost per second?

Pay as you go, HappyWan costs <!-- prices:start line model=happywan -->$0.0385 a second at 480p, $0.0770 at 720p and $0.1540 at 1080p<!-- prices:end -->. Sound on or off costs the same, and each clip is rounded up to the cent once.

### What is the lowest HappyWan API price on loopling?

It is <!-- prices:start below model=happywan tier=volume_20k -->29%<!-- prices:end --> below official, from $5,000 of top-ups in the last 30 days. From $1,000 it is <!-- prices:start below model=happywan tier=volume_5k -->26%<!-- prices:end -->, and pay as you go <!-- prices:start below model=happywan -->23%<!-- prices:end -->. Every size at every rate: [the price table](#happywan-api-price-per-second).

### What does a 5-second, 10-second or 45-second HappyWan video cost?

A 5-second clip costs <!-- prices:start clip model=happywan seconds=5 -->$0.20 at 480p, $0.39 at 720p and $0.77 at 1080p<!-- prices:end -->. A 10-second clip costs <!-- prices:start clip model=happywan seconds=10 -->$0.39 at 480p, $0.77 at 720p and $1.54 at 1080p<!-- prices:end -->. A 45-second clip costs <!-- prices:start clip model=happywan seconds=45 -->$1.74 at 480p, $3.47 at 720p and $6.93 at 1080p<!-- prices:end -->. Pay as you go.

### What does $10 buy?

About <!-- prices:start buys model=happywan usd=10 -->259 seconds at 480p, 129 at 720p or 64 at 1080p<!-- prices:end -->. $10 is the smallest top-up.

### How do I get a HappyWan API key?

Sign in at [loopling.ai](https://loopling.ai/developers/keys) with Google or an emailed link, make one top-up, and create a key. No waitlist and no contract. Then send `"model": "happywan"` to `POST /v1/video/generations`.

### How many references does HappyWan take?

Up to 70 in one request: 50 images, 10 videos and 10 audio files. Each reference clip or sound runs 2–45 s; the videos together 45 s at most, and the audio together 45 s at most.

### How long can a HappyWan clip be?

2 to 45 seconds, in whole seconds, as one take. HappyWan has no default length, so always send `duration`.

### Can HappyWan start from an image, or end on one?

Both. Send `first_frame_url`, and `last_frame_url` beside it to set the ending, with a prompt. A frame adds nothing to the price.

### Can I turn the sound off?

Yes: `"generate_audio": false`. The price is the same.

### Can HappyWan extend a clip?

No. It edits a clip of yours (`task: "edit"`) but does not continue one; Seedance 2.5 extends.

### Can I call HappyWan from Python or ComfyUI?

Yes. From Python, send `POST /v1/video/generations` with `"model": "happywan"` and poll the id it returns: the [Python quickstart](#python) above is the whole script, and the [Python guide](https://loopling.ai/developers/docs/python) has more. In ComfyUI, the loopling Video nodes ([comfyui-loopling-video](https://github.com/loopling-ai/comfyui-loopling-video)) list `happywan` in their model dropdown and run on the same API key.

### Can I use my OpenAI SDK or OpenRouter code with HappyWan?

Yes. Change three lines: the address, the key and the model.

```python
import os

from openai import OpenAI

client = OpenAI(base_url="https://loopling.ai/v1", api_key=os.environ["LOOPLING_API_KEY"])
video = client.videos.create_and_poll(
    model="happywan",
    prompt="A paper lantern drifting over a night harbour, slow dolly in",
    seconds="8",
    size="1280x720",
)
client.videos.download_content(video.id).write_to_file("lantern.mp4")
```

As pasted: 8 seconds at 720p, <!-- prices:start cost model=happywan resolution=720p seconds=8 -->$0.62<!-- prices:end -->. Code for OpenRouter keeps its request: send it to `https://loopling.ai/v1/videos` with `"model": "happywan"`. Both, step by step: [openai-compatible-video-api](https://github.com/loopling-ai/openai-compatible-video-api).

## What you don't pay for

- A failed generation. It reads `failed` with `ink_charged: 0`.
- A deposit or a processing fee.
- Credit that expires. Yours doesn't.

Clips carry no watermark and are kept until you delete them.

## Same key, other models

<!-- prices:start siblings self=happywan -->
| Model | `model` | From, per second | Length | Code |
| --- | --- | ---: | --- | --- |
| PixVerse V7 | `pixverse-v7` | $0.0273 at 480p | 4–60 s | [pixverse-v7-api](https://github.com/loopling-ai/pixverse-v7-api) |
| Gemini Omni 1.2 Flash | `omni-1.2-flash` | $0.0535 at 720p | 3–15 s | [Model page](https://loopling.ai/developers/models/omni-1.2-flash) |
| Seedance 2.6 | `seedance-2.6` | $0.1945 at 720p | 4–30 s | [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api) |
| Seedance 2.6 Flash | `seedance-2.6-flash` | $0.0384 at 480p | 4–30 s | [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api) |
| Muse Video 2 | `muse-video-2` | $0.0616 at 720p | 4–30 s | [muse-video-2-api](https://github.com/loopling-ai/muse-video-2-api) |
| Kling 4.5 | `kling-4.5` | $0.0377 at 480p | 3–45 s | [kling-4.5-api](https://github.com/loopling-ai/kling-4.5-api) |
| Kling 4.0 | `kling-4.0` | $0.1208 at 720p | 4–30 s | [kling-4.0-api](https://github.com/loopling-ai/kling-4.0-api) |
| Seedance 2.0 Mini | `seedance-2.0-mini` | $0.0270 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |
| MAGI-2 | `magi-2` | $0.0616 at 1080p | 4–30 s | [magi-2-api](https://github.com/loopling-ai/magi-2-api) |
| Seedance 2.5 Flash | `seedance-2.5-flash` | $0.0517 at 480p | 4–30 s | [seedance-2.5-api](https://github.com/loopling-ai/seedance-2.5-api) |
| Seedance 2.5 | `seedance-2.5` | $0.0791 at 480p | 4–30 s | [seedance-2.5-api](https://github.com/loopling-ai/seedance-2.5-api) |
| Seedance 2.0 | `seedance-2.0` | $0.0541 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |
| Seedance 2.0 Fast | `seedance-2.0-fast` | $0.0433 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |

All of them as ComfyUI nodes: [comfyui-loopling-video](https://github.com/loopling-ai/comfyui-loopling-video). The finished film from one brief, on the same key: [loopling 1.1](https://github.com/loopling-ai/ai-film-generator-api). From [`/v1/models`](https://loopling.ai/v1/models), read on December 25, 2026.
<!-- prices:end -->

Images on the same key: Google's Nano Banana 3, from a prompt or up to 14 images of yours, at 1K or 2K: [nano-banana-3-api](https://github.com/loopling-ai/nano-banana-3-api).

---

loopling is an independent API provider, not affiliated with the models' makers.
