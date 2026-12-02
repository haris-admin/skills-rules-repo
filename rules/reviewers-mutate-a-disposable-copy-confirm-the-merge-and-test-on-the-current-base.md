# Reviewers mutate a disposable copy, confirm the merge happened, and test on the current base

Three ways a correct-looking verification can be wrong when several agents share one repository.

**Scope:** an orchestrating agent that runs builders and reviewers, especially while other agents commit to the same checkout.

---

## Core Directives
1. **Mutations only in a disposable copy.** Each reviewer makes its own private folder (`mktemp -d`), adds a detached worktree or a `git archive` copy there, and mutates only that. Never a builder's worktree. Never a scratch folder shared with another reviewer. Remove the copy at the end.
2. **After a crash or usage limit, treat every uncommitted change as suspect.** Match each one to its author (a mutation script, a run log, the transcript) before reverting or keeping it.
3. **Confirm the merge before trusting the tests after it.** Check that the branch is an ancestor of the target (`git merge-base --is-ancestor <branch> <target>`) and record the tested commit. A guard or a chained command can skip the merge while the test run still goes green on the old code. Unchanged test counts after adding tests are a warning.
4. **Update the branch under review before any trial.** Merge the current integration branch into it first. A design or plan trialled on an old base can miss a clash with a test that merged an hour earlier.
5. **A rule the owner picked against the recommendation still gets a fresh bypass review.** Before calling it safe, a reviewer who did not write it tries to get past it. State in the question when an option has not been tried that way.

## Anti-patterns
- Restoring mutations only in a `finally` block inside the real worktree: a reboot or kill skips it.
- Two reviewers writing logs into one scratch folder.
- Reporting "checks passed on the merged tree" without the merged commit id.

## Why this exists
**27 Nov 2026 (SonoVantage):** a usage limit and a restart left one mutated line in each of two builder worktrees, including a changed SQL filter. The same two reviewers had shared one scratch folder and their logs mixed. Later a merge was skipped by a guard while the checks ran on the old code; only the unchanged test counts showed it. A plan trial on a branch without that day's merge reported that no other test needed a change, and a reviewer on the current base found one that did. A route rule chosen against the recommendation then had a bypass and was withdrawn.

## Related
- `prove-new-security-tests-bite-with-mutations.md`
- `subagent-branch-verification-and-merge-hygiene.md`
- `git-commit-hygiene-shared-worktree.md`
- `shared-file-commit-resolution.md`
