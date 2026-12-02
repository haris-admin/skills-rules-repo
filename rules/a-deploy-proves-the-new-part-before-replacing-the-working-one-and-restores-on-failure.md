# A deploy proves the new part before it replaces the working one, and restores what was there when it fails

A deploy that turns something off or overwrites it before proving the replacement leaves production half changed when a later step fails.

**Scope:** deploy scripts that replace helpers, timers, containers, schedules or configuration on a live host.

## Why this exists

**26 Nov 2026 (HandleDispute):** the deploy replaced the virus signature updater and disabled its timer, then the new updater crashed. Nothing restored either, so scanner updates were off in production. The website job ran beside the backend job and succeeded, leaving a new website on an old backend. A script named `rollback.sh` removed the web edge instead of restoring the previous version.

## Rules

1. Load or smoke test the new part on the host before replacing the old one or disabling anything.
2. From the first change until the new part is verified, an exit trap restores the previous state. Restore only what was there: do not enable something that was off. Say loudly when the restore itself fails.
3. When the frontend depends on the backend, the frontend job waits for the backend job, or the mixed state is a stated and accepted risk.
4. Make retries safe: an immutable image tag that already exists is reused, never a dead end; a schema upgrade has a lock timeout.
5. Never recommend a recovery script by its name. Read what it does first, and keep a tested way back to the previous website and backend.
6. After a failed deploy, do not re-run it. Read the live state first: versions, schema revision, timers, replaced files.
