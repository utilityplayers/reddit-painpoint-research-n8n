#!/usr/bin/env python3
"""Mine Reddit pain points and print the LLM-ready research digest.

Uses the live Cloudflare Worker origin by default. Switch to RapidAPI by
setting RAPIDAPI_KEY (and optional RAPIDAPI_HOST) once the listing is public.

    python3 python/painpoint_miner.py "CRM" saas,startups
"""
from __future__ import annotations

import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

def load_env(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip())


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    load_env(root / ".env")
    query = sys.argv[1] if len(sys.argv) > 1 else "CRM"
    subreddits = sys.argv[2] if len(sys.argv) > 2 else "saas,startups"
    params = urllib.parse.urlencode(
        {"q": query, "subreddits": subreddits, "time": "year", "limit": "10", "includeMarkdown": "true"}
    )
    rapid_key = os.environ.get("RAPIDAPI_KEY")
    if rapid_key and rapid_key != "YOUR_RAPIDAPI_KEY":
        host = os.environ.get("RAPIDAPI_HOST", "reddit-pain-point-search-scraper-api.p.rapidapi.com")
        url = f"https://{host}/v1/painpoints?{params}"
        headers = {"X-RapidAPI-Key": rapid_key, "X-RapidAPI-Host": host, "Accept": "application/json"}
    else:
        base = os.environ.get("API_BASE_URL", "https://reddit-painpoint-api.toolman98.workers.dev").rstrip("/")
        secret = os.environ.get("API_PROXY_SECRET", "YOUR_API_PROXY_SECRET")
        url = f"{base}/v1/painpoints?{params}"
        headers = {"X-Api-Proxy-Secret": secret, "Accept": "application/json"}
        if secret == "YOUR_API_PROXY_SECRET":
            print("Set API_PROXY_SECRET in .env (or RAPIDAPI_KEY once the listing is live).", file=sys.stderr)
            return 2
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=90) as res:
        body = json.loads(res.read())
    print(body.get("llmReadyMarkdown") or json.dumps(body, indent=2)[:4000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
