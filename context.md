# Repository Context

Facts an agent needs that are not in `AGENTS.md`. Known gaps are in `TECHNICAL_DEBT.md`.

## Remaining work register (2026-11-27)

Read this at the start of a session. Check each row against `git log` before acting on it.

| ID | What | Why | Blocker | Owner |
| :--- | :--- | :--- | :--- | :--- |
| RW-01 | Closed 2026-11-27: the judge work was checked in as a local commit on `feat/addy-agent-skills-intake` (the commit that adds this file). | Owner chose to commit. | None. | Closed |
| RW-02 | Decide whether to build an LLM judge test set from Tap-Ease: 20 to 30 defects confirmed by an earlier blind review and a similar number of verified correct changes, then measure catch rate and false rejections with the rule above. The judge stays advisory. The size and the project are an agent recommendation, not a decision. | The 2026-11-26 experiment used short synthetic functions, so it says nothing about real code. | Owner decision. | Haris |
| RW-03 | Experiment harness at `~/code/research/software-factory-2026-11-26/judgelab` (outside this repo, one machine only): the hidden test for `page` does not try a non-integer `size`, and `truth.py` still labels `page/correct_odd` correct. `report2.py` overrides the label. Add the test case, fix the label and re-run `truth.py`, `report.py`, `report2.py`. | The rule says to fix the hidden test and rescore. `report.py` still scores with the wrong label. | None. Only needed before reusing the harness. | Agent |
| RW-04 | Evaluate a pre-tool-use hook that stops an implementer editing approved tests, including edits made through shell commands. Idea from the protected paths in `florianbuetow/opensoftwarefactory` (PolyForm Noncommercial: write our own, copy no code). | Enforces the test-first rule by tooling instead of instruction. This is an agent recommendation. | Owner decision. | Haris |
| RW-05 | Push `feat/addy-agent-skills-intake`: On 2026-11-27, 10 earlier local commits were unpushed (`a0c86d9` to `f2297bf`), plus the judge commit of RW-01. The branch was also 36 commits behind and 20 ahead of `origin/main` before that commit. | The work exists on one machine only, and the branch has diverged from `main`. The repo is public, so review before pushing. | Owner approval. | Haris |
