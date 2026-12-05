# The closeout's final suite runs on the exact final commit

Every closeout runs the full test suite once on the last commit it leaves, even when that commit holds only documents.

**Scope:** every session closeout, in every project whose tests read documents (most do: specs, guides, rules, version and compatibility records).

## Why this exists

Smart Homes, 6 Dec 2026. A closeout ran the full suite on both databases, then committed one more audit-only document and pushed it with a "Full suite: ran on the previous commit, not repeated" warning. The owner asked for a rule so that warning never appears again. Earlier the same day a document edit (a guide link) had broken a test that reads documents; "documents only" is not proof of "nothing to test".

## Core Directives

1. **Order: documents first, final suite last.** Finish and commit every document the closeout writes (handover, context, register, audit, drift report), then run the full suite once on that exact commit, then push that commit.
2. **The full suite means every gate the project names**, on every database it supports (for example SQLite and PostgreSQL), plus its document and version checks.
3. **A later commit restarts the rule.** If anything is committed after the final suite, run the full suite again on the new commit before pushing or reporting.
4. **The closeout check names the commit** the suite ran on, and it equals `git rev-parse HEAD`. Never write a check as "ran on an earlier commit".
