# Check the branch before committing in a shared checkout

Before committing in a repository you do not own the session for, confirm which branch is checked out.

**Scope:** every commit an agent makes in a checkout that other sessions also use (shared skill and rule repositories, sibling project checkouts).

## Why this exists

Smart Homes, 6 Dec 2026. An agent wrote two shared rules in `skills-rules-repo` and committed them by path, assuming `main`. The checkout was on another session's feature branch, on top of that session's unpushed commit; the rules landed on its branch. Nothing was pushed, but publishing them meant cherry-picking onto `origin/main` in a separate worktree.

## Core Directives

1. **Read the state first:** `git branch --show-current`, `git status --short`, `git log --oneline origin/main..HEAD` and `git worktree list`.
2. **If the checkout is on any branch other than the one you mean, do not commit there.** Create your own worktree from `origin/main` (`git worktree add -b <your-branch> <scratch path> origin/main`) and commit there.
3. **Never commit, stash or reset another session's uncommitted edits.** Commit by explicit paths only.
4. **To publish, apply only your own commits onto the current remote base** (cherry-pick in your worktree), regenerate generated files, run the validator, push fast-forward, then remove your worktree.
5. **If you already committed on the wrong branch,** leave that branch alone, mark your commits with a pointer branch, record it, and fix it as in 4 with the owner's word.
