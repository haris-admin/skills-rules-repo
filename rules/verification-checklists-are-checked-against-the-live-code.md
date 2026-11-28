# Check a manual verification checklist against the released code before anyone follows it

A checklist a person follows on a live system can pass on broken code, mislead them or contact real people.

**Scope:** verification tickets, before-launch checks and any manual test steps on a deployed system.

---

## Core Directives

1. **Judge every step against the deployed commit**: labels, switches that are off, what the screen can really show.
2. **Prove the check would fail without the fix.** If it would pass on unfixed code, say so and ask the owner what to test.
3. **List every record, email, text, lockout and later automatic effect**, with the recipient, and a stop that protects a real person or business.
4. **Never write a server id or other live value from a document into a step.** Give the read only command that prints the current one.
5. **Evidence holds no personal data or secrets**, and an unobservable expectation is recorded as not checked, never as passed.

## Why this exists

**28 Nov 2026 (HandleDispute):** one check refused a second file, but the bug only happened when the upload could not reach the server, so it passed without the fix. A single character wildcard search could never return anything. A step used an old production server id copied from a runbook. A reset check expected two alerts where a rate limit sends one.
