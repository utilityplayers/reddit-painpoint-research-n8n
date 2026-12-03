# Security policy

This repository is a public example kit. It must never contain:

- RapidAPI keys (`X-RapidAPI-Key`, `RAPIDAPI_KEY`)
- Cloudflare Worker proxy secrets (`PROXY_SECRET`, `X-RapidAPI-Proxy-Secret`, `X-Api-Proxy-Secret`)
- Apify tokens, PayPal credentials, or any personal account passwords

Report a leaked secret in a commit or issue by rotating the key on the issuing platform first, then opening an issue without pasting the secret.
