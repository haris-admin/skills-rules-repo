---
name: agent-handover-briefs
description: Brief another agent or vendor on one of our systems.
version: 1.0.0
author: mercury
license: MIT
metadata:
  hermes:
    tags: [handover, briefs, multi-agent, documentation]
    related_skills: [plane-issues, tool-adoption-trial, alexandria-vault-sync]
---

# Agent handover briefs

Someone is going to hand our system to a *different* agent or vendor - "a one-pager another agent can
understand", "prepare this for Gemini", "what we're trying to build" - usually for several systems at
once. The deliverable is a self-contained operating picture per system, built from source, that a reader
with no access to our chat history can act on.

This is not a README and not a marketing summary. The receiving agent needs: what it is, how it is wired,
how big it actually is, the flow it serves, and **the traps that will cost it a day**.

## When to Use

- "Create a one-pager another agent can understand", "prepare this to share with Gemini", "what we are
  trying to build" - one system or several in the same request.
- Any handover of our own systems to a third-party agent, vendor, investor or incoming engineer.
- A request for architecture, complexity, feature inventory or "technical gotchas" in written form.

## Deliverable format (user preference - do not re-litigate)

**One markdown file, attached, plus a short inline index.** Handover content is long and gets pasted into
another tool, so the chat message carries a summary and the file carries the brief.

- Inline-only delivery of several one-pagers is a mistake the user has corrected: "Give the file as an
  attachment."
- Still print a compact map in chat (each system, its measured headline numbers, the top gotchas) so the
  message stands alone if the attachment is ignored.
- If any section is large, one file with a table of contents beats several files; offer to split only if
  each system goes to a *different* consumer.

## Procedure

### 1. Resolve every named system before writing a word

Names arrive from speech and are often approximate ("the IDR dash handle dispute repo"). Resolve them
against the filesystem and the forge:

```bash
ls -1 /home/habib/code /mnt/c/Code/github/*/          # working copies
git -C <dir> remote -v                                # which repo a working copy actually is
```

If a name does not resolve to a repo, say so in one line, state the reading you adopted, and continue -
do not stall the whole brief, and do not silently substitute a different system. A product name and a
regulatory term can collide (a dispute-resolution product vs "IDR" as a compliance term); name the
ambiguity and proceed with the interpretation you can verify.

Working copies are often not named after their repo: confirm with `git remote -v` before citing a
repository in the brief.

### 2. Measure, never estimate

Every size claim in the brief is produced by a command in this session. A table of measured counts is the
most useful thing in the document, because it tells the receiving agent what it is walking into.

```bash
# scale
find $R/backend -name '*.py' | xargs cat | wc -l
find $R/frontend \( -name '*.ts' -o -name '*.tsx' \) -not -path '*/node_modules/*' | xargs cat | wc -l
# surface
ls -1 $R/backend/app/services/*.py | wc -l
grep -rhoE '^class [A-Z][A-Za-z]+' $R/backend/app/models/*.py | sort -u | wc -l
ls -1 $R/backend/alembic/versions/*.py | wc -l
find $R/frontend/src/app -name 'page.tsx' | wc -l
grep -rh 'def test_' $R/backend/tests --include='*.py' | wc -l
# versions
grep -iE '^(fastapi|sqlalchemy|alembic|pydantic) ' $R/backend/pyproject.toml
```

Route and page counts only work on the right root - a `page.tsx` count of 0 means the layout is
`frontend/app`, not `frontend/src/app`. Check the directory before reporting a zero.

### 3. Section shape (one per system, each standalone)

1. **What it is** - one paragraph: commercial purpose, live URLs, current version and the branch it sits on.
2. **Architecture** - a table: backend, frontend, database, hosting, storage, CI/CD, tests. Name the
   hosting account and region when it is real.
3. **Measured complexity** - the table from step 2.
4. **Domain surface** - model groups or modules, so the reader learns the nouns of the system.
5. **Typical flow** - numbered, 6-8 steps, from a user action to the recorded outcome.
6. **Technical gotchas** - numbered, and the highest-value part of the brief.
7. **Open items** - what is not built, what is switched off, what is red.

Add a header block: prepared date, from/for, and one line stating that facts were read from source rather
than recalled.

### 4. Gotchas carry the value - write the mechanism, not the warning

A gotcha without a mechanism is noise to the next agent. Give each one its *why* in the same sentence:

- "The frontend is a static export, so **authorisation must be enforced by the API on every call** - hiding
  a page is not a control."
- "Containers are renamed per deploy, so **use `docker ps`, never a remembered container name**."
- "CI passes when the tests fail, so **green is unverified until the test step's own output is read**."

Pull these from `AGENTS.md`, the ops runbooks and the open issue list: an issue titled "CI test steps pass
even when tests fail" is worth more to the reader than any architecture diagram.

### 5. Name the source of truth for every volatile fact

Versions, CI state, deploy status and backlog counts go stale within a week. Write the check next to the
fact so the receiving agent re-verifies instead of trusting:

- version: the product's own endpoint (`curl https://api.<domain>/version`)
- engineering state: the repo's `docs/engineering/current-state.md` / `RELEASE_NOTES.md`
- backlog: the issue tracker project id, with **"counts are a floor when pagination was capped"**

### 6. Secret hygiene, then verification

Placeholder variable NAMES are useful (`X-API-Key: <PLANE_API_KEY_...>`); values never appear. Before
attaching, scan the file and state the result:

```bash
grep -nEi 'ghp_|github_pat_|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|BEGIN PRIVATE' <file>
```

A hit on a placeholder line is fine - say so rather than silently shipping it, and never let a scan hit
stand unexplained.

Report which facts were **measured** and which were **read from docs**. Never present a repo's own README
figures as your own measurement.

## Pitfalls

- **Delivering briefs inline because the task arrived as a chat message.** Attach the file; the inline
  message is the index.
- **Writing from memory of the project.** Every section is re-read from the repo in the same session; one
  stale version number or removed feature destroys the brief's credibility with the receiving agent.
- **Restating the repo's `AGENTS.md` map verbatim.** The other agent needs the operating picture - what
  breaks, what to run - not a directory listing it could generate itself.
- **Letting one section depend on another.** Each system is handed over separately, so a cross-reference
  strands the reader.
- **Reporting a backlog total that paging truncated.** Say "400 fetched across 8 pages, cap hit" or omit
  the number; a wrong total is worse than a floor.

## Related

- `plane-issues` - reading the backlog for the "what are we trying to build" section.
- `alexandria-vault-sync` - filing the finished brief into the vault when it should persist.
- `tool-adoption-trial` - the inverse read: assessing someone else's tool instead of briefing our own.
