---
name: system-handoff-brief
description: "Use when writing a system one-pager for another agent."
version: 1.0.0
author: mercury
license: MIT
metadata:
  hermes:
    tags: [handoff, documentation, agents, one-pager]
    related_skills: [tool-adoption-trial, ai-operating-layer, plane-issues]
---

# System hand-off briefs (one-pagers for another agent)

The ask sounds like "prepare a one-pager on X so I can share it with Gemini / another system". The
deliverable is **a self-contained brief a different agent can act on without our conversation**: what
the system is, how it is built, how big it actually is, the flow it implements, and - most importantly -
the traps that will cost that agent a day if nobody warns it.

## When to use

- "Create a one-pager for <system>", "prepare this for another agent", "write it up so I can share it".
- Onboarding briefs, hand-off specs, architecture summaries that leave the building.
- Several systems in one request: they are separate briefs, never one merged document.

## Format rules (these are the user's, not suggestions)

1. **Paste-ready markdown, inline in chat.** Never a file, never a zip, never "saved to path" - the next
   step is a copy-paste into another tool, so the artefact has to be in the message. Write files
   afterwards only if asked.
2. **One block per system, each self-contained.** Assume the receiving agent gets only its own section:
   no "as above", no cross-references, no shared preamble. Repeat the shared context inside each block.
3. **Measured beats estimated, always.** Every number carries the command or file it came from. If you
   did not measure it, do not state it.
4. **Say where the facts came from and when** - repo path, branch/version, date. The reader cannot check
   your work, so the provenance is part of the brief.
5. **Tables for metrics, bullets for behaviour.** No marketing adjectives, no feature-list padding.
6. **A brief without gotchas is a README.** The technical-traps section is the reason the brief exists.

## Procedure

### 1. Resolve the named system to a real artefact on disk

Search the estate before writing: list the code roots with `search_files(target='files')`, then search
for `*<term>*` across them, then check the tracker and the vault. Names in the request are product
names, repo names, or regulatory acronyms, and they rarely match a directory.

- When the name does not resolve to an artefact, **map it to the closest real thing, state the mapping in
  one line at the top of the brief, and proceed.** Do not stall the whole request on a clarification, and
  do not silently substitute a different system.
- A term that only exists as a regulation or industry acronym usually means "the part of the product that
  implements it", not a separate codebase. Say which reading you used.
- Same product under several names (renames, branch names, old release notes) - name the current one and
  list the aliases once so the reader is not derailed by old artefacts.

### 2. Read the repo's own state docs, in this order

`README` -> the **current-state / status** doc -> product or PRD -> `AGENTS.md` / `CONTEXT.md` -> specs
index -> debt register.

- The dated state doc outranks the product doc. A PRD describes intent; the status file describes what is
  running, what is undeployed, and what is broken.
- "Built", "released" and "deployed" are three different things in these repos. Use the repo's own labels
  and say which branch carries what.

### 3. Measure the system

```bash
bash ~/.hermes/skills/autonomous-ai-agents/system-handoff-brief/scripts/repo-facts.sh /path/to/repo
```

Prints version, git head, LOC by language, router/service/model/migration counts, test counts, route
count, compose services and an infra-resource census. Quote those numbers; do not eyeball the repo.

### 4. Capture the flow as a journey, not a module list

Write the numbered path a real user takes end to end (signup -> setup -> the core action -> the outcome
record). A module list tells the receiving agent what exists; a flow tells it where things break.

### 5. Mine the gotchas from the repo's own guardrails

Highest-value section, and never in the README:

- **Local-env scripts that point at live systems** - "source local-env.sh first" may be the only thing
  between a test run and production data.
- **Build/deploy shape constraints** - static export with no server routes, containers renamed per
  deploy, immutable image tags, manual release workflows.
- **Feature switches that are off in production** while the code and routes exist.
- **Freshness or approval gates** that silently refuse work (scanner definitions, signed packs, expiring
  credentials).
- **Migration-head drift** between branches.
- **CI that cannot be trusted** ("passes when the tests fail") and open security items in the tracker.
- **Data-handling rules that are load-bearing** - what a party may never see, what is never stored.

Pull open work from the tracker when reachable, and **bound the count**: a capped crawl is a floor, so
write "first N of at least N", never "all issues".

### 6. Write, then re-check every number

Re-read the draft against the command output. Never round a measurement up, never report a test-suite
result you did not see, never call a deployment live because a branch says so.

## Pitfalls

- **Do not copy the README into the brief.** The README is the builder's view; the brief is the
  operator's view - measured size, real flow, real traps.
- **Do not merge systems into one document** when several are requested. Each gets its own block and its
  own gotchas; a shared "context" section is the first thing lost when the user pastes one block.
- **Do not let an unresolvable name become an interrogation.** State the mapping, deliver the brief, and
  offer the correction as a one-line note at the end.
- **Never put credentials, connection strings or hostnames from `.env` into a hand-off brief.** Another
  agent is another blast radius; cite the variable name, never the value.
- **Complexity numbers need their unit.** "106 models" and "8,845 tests" mean nothing without "ORM model
  classes" and "backend tests, release code" - annotate them or the reader over-trusts the count.

## Related

- `tool-adoption-trial` - the mirror image: assessing someone else's tool rather than describing ours.
- `plane-issues` - reading the tracker for the open-work section.
- `ai-operating-layer` - when the brief is about an agent stack rather than a product.
