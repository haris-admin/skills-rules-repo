# Tests leave shared process state clean, and one suite runs at a time on a shared test database

A new test that records a failure against an in-process limiter or lockout key can fail an older test later in the same run, and two agents running database tests together corrupt each other.

**Scope:** backend test suites with in-process singletons or one fixed test database.

## Why this exists

**23 Nov 2026 (HandleDispute):** a new login test recorded one failed secret attempt against the process wide lockout key; in a 4,000 test run `test_admin_login_with_secret_key` then answered 401. The test passed alone. Separately, the test database name is fixed in `conftest.py`, so a second implementer could not run backend tests while another did.

## Rules

1. A test that touches a shared singleton (limiter, lockout guard, snapshot) resets it in a `try/finally` or a fixture.
2. After writing a test, run it together with the older tests that share the singleton, not only alone, and run the wide family before committing.
3. Read the log's summary line and `exit=`, never a background notification, before saying a suite is green.
4. With one shared test database, one pytest process at a time. When a second implementer is added, give it only work that needs no database (script shim tests), or hand it the database for the whole run and stop running backend tests yourself.
5. Check a failing test on a clean tree (a second worktree at the base commit, never `git stash` in a shared checkout) before calling it pre-existing.

## Waiting for the database (HandleDispute, 25 Nov 2026)

A session checked for a running suite with `pgrep ...; pytest ...`. The check printed a process and the `;` ran the suite anyway. Later another session renamed and recreated the shared database while a run was going: 17 tests failed with `relation "cases" does not exist`, and all passed on the next run. Two waiting loops that used `pgrep -f 'pytest'` also matched each other's shell command text and blocked each other.

6. The check must block: `while <a suite is running>; do sleep 10; done`, never a check followed by `;`.
7. Match the real test process (for example the Python process), not any command line that contains the word.
8. The check and the start are not atomic. Never rename, drop or recreate the shared database without the same check, and say when you did it.
9. `relation does not exist` across many unrelated tests means the database moved under the run. Re-run before blaming the code.
10. After runs by you or a subagent, list leftover processes, containers and listening ports (for example `lsof -a -d cwd` filtered to the worktrees). Orphaned mock servers stayed open for hours (SonoVantage, 26 Nov 2026). Stop only what you can prove you started.
