# Internal tooling is specialised to what we run, not assembled from general libraries

**Status:** Canonical · **Created:** 2026-12-12 · **Applies to:** all agents writing internal scripts, cron jobs, pipelines or fleet tooling

A general-purpose library is a program that solves every case its authors met. We call a sliver of it and inherit all of its bugs, version constraints and environment assumptions. When an internal tool has a fixed configuration — our channels, chambers, job table, prompts, schemas, regulatory set — treat that configuration as a static parameter and generate the tool that only handles it. Do not carry the general program.

## Why this exists
**12 Dec 2026, fleet tooling:** every failure that day was environmental, not logical — a router that would not start because it loaded a script from `$HOME/.hermes/scripts` on a host where scripts live in the profile directory; a ledger written to a path that did not exist; a Python 3.14 shell beside a 3.11 venv. None of it was a bug in what the tool was trying to do. The generality was the liability. Erik Meijer's "AI Chop Shop" argument (AI Native Dev, Dec 2026) is the theory; this rule is the part we enforce.

## Rules
1. Before adding a dependency to internal tooling, name what it provides and the share of it we call. If it is under roughly a fifth and the rest is dead weight, specialise it instead — reimplement that share, or use the stdlib.
2. Name the static parameter explicitly in the design note: the thing that never varies at runtime. A tool with no nameable static parameter is not a specialisation candidate; do not pretend it is.
3. Paths, interpreters and credentials are part of the static parameter and are resolved from the artefact's own location (`__file__`), never from `$HOME` or a shell default. A tool that only runs in one home directory is not finished.
4. A bespoke replacement ships with an equivalence oracle written *before* the replacement, captured from a real run of the current system, and comparing structure, counts and invariants — never "it looks right".
5. Shadow the new artefact until it matches the oracle on consecutive real runs, then cut over and delete the old path in the same commit. Two live codepaths is a failure state, not a migration.
6. This applies to internal tooling only. A customer-facing, multi-tenant or regulated product keeps its boring, well-supported stack; do not specialise a data plane to save a dependency.
7. Never build a commercial or licensing position on "the output cannot be protected". AI authorship is unsettled law, and a claim about it is not a business model.
