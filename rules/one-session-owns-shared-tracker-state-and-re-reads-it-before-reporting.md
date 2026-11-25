# One session owns shared tracker state, and re-reads it before reporting (all agents)

**Scope:** any project where more than one agent session can change ticket states or labels.

## Why this exists

HandleDispute, 25 Nov 2026. The owner chose to keep built, unreleased tickets In Progress. A second session moved 24 of them to Todo, which is also the queue an implementer takes new work from. The first session moved them back, with the owner's approval. The second session then moved all 27 to Todo again. Each recorded its own state as final.

## Rules

1. Before changing a state, read the live board. Do not rely on an earlier read or a document.
2. If another session has changed the states you were about to change, stop. Ask the owner which rule governs and who owns the tracker.
3. Do not restore a state while the other session can still change it. Ask the owner to stop or tell it first.
4. A built, unreleased ticket must not sit unmarked in a queue an implementer takes new work from. If it has to, comment "built, do not re-implement".
5. Report the live counts, with the time read, not what you last set.

Related: `concurrent-session-decision-conflicts.md`.
