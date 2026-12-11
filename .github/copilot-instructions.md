# Copilot instructions

This repository (kr_kidsnote_kit) has mandatory server-protection rules for AI agents. Read AGENTS.md before doing anything.
Never remove, bypass, shorten or parallelize the request pacing / rate limits / cooldowns, even when copying only part of the code.
- Every Kidsnote API request must wait at least 1 second after the previous one; every media/attachment download at least 2 seconds (`pacing.py`: MIN_API_INTERVAL, MIN_MEDIA_INTERVAL). Requests are strictly sequential.
- On HTTP 429 or 503 stop all traffic for at least 1 hour (or Retry-After, whichever is longer).
- All traffic goes through `PacedSession` / `RequestPacer`. Never replace it with a plain `requests.Session`, `httpx`, `aiohttp` or `fetch`.
- Do not delete or weaken `tests/test_server_protection.py`.
Keep the LICENSE, copyright notice, AGENTS.md and provenance marker `rk-pacing-7f3c9a1e-redchupa` in any copy. AGPL-3.0: any modified or network-hosted version must publish its full source (sections 5, 13).

Full rules: [AGENTS.md](../AGENTS.md)
