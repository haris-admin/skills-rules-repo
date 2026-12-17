#!/usr/bin/env python3
"""ARTEX posture check — passive, owner-authorized, no exploitation.

Runs the checks that answer "would an agentic pentest framework find an easy door
here": security headers, WAF presence, admin surface exposure, secret-file exposure,
cookie flags, TLS and certificate state. It sends GET requests only; it does not
inject payloads, brute force, or enumerate beyond a short fixed path list.

Usage
  python3 artex_posture.py --domains domains.txt
  python3 artex_posture.py --domains domains.txt --json out.json
  python3 artex_posture.py --domains domains.txt --strict   # exit 1 if any FAIL
"""
from __future__ import annotations

import argparse
import json
import socket
import ssl
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

UA = "Mozilla/5.0 (owner-posture-check; +https://amlhive.com.au)"
TIMEOUT = 15

PROBES = ["/.git/config", "/.env", "/admin", "/wp-admin", "/.well-known/security.txt", "/robots.txt"]
ADMIN_LIKE = {"/admin", "/wp-admin"}


def fetch(url: str) -> tuple[int | None, dict[str, str], str, str | None]:
    """GET url; return (status, headers, final_url, error). No redirect follow for probes."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.geturl(), None
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in e.headers.items()}, url, None
    except Exception as e:  # noqa: BLE001
        return None, {}, url, f"{type(e).__name__}: {e}"


def tls_info(host: str) -> dict:
    out: dict = {}
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=TIMEOUT) as s:
            with ctx.wrap_socket(s, server_hostname=host) as ss:
                out["version"] = ss.version()
                cert = ss.getpeercert()
                out["issuer"] = dict(x[0] for x in cert.get("issuer", ())).get("organizationName")
                out["not_after"] = cert.get("notAfter")
                if cert.get("notAfter"):
                    exp = datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
                    out["days_to_expiry"] = (exp - datetime.now(timezone.utc)).days
    except Exception as e:  # noqa: BLE001
        out["error"] = f"{type(e).__name__}: {e}"
    return out


def check_domain(domain: str) -> dict:
    root = f"https://{domain}/"
    status, h, final, err = fetch(root)
    res: dict = {"domain": domain, "status": status, "final_url": final, "error": err,
                 "headers": h, "findings": [], "probes": {}}

    if err:
        res["findings"].append(("FAIL", "https", err))
        return res

    hsts = h.get("strict-transport-security", "")
    csp = h.get("content-security-policy", "")
    xfo = h.get("x-frame-options", "")
    nosniff = h.get("x-content-type-options", "")
    ref = h.get("referrer-policy", "")
    perm = h.get("permissions-policy", "")
    server = h.get("server", "")
    powered = h.get("x-powered-by", "")

    def add(level, key, msg):
        res["findings"].append((level, key, msg))

    # --- transport
    if not hsts:
        add("FAIL", "hsts", "no Strict-Transport-Security header")
    else:
        ma = "max-age=0" in hsts
        if ma:
            add("FAIL", "hsts", f"HSTS weak: {hsts}")
        elif "includeSubDomains" not in hsts:
            add("WARN", "hsts", f"HSTS without includeSubDomains: {hsts}")
        else:
            add("OK", "hsts", hsts)

    # --- browser containment
    if "frame-ancestors" in csp:
        add("OK", "frame", "frame-ancestors in CSP")
    elif xfo:
        add("WARN", "frame", f"X-Frame-Options only ({xfo}); prefer CSP frame-ancestors")
    else:
        add("FAIL", "frame", "no X-Frame-Options and no CSP frame-ancestors (clickjacking)")

    if not csp:
        add("FAIL", "csp", "no Content-Security-Policy (XSS containment missing)")
    else:
        add("OK", "csp", f"present ({len(csp)} chars)")

    if nosniff.lower() == "nosniff":
        add("OK", "nosniff", "nosniff")
    else:
        add("FAIL", "nosniff", "missing X-Content-Type-Options: nosniff")

    if ref:
        add("OK", "referrer", ref)
    else:
        add("WARN", "referrer", "no Referrer-Policy")
    if perm:
        add("OK", "permissions", perm)
    else:
        add("WARN", "permissions", "no Permissions-Policy")

    # --- disclosure
    if powered:
        add("WARN", "disclosure", f"X-Powered-By leaks stack: {powered}")
    if server and "cloudflare" not in server.lower():
        add("WARN", "disclosure", f"Server header: {server}")
    elif server:
        add("OK", "waf", f"Cloudflare edge in front (server={server})")
    else:
        add("WARN", "waf", "no Server header seen — confirm a WAF is in front")

    # --- cookies
    raw = h.get("set-cookie", "")
    if raw:
        missing = [f for f in ("secure", "httponly", "samesite") if f not in raw.lower()]
        if missing:
            add("WARN", "cookies", f"Set-Cookie missing flags: {missing}")
        else:
            add("OK", "cookies", "cookie flags set")

    # --- TLS
    t = tls_info(domain)
    res["tls"] = t
    if t.get("error"):
        add("WARN", "tls", t["error"])
    else:
        if t.get("version") and t["version"] < "TLSv1.2":
            add("FAIL", "tls", f"old TLS version {t['version']}")
        else:
            add("OK", "tls", f"{t.get('version')} cert {t.get('issuer')} expires in {t.get('days_to_expiry')}d")
        if t.get("days_to_expiry") is not None and t["days_to_expiry"] < 21:
            add("WARN", "cert", f"certificate expires in {t['days_to_expiry']} days")

    # --- exposure probes (GET only, no payloads)
    for p in PROBES:
        code, ph, _, perr = fetch(root.rstrip("/") + p)
        res["probes"][p] = code
        if p == "/.git/config" and code == 200:
            add("FAIL", "exposure", "Git metadata exposed at /.git/config")
        if p == "/.env" and code == 200:
            add("FAIL", "exposure", ".env exposed")
        if p in ADMIN_LIKE and code == 200:
            add("FAIL", "exposure", f"admin surface reachable: {p} -> 200")
        if p == "/.well-known/security.txt" and code != 200:
            add("INFO", "security.txt", f"absent ({code})")
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--domains", required=True)
    ap.add_argument("--json")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()

    doms = [d.strip() for d in Path(a.domains).read_text(encoding="utf-8").splitlines()
            if d.strip() and not d.startswith("#")]
    results = [check_domain(d) for d in doms]

    worst = 0
    for r in results:
        print(f"\n{'='*74}\n{r['domain']}  ->  {r['status']} {r['final_url']}")
        if r.get("error"):
            print("  ERROR", r["error"]); worst = max(worst, 2); continue
        for level, key, msg in r["findings"]:
            if level in ("FAIL", "WARN"):
                print(f"  {level:<4} {key:<12} {msg}")
        fails = sum(1 for f in r["findings"] if f[0] == "FAIL")
        warns = sum(1 for f in r["findings"] if f[0] == "WARN")
        print(f"  -- {fails} FAIL, {warns} WARN, probes {r['probes']}")
        worst = max(worst, 1 if fails else 0)

    if a.json:
        Path(a.json).write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")
        print(f"\nwrote {a.json}")
    return 1 if (a.strict and worst) else 0


if __name__ == "__main__":
    sys.exit(main())
