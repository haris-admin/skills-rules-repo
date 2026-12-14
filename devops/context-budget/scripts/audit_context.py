#!/usr/bin/env python3
"""Audit the standing context tax of an agent profile.

Counts what is loaded before any task starts — skill index entries, rule corpus, cron prompts,
MCP server tool schemas — and reports the largest offenders plus a budget verdict.

Usage
  python3 audit_context.py --repo C:/Code/github/haris-admin/skills-rules-repo
  python3 audit_context.py --repo <repo> --profile %LOCALAPPDATA%/hermes/profiles/pluto
  python3 audit_context.py --repo <repo> --json

Exit codes: 0 report produced (even when over budget), 2 cannot run.
Budget overruns are reported, not raised: this is a measurement, not a gate.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CHARS_PER_TOKEN = 4.0
BUDGET_CHARS = 60_000          # skill index + rule index a session carries by default
INDEX_FIELD_BUDGET = 60        # description chars that actually survive the index truncation


def read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def frontmatter(text: str) -> dict:
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        if k.strip() and v.strip():
            out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def skills(root: Path) -> list[dict]:
    rows = []
    for sm in root.rglob("SKILL.md"):
        if ".archive" in sm.parts or "_archive" in sm.parts:
            continue
        fm = frontmatter(read(sm))
        name = fm.get("name") or sm.parent.name
        desc = fm.get("description") or ""
        rows.append({
            "name": name,
            "dir": str(sm.parent.relative_to(root)),
            "desc_chars": len(desc),
            "index_chars": len(name) + len(desc),
            "body_chars": len(read(sm)),
        })
    return rows


def rules(root: Path) -> list[dict]:
    d = root / "rules"
    if not d.is_dir():
        return []
    out = []
    for f in d.glob("*.md"):
        if f.name.lower() == "readme.md":
            continue
        t = read(f)
        h1 = next((ln[2:].strip() for ln in t.splitlines() if ln.startswith("# ")), f.stem)
        out.append({"name": f.stem, "heading": h1, "chars": len(t)})
    return out


def cron(profile: Path) -> list[dict]:
    jf = profile / "cron" / "jobs.json"
    if not jf.is_file():
        return []
    try:
        data = json.loads(read(jf))
    except json.JSONDecodeError:
        return []
    jobs = data if isinstance(data, list) else data.get("jobs", data)
    if isinstance(jobs, dict):
        jobs = list(jobs.values())
    out = []
    for j in jobs:
        if not isinstance(j, dict) or j.get("enabled") is False:
            continue
        text = " ".join(str(j.get(k) or "") for k in ("name", "prompt", "script"))
        out.append({"name": str(j.get("name") or j.get("id"))[:70], "chars": len(text)})
    return out


def mcp(profile: Path) -> tuple[int, bool]:
    cfg = profile / "config.yaml"
    if not cfg.is_file():
        return 0, False
    t = read(cfg)
    m = re.search(r"^mcp_servers:\s*$(.*?)(?=^\S)", t, re.S | re.M)
    if not m:
        return 0, True
    tools = len(re.findall(r"^\s{2,4}[-]?\s*name:", m.group(1), re.M))
    return tools, True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="skills-rules-repo root")
    ap.add_argument("--profile", help="Hermes profile dir (for cron jobs and MCP config)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    repo = Path(a.repo)
    if not repo.is_dir():
        print(f"cannot run: repo not found: {repo}", file=sys.stderr)
        return 2

    sk = skills(repo)
    ru = rules(repo)
    cr = cron(Path(a.profile)) if a.profile else []
    tools, mcp_read = mcp(Path(a.profile)) if a.profile else (0, False)

    index_chars = sum(r["index_chars"] for r in sk) + sum(len(r["heading"]) + 2 for r in ru)
    body_chars = sum(r["body_chars"] for r in sk)
    rule_chars = sum(r["chars"] for r in ru)
    cron_chars = sum(r["chars"] for r in cr)
    mcp_chars = tools * 500 * CHARS_PER_TOKEN      # ~sentence per tool, 4 chars/token

    payload = {
        "skills": len(sk),
        "rules": len(ru),
        "cron_enabled": len(cr),
        "mcp_tools": tools if mcp_read else None,
        "chars": {
            "skill_index": index_chars,
            "skill_bodies": body_chars,
            "rules": rule_chars,
            "cron_prompts": cron_chars,
            "mcp_schemas": int(mcp_chars),
        },
        "est_tokens_standing": int(index_chars / CHARS_PER_TOKEN),
        "est_tokens_if_all_bodies_loaded": int((index_chars + body_chars + rule_chars) / CHARS_PER_TOKEN),
        "budget_chars": BUDGET_CHARS,
        "over_budget": index_chars > BUDGET_CHARS,
        "long_descriptions": sorted(sk, key=lambda r: -r["desc_chars"])[:10],
        "long_bodies": sorted(sk, key=lambda r: -r["body_chars"])[:10],
        "long_cron": sorted(cr, key=lambda r: -r["chars"])[:5],
    }

    if a.json:
        print(json.dumps(payload, indent=2))
        return 0

    print("CONTEXT BUDGET AUDIT")
    print("=" * 60)
    print(f"corpus            {len(sk)} skills, {len(ru)} rules")
    print(f"skill index       {index_chars:>8,} chars  ~{int(index_chars / CHARS_PER_TOKEN):>7,} tokens  (what every session pays)")
    print(f"rules index       {rule_chars:>8,} chars  (loaded by category, not all at once)")
    print(f"skill bodies      {body_chars:>8,} chars  (paid only when a skill is opened)")
    if a.profile:
        print(f"cron prompts      {cron_chars:>8,} chars  across {len(cr)} enabled jobs")
        if not mcp_read:
            print("mcp               no config.yaml found in profile")
        elif tools:
            print(f"mcp schemas       {int(mcp_chars):>8,} chars  ~{tools} tools x ~500 tokens")
        else:
            print("mcp               0 servers configured")
    print(f"\nstanding cost     ~{int(index_chars / CHARS_PER_TOKEN):,} tokens before any task")
    print(f"budget            {BUDGET_CHARS:,} chars  ->  {'OVER' if index_chars > BUDGET_CHARS else 'within'}")

    print("\nTOP DESCRIPTIONS (these are the index; anything past ~60 chars is truncated)")
    for r in payload["long_descriptions"][:5]:
        flag = "TRUNCATED" if r["desc_chars"] > INDEX_FIELD_BUDGET else "ok"
        print(f"  {r['desc_chars']:>4}  {flag:<9} {r['name']}")

    print("\nTOP BODIES (opened on demand, but they are what the agent reads)")
    for r in payload["long_bodies"][:5]:
        print(f"  {r['body_chars']:>6}  {r['name']}")

    if cr:
        print("\nTOP CRON PROMPTS (paid on every firing)")
        for r in payload["long_cron"]:
            print(f"  {r['chars']:>6}  {r['name']}")

    print("\nACTIONS")
    print("  1. Any description over ~60 chars: shorten the first sentence to the trigger.")
    print("  2. Bodies over ~15k chars: move the bulk to references/ and link it.")
    print("  3. Cron prompts that restate policy: cite the skill instead of quoting it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
