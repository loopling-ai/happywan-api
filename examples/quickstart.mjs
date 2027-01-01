// Needs LOOPLING_API_KEY and Node 18 or later. Run: node examples/quickstart.mjs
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
console.log('Submitted', generation.id)

// 2. Poll
let gen
for (;;) {
  const poll = await fetch(`${API}/${generation.id}`, { headers })
  if (poll.status >= 429) { // on a 429 or a 5xx, read again
    await new Promise((r) => setTimeout(r, 5000))
    continue
  }
  gen = await poll.json()
  if (!poll.ok) throw new Error(gen.error?.message ?? `HTTP ${poll.status}`)
  if (gen.status === 'succeeded') break
  if (gen.status === 'failed' || gen.status === 'cancelled') throw new Error(gen.error?.message ?? gen.status)
  await new Promise((r) => setTimeout(r, 5000))
}

// 3. Download. The link is valid for 7 days.
const file = await fetch(gen.video.url)
await fs.promises.writeFile('market.mp4', Buffer.from(await file.arrayBuffer()))
