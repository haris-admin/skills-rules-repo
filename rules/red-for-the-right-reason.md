# Valid Red, and guard tests that are not vacuous

**Scope:** every TDD cycle, every agent. Detail for
`docs/agent_rules/openspec-tdd-mandate.md` §4, which owns the Red → Green → Refactor mandate
itself.

## Why this exists

Added 12 Aug 2026 (C405). The TDD mandate said to confirm Red for the right reason —
"the expected assertion failure, **not an import error** or crash". That wording is wrong for a
case that is completely normal in this repo, and an agent following it literally would either
reject a correct Red or contort a test to produce a cosmetic assertion failure.

## Rule 1 — Valid Red is "the failure names the thing you are about to build"

Not "the failure is an `AssertionError`". The exception class is not the test.

**These are correct Red:**

| Failure | Why it is valid |
|---|---|
| `FileNotFoundError: …a167_db_index_query_hygiene_round_2.py` | The migration under test does not exist yet — C405 T405.01 |
| `ImportError: cannot import name 'MatterPartyCompact'` (at collection) | The schema the change introduces does not exist yet — C405 T405.06 |
| `AssertionError: 4 != 2` | Behaviour exists but is wrong — the classic case |
| `AttributeError: module has no attribute 'list_parties_for_matters'` | The function under test is not written yet |

C330's `tests/migrations/test_a146_indexes.py` behaves identically and has since July. This is the
established pattern here, not an exception.

**These are NOT valid Red — fix the test, then re-run:**

- A typo in the test, or a wrong import path to something that *does* exist.
- A broken or missing fixture (`fixture 'seed_matter_c11' not found`) — C405 hit this and fixed the
  fixture rather than accepting the failure.
- A collection error in an unrelated module.
- A crash from bad test data that would fail identically after the change ships.

**The question to ask:** *will this exact failure disappear because of the thing I am about to
build, and for no other reason?* If yes, it is Red. If you cannot say, it is not.

## Rule 2 — A guard test must be proven non-vacuous before you trust it

A test asserting "nothing is broken" passes identically when it is checking nothing at all. Its
Green is not evidence until you have watched it go Red.

**Make it fail on purpose, then restore.** C405's drift guard
(`test_every_agency_scoped_table_has_a_leading_agency_id_index`) enumerates every `agency_id`
table and asserts each has a leading-`agency_id` index. To prove it worked:

```bash
# drop one index on the disposable migrated Postgres
psql -c "DROP INDEX ix_training_modules_agency_id;"
pytest …::test_every_agency_scoped_table_has_a_leading_agency_id_index -m integration
# → 1 failed, and the message names ['training_modules']
psql -c "CREATE INDEX ix_training_modules_agency_id ON training_modules (agency_id);"
```

Two things must hold, not one:

1. It **fails** when the invariant is broken.
2. It **names the offender** in the assertion message. A guard that fails with a bare
   `assert [] == [...]` sends the next person hunting; C405's prints the offending table names and
   why they matter.

Record the deliberate-failure check in the change's `tasks.md` completion log. A guard nobody has
watched fail is not known to work.

### Rule 2b. Data written before its test, and assertions on the wrong shape

Two more ways a green test proves nothing (Simplifii-OS, 26 Sep 2026):

- **The fixture came first.** When the data file (an eval case set, a golden file) is written before
  the test that checks it, the test is green on its first run and Red was never seen. Break the data
  on purpose (flip one expected value, reword one case past the detector), watch the named test go
  red, then restore it. Record the check in the commit body.
- **The assertion reads the wrong shape.** A Guardian test did `String(captured.system)` on a prompt
  sent as a list of blocks, so it compared against `"[object Object],[object Object]"` and could never
  fail. The same request was also refused (400) before any prompt was built. Assert on what the code
  actually sends (join the blocks), and check the call happened (`calls === 1`) before asserting on
  its content.
- **An outcome test cannot catch a redundant guard.** When two mechanisms produce the same outcome
  (a task mode builds a separate prompt, so a `taskMode ? '' : block` guard is belt and braces),
  deleting the guard leaves the outcome test green. Say so in the test comment rather than claiming
  the test pins the guard.

### Rule 2c. A checker that says "clean" must be probed with something dirty

Tooling passes are guard tests too. `scripts/check-style.js` printed "Clean" for any file named on
its command line because it ignored its arguments and only walked `src/` and `public/`; every
"style clean" report on `docs/` and `api/` files that day checked nothing (Simplifii-OS, 26 Sep
2026). Before trusting a linter, style checker or scanner on a new path, feed it one file you know
is dirty and confirm it fails (and check the exit code, not just the printed text).

## Rule 3 — Source-text inspection is not a behaviour test

Added 7 Sep 2026 (C476, C473 — found in the C472–C489 validation batch). A test that greps a
`.sql` / `.tf` / `.py` / `Dockerfile` for a string, a substring order, or a regex — instead of
*executing* the code — passes whether or not the behaviour works, and has no valid Red because
there is nothing under test.

- C476's AC-04 auth-hook carve-out "test" string-greps `custom_claims_hook.sql`
  (`"is_active = true" in sql`, `platform_idx < users_idx`). The design **explicitly** said SQLite
  cannot run the PL/pgSQL and the test must execute the hook on real Postgres against a seeded
  colliding row. A grep is not that test — and the task was marked `[x]`.
- C473's veriff-webhook audit test asserts `write_entry.assert_called_with(...)` on a mock. That
  proves the code *called* the logger, not that a durable `audit_entries` row exists. "Writes a
  row" / "persists" / "records" needs a real `select(...)` against the committed row — see
  `test-doubles-vs-assertions.md`.

**If the design or acceptance criterion says "on real Postgres", "invoke the function", "assert the
persisted row", or "confirm live" — a source-text match or a mock-call-args assertion does not
close it.** A task marked `[x]` on that basis is a false completion-log entry, and `openspec-verify`
Mode B step 11 exists to catch it.

## Applies especially to

Invariant/contract/coverage-style tests: "every table has X", "every endpoint enforces Y", "no file
contains Z", static `fs.readFileSync` guardrails, and any test whose happy path is an empty list.
These are the highest-value tests in the repo and the easiest to write vacuously.

## Related

- `docs/agent_rules/openspec-tdd-mandate.md` — the Red → Green → Refactor mandate
- `docs/agent_rules/test-doubles-vs-assertions.md` — when a test may legitimately be touched
- `.claude/skills/prod-db-perf-audit/SKILL.md` Step 5e — leave a drift guard behind, not just a fix

## Lessons 16 Oct 2026 (C531 Phase A2 Red acceptance)

- **A Red or Green result can depend on the environment, not the code.** An S1-33 "no row written" test passed on the old code because `AWS_PROFILE` was set to an empty string (boto3 raised `ProfileNotFound` while the code under test imported a module that builds a client at import time), so the audit write failed silently and the test saw no row. With the variable unset the Red appeared. Run Red and Green under the same environment, unset (not empty) any variable the code reads, and show that the swallowed-error warning is absent from the Green run.
- **When a test asserts that something was not written, prove the write path could have run.** Break the production code once and watch the row appear, in the same environment as the Green run.

## Lessons 10 Nov 2026 (C559 Red tests)

- **A Red test for a migration that does not exist yet finds its revision by content.** Match the
  policy, constraint or index name, restrict to ids after the current head, and assert exactly one
  file matches; while it is missing that assertion is the Red reason ("the revision does not
  exist"). Once written, derive `revision` and `down_revision` from the file, never a head literal.
  Seed below the revision, upgrade, assert, downgrade, each on its own fresh database.
- **Harness mechanics.** A wrapper that runs pytest from an empty scratch folder needs absolute test
  paths and is run through `bash`. Never end a heredoc command with a command that reads stdin (a
  stray `cat >> /dev/null` hangs the shell). Run the SQLite and PostgreSQL lanes separately.
- **Resuming after a usage-limit stop.** Read the stopped builder's uncommitted files first; finish
  them if intact. Resume the same agent with `SendMessage` after the limit resets.

## A missing module hides which tests are already green

When every test in a new file imports one module that does not exist yet, the whole file fails at import with one error: valid Red, but it tells you nothing about each test. Add an empty stub that exports the names the tests import (functions returning `null` or `""`), run again, and read each test's own failure. A test that **passes against the stub** is a guard that today's code already meets (for example "admin styles use only colour tokens"); keep it, and prove it bites with a mutant before trusting it. Replace the stub with the real module in the Green step.

KynexWorks, 6 Dec 2026 (OpenSpec 09 AL-T3 to AL-T6): with a stub, 15 of 17 page tests failed on their own assertions and 2 drift guards passed at once; mutants (a raw hex colour, a web font) then showed both guards bite.
