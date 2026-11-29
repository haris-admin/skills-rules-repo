# A ready card goes stale when other work touches its files or tests

A build card measured last week is a claim today. Re-measure before listing it, and re-check ready cards after every merge that touches their files.

**Scope:** agent-ready tickets and build cards that carry patches, counts or hashes.

---

## Core Directives

1. **Re-run an old card on the current base before promoting it.**
2. **After merging any change, search ready cards for the changed paths.** If a card patches or counts one, pause it in the tracker, rebase it, and list the new hash.
3. **Prefer anchors and counts measured relative to a recorded baseline** over absolute totals.
4. **Pause in the tracker first,** so no builder starts the stale card.

---

## Why this exists

28 and 30 Nov 2026 (SonoVantage): a card would have failed with 21 tests because tests merged after it was written; a safety fix to one test file stopped another ready card at its first check.
