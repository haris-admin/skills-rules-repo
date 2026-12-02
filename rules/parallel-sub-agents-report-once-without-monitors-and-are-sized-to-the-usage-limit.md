# Parallel sub-agents report once, without monitors, and are sized to the usage limit

Parallel grooming is fast and expensive. Size each wave, forbid monitor loops, and make the work resumable.

**Scope:** orchestrators dispatching several sub-agents.

---

## Core Directives

1. **Tell each sub-agent: no monitors or open background waits; one final report.** Monitor wake-ups send repeated "still waiting" notices to the owner.
2. **Put a time limit on every run in the sandbox,** so a hung stand-in cannot stall a review for an hour.
3. **Start in waves,** warn the owner about usage, and after a usage-limit stop inspect each work folder and resume the same agent.
4. **Commit work early on the agent's own branch;** a temporary folder can be cleared.
5. **Verify a report's claims about project files.** A sub-agent can read stale injected instructions and report them as current.

---

## Why this exists

29 Nov 2026 (SonoVantage): seven sub-agents hit a 5-hour limit with uncommitted work in a temporary folder; a fake tool that called itself hung a review for 84 minutes; monitor notices repeated on the owner's screen; one report named an old coordinating session that the files no longer named.
