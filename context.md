# Repository Context

Facts an agent needs that are not in `AGENTS.md`. Known gaps are in `TECHNICAL_DEBT.md`.

## Remaining work register (2026-11-27)

Read this at the start of a session. Check each row against `git log` before acting on it.

| ID | What | Why | Blocker | Owner |
| :--- | :--- | :--- | :--- | :--- |
| RW-01 | Closed 2026-11-27: the judge work was checked in as a local commit on `feat/addy-agent-skills-intake` (the commit that adds this file). | Owner chose to commit. | None. | Closed |
| RW-02 | **Approved 2026-11-27, not started.** In the Tap-Ease project, build an LLM judge trial: 20 to 30 defects that an earlier blind review confirmed, plus a similar number of verified correct changes. Measure catch rate and false rejections with `rules/llm-judge-is-measured-against-proven-labels-before-it-gates.md`. The judge only advises. No blocking threshold is decided. | The 2026-11-26 experiment used short synthetic functions, so it says nothing about real code. | None. Needs a session in the Tap-Ease project. | Agent |
| RW-03 | Experiment harness at `~/code/research/software-factory-2026-11-26/judgelab` (outside this repo, one machine only): the hidden test for `page` does not try a non-integer `size`, and `truth.py` still labels `page/correct_odd` correct. `report2.py` overrides the label. Add the test case, fix the label and re-run `truth.py`, `report.py`, `report2.py`. | The rule says to fix the hidden test and rescore. `report.py` still scores with the wrong label. | None. Only needed before reusing the harness. | Agent |
| RW-04 | **Trial approved 2026-11-27, design first, not started.** A hook that stops the implementing agent editing approved tests. The design must cover shell writes and legitimate requirement changes. Idea from the protected paths in `florianbuetow/opensoftwarefactory` (PolyForm Noncommercial: write our own, copy no code). | Enforces the test-first rule by tooling instead of instruction. | Design acceptance by the owner before building. | Agent, then Haris |
| RW-05 | **Do not push `feat/addy-agent-skills-intake` (owner, 2026-11-27: leave unpushed).** The unpushed commits (`a0c86d9` to the branch head) stay local. A review of the 10 commits `a0c86d9` to `f2297bf` found no secrets by pattern scan, but found operational detail about other projects that this public repo would expose. Before any push, that detail is removed from the unpushed history or the owner accepts it, and the owner is asked again. The details are deliberately not repeated here; read the added lines of those commits. The branch was also 36 commits behind `origin/main` on 2026-11-27. | The work exists on one machine only and has diverged from `main`. | Owner decision on the detail. | Haris |
