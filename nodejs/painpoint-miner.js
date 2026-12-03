#!/usr/bin/env node
/**
 * Mine Reddit pain points and print the LLM-ready research digest.
 * Node.js 18+ (built-in fetch). Copy .env.example to .env first.
 *
 *   node nodejs/painpoint-miner.js "CRM" saas,startups
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const envPath = path.join(root, ".env");
if (fs.existsSync(envPath)) {
  for (const line of fs.readFileSync(envPath, "utf8").split("\n")) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith("#") || !trimmed.includes("=")) continue;
    const idx = trimmed.indexOf("=");
    const key = trimmed.slice(0, idx).trim();
    const value = trimmed.slice(idx + 1).trim();
    if (!process.env[key]) process.env[key] = value;
  }
}

const query = process.argv[2] || "CRM";
const subreddits = process.argv[3] || "saas,startups";
const params = new URLSearchParams({
  q: query,
  subreddits,
  time: "year",
  limit: "10",
  includeMarkdown: "true",
});

const rapidKey = process.env.RAPIDAPI_KEY;
let url;
const headers = { Accept: "application/json" };
if (rapidKey && rapidKey !== "YOUR_RAPIDAPI_KEY") {
  const host = process.env.RAPIDAPI_HOST || "reddit-pain-point-search-scraper-api.p.rapidapi.com";
  url = `https://${host}/v1/painpoints?${params}`;
  headers["X-RapidAPI-Key"] = rapidKey;
  headers["X-RapidAPI-Host"] = host;
} else {
  const base = (process.env.API_BASE_URL || "https://reddit-painpoint-api.toolman98.workers.dev").replace(/\/$/, "");
  const secret = process.env.API_PROXY_SECRET || "YOUR_API_PROXY_SECRET";
  if (secret === "YOUR_API_PROXY_SECRET") {
    console.error("Set API_PROXY_SECRET in .env (or RAPIDAPI_KEY once the listing is live).");
    process.exit(2);
  }
  url = `${base}/v1/painpoints?${params}`;
  headers["X-Api-Proxy-Secret"] = secret;
}

const res = await fetch(url, { headers });
const body = await res.json();
if (!res.ok) {
  console.error(JSON.stringify(body, null, 2));
  process.exit(1);
}
console.log(body.llmReadyMarkdown || JSON.stringify(body, null, 2).slice(0, 4000));
