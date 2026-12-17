# Every public host we own carries the same defensive baseline

**Status:** Canonical · **Created:** 2026-12-17 · **Applies to:** all agents adding, reviewing or documenting an internet-facing host we own

An agentic offensive framework does not need a zero-day. It needs an unpatched host, an internet-facing admin page, a missing rate limit or a secret in a public repo. The baseline below is the minimum for every domain we run — measured, not asserted.

## Why this exists
**Dec 2026:** ARTEX, an LLM-driven pentest framework (Go + Next.js, six sub-agents), was adopted by state and criminal actors within months of release. Microsoft and Mandiant both note its speed comes from brute iteration: 2–25 second bursts, 240 log events in one session, first-access-to-deep-access in as little as 15 minutes. A passive scan of our five public domains on 17 Dec 2026 found two with a reachable `/admin` route, three with no Content-Security-Policy, one with no HSTS at all — all fixable in a Cloudflare rule, none needing a new product.

## Rules
1. Every internet-facing host is listed in `devops/artex-defence/scripts/domains.txt` and passes `artex_posture.py --strict` before launch and at each review. A new subdomain is added to the list the day it is created.
2. Admin surfaces are gated at the edge (Cloudflare Access, IP allow-list or VPN) — a login form on a public route is not enough. `/admin` returning 200 from an SPA shell counts as reachable.
3. The WAF runs in **prevention** mode with managed rules for SQLi/XSS/SSTI/XXE/file upload, and per-IP, per-account and per-token rate limits are on. Log-only WAF is not a control.
4. No secret ever reaches a public repository. A key found in a public repo is rotated, not removed from the tip commit — the framework scans history.
5. Every public host sends HSTS with `includeSubDomains` (preload where possible), a CSP, `X-Content-Type-Options: nosniff`, and a frame-ancestors directive. `X-Powered-By` and version banners are stripped.
6. Alerts fire on **burst shape**, not signatures: request rate per IP/session above p99 across many distinct paths, 404 storms across a wordlist, and auth/API events clustered in seconds. IP and User-Agent are attacker-controlled and cannot be the control.
7. Outbound traffic from internet-facing servers is restricted to required destinations. A host that can reach the database, the cloud control plane and the other four domains is one compromise away from all of them.
