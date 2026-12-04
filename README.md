# Move from Linkup to SpecStream in one line

Keep your Linkup code and its official SDK. Set the base URL to `https://api.specstream.ai/linkup/v1` in place of `https://api.linkup.so/v1` and use a [SpecStream](https://specstream.ai/migrate/linkup?src=gh-linkup-migration) key as the Bearer token. The body, `depth`, `outputType` and the reply stay Linkup's own.

```diff
  client = LinkupClient(
      api_key=os.environ["SPECSTREAM_API_KEY"],
+     base_url="https://api.specstream.ai/linkup/v1",
  )
```

SpecStream is the live web data engine: first on WideSearch and 99 on SimpleQA Verified ([benchmarks](https://specstream.ai/benchmarks)). Tested with `linkup-sdk` 0.25.0 for Python and `linkup-sdk` 3.8.0 for JavaScript.

## Python, with the official SDK

```python
import os
from linkup import LinkupClient

client = LinkupClient(
    api_key=os.environ["SPECSTREAM_API_KEY"],
    base_url="https://api.specstream.ai/linkup/v1",      # was https://api.linkup.so/v1
)
results = client.search(query="which EU startups raised a Series B in November 2026",
                        depth="standard", output_type="searchResults")
for r in results.results:
    print(r.name, r.url)

answer = client.search(query="when do the EU AI Act rules for general purpose models apply", depth="standard", output_type="sourcedAnswer")
print(answer.answer, [s.url for s in answer.sources])
```

Run it: `pip install -r requirements.txt && python python/linkup_sdk_example.py "your question"`. [`python/linkup_search.py`](python/linkup_search.py) makes the same call with the standard library only.

## Node, with the official SDK

```js
import { LinkupClient } from 'linkup-sdk'

const client = new LinkupClient({
  apiKey: process.env.SPECSTREAM_API_KEY,
  baseUrl: 'https://api.specstream.ai/linkup/v1',        // was https://api.linkup.so/v1
})
const { results } = await client.search({ query: 'which EU startups raised a Series B in November 2026', depth: 'standard', outputType: 'searchResults' })
```

Run it: `npm install && node node/linkupSdkExample.mjs "your question"`. [`node/linkupSearch.mjs`](node/linkupSearch.mjs) makes the same call with `fetch` only.

## cURL

```bash
curl https://api.specstream.ai/linkup/v1/search \
  -H "Authorization: Bearer $SPECSTREAM_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"q": "which EU startups raised a Series B in November 2026", "depth": "standard", "outputType": "searchResults"}'
```

## What carries over

| Linkup | On SpecStream |
|---|---|
| `POST /v1/search` and `GET /v1/search` | `/linkup/v1/search` |
| `q`, `depth` (`flash`, `fast`, `standard`, `deep`), `outputType` (`searchResults`, `sourcedAnswer`, `structured`) | the same |
| `structuredOutputSchema`, `includeSources`, `includeDomains`, `excludeDomains`, `fromDate`, `toDate`, `maxResults` | the same |
| `results[]` with `type`, `name`, `url`, `content`; `answer` with `sources[]`; your structured object | the same |
| Errors as `{"statusCode", "error": {"code", "message", "details"}}`, read by the SDK as `LinkupAuthenticationError` and the rest | the same shape |

`structured` fills the JSON object of your own schema from the pages the search read. Each reply also carries a `specstream` object with the `request_id` and the `price_usd` of the call.

## Prices

| | Price |
|---|---|
| `searchResults` at `flash`, `fast` or `standard` depth, up to 10 results | $0.001, which is $1 per 1,000 |
| `deep`, `sourcedAnswer` or `structured`, on the default search | $0.005, which is $5 per 1,000 |
| Free credit on sign up | $2, which is 2,000 fast searches, no card |
| [Monthly Pro Pass](https://specstream.ai/v1/billing/credit-plans/checkout?plan=starter) | $49 a month: 5,000 ready list rows a month and $49 of API credit |

The fast tier answers at a 937 ms median over 6,548 live calls in the 7 days to December 1, 2026. The Extract API reads any page as Markdown for $0.80 per 1,000 pages.

## Check it without a key

```bash
python check_live.py
```

```
https://api.specstream.ai/linkup replaces https://api.linkup.so/v1, key in the Authorization: Bearer header
no key       401 MISSING_API_KEY: Missing API key. Send your SpecStream API key in an Authorization: Bearer header. Get a ke
made up key  401 INVALID_TOKEN: SpecStream didn't accept this API key or token. Create a key under Agents & API, or connec
The route answers in Linkup's own error shape. Set SPECSTREAM_API_KEY to search.
```

A call with no key or a made up key is refused before any search runs, so the check spends nothing. With a made up key, both official SDKs raise `LinkupAuthenticationError`, as they do on Linkup.

## Test

```bash
pip install -r requirements.txt        # optional: adds the official SDK test
python -m unittest discover -s tests -v
npm install                            # optional: adds the official SDK test
node --test node/test.mjs
```

The tests run against a local stand-in for the route, with empty and missing fields, so they need no key and spend nothing.

## Links

* Linkup migration guide: [specstream.ai/migrate/linkup](https://specstream.ai/migrate/linkup)
* SpecStream vs Linkup: [specstream.ai/vs/linkup](https://specstream.ai/vs/linkup)
* All 70 drop-in APIs on 78 routes: [specstream.ai/docs/integrations/drop-in-search](https://specstream.ai/docs/integrations/drop-in-search)
* Search API: [specstream.ai/search-api](https://specstream.ai/search-api)
* Prices: [specstream.ai/pricing](https://specstream.ai/pricing)
* Get a key: [specstream.ai/workspace](https://specstream.ai/workspace)

## Related data and plans

* Side by side: [SerpApi alternative](https://specstream.ai/alternatives/serpapi), [Exa alternative](https://specstream.ai/alternatives/exa), [Tavily alternative](https://specstream.ai/alternatives/tavily), [Firecrawl alternative](https://specstream.ai/alternatives/firecrawl)
* Open samples with DOIs: [SpecStream tools](https://zenodo.org/records/23904369) and [Open Web Authority 100K](https://zenodo.org/records/24798026)
* API reference, quickstarts and the MCP server: [specstream.ai/docs](https://specstream.ai/docs)
* Every request ready to run in Postman: [SpecStream API collection](https://www.postman.com/specstream-9463290/specstream/collection/b1o0cmn/specstream-api)
* Ready datasets searched in plain words: [dataset finder](https://specstream.ai/tools/dataset-finder)
* Current offers: [specstream.ai/deals](https://specstream.ai/deals)
* Monthly plans: Starter $49, Growth $199 and Scale $499, each fee paid back as API credit; Enterprise from $2,500 a month. Every new account starts with $2 of credit, no card: [specstream.ai/pricing](https://specstream.ai/pricing)

## License

MIT
