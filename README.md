# Reddit Pain-Point Research for n8n, RAG & SaaS Founders

Open-source starters that turn **public Reddit threads** into structured pain-point research for LLM, RAG, n8n, LangChain and founder interviews.

This repository is the 1:1 distribution companion to:

- The live Cloudflare Worker API at [reddit-painpoint-api.toolman98.workers.dev](https://reddit-painpoint-api.toolman98.workers.dev) (`GET /health` and `GET /openapi.json` are public)
- The no-code Apify Store entry [`toolman98/reddit-painpoint-search-scraper`](https://apify.com/toolman98/reddit-painpoint-search-scraper) (console: [LNNjZrMuzCBqiVCWv](https://console.apify.com/actors/LNNjZrMuzCBqiVCWv)) — week-1 icebreaker pricing **$0.0008 per post**
- The live RapidAPI listing (subscribe here): [Reddit Pain-Point & Search Scraper API](https://rapidapi.com/toolman98-toolman98-default/api/reddit-pain-point-search-scraper-api) · [Pricing](https://rapidapi.com/toolman98-toolman98-default/api/reddit-pain-point-search-scraper-api/pricing) — see `config/rapidapi.json`

It ships runnable **Python**, **Node.js** and **cURL** examples, **real (abridged) JSON from live smoke tests**, and an **importable n8n workflow**. Zero secrets in the repo — placeholders only.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![n8n](https://img.shields.io/badge/n8n-workflow-orange.svg)](n8n/reddit-painpoint-miner-to-llm-report.json)
[![Apify](https://img.shields.io/badge/Apify-Actor-76d813.svg)](https://apify.com/toolman98/reddit-painpoint-search-scraper)

## What you get back

Each post is normalized to:

| Field | Meaning |
| --- | --- |
| `id`, `title`, `subreddit`, `author` | Reddit submission identity |
| `score`, `numComments`, `createdUtc`, `permalink`, `selftext` | Engagement and body |
| `painPointSignals` | Detected categories: `complaint`, `question`, `budget`, `alternative`, `wish`, `churn` plus matched keywords |
| `painScore` | 0–100 score combining signals and engagement |
| `llmReadyMarkdown` | Ready-to-ingest Markdown for RAG / ChatGPT / Claude / n8n |

The specialized `GET /v1/painpoints` endpoint also expands the query (alternatives, pricing, frustrated, recommendations, “wish there was”), clusters posts, and returns a combined research digest.

## Architecture

```mermaid
flowchart LR
  subgraph Clients
    PY[Python script]
    ND[Node.js script]
    N8[n8n workflow]
    CURL[cURL]
  end
  subgraph Origins
    W[Cloudflare Worker API]
    A[Apify Actor]
    R[RapidAPI gateway]
  end
  subgraph Upstream["Public Reddit sources"]
    OR[old.reddit.com / www.reddit.com JSON + RSS]
    AS[Arctic Shift fallback]
    PP[Pullpush fallback]
  end
  LLM[Your LLM / RAG / Notion / Sheets]
  PY --> W
  ND --> W
  N8 --> W
  CURL --> W
  PY -.-> R
  N8 -.-> R
  A --> Upstream
  W --> Upstream
  W --> LLM
  A --> LLM
```

Official Reddit often returns a 403 or an HTML interstitial to datacenter and Cloudflare edge IPs. The API tries `old.reddit.com` / `www.reddit.com` JSON and RSS first, then automatically falls back to Arctic Shift (the path that returned **HTTP 200** in our live Cloudflare-edge smoke test on 2026-12-03) and Pullpush.

## API endpoints

Origin: `https://reddit-painpoint-api.toolman98.workers.dev`

| Method | Path | Auth | Purpose |
| --- | --- | --- | --- |
| `GET` | `/health` | Public | Liveness |
| `GET` | `/openapi.json` | Public | OpenAPI 3.0.3 (RapidAPI-import ready, no `security` schemes) |
| `GET` | `/v1/search` | `X-Api-Proxy-Secret` or `X-RapidAPI-Proxy-Secret` | Keyword search (`q`, `subreddit`, `sort`, `time`, `limit`, `includeMarkdown`) |
| `GET` | `/v1/subreddit` | same | `hot` / `new` / `top` / `rising` listing |
| `GET` | `/v1/thread` | same | Post + top comments + Markdown digest (`url` or `postId`) |
| `GET` | `/v1/painpoints` | same | Research mining with query expansion, `painScore`, clusters, digest |

## Quickstart

```bash
cp .env.example .env   # then paste API_PROXY_SECRET (Worker) or RAPIDAPI_KEY

# Research digest for "CRM" across r/saas and r/startups
python3 python/painpoint_miner.py "CRM" saas,startups
# or: node nodejs/painpoint-miner.js "CRM" saas,startups
# or: ./curl/painpoints.sh "CRM" saas,startups
```

### 10-second curl

Subscribe on the [RapidAPI listing](https://rapidapi.com/toolman98-toolman98-default/api/reddit-pain-point-search-scraper-api), export `RAPIDAPI_KEY`, and run:

```bash
curl -sS "https://reddit-pain-point-search-scraper-api.p.rapidapi.com/v1/painpoints?q=CRM&subreddits=saas,startups&time=year&limit=10&includeMarkdown=true" \
  -H "X-RapidAPI-Key: $RAPIDAPI_KEY" \
  -H "X-RapidAPI-Host: reddit-pain-point-search-scraper-api.p.rapidapi.com"
```

The same call via the helper script is [`curl/painpoints.sh`](curl/painpoints.sh). To use the Worker origin instead, set `API_PROXY_SECRET` as shown in `.env.example`.

### n8n

1. In n8n: **Workflows → ⋯ → Import from File**, pick [`n8n/reddit-painpoint-miner-to-llm-report.json`](n8n/reddit-painpoint-miner-to-llm-report.json).
2. Open **Set Input** and replace `YOUR_API_PROXY_SECRET`.
3. Click **Test workflow**. Append an OpenAI / Anthropic / local LLM node to the `prompt` field if you want a written report.

To use the live RapidAPI listing, change `apiBaseUrl` to `https://reddit-pain-point-search-scraper-api.p.rapidapi.com` and swap the header to `X-RapidAPI-Key` / `X-RapidAPI-Host`. Subscribe / docs: https://rapidapi.com/toolman98-toolman98-default/api/reddit-pain-point-search-scraper-api — pricing: https://rapidapi.com/toolman98-toolman98-default/api/reddit-pain-point-search-scraper-api/pricing

## Live sample (abridged)

From a production smoke test of `GET /v1/painpoints?q=CRM&subreddits=saas,startups` against the Cloudflare Worker on 2026-12-03 (Asia/Shanghai). Source used from the edge: **arctic-shift**. Full abridged fixtures live in [`examples/`](examples/).

```json
{
  "success": true,
  "mode": "painpoints",
  "query": "CRM",
  "expandedQueries": [
    "CRM",
    "CRM alternative",
    "CRM pricing",
    "CRM frustrated",
    "CRM recommendation",
    "wish there was CRM"
  ],
  "source": "arctic-shift",
  "count": 10,
  "clusters": [
    { "label": "complaint", "count": 9, "avgPainScore": 88.9 },
    { "label": "budget", "count": 1, "avgPainScore": 74.6 }
  ],
  "posts": [
    {
      "id": "1ybq1f1",
      "title": "Has anyone vibe-coded their own CRM instead of buying one? Was it actually worth it?",
      "subreddit": "SaaS",
      "painScore": 100,
      "painPointSignals": {
        "categories": ["complaint", "budget", "alternative", "question"],
        "keywords": ["bugs", "issues", "problems", "has anyone", "worth it", "instead of", "compared to"]
      }
    }
  ]
}
```

The Apify cloud test run `DXcaBC4qtz9DtCfhR` finished **SUCCEEDED** in 7.4s with 8 dataset items and the same CRM research query. See [`examples/apify-cloud-test-sample.json`](examples/apify-cloud-test-sample.json).

## No-code on Apify Store

Prefer a form in the browser instead of a REST call? Open the live Store page [toolman98/reddit-painpoint-search-scraper](https://apify.com/toolman98/reddit-painpoint-search-scraper) and click **Try for free**. It supports the same four modes (`painpoints`, `search`, `subreddit`, `thread`) and writes one dataset record per post. Week-1 icebreaker pricing is **$0.0008 per post** (`post-extracted`), plus the platform start fee. Console: [LNNjZrMuzCBqiVCWv](https://console.apify.com/actors/LNNjZrMuzCBqiVCWv).

Optional Actor curl (uses an [Apify API token](https://console.apify.com/settings/integrations), never commit it):

```bash
curl -sS "https://api.apify.com/v2/acts/toolman98~reddit-painpoint-search-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"mode":"painpoints","query":"CRM","subreddits":["saas","startups"],"time":"year","limit":10,"includeMarkdown":true}'
```

## License

MIT © 2026 toolman98. See [LICENSE](LICENSE). Do not commit API keys, proxy secrets or Apify tokens — see [SECURITY.md](SECURITY.md).
