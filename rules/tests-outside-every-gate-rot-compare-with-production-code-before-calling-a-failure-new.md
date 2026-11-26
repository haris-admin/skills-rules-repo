# Tests that no gate runs go stale: compare with the production code before calling a failure new, and read where each one stopped

**Scope:** browser, end to end or load suites that are run only by hand.

## Why this exists

**26 Nov 2026 (HandleDispute):** a final browser run gave 20 passed and 24 failed. Running the same suite against the production code on the same machine showed all 24 failed there too (old case number prefix, moved menus, a removed sign-in shortcut). Two privacy tests had stopped at an old selector, so their privacy assertions had never run.

## Rules

1. Run the same suite against the deployed commit, with the same environment, before calling a failure a regression or old.
2. Failing on both does not make it harmless. Read where each test stopped: everything after that line was not checked.
3. For privacy and security assertions that did not run, run a temporary copy with only the outdated lines changed, and report what it showed. Do not edit the real test without the owner's approval.
4. A suite worth keeping goes into a gate; otherwise record it as technical debt with the failing count.
