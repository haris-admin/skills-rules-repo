# Re-read the shared board and every work folder before and after every write

With several agents active, what you read a few minutes ago is already stale.

**Scope:** any session that moves tickets, allocates ids or edits a shared checkout.

---

## Core Directives

1. **Take a new debt or spec number only after checking the ticket board and uncommitted files in every worktree**, not only branches.
2. **Read the board after a write as well**; report any state you did not set and do not change it back without the owner's word.
3. **Never edit or commit a file another session has left uncommitted.** Record your part in a new file.
4. **Ask the owner for one board manager** as soon as two sessions change the same tickets.

## Why this exists

**28 Nov 2026 (HandleDispute):** other sessions moved tickets back, claimed one during its final check, reused a spec number and took seven debt numbers that were unused on every branch, then edited a document in the shared folder during a cleanup.
