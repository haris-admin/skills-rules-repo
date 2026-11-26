---
name: subagent-verification
description: Verification protocol for an orchestrator agent to check a dispatched subagent's work directly rather than trusting its self-report. Use when a subagent (or parallel batch of subagents) reports a task complete, before accepting that report as fact — verify file scope, run the tests yourself, and confirm the actual changes match the claim.
---

# Subagent Verification Protocol

## Protocol
1. **Never Trust Self-Reports Alone**: When a subagent reports completion, verify its work directly via `git status --short -- <paths>` and by running the tests yourself.
2. **Scope Verification**: Verify that the subagent modified ONLY files within its assigned scope. Revert out-of-lane edits immediately.
3. **Evidence-Based Completion**: A task is done only when real test command execution output confirms it passes.
4. **A consistency-scanner's "majority" is a display heuristic, not a verdict.** A tool that flags
   outliers-vs-majority within a group can have the direction backwards — if the bug itself has
   become common enough, the tool reports the *correct* remaining cases as the outliers and the
   *buggy* cases as "the majority." Cross-check against the actual documented rule, not the vote
   count.
5. **Re-verify every cited file:line before trusting it, and check every place a rule can live.**
   A subagent's citation can be stale (the code moved), fabricated (the function never existed), or
   incomplete (it checked one enforcement location — e.g. a function's default parameter — and
   missed a second one — e.g. the same guard applied via a decorator/wrapper instead). Confirm
   against live source, not the subagent's confidence.
6. **A rate-limited / `failed` subagent has usually already written most of its files — resume it,
   don't cold re-dispatch.** Check disk first (`git status --short` + `wc -l` on its scoped paths),
   then `SendMessage` to its id with a "finish exactly these gaps" instruction. Full detail:
   `rules/subagent-verification-protocol.md` rule 6.
7. **A parallel session may have committed the same work while your subagents ran** (multi-device,
   Remote Control, teammates). Before you write or commit a rollup/index doc (README, CHANGELOG,
   a master index), run `git log --oneline -5` and `git show HEAD:<path>` for anything you're
   about to overwrite. Converged per-target subagent outputs are usually byte-identical and safe;
   the hand-authored rollups are where a thinner write clobbers a richer committed one — if that
   happens, `git checkout HEAD -- <path>` and re-apply only your genuine additions. See also
   `rules/shared-file-commit-resolution.md`.

8. **Linked lanes and review loops**: commit each lane and state its SHA in every dispatch that reads it; re-check any
   claimed cross-change contradiction at current HEAD; stop new review rounds once a round returns only narrow, local
   findings, then fix and verify those directly. Full detail: `rules/subagent-verification-protocol.md` rule 7.

9. **Waves of parallel implementers (spec 85, 17 Nov 2026)**: verify each report with `git status`, `git log base..HEAD`, a forbidden-path diff and `git branch -r --contains HEAD`, re-run its tests, merge one branch at a time, regenerate shared registries (router list, audit catalogue, snapshot, label review) instead of hand merging, and run the whole suite on a fresh test database after the last merge. A repeated "waiting on background work" notice is checked against the process table. Full detail: `rules/parallel-implementer-waves-verify-merge-and-regenerate-shared-registries.md` and `rules/a-shared-test-database-is-recreated-per-full-run-and-tests-never-assume-empty-tables.md`.
   Template for the shared rules file: `references/implementer-wave-rules-template.md`.
10. **A subagent can be made to hand back while it is still waiting** (for a shared database or another process). Read its
   report for what is NOT done before treating the hand-back as completion, and tell it to wait inside a foreground command
   that polls. Work that needs no shared resource is told it need not wait (HandleDispute, 25 Nov 2026).

11. **Check that another session is not changing what you are about to verify.** Before merging or re-testing, re-read
   `git log` on the integration branch and look for a running test process. A failure seen while another session moves the
   shared database or the branch is re-run before it is believed.

## Briefing a deploy review (HandleDispute, 26 Nov 2026)

A review of a deploy change checks what it is asked about. Ask explicitly: what runs on the host and with which interpreter version; which steps production has never run; which cloud permissions each call needs and how they differ from the applied infrastructure; what state is left if each step fails; and what the tests fake. Ask the reviewer to assume at least one more failure exists.
