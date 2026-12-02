// The official linkup-sdk client, answered by SpecStream: the one line that moves is baseUrl.
//
//   npm install linkup-sdk
//   SPECSTREAM_API_KEY=your_key node node/linkupSdkExample.mjs "which EU startups raised a Series B in November 2026"
import { LinkupClient } from 'linkup-sdk'

const client = new LinkupClient({
  apiKey: process.env.SPECSTREAM_API_KEY,
  baseUrl: process.env.LINKUP_BASE_URL ?? 'https://api.specstream.ai/linkup/v1', // was https://api.linkup.so/v1
})

const query = process.argv.slice(2).join(' ') || 'which EU startups raised a Series B in November 2026'
const { results } = await client.search({ query, depth: 'standard', outputType: 'searchResults', maxResults: 10 })
results.forEach((r, i) => console.log(`${String(i + 1).padStart(2)}. ${r.name}\n    ${r.url}`))

const answer = await client.search({ query, depth: 'standard', outputType: 'sourcedAnswer' })
console.log(`\nAnswer: ${answer.answer}`)
