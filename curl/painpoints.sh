#!/usr/bin/env bash
# Mine Reddit pain points. Copy ../.env.example to ../.env first.
# Usage: ./curl/painpoints.sh "CRM" saas,startups
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [[ -f "$ROOT/.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "$ROOT/.env"
  set +a
fi
QUERY="${1:-CRM}"
SUBS="${2:-saas,startups}"
if [[ -n "${RAPIDAPI_KEY:-}" && "${RAPIDAPI_KEY}" != "YOUR_RAPIDAPI_KEY" ]]; then
  HOST="${RAPIDAPI_HOST:-reddit-pain-point-search-scraper-api.p.rapidapi.com}"
  curl -sS "https://${HOST}/v1/painpoints?q=$(printf %s "$QUERY" | jq -sRr @uri)&subreddits=${SUBS}&time=year&limit=10&includeMarkdown=true" \
    -H "X-RapidAPI-Key: ${RAPIDAPI_KEY}" \
    -H "X-RapidAPI-Host: ${HOST}"
else
  BASE="${API_BASE_URL:-https://reddit-painpoint-api.toolman98.workers.dev}"
  if [[ -z "${API_PROXY_SECRET:-}" || "${API_PROXY_SECRET}" == "YOUR_API_PROXY_SECRET" ]]; then
    echo "Set API_PROXY_SECRET in .env (or RAPIDAPI_KEY once the listing is live)." >&2
    exit 2
  fi
  curl -sS "${BASE}/v1/painpoints?q=$(python3 -c 'import urllib.parse,sys; print(urllib.parse.quote(sys.argv[1]))' "$QUERY")&subreddits=${SUBS}&time=year&limit=10&includeMarkdown=true" \
    -H "X-Api-Proxy-Secret: ${API_PROXY_SECRET}"
fi
echo
