---
name: backlog-to-todo-agent-ready
description: >-
  Use when a backlog ticket is about to move to Todo, so that it is detailed and mechanical enough for any agent to implement, including smaller or less
  capable models (Sonnet, Haiku, or agents from other providers) with no prior conversation. Produces an agent-ready ticket: exact files, ordered
  steps, copy-pasteable commands, test-first cases with the expected red reason, acceptance criteria, guardrails, stop conditions and evidence required.
  Trigger on "move to todo", "make it ready", "polish this ticket", "get it ready for an agent", "write the how", "promote from backlog". Do NOT use to
  capture a new requirement (use requirements-backlog-first) or to implement the ticket.
---

# Backlog to Todo: make the ticket agent-ready

A ticket in **Todo** means: *a different agent, with no memory of this conversation and less reasoning power than the author, can pick it up and finish it
correctly without asking anything except at a listed stop point.* If that is not true, the ticket stays in Backlog.

The author does the thinking. The implementer follows. Put every decision, path, command and expected output in the ticket. Do not rely on the
implementer being clever, remembering the project, or guessing intent.

## When to use

- The owner says to bring tickets from Backlog to Todo, or a ticket has been prioritised for the next work.
- Do the promotion for one ticket at a time, in priority order, unless the owner names a set.

## Procedure

1. **Read the ticket and its source.** Open the linked document, finding, spec or message. Re-verify the claim against the code today (open the file,
   run the read-only command). A finding that no longer holds is closed with evidence, not promoted. A ticked task or a past review is not proof.
2. **Resolve decisions first.** If the ticket needs a choice from the owner (design option, scope, version, contract change), ask the owner one question at
   a time with options and a recommendation, record the answer verbatim in the ticket, and only then continue. If the owner has not answered, the ticket
   stays in Backlog with a "Blocked on decision" note. Never decide for the owner.
3. **Find the origin spec.** Work traces to an OpenSpec: a new capability gets the next number; a fix to an existing feature is the next letter on the origin
   spec (`amends:` set), one issue per amendment. Create `.openspec.yaml`, `proposal.md`, `design.md`, `tasks.md` or reference the existing ones.
4. **Fill the agent-ready template** in [references/ticket-template.md](./references/ticket-template.md). Every section is mandatory; write "None" where
   it truly does not apply.
5. **Make it mechanical.** Apply the rules below, then run the readiness checklist in
   [references/readiness-checklist.md](./references/readiness-checklist.md).
6. **Cold-start test.** Dispatch a fresh, small model (for example Haiku) with only the ticket text and this instruction: "Restate the steps you would
   take, name the first command you would run, list every file you would touch, and list anything you are unsure of. Do not do the work." If its answer
   is wrong, vague, or lists an unsure item, fix the ticket and repeat. Two clean passes means ready. Give the test agent a denial of authority (read
   only, no edits, no commits, no pushes, no provider calls).
7. **Move the ticket to Todo** (Plane state Todo) and add a comment with: the date, the readiness checklist result, the cold-start test outcome, the
   recommended implementer tier, and the evidence link. Add the label `agent-ready` and one tier label: `tier-small` (Haiku-class or other small
   models), `tier-medium` (Sonnet-class), `tier-large` (needs a top model or the owner present). Choose the **lowest tier that passed the cold-start test**.
8. **Report** the ticket id, tier, and anything still needing the owner. Do not implement it unless told to.

## Rules that make a ticket small-model-safe

- **Absolute or repo-root-relative paths, always.** Name every file to create or change. Quote the exact function or section and its current line
  range, and say how to find it if lines move (a `grep -n` command).
- **One action per step, in order,** each with the command to run and the exact output that means success. No "as appropriate", no "etc.", no "similar
  to", no "ensure it works".
- **Show, do not describe.** Give the code to add or the exact before and after text for each edit, not a prose description of the change. For a long
  body, give the signature, the full body and a worked example input and output.
- **Test first, spelled out.** Name the test file and test names, the fixture values, the exact assertions, and the failure message the test must show
  while red ("Red for the right reason"). Name the command that runs only that test and the command that runs the related suite. Cite the requirement id in
  each test (`T66c.02`). Include negative cases and boundary cases. A test is never edited to make it pass.
- **Define every project term once,** with a link. Do not assume the agent knows what a "CRR", "APP 6" or "ledger" is.
- **State constraints as prohibitions with reasons:** frozen API contract (no status code or response field changes), no hardcoded tunable values, no
  secrets or tokens in output, provider errors generic for users and detailed for admins, every mutating route needs an audit activity or a written
  exemption, migrations need downgrade and a rehearsal, never invent a fallback for a missing identifier or payment state.
- **Denial-of-authority clause in every ticket:** the implementer may not push, merge, deploy, run a workflow, send any message, call a live provider,
  rotate or print a secret, delete data, or touch files outside the listed set. Silence is a denial. Anything useful found outside the scope is reported in
  a comment, not acted on.
- **Stop points.** List the exact situations where the implementer must stop and ask: a failing test that seems to contradict the requirement, a needed
  change to an API contract, a design choice not recorded, a file outside the list, a command that behaves differently from the ticket.
- **Evidence required to call it done:** the commands and their outputs (summary lines and exit codes read from the log, never inferred from a background
  notification), the commit hash, the files changed list, screenshots for UI at the named widths. "Done" is claimed by the implementer and checked by
  someone else.
- **Rollback:** how to undo the change if the check fails.
- **Right-size it.** If the steps exceed about 15, or touch more than about 6 files, or mix a migration with UI work, split it into several tickets, each
  independently verifiable, with the order and dependencies written down.

## Guardrails

- Only the author of the ticket marks it ready, and only after the cold-start test. A ticket promoted without it is moved back to Backlog.
- Do not change the requirement while polishing. If polishing shows the requirement is wrong or ambiguous, stop and ask the owner.
- Do not push, deploy or release as part of promotion. Promotion edits the ticket and the spec files only.
- Keep the ticket self-contained: paste the needed facts in. Links are for evidence and depth, not for essentials, because a small agent may not follow them.
- Plane limits: about 30 writes before HTTP 429. Sleep 3 seconds between calls, retry after 40 seconds, browser-like User-Agent, key from the git-ignored
  env file, never printed.
- Plain Australian English, no em dashes, sentence case headings.

- **Approval is a hash, not a state.** Keep the plan at `docs/plans/agent_ready/<ticket>.md`. The implementer starts only when the ticket is in Todo AND Haris has commented the first 12 characters of the plan's `shasum -a 256`. Any later edit voids the old approval; post a new hash comment. The plan's first step checks this and stops if it is missing.
- **Never post placeholder text.** A promotion script must reject arguments containing `<` or `>` and print the comment before posting it. Comments cannot be deleted by an agent, so a rerun duplicates them: check `show` for a marker line first.
- **The tool cannot retitle or label.** Name the Plane UI steps (new title, `agent-ready`, one tier label) in the ticket and as the last line of the script.
- **Run every embedded test and script in a scratch folder** before calling the plan ready, then run one blind review by a different model. Re-check each reviewer claim against the code.

## Verification before you finish

- [ ] The readiness checklist passes, every box.
- [ ] A cold-start test by a small model passed twice, with no unsure items.
- [ ] Decisions are recorded verbatim, with the question and the selected option.
- [ ] State is Todo, labels `agent-ready` and one tier label are set, and the comment records the evidence.

## Lessons from four cold-start checks (HandleDispute, 23 Nov 2026)

- A cold-start reader finds real defects: an edit whose BEFORE block stops one line early (it would delete the lines after it), pytest ids that do not exist (parametrised timedelta ids are `delta0`, not the value), a cited file that does not exist, a contradiction between "one line only" and the lines the edit adds, and a log path that breaks the session's scratchpad rule. Fix each and repeat the check on the changed text.
- Copy BEFORE blocks from the real file in the worktree, never from memory, and keep the line that follows the block.
- A ticket that is second or third in a sequence has a preflight that stops until the earlier commit exists. That is intended; say so in one sentence so the reader does not count it as a defect.
- If a probe settles a doubt (does the shell run the EXIT trap on SIGTERM), run the probe and write the result in the ticket instead of leaving a question.
- State whether the test folder touches the shared database, with the file and line as evidence.
- Move the state with a script that changes only the named tickets; do not use a tracker that also writes comments on other tickets.

## Lessons from grooming a whole backlog (SonoVantage, 30 Nov 2026, 59 tickets)

Result: 14 reached Todo. 45 needed an owner decision, other work, were tracking parents or a closure, or could not be written to the tracker. These steps raise the share that can really be done, and show early what cannot.

**Before drafting anything (triage pass, one cheap pass over every ticket):**
- Confirm who may pick up tickets today. If the named coordinator's session has ended, every "ready" ticket still waits. Say this first.
- Sort each ticket: agent can finish the next deliverable now; needs an owner decision; needs other work; tracking parent; likely closure. Tell the owner the counts before spending on drafts. A request to make "all tickets ready" cannot be met when parents and undecided tickets exist: define ready as "every ticket has either a ready card or a written blocker with the exact question".
- Group the owner questions by how many tickets each unblocks. One decision (a scope freeze, a decision-log location, a coordinator) can matter more than dozens of cards.
- Check for overlap with tickets already in Todo before writing a card.
- Claim each ticket before drafting it, not afterwards.

**While writing cards:**
- Write pickup, claim, tracker-write, work-folder and commit rules **once**, in one shared block, and never restate them in any other section. Duplicated Plane rules caused most failed cold starts.
- Say which steps are **text to write into a document** and which are **actions to perform**. A small reader mistook one for the other.
- Never tell the builder to post a comment if a sub-agent may not write to the tracker.

**Checking:**
- Independent review first, then cold starts. Cold-start two or three cards first, fix shared faults, then run the rest. Running 13 at once repeated one fault 13 times and needed six rounds (about 66 small-model runs).
- Cold-start prompt: say that deliberate stops are intended, ask for the steps the reader would take, and require a final `VERDICT: CLEAN` or `VERDICT: DOUBT`. Discard a run that describes reading the file instead of the plan.

**Writing to the tracker:**
- Validate every description against the tool's own safety filter and HTML rules before the write run. If the live tool still refuses a text, stop: do not trim or reword it until it passes (that uses the filter to learn what matched). Leave the ticket unchanged, release the claim and hand it to the owner.
- Importing the project tool from a checker creates a cache folder in the checkout: use `python3 -B` and check `git status` after.
- Plan for rate limits (about one ticket every 80 seconds for description, labels, comment and state), make the run resumable, re-check claims and state before each ticket, and verify afterwards with a fresh board read.

**Goals and hooks:** an automatic "goal not met" reminder is not an owner decision. When the rest needs the owner, record why and what would meet it, say so once, and stop. Do not mark anything ready to satisfy it.

## Lessons from a third pass over a large backlog (HandleDispute, 30 Nov 2026, 403 tickets)

Result: eight briefs reached Todo, 400 tickets stayed in Backlog. The earlier passes had already triaged the board.

- **On a repeat pass, do not triage again first. Look for what changed:** owner decisions recorded since the last pass (search the decision files for ticket numbers), drafts saved unfinished, holds that have cleared (re-check them live), and pieces an earlier note called buildable but never ticketed (search the notes for phrases such as "needs no decision" and "ready candidate"). That is where almost all the new ready work was.
- **Fix stale notes on blocked tickets.** A ticket that still says "needs your decision" after the decision misleads the next agent. Add a dated comment. Know what the tracker tool's description command replaces: it may delete the earlier grooming notes.
- **A script that breaks product code on purpose** must restore it on a plain kill and a closed terminal (handle SIGTERM and SIGHUP; a `finally` block alone does not run), and must refuse to run unless it is in the right folder, on the right branch, with no other change to the files it breaks. Prove it by killing it while the code is broken. Tool time limits send exactly that kill.
- **Command blocks extracted from a brief must change into the work folder and check the branch inside a `set -e` subshell** before any git command. A writer's trial ran two commit blocks in the real checkout.
- **Say the achievable target at the start.** "Every Backlog ticket ready" cannot be met while tickets are parents, delivered, duplicates, claimed by others or waiting for decisions. Offer instead: every ticket has either a ready brief or a written blocker with the exact question or step.
