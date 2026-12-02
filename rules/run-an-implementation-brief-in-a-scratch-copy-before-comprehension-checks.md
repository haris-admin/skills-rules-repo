# Run an implementation brief in a scratch copy before any comprehension check

A small model restating a brief proves it can be read, not that it works or is safe.

**Scope:** any agent preparing a code ticket for another agent to build.

---

## Core Directives

1. **A different model runs the brief first** in a throwaway worktree: red for the stated reason, green, related tests, gates. No commits.
2. **Attack the design**: concurrency, a refused or lost step in the middle, work already pending in the caller. Then remove each protection and see a test fail. A protection no test misses is not covered.
3. **Fix, then run the small model checks** on the final text. Any later edit voids earlier checks and approvals.
4. **A new requirement found this way goes to the owner** before it enters the brief.

## Why this exists

**28 Nov 2026 (HandleDispute):** a send ticket that two earlier checks would have passed could send a message twice and send to a suppressed recipient (reproduced with a mock provider). After the redesign, removing the row lock sent 4 of 6 messages twice while all tests still passed. Another brief's test runner failed in zsh, left the shared lock and reported success.
