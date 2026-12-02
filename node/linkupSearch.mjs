// Linkup's /search, answered by SpecStream, with fetch only (Node 18+).
// The one line that moves: BASE. Linkup's body, Bearer header and reply stay as they are.
//
//   SPECSTREAM_API_KEY=your_key node node/linkupSearch.mjs "which EU startups raised a Series B in November 2026"

export const BASE = process.env.LINKUP_BASE_URL ?? 'https://api.specstream.ai/linkup/v1' // was https://api.linkup.so/v1

export class LinkupError extends Error {
  constructor(status, code, message) {
    super(`HTTP ${status} ${code}: ${message}`)
    Object.assign(this, { status, code, detail: message })
  }
}

export async function search(q, { depth = 'standard', outputType = 'searchResults', key = process.env.SPECSTREAM_API_KEY ?? '', ...more } = {}) {
  const res = await fetch(`${BASE}/search`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ q, depth, outputType, ...more }),
  })
  const reply = await res.json().catch(() => ({}))
  if (!res.ok) throw new LinkupError(res.status, reply.error?.code ?? '', reply.error?.message ?? res.statusText)
  return reply
}

export const results = (reply) => (reply?.results ?? []).map((r) => ({ name: r.name ?? '', url: r.url ?? '', content: r.content ?? '' }))

if (import.meta.url === `file://${process.argv[1]}`) {
  const q = process.argv.slice(2).join(' ')
  if (!q) {
    console.log('node node/linkupSearch.mjs "your question"')
    process.exit(2)
  }
  try {
    const reply = await search(q, { outputType: 'sourcedAnswer' })
    console.log(`Answer: ${reply.answer || '(none printed by the pages)'}\n`)
    for (const s of reply.sources ?? []) console.log(`  ${s.name ?? ''}\n  ${s.url ?? ''}`)
  } catch (error) {
    console.error(error.message)
    process.exit(1)
  }
}
