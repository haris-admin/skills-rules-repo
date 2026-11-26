# Session audit, 2026-11-26 to 2026-11-27

Self-assessment by the agent that did the work. No independent review was run.
Scope: study of a software factory talk and repository, and an LLM judge experiment.

## Verdict

The main goal was met in part. The talk and the repository were reviewed and a small judge experiment was run.
Nothing has yet been tried on real project code.

## Asked versus delivered

| Request | Result |
| :--- | :--- |
| Transcribe the video | Partly. The full auto-caption transcript was saved outside the repo, uncorrected. The reply gave a timed summary. |
| See how the factory does experimentation, validation and LLM judging, for our development | Delivered for reading and a synthetic experiment. The factory was not run, so its behaviour is not verified. |
| Review the factory repository and take what is useful | Partly. Docs and selected source files were read, not the whole repository. |
| Close out the session | This audit and the register in `context.md`. |

## Cost

- At the count taken early in closeout: 33 tool calls (25 shell), before the closeout's later steps. No subagents or workflows. Five structured questions were put to the owner during closeout.
- 385 headless model calls: 1 smoke test, 192 in the first experiment, 96 in the second, 96 in an accidental repeat.
- Reported list price for the three batches: about USD 1.66, including about USD 0.41 for the repeat. The smoke test was negligible.
- Not measured: this session's own token use and elapsed time.

## Errors and corrections

1. Importing `run2.py` before adding a run guard re-ran 96 calls and overwrote that run's raw results. The first run's counts survive only in the session log. The repo already had the rule `scripts-tests-import-must-not-run-side-effects.md`.
2. One experiment label was wrong: the hidden test missed a non-integer `size`. A judge found it and running the code confirmed it. The hidden test is still not fixed (RW-03).
3. The report and the first draft of the rule said every confirmed claim was true behaviour. The check only shows each generated test failed an assertion. The rule was corrected at closeout.
4. The checker's ability to disprove a claim was proven only after the experiment ran. The check that 77 defect tests pass on correct code used the repeat run only.

## Rules

| Rule | Status |
| :--- | :--- |
| Report mistakes and what was not done | Kept, apart from error 3 above. |
| No push, deploy, send or delete without an ask | Kept. No push. Two local commits, each after the owner approved it (below). One in-place edit changed a script in the session's own scratch folder. |
| Do not copy noncommercial code | Kept. The rule was written from the behaviour and our experiment. |
| Keep raw eval output out of git | Kept. Results are outside the repo. |
| Model-written test code sandboxed with no network or writes | Kept, with a limit: the sandbox did not restrict file reads or clear the environment. |
| Test an import for side effects before running it | Broken (error 1). |
| Test first for behaviour changes | Not applicable: no product behaviour changed. |

## Judgement calls and external actions

- Ran an experiment on a broad request, spending model calls without first stating a budget.
- Added one rule to a public repository without being asked for that exact file.
- Copied the transcript and harness to `~/code/research/software-factory-2026-11-26/`.
- External reads: the video captions and metadata, a clone of the public factory repository, a package install into a scratch environment, `git fetch`. The factory's code was not run.
- Model prompts held synthetic code and requirements only.

## Owner decisions

Question (2026-11-27): "Closeout decision 1: the LLM judge work is uncommitted in skills-rules-repo (a public repo). [...] How should it be checked in? Nothing gets pushed either way."

Selected: "Commit on this branch (Recommended)": "One local docs commit on feat/addy-agent-skills-intake, where today's other lesson commits are. No branch switch in the shared checkout."

This decides the local commit only.

Question: "should the next step be an LLM judge trial on real Tap-Ease code? It would use 20 to 30 defects your earlier blind review confirmed, plus a similar number of verified correct changes. The judge would only advise. [...]"
Selected: "Yes, build it (Recommended)": "Record it as approved for a future session in the Tap-Ease project. Nothing is built during this closeout."

Question: whether to push the 11 local commits to the public repo.
Selected: "Review, then ask again": "I scan the 10 other commits for secrets and private detail now, report, and ask again before any push."
After the review, the second question listed operational detail that a push would expose.
Selected: "Leave unpushed (Recommended)": "Keep all 11 commits local. Record in RW-05 that these details need removing or your acceptance before any push."

Question: "should we trial a hook that stops the implementing agent from editing approved tests? [...]"
Selected: "Approve the trial": "Record it as approved for a future session: design it first, including how shell writes and legitimate requirement changes are handled."

Question: "Your decisions are now recorded in context.md and the session audit, but these 2 files are uncommitted. [...] Should I add a second local commit for these records? Nothing will be pushed."
Selected: "Commit locally (Recommended)": "A second docs-only commit with just context.md and the audit file."

## Push review (2026-11-27)

Scope: commit messages and added lines of `a0c86d9` to `f2297bf`. A pattern scan for keys, tokens, URL credentials, cloud ids, IP addresses, email addresses, phone numbers, domains, home paths and UUIDs found nothing that was not already in the pushed tree. Each pattern was shown to match a fake example. The 350 unique added lines outside `README.md` were read; `README.md` rows had the pattern scan only. Removed lines and repeated lines were not read. A pattern scan does not prove that no secret exists.

## Release gates

No release. `validate.py` and `generate_catalog.py --check` passed on the uncommitted tree during closeout.
They run in the repo's pre-commit hook and CI, so they will run again at commit time.

## What to change

| Change | Where it is recorded |
| :--- | :--- |
| Measure a judge before it gates | The new rule, and TD-JUDGE-01 for the skill that should link to it |
| Prove a checker can fail before trusting its counts | Directive 10 of the new rule |
| Fix the hidden test after a label correction | RW-03 |
| Guard script entry points before any import | Already a rule; no new item |
