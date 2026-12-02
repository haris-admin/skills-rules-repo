---
name: session-closeout
description: >
  End-of-session check-in. Documents the session's changes, updates AGENTS.md
  and the context and progress docs, updates release and API documentation,
  cleans up the repo and temporary handoff files, and lists the work still
  required before the session can close. Includes a drift analysis of requirements, design,
  specs and tickets, the reasons any goal is unmet, stale work folder cleanup, merge back,
  a release recommendation and, only when asked, the push. Use when asked to "check in", "close
  out", "wrap up", "end the session", "session closeout", or "what is left
  before we stop". Runs regularly. Never commits, pushes, deploys or deletes
  without the explicit ask.
---

# Session Closeout

Run this in order. Report facts, not hopes: if something was skipped or failed, say so.
Do not use em dashes in any prose written into docs, commits or messages.

## Authority boundary (read first)

- This skill edits files and reports. It does NOT commit, push, deploy, send, rotate
  credentials or delete data unless Haris asks for that specific action in this turn.
- Exception (owner, 3 Dec 2026): local commits of this session's own files by explicit paths are part of the closeout when the project's rules allow local commits or the owner asked to check in (Step 3g). Pushing stays a separate ask.
- Check the project rules for what a push does. In some projects pushing `main` deploys; in others (HandleDispute) it never does and only the owner's manual workflow deploys. State the true effect before offering a push or a deploy.
- Never print secrets, tokens or fragments of them. Compare with booleans.
- If dispatching subagents, give each an explicit denial-of-authority clause and verify
  branch state afterwards (`git log origin/<branch>..HEAD --oneline`).

## Step 1: Establish what changed

1. `git status --short`, `git diff --stat`, `git log origin/<branch>..HEAD --oneline`,
   and `git log --since=<session start> --oneline`.
2. List external side effects of the session (secret edits, restarts, deploys, DB
   writes, emails drafted or sent). Source: conversation history, not memory.
3. Write a short "what changed and why" list. Group by: code, config/secrets, infra,
   data, docs.

## Step 1b: Find and fix conflicts

Look for every kind of conflict before documenting, and resolve what can be resolved
safely. Escalate the rest as open decisions.

1. **Merge conflicts:** `git diff --name-only --diff-filter=U` and a grep for conflict
   markers (`<<<<<<<`, `>>>>>>>`) in changed files. Resolve by reading both sides and the
   requirement, never by blindly taking one side. Re-run the touched tests after.
2. **Behind the remote:** `git fetch`, then `git rev-list --left-right --count origin/<branch>...HEAD`.
   If behind, integrate only when the tree is clean, using the project's method. Never stash in a shared checkout,
   never force, never rebase where the project forbids it. Do not push.
3. **Mixed work in one tree, and sibling checkouts:** `git worktree list` also shows sibling directories of the same repo (for example `<repo>-fix`) that another session may be using. Read their `git status` and `git diff` (never change them) and compare with what was delivered: on 9 Nov 2026 a parallel session held an uncommitted duplicate of the released fix, claiming the same version, that would have conflicted with `master`. Changes from different tasks or sessions sharing the working
   tree. Group files by task and propose separate commits (`git add -p` or explicit paths).
   A fix that unblocks CI is committed on its own, ahead of unrelated feature work.
4. **Branch mismatch:** compare the current branch with the one the session started on and
   with the project's branch rules. Flag any difference; do not switch branches silently.
5. **Doc versus code disagreement:** version lines, route lists or counts in docs that no
   longer match code (`pyproject.toml`, config VERSION, `/health`). Fix docs to match the
   code unless the code is wrong, then raise the gap.
6. **Ignored or untracked docs:** `git check-ignore -v` on every doc you edit. If a doc is
   gitignored, say so in the report, because the edit will not reach other machines.
8. **A dirty shared checkout that duplicates delivered work.** Before cleaning it, compare every differing file with the delivered branch (`git diff origin/<branch> -- <file>`); in the Tap-Ease 16 Nov 2026 closeout the only real difference was comment and test-name labels in the unstaged half of `MM` files, which a staged-only patch had left behind. List the differences and ask before committing or switching anything.
9. **A production host may run a branch other than the default.** Read `/health` and the box before saying production is up to date; two copies of one change on two branches go in the register as reconciliation debt.
10. **Another session working right now.** Compare the integration branch log and the shared tracker with what you last read:
   both can change during the closeout. Do not edit documents, switch branches or recreate a shared database while any
   session's test suite that reads them is running. If two sessions keep changing the same tracker state, stop and ask which
   one owns it (rule `one-session-owns-shared-tracker-state-and-re-reads-it-before-reporting.md`).
7. **Skill and rule copies:** if a skill or rule was edited, make sure the repo copy
   (`skills-rules-repo`) and the installed copy (`~/.claude/skills/...`) are identical
   (`diff -r`). Compare both directions, merge text that only one copy holds, ask if they conflict, then re-sync.

Anything that needs a design decision, or where two sources conflict on what is
required, goes to Step 5 as a structured question. Record both answers.

## Step 2: Verify before documenting

- Run the project's quick checks that the session touched (lint, type check, the
  relevant tests). State exactly what was run and what was not.
- Confirm the Requirement, Test, Implementation chain: every behaviour change has a
  requirement (OpenSpec change, RCA, or explicit instruction) and a test that cites it.
  A change with no test is "not implemented" for closeout purposes. List it as a gap.
- Confirm the API contract was not changed as a side effect (status codes, response fields).
- Run the project's CI gate commands locally (format check, lint, security scan under the CI Python version, contract guard, snapshot checks) and
  never chain a commit after a pipeline ending in `| tail`. Treat every ticked task as a claim: verify it against the test or file.
- For a release: run the real production build and open new pages from it; run host-executed files on the host's operating system image; check live cloud permissions for steps production has never run. After a failed or partial deploy, record the live state of every component (versions, schema revision, timers, replaced files) before anything else.
- Check what the session's subagents left: `git worktree list`, `git branch`, remote branches, and that their branches were merged and removed.
- Before saying all work is checked in, inspect the status of each relevant checkout, including the shared checkout. Compare uncommitted content and parallel commits with the delivered version; a different commit hash alone does not establish different content. Report remaining edits and ownership accurately. Preserve another session's work and do not remove its worktree or overwrite its edits without authorization.
- Re-check every register row against `git log` and the live system before keeping it: rows go stale after pushes and deploys (RW-08 and RW-09 stayed open after the push in 2026-11). Close them with the commit hash.

## Step 3: Update documentation

Update only what the session actually changed. Read each file before editing.

Use the project's own files and register where its rules name them (HandleDispute: `CONTEXT.md` section 2, `docs/engineering/current-state.md`, `prod-issues/`). The paths below apply only when it names none.

| Target | Update when |
|---|---|
| `AGENTS.md` | A new domain rule, gotcha, guardrail or procedure was learned. Add to the right numbered section, do not append a diary. |
| `docs/context.md` | Version, architecture, integrations, endpoints or operational facts changed. Keep the version line current. |
| `current-progress.md` (or `docs/current_progress.md`) | Status of in-flight work, what is done, what is next. |
| `CHANGELOG.md`, `RELEASE_NOTES.md` | A release or user-visible change shipped or is staged. |
| `docs/api_version_tracking.md` and API/frontend guides | Any route or response shape changed. |
| `prod_issues/` (RCA files) | A defect was investigated or fixed. Search existing RCAs first. |
| `openspec/` | A requirement changed. Tests and spec change together, with Haris confirming. |
| **Remaining work register** (`context.md`, section `Remaining work register`; create it if missing, above `Not yet done`) | EVERY closeout. Rewrite the table from Step 5 item 2: close finished rows, add new ones with the next free `RW-nn` id, keep each row's what, why, blocker, owner. Never drop an unfinished row silently; say why in the row or the change log. Date the heading. |
| Memory (`~/.claude/projects/.../memory/`) | Durable facts, decisions or feedback. Update an existing memory before creating a new one. Do not save what the repo already records. |

Rules for what you write:
- Record Haris's decisions verbatim: the question, the selected option, what it decides.
  Record an agent recommendation as a recommendation, never as a decision.
- Label interpretations of free or voice text as "my reading".
- Do not hardcode values a person might change. Do not pin counts or rosters in tests or docs.
- Dates absolute (e.g. 2026-11-05), never "today" or "last week".
- Future agents pick up from the register, so write each row to stand alone: a fresh agent with no chat history must be able to start it. Reference files, OpenSpec ids and commit hashes, not conversation. Also make sure `AGENTS.md` section 4 (handoff routine) tells new sessions to read the register; add that step if missing.

## Step 3b: Recap and update the project's agent and context documents (every closeout)

Added 27 Nov 2026 (owner: "add the recap and update documentation, updating agents.md and contest.md as well"). Not optional, even when the session feels small.

1. **Recap** in the report, in plain words: what was asked, what was delivered, what is live and what is not.
2. **Update `AGENTS.md`**: add new standing rules and lessons, and correct lines the session made untrue (versions, "next release", paused or planned states, paths of files that moved or were removed). Keep it rules only and within its size limit.
3. **Update `CONTEXT.md`** (or the project's context file): current production and branch state, what is in the release and what is not, and an **open items** section. Every open item has: what is open, **how to close it** (concrete steps, commands or files, safe to follow by an agent with no chat history), who does it, and any deadline. Time critical items come first. Verify each "how to close" against the code or the live system before writing it; do not suggest a control or setting without checking it allows that change.
4. Make `AGENTS.md` point to that open items section.
5. Re-check old open items: close or rewrite stale ones, keeping the earlier text in an archive file so nothing is dropped silently.

## Step 3c: Review every open spec, task and action, and record its true state (every closeout)

Added 27 Nov 2026 (owner: "review all the open specs, the task, and the actions, and see which one has been closed in this session. Mark them as closed, and mark those open specs as archived as well. Look for the already implemented open specs as well, and move them to the right box, right state").

1. **List all of them**, not only this session's: every open change or spec (for example `openspec/changes/*`, the spec index), every unticked task in them, every open action (work register, open items, prod issues, tracker tickets).
2. **Find what is true for each**, with evidence: built on which commit, tests that cite its tasks (run or already run on that code), merged, released (the deployed commit contains it), verified live, or not built, superseded or abandoned. A ticked box, a status field or an index row is a claim: check the code, the tests, `git log` and the live system. Check specs that look open but are already implemented, and specs marked done that are not.
3. **Move each to its right state** using the project's own states and tracker rules: update the status field, the index row, task ticks (only with evidence), the issue record, the register row and the ticket. Mark as **closed** what was finished, including what this session finished. Mark as **archived** the specs that are closed under the project's rule for done (for example released and verified), in the project's own way of archiving. If the project has no archive convention, mark the state in the index and status field and ask before moving any folder.
4. **Do not break what depends on a spec:** search tests, scripts, links and tickets for its path before moving or renaming it. Never edit a file whose digest or acceptance is pinned. Keep history: never delete a spec.
5. A state that needs the owner (a "done" rule that needs their verification, an abandoned spec, a ticket claimed by another agent or person) is listed with the evidence and asked, not set.
6. Report counts by state before and after, what moved and why, and what stays open with what is missing.

## Step 3d: Update the project's ticket tracker (every closeout)

Added 27 Nov 2026 (owner: "Update the plane.so tickets as well. Add that to the session-close command"). Applies to Plane.so or whatever tracker the project uses.

1. Do this after Step 3c, from its evidence. Read the live board first; it may have changed since you last read it. Read claim labels: never change a ticket that carries another agent's or person's claim, list it instead.
2. For every ticket the session touched, and every ticket whose spec or issue changed state: add a short comment with what is true now (merged, released with version and run, verified live and how, what is not verified) and set the state only where the project's rule allows it. A "done only when released and verified" rule is applied as written; when verification is the owner's, ask which tickets move, with the list and a recommendation.
3. Create missing tickets for new open work (new debt rows, open items, amendments) in the state the project's rules give new tickets.
4. Use the project's own tracker tool, dry run first, and read what it would write before applying. Never write a temporary script that reads an API key from a secret file when the project forbids it; if the tool cannot do the update safely, say so, record it as debt and hand the update to the owner. A bulk dry run that would write far more than intended is not applied.
5. Respect rate limits, make reruns idempotent, and report the board counts and every ticket created or moved.

## Step 4: Clean up

Look at each target before removing it. Present deletions as a list for approval
unless the item is clearly one of this session's own temporary files.

- Handoff scripts Haris was asked to run (e.g. `~/*.sh`): remind him to delete them
  (rule: he runs `rm`), or delete only if he confirmed the run succeeded and asked.
- Scratch files, debug prints, `.orig`, `__pycache__` noise, stray logs, temp SQL.
- **Stale-document sweep.** List tracked files by last commit date and inbound references (`git log -1 --format=%cs -- <file>`, `grep -rIlF <name>`). Check every document index in `AGENTS.md` and `README` for entries whose target does not exist, and every markdown link for dead targets. Remove only tracked files that are clearly historical, have no live inbound reference and are recoverable from git (for example a progress file stuck on an old version, finished migration prompts, a scratch test), in a local commit, and fix the pointers that named them. List borderline files (duplicates, plans, policy JSON, anything an index or script still cites) for approval instead of deleting.
- Untracked files: classify as keep (commit), ignore (.gitignore), or delete.
- Stale branches and worktrees created in the session (`git branch -vv`, `git worktree list`).
- **Stale work folders (worktrees), every closeout** (added 27 Nov 2026, owner: "Add this stale worktree check into the session closeout as well"). For each worktree of the repo (`git worktree list`), record: processes working inside it (for example `lsof -a -d cwd`), files changed recently, uncommitted changes, patches not on the main branch (`git cherry`), ignored files that are not caches (uploads, logs, databases, keys), and who owns it. A folder is stale when no process uses it, nobody has changed it recently and its work is merged, parked or finished. Remove stale folders when the owner has asked in this turn, otherwise list them and ask once. Removing a folder keeps its branch: before removal, save an uncommitted change on that branch in a clearly marked wip commit, and look at ignored files first. Never remove a folder that another tool or session is using or whose work is waiting to be merged. Deleting a branch is a separate question.
- **Stale and consumed files, every closeout** (added 27 Nov 2026, owner: "also check that all the stale files or used files which are not in scope and which have already been consumed can be removed as well"). Check the repository, the home folder, the system temp folder and local scratch data for files that have **already been used up or are no longer in scope**: handoff scripts the owner has run, saved plans that were applied (they can hold sensitive state), implementation briefs and ticket snapshots for work that is built and released, superseded drafts, one-off migration or fix scripts, downloaded or generated outputs, test result folders, and old temporary copies. For each, record: consumed or superseded by what, inbound references (by path, file name and folder name), whether a test, build, script, spec or open ticket needs it, and whether Git or another copy can restore it. This session's own consumed temporary files may be removed; list everything else and ask once, unless the owner has asked for stale files to be removed in this turn. Keep anything an open item still needs. A shared temp folder holds other projects' files: remove only what can be attributed to this project, previewing the list first. A temporary script that reads a secret file is deleted and reported as a breach if the project forbids it. After removing tracked files, update the indexes that named them, say which commit holds them, and rerun the document tests.
- Local databases and anything that is data rather than a file are listed with sizes and removed only with the owner's explicit yes.
- Anything in the scratchpad directory is disposable; anything in the repo is not
  until checked.
- Confirm no secrets landed in the working tree (`git diff` scan for key-like strings
  using a pattern match that reports file and line only, never the value).

## Step 5: Open items and decisions

1. List every open decision as a structured question with options and a recommendation
   (use AskUserQuestion). Do not relay status while decisions are pending.
2. List remaining work, each with: what, why it matters, blocker, owner (Haris, agent,
   third party). Write this same list into the
   `Remaining work register` in `context.md` (Step 3) so it survives the session.
3. Flag review debt: requirement changes void reviews of the changed scope.
4. Flag release state: version bumped in all files? CI gate run? Production push
   needed, and if so the plain warning that pushing `main` deploys.
5. Flag follow-ups that depend on external parties (providers, partners). Drafts of
   emails stay drafts; never send.

## Step 5b: Git decisions, stale files and technical debt

Added 25 Nov 2026 from the SonoVantage closeout (owner request). Every closeout does all of this, not only reports `git status`.

1. **Decide the Git status of everything.** For each changed or untracked file (in every worktree of the repo), local branch, worktree and temporary script, record one verdict with a reason: **check in**, **leave** (another session's or owner's work), or **remove**.
   - Branches: count commits not in the main branch and, with `git cherry <main> <branch>`, patches not in it. Zero missing patches is a removal candidate. Any unique patch means keep unless the owner says otherwise.
   - Commits and removals still need the authority in the boundary above: ask once, with the list and a recommendation. A push is a separate question.
2. **Stale files.** Run the stale-document sweep in Step 4. A file with no inbound reference is only a candidate.
3. **Technical debt and overall position.** Assess the codebase and the project, not only this session: release and operations, security, tests and gates that are skipped or permanently failing, code that specs promise but that does not exist, documents and repository hygiene. Record it in the project's technical debt file (create `docs/technical-debt.md` if none exists), with an id per item, how to check it, the date and the commit assessed. Open with a short overall position. Say what was not assessed.
4. Point to the debt file from the project's context file and agent rules, so the next session reads it at the start.

## Step 5c: Session performance audit

Added 25 Nov 2026 (owner: "we need to do a full audit as well. How did we perform?"). Do it at every closeout and save it in the project (for example `docs/history/<date>-session-audit.md`). Take facts and counts from the session log, `git log` and the live systems, not from memory.

1. **Asked versus delivered:** every owner request, with delivered, partly or not delivered. Start with a plain verdict on the owner's main goal. A large amount of activity is not delivery.
2. **Cost:** tool calls, sub-agent dispatches and follow-ups, review rounds, questions put to the owner, repeated or failed work. Say what was not measured.
3. **Errors and corrections:** wrong or unproven statements, failed commands that mattered, friction caused to the owner.
4. **Rules:** each important rule as kept, broken or not checked. Name breaches plainly.
5. **Judgement calls and external actions:** anything done on a broad instruction (commits, deletions, messages sent, accounts used, external writes).
6. **Release gates:** did the gates and scans run on the exact released commit, and does tooling enforce them? An unenforced gate is a finding.
7. **What to change:** place each change in a rule, a remaining-work row or a ticket. A lesson written only in the audit is not adopted.

Label it a self-assessment. For high-stakes work, offer an independent blind review.

## Step 3e: Drift analysis (every closeout that touches requirements, specs, tickets or code; always when asked)

Added 30 Nov 2026 (owner: "check into the overall assessment of the design: whether things are meeting the requirement ... and check whether open spec and the tickets of plane.so are aligned Or we got some discrepancies now ... Do a drift analysis, to be exact").

1. **Model:** this is a whole-system assessment. Use the highest-capability model the harness offers (rule `architecture-assessments-use-the-highest-capability-model.md`; method in the `architecture-and-delivery-assessment` skill). Report only: the reviewer edits nothing and calls no tracker or live system. Give it a fresh tracker snapshot taken by the orchestrator.
2. **Requirements against what is built:** for each requirement family: built, partly built, specified only, or contradicted by a later decision. A ticked task is a claim: sample the code and tests behind ticks, look for built code with unticked tasks, and say what share was sampled.
3. **Design against code:** architecture, deployment and contract documents against the code and infrastructure files.
4. **Specs against the tracker:** for every open spec: status label, ticked and unticked counts, mapped ticket and its state. List Done tickets with open work, finished specs with open tickets, ready-state tickets that describe a superseded stack or region, tickets with no spec, specs with no ticket, duplicate ids, and in-progress tickets with no sign of work.
5. **Records against records:** context file, agent rules, debt register and work register against each other and against the tracker.
6. **Check the findings:** re-check every high-severity claim yourself before repeating it. Write the discrepancy table (id, severity, what disagrees, evidence, fix, who decides), save it in the project, put the open ids in the register or debt file, and say what was not checked.
7. Compare with the last drift report: what closed, what is new, what is older than one closeout and still open.

## Step 3f: Record why a goal is not met, and what would meet it

Added 30 Nov 2026 (owner: "update the reason why the goal is unmet and what need to be done to meet the goal. Also record").

For the session's main goal and any standing goal that is not fully met, write in the context file (and the session history): the goal word for word; the measured result (counts with the command or source); each cause, grouped (needs an owner decision, needs other work first, not achievable as worded, tool refused, ran out of budget); for each cause the exact action that clears it, who does it and in what order; and what would still be left after that. Say plainly when the wording cannot be met by any amount of agent work (for example "all tickets ready" when some are tracking parents or need the owner's choice), and propose a measurable goal that can be met. Never mark something done to satisfy a goal or a goal hook.

## Step 4b: Merge back and clean the work folders (only when the owner asks in this turn)

Order, with a check after each step:

1. Record the owner's words as a decision, including any role limit they replace (who may merge).
2. Look for live work first: processes inside each work folder, the newest commit and file times, tracker claims. If another tool is active, leave its folder and say so.
3. Save unsaved work as a clearly marked wip commit on that folder's own branch. Never commit another session's edits in a **shared** checkout; list them instead.
4. Merge one branch at a time into the integration branch, resolve conflicts by reading both sides, renumber duplicate ids, and check the main checkout is clean after each. State that merging approves no draft.
5. Verify: every branch is zero commits ahead, the diff against the old tip is what you expect (say whether it holds code), and approved files frozen by hash are unchanged.
6. Remove merged work folders. Keep release or rollback folders the project keeps. Removing a folder keeps its branch; deleting branches and stashes is a separate question.
7. Sweep for consumed files (Step 4). Delete what this session consumed or what is provably recoverable and unreferenced; list the rest.

## Step 5d: Release readiness and recommendation (every closeout)

1. What is merged but not live, in words a user would notice. Separate documents from code.
2. What blocks a release: unmerged or unbuilt gate work, open owner decisions, gates not run, version not bumped, no staging.
3. Give one recommendation, **release** or **do not release**, with the reason and the smallest set of work that would change it. A release or production deploy is never started from a closeout without its own explicit ask. When nothing a user would notice has changed, say so.

## Step 5e: Push to the remote (only when the owner asks in this turn)

1. Read the CI and deploy workflows first and state what the push triggers. "Deploy it to the remote repository" means push; it is not a production deploy. Say which reading you used.
2. Run the project's gates on the exact commit to be pushed, read each gate's exit code and every SKIP line from the log, and run the style or history gates against the remote base, not only the last commit.
3. List every commit the push carries (`git log origin/<branch>..<sha>`), push fast-forward only, never force.
4. Afterwards check the remote heads equal the local ones, the CI result for that commit, and that no deploy run started. Report a red CI plainly.
5. A second repository (for example the shared skills repository) is pushed only if the ask covers it; if its branch carries other sessions' unpushed commits, do not push, and say so.

## Step 5f: Feed the lessons back into skills and rules

When the session showed that a skill or rule let work fail, change it (or add one) in the shared repository: use your own work folder and branch, commit only your own lines, leave another session's uncommitted edits untouched, run the repository's validator, then apply the same added text to the installed copy and show the two differ only by edits that are not yours.

## Robustness checks added from HandleDispute, 30 Nov 2026

These make steps 3e, 4b, 5d, 5e and 5f harder to pass by accident.

- **Drift, mechanical pass first.** Before any model judgement, compare by script, from a fresh tracker listing and the spec folders: specs with no row in the index's main table; index status or task counts that differ from `tasks.md`; the spec file's own status that contradicts the index; Done tickets whose spec has open tasks; open tickets whose spec is marked released or closed; specs marked unreleased whose merge is already on the production branch; spec ids with several open tickets; titles that name a spec that does not exist; ready labels outside the ready state; ready-state tickets without the label. Check each class for false positives on at least one example before reporting it (a second table in the index, or a brief named after the spec and not the ticket, both produce false alarms).
- **Merge back, show the evidence per branch:** unique patches (`git cherry`), conflicts (`git merge-tree --write-tree`), and what it would add. "Merge everything" does not cover a branch that only adds failing tests for unbuilt work, an older draft of something already merged, or a stale version bump: leave it, say why, and ask before deleting it.
- **Documents first, final suite last.** Tests that read documents make every document edit part of the code under test. Finish and commit the documents, then run the full suite once on that commit, on a fresh test database.
- **A flagged secret is settled before the push.** If any tool said a file holds a value from a secret store, do not trim or bisect the file to learn what matched. Ask whether the same file as already published on the remote is flagged too (one yes or no answer). If that cannot be answered, hold the push and hand it to the owner. Run the same yes or no check over the added lines of everything the push carries.
- **Leftovers that block the next builder:** stale lock folders and evidence folders that a brief's first step expects to be absent. Remove a lock only after confirming no test process runs, in its own plain command.
- **Release recommendation needs a reading of the delta,** not the last closeout's list: have an independent reviewer check each unreleased change from requirement to code to test, and recheck every earlier "why not" reason.
- **Another session may be editing the same skill.** Before editing a shared or installed skill, read the file times and the repository's newest commits on all branches. If it changed in this session's lifetime, build on that commit and add only what is missing.

## Step 3g: Handover document, clean check-in, or a plain "not closed" (every closeout)

Added 3 Dec 2026 (owner, HandleDispute: "Add these steps into the session close that we do the recap: we update the context.md and agents.md, and we create a handover document for the next agent to pick up. We create instructions for that as well, clear instructions on where we are at and what's happening from the agent point of view. We should also include more generic controlling, covering everything that we want to tell to the next agent. Additionally, we should clean up the repo and make it ready for checking in, or at least check it in locally if required. If that is not possible, then session closed to restart and tell us what activity needs to be done to actually get these things closed out."). In that sentence "session closed" means this skill, `session-closeout` (owner clarification, 3 Dec 2026: "I was referring to session-closeout."): when the clean-up or check-in is not possible, the closeout itself tells the owner what activity is needed to get these things closed out.

1. **Recap** (Step 3b) and **update `CONTEXT.md` and `AGENTS.md`** (Step 3b): correct every line the session made untrue (production version, branch state, "next" items) and point `AGENTS.md`'s start-here section at the new handover.
2. **Write a new handover document** in the project's handover folder (HandleDispute: `docs/handover/<date>-<topic>.md`), written for an agent with no chat history. It has these sections, in this order:
   - **How to use this document (the agent's instructions):** read order, then stop reading; check the live state first (`git status`, `git fetch`, `git log origin/<branch>..<branch>`, `git worktree list`, tracker claims); one job per session; ask the owner one decision at a time with a recommendation and record the answer verbatim; quote the file and line behind every code fact.
   - **Where we are:** production version and commit (and how it was checked), the integration branch and how far ahead or behind, other sessions working in the same checkout, worktrees and branches left and why, the checks run on which commit and what was not run.
   - **Waiting for the owner:** a table of what, how (the exact command or screen action) and the record id.
   - **Jobs for the next agent, in order:** each with the files to read, the exact commands, the stop points and what "done" looks like.
   - **Generic controls:** the project's authority boundary (no push, merge, deploy, workflow, live message or secret without the owner's word), tracker writes only through the project's tool with a dry run first, test first and red for the right reason, read logs and exit lines and never a background notice, pathspec commits with `git show --stat HEAD`, never commit another session's files, the project's words and style rules.
   - **Traps** found in this session, and a **paste-in message** for the next session.
   Point the context file's start section at it and say which older handover it replaces.
3. **Clean up the repository and check in locally.** Remove this session's scratch worktrees after saving any unique work as a clearly marked wip commit on its own branch; remove this session's consumed temporary files; leave other sessions' files untouched. Commit this session's documents and code locally by explicit paths when the project's rules allow local commits (HandleDispute AGENTS 5.1) or the owner asked to check in; then `git status --short` must show only other sessions' files. A push is a separate question.
4. **If the clean-up or a local check-in is not possible** (another session's uncommitted edits in the same file, a failing check, a suite still running, a tracker or tool refusal, an owner step outstanding), the closeout says so plainly and tells the owner what activity is needed to get each item closed out: the exact command or action, who does it, what it unblocks and where it is recorded (handover section "Waiting for the owner" or "Jobs"). "Safe to close" is then no.

## Order of work and exit check (run down this list before the report)

- [ ] 1 and 1b: changes and conflicts
- [ ] 2: verified, with what was not run
- [ ] 3, 3b, 3c, 3d: documents, recap, agent and context files, specs, tracker
- [ ] 3e: drift analysis saved, high findings re-checked
- [ ] 3f: unmet goals recorded with the way to meet them
- [ ] 4 and 4b: stale files, work folders, merge back (if asked)
- [ ] 5, 5b, 5c: open decisions, Git decisions, debt, performance audit
- [ ] 5d: release recommendation
- [ ] 5e: push and remote checks (if asked)
- [ ] 5f: skills and rules updated
- [ ] 3g: handover document written, repository clean and checked in locally, or a plain "not closed" with the activities that close it
- [ ] 6: report

## Step 6: Closeout report

Output, concise and skimmable:

```
## Session closeout, <date>
Changed:        <grouped list>
Verified:       <commands run and results; what was NOT run>
Conflicts:      <found, fixed, escalated>
Recap:          <asked, delivered, live or not>
Docs updated:   <files, always including AGENTS.md and CONTEXT.md, or why one needed no change>
Open items:     <each with how to close it and who; time critical first>
Tracker:        <tickets commented, moved, created; not updated and why; board counts>
Specs and tasks: <reviewed count; closed and archived this session; moved to the right state; still open with what is missing; asked>
Worktrees:      <removed, kept and why>
Stale files:    <removed, kept and why, needing approval>
Docs skipped:   <files and why>
Cleaned:        <items>   Needs your OK to delete: <items>
Git decisions:  <check in / leave / remove, with reasons>
Uncommitted:    <count and summary>   Unpushed commits: <count>
Technical debt: <file, new or changed ids, overall position in two lines>
Open decisions: <list or "none">
Remaining work: <list; also written to the context.md register, say which RW ids>
Performance:    <audit file, verdict, rules broken>
Drift:          <report file; counts by severity; top items; new or still open since last time; not checked>
Unmet goals:    <goal, result, causes, what would meet it, or "none">
Merge back:     <branches merged, wip commits, folders removed and kept, or "not asked">
Release:        <release or do not release, why, smallest work that would change it>
Push:           <what it triggered, remote heads, CI result, deploy runs, or "not asked">
Skills, rules:  <changed files, branch, pushed or not>
Safe to close:  yes / no, because <reason>
```

"Safe to close" is "no" while any of these is true: unresolved conflicts, failing checks (including red CI after a push), a high-severity drift finding that is not recorded with an owner, an unmet goal with no recorded reason, uncommitted work
Haris has not chosen to leave, undocumented contract change, unrecorded decision,
a handoff command not yet confirmed run, no handover document for the next agent (Step 3g), or the remaining-work register not updated, or `AGENTS.md`, `CONTEXT.md` and the open items (each with how to close it) not brought up to date.

Also check before closing a build session (HandleDispute, 17 Nov 2026): scratch worktrees and build branches are removed only after `git merge-base --is-ancestor <branch> <integration-branch>` says merged; a release branch that holds a version bump stays until the owner releases; the shared test database was recreated and the stale one is named to the owner; the shared checkout is back on the branch the owner asked for; and nothing was pushed that the owner did not ask for (`git rev-list --count origin/<branch>..<branch>` is reported).

## Lessons from 28 Nov 2026 (HandleDispute)

- If another session has an uncommitted edit in a document you were going to rewrite, leave it, write a new dated closeout file and point the context file at it.
- Run the full suite on the exact commit you are about to back up or push, even for a docs closeout: on 28 Nov it found two failures from another session's merged work.
- When the integration branch is red or split, offer a backup branch with a plain statement of what it publishes; do not merge to make it green.
- Say where unmerged but finished work lives (branch name) in the first section of the context file.
