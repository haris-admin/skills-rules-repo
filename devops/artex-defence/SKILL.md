---
name: artex-defence
category: devops
description: >-
  Defend our internet-facing estate against ARTEX-class agentic offensive frameworks:
  passive posture check, WAF and rate-limit baseline, admin-surface gating, and the
  burst-pattern detection that catches machine-speed attacks. Use when safeguarding our
  public domains, adding a new internet-facing service, or responding to spray/probe bursts.
version: 1.0.0
author: Pluto
---

# ARTEX defence

ARTEX is an open-source, LLM-driven **offensive** framework (Go backend, embedded Next.js console,
six sub-agents: goals, planner, workers, reporter) that threat actors adopted in Aug–Nov 2026. It
does not invent new techniques — it automates known ones at machine speed. This skill is our
defensive framework for the five public domains.

> Microsoft Threat Intelligence (25 Nov 2026) and Google GTIG/Mandiant (30 Oct 2026) are the
> primary sources; F5 Labs and CrowdStrike published companion guidance. ARTEX is a *threat*
> framework — we do not run it; we defend against what it does.

## What it actually does (so the controls line up)

- **Tools it drives:** nmap, netcat, dig, whois, curl/wget, Playwright+Chromium, node, python3,
  git, ripgrep, jq — plus sqlmap, hydra, medusa, ncrack, nuclei, nikto, gobuster, ffuf,
  Metasploit, john, hashcat.
- **Attack surface it prefers:** HTTP applications and APIs — SQL injection, SSTI, XXE, file
  upload flaws, auth bypass (unsigned tokens, manipulated OAuth callbacks), IDOR. Also harvests
  JS bundles, source maps, runtime config and API docs to find internal routes, then enumerates
  REST/WebSocket/SSE endpoints.
- **Why it is different:** bursts. Mandiant measured individual execution sequences in **2–25
  seconds** (27 events in 23 s probing AWS permissions); one session produced **240 log events**
  with trial-and-error retries; first account to deep access in **~4 hours, one case 15 minutes**.
- **IOCs are weak on purpose:** source IP and User-Agent are configurable. Microsoft says the
  durable signal is **behavioural** — many varied requests in a brief window, retries on the same
  technique, rapid next-stage actions. Known artefacts to look for anyway: UA or words like
  `artex` / `authorized`; dropped files `artex-probe-<5 digits>`; incremental numeric markers in
  account names, passwords and email subjects.

## The five layers we enforce

1. **Inventory and exposure.** Every public host, subdomain, API and auth flow (including password
   reset) is known and owned. Admin surfaces are **not internet-facing** — put them behind
   Cloudflare Access / IP allow-list / VPN, not just a login form.
2. **Edge protection in prevention mode.** Cloudflare WAF managed rules on (SQLi, XSS, SSTI, XXE,
   file upload, path traversal); bot fight mode; managed challenge on /admin, /login, /api/auth.
   A WAF that only logs is a log, not a defence.
3. **Rate limits and bot challenges.** Per IP, per account, per API token, per session. Throttle
   account creation and sign-in. This is the single control that costs ARTEX its main advantage —
   the burst.
4. **Identity and secrets.** Phishing-resistant MFA on admin and cloud accounts; short-lived
   credentials; rotate on suspicion and invalidate sessions/tokens; **no secrets in public
   repos** (ARTEX scans GitHub for exposed keys — that is its supply-chain path).
5. **Egress and segmentation.** Outbound from internet-facing servers restricted to needed
   destinations; least privilege on every token; a compromised web server should not be able to
   reach the database, the cloud control plane, or the other four domains.

## Detection that actually catches it

Watch for **burst shape**, not strings:

- `requests/min` per IP or per session above the p99 of real traffic, especially across many
  distinct paths
- 4xx storms: 404s across path wordlists (`/admin`, `/.git`, `/.env`, `/wp-*`, `/api/v1/*`)
- repeated near-identical requests (retry loop) then a sudden shift to a different technique
- a single session producing dozens of events over seconds in app/auth logs
- POSTs to login/API endpoints from a session that never loaded the page's JS/CSS assets
- Cloudflare security events: managed challenge solved at machine cadence, or a new ASN per request

## Operating the check

```bash
python3 <SKILL_DIR>/scripts/artex_posture.py --domains <SKILL_DIR>/scripts/domains.txt \
  --json report.json --strict
```

Passive GET-only: security headers, WAF presence, HSTS/TLS/cert, cookie flags, admin surface
reachability, `.git`/`.env` exposure. It does **not** inject, fuzz or brute force — this is an
owner posture check, not a pentest.

A 200 on `/admin` from an SPA shell means the route is *reachable*; confirm whether the shell
renders data unauthenticated before calling it a break. The fix is the same either way: gate it at
the edge.

## Estate baseline (measured 17 Dec 2026)

All five are behind Cloudflare. `amlhive.com.au` is the reference implementation: CSP with nonce,
HSTS preload, frame-ancestors, permissions-policy, 403 on `/.git` and `/.env`, 404 on `/admin`.
The gaps found that day:

- **handledispute.com.au** — no HSTS, no CSP, no X-Frame-Options, no Referrer-Policy, and
  `/admin` returns 200 (dashboard shell). Weakest of the five.
- **kynexworks.com** — redirects to `kynexworks.com.au`; HSTS lacks includeSubDomains, no
  Permissions-Policy, `/admin` returns 200 (admin shell). Also: the `.com` is only a redirect —
  include both in WAF/rate-limit scope.
- **sonovantage.com** — no CSP; HSTS lacks includeSubDomains; X-Frame-Options where CSP
  frame-ancestors is preferred.
- **chargerail.com.au** — no CSP; HSTS lacks includeSubDomains; X-Frame-Options only.
- **amlhive.com.au** — only issue: `X-Powered-By: Next.js` (stack disclosure; disable it).

## Response runbook (suspected ARTEX activity)

1. **Do not block the IP alone** — it rotates. Challenge the session and tighten rate limits at
   the edge for the whole ASN; block the UA only as a tripwire, not the control.
2. **Invalidate** sessions and tokens for any account touched; rotate API keys, signing keys and
   the credentials of any secret that ever sat in a public repo.
3. **Check the write paths** the framework favours: file uploads, SQL error logs, template
   renders, OAuth callbacks, and any endpoint that returned 200 on an admin path.
4. **Preserve logs** for Cloudflare + app + auth before rotating, then search the burst window
   (±30 min) for the patterns above.
5. **Confirm outbound**: was any server able to reach an unexpected destination? If yes, treat
   the domain as compromised and isolate before restoring.
6. Record the incident, the window, and which layer failed; add the failing check as a new
   posture assertion.
