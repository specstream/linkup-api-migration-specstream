// node --test node/test.mjs  (Node 18+). A local stand-in for the route, so it runs offline and spends nothing.
// With linkup-sdk installed (npm install linkup-sdk), the official client is tested too.
import { test, before, after } from 'node:test'
import assert from 'node:assert/strict'
import http from 'node:http'

const seen = []
const server = http.createServer((req, res) => {
  let raw = ''
  req.on('data', (c) => (raw += c))
  req.on('end', () => {
    const body = JSON.parse(raw || '{}')
    seen.push({ path: req.url, body, auth: req.headers.authorization })
    res.setHeader('Content-Type', 'application/json')
    if (!req.headers.authorization || req.headers.authorization.trim() === 'Bearer') {
      res.statusCode = 401
      return res.end(JSON.stringify({ statusCode: 401, error: { code: 'MISSING_API_KEY', message: 'Missing API key.', details: [] } }))
    }
    if (body.outputType === 'sourcedAnswer') {
      return res.end(JSON.stringify({ answer: 'Twelve startups', sources: [{ name: '', url: 'https://news.example/a', snippet: '', favicon: '' }] }))
    }
    res.end(JSON.stringify({ results: [
      { type: 'text', name: 'Series B rounds in Europe', url: 'https://news.example/a', content: 'Twelve startups.', favicon: '' },
      { type: 'text', name: '', url: 'https://fund.example/p', content: '', favicon: '' },
    ] }))
  })
})
let mod
let base
before(async () => {
  await new Promise((r) => server.listen(0, '127.0.0.1', r))
  base = `http://127.0.0.1:${server.address().port}`
  process.env.LINKUP_BASE_URL = base
  mod = await import('./linkupSearch.mjs')
})
after(() => server.close())

test('same path, body and Bearer header as Linkup', async () => {
  await mod.search('series b', { depth: 'fast', key: 'test-key', maxResults: 5 })
  assert.deepEqual(seen.at(-1), { path: '/search', body: { q: 'series b', depth: 'fast', outputType: 'searchResults', maxResults: 5 }, auth: 'Bearer test-key' })
})

test('empty fields read as empty', async () => {
  const found = mod.results(await mod.search('series b', { key: 'k' }))
  assert.deepEqual(found[1], { name: '', url: 'https://fund.example/p', content: '' })
})

test('a missing key is a Linkup shaped error', async () => {
  await assert.rejects(mod.search('q', { key: '' }), (e) => e.status === 401 && e.code === 'MISSING_API_KEY')
})

test('the official linkup-sdk with baseUrl', async (t) => {
  let LinkupClient
  try {
    ({ LinkupClient } = await import('linkup-sdk'))
  } catch {
    return t.skip('npm install linkup-sdk to test the official client')
  }
  const client = new LinkupClient({ apiKey: 'test-key', baseUrl: base })
  const found = await client.search({ query: 'series b', depth: 'standard', outputType: 'searchResults' })
  assert.equal(found.results[0].name, 'Series B rounds in Europe')
  const answer = await client.search({ query: 'series b', depth: 'standard', outputType: 'sourcedAnswer' })
  assert.equal(answer.answer, 'Twelve startups')
  assert.equal(seen.at(-1).auth, 'Bearer test-key')
})
