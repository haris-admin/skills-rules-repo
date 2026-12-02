# A periodic check beside a periodic job needs an in-progress state (all agents)

**Scope:** health checks, probes and alerts that share a lock or a resource with a scheduled job.

## Why this exists

HandleDispute, 25 Nov 2026. A scanner signature update took 15 to 22 seconds every 6 hours under an exclusive lock. A health check ran about every 360 seconds. 6 hours is exactly 60 of those periods, so once the two lined up they stayed lined up, and normal updates raised "scanner failed" alerts. The code gave one error for a running update, a missing lock file and an unreadable lock, so the alert could not say which. The first fix left the previous run's progress marker in place, so a check landing between lock and marker write could report a false stall.

## Rules

1. Give "the job is running", "the job is stuck" and "the coordination is broken" three different errors. Only the first is quiet.
2. Bound "running" with a maximum duration. Past it, alert.
3. A quiet in-progress result still writes one log line, so suppression is visible.
4. Dependent features stay closed while the job runs. Quiet alerting is not readiness.
5. A progress marker left by the last run must not be read as the current one. Re-read briefly before calling a job stuck or a marker invalid, without blocking the event loop.
6. When two periods divide evenly, expect repeat collisions. Matching the start and end times of both is the first diagnosis step.
