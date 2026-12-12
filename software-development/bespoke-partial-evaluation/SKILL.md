---
name: bespoke-partial-evaluation
category: software-development
description: >-
  Specialise our own tooling into dependency-free bespoke code instead of
  carrying general-purpose libraries, using the partial-evaluation method
  (Futamura projections) plus an LLM as the specialiser. Use when an internal
  script or pipeline keeps breaking on environment drift, when a job drags a
  heavy dependency graph to do 10% of it, or when deciding whether to rewrite a
  fragile internal tool as a self-contained artefact.
version: 1.0.0
author: Pluto
---

# Bespoke software by partial evaluation

Source: Erik Meijer, **"The AI Chop Shop: Everything You Ship Will Be Stolen"**, AI Native Dev
(Tessl), Dec 2026 — https://youtu.be/JCUUAS0cEDc · transcript extract in
Alexandria: `vault/refined/software-factories/04-ai-engineer-erik-meijer-partial-evaluation-2026-12-12.md`

## The claim, stated in a form we can act on

Code became cheap, so **generality stopped being an asset and became a tax**. A dependency you
call is a general-purpose program carrying every case its authors ever handled; you exercise a
sliver of it, and you inherit all of its bugs, its version constraints and its environment
assumptions. Instead of calling it, **specialise it away**: treat the parts of your program that
never change at runtime (your config, your schemas, your prompts, your channel list) as *static
parameters*, and generate the residual program that only handles those.

That is partial evaluation. The classic result is Futamura: partially evaluating an interpreter
with respect to a program yields a compiled program; specialising the specialiser yields a
compiler generator. The engineering point for us is much smaller than the theory: **an LLM is
already a working partial evaluator.** You do not need to write one — you need to feed it the
right static parameter and an equivalence test.

## When to use it here

Reach for this on **our own tooling**, not on product code we sell:

- an internal script/pipeline whose failure mode is *environment*, not logic (hardcoded home
  paths, python version drift, a library that must be importable);
- a job that imports a large graph to do a small, fixed job (a scheduler, an ORM, a dataframe
  library, a vector DB, a workflow engine) for one known configuration;
- a subsystem with a stable golden artefact we can diff (a generated report, a digest, a ledger).

Do **not** apply it to a regulated, multi-tenant, tested product surface. Specialising away a
service is a decision about blast radius, not about taste.

## Method — five steps, in this order

1. **Name the static parameter.** What never varies at runtime? Our channel list, our 12 chambers,
   our job table, our prompts, our fixed schemas, the AU regulatory set. If you cannot name it in
   one sentence, you do not yet have a specialisation — you have a rewrite.
2. **Freeze a golden.** Capture 3–5 real runs: inputs, config, and the produced artefact. Freeze
   the model response too, so a model change does not read as a code regression.
3. **Write the equivalence oracle before the replacement.** Structure, counts, schema and
   invariants — not byte equality. For generated prose: quote verification, required sections,
   record counts. A bespoke replacement without an oracle is a guess.
4. **Specialise into one artefact.** Prefer stdlib + a single file, or a single binary. Inline the
   config, inline the prompt, drop the framework, keep sqlite3 rather than a server. Reimplement
   only the 10% of the library we actually call — do not reimplement the library.
5. **Shadow, then cut over.** Run both on the same input; the bespoke one writes to a shadow path
   until it matches the oracle on N consecutive runs. Then switch and delete the old path in the
   same commit as the switch, not later.

## What survives from the talk, and what to reject

**Keep:** code is cheap; dependency is a choice; the residual program is smaller and safer;
design interfaces for agents as consumers; a static parameter is a licence to specialise.

**Reject or bound:**

- *"Get rid of all humans"* — rhetoric. Humans still own the spec, the oracle and the acceptance
  boundary. The bottleneck moves, it does not disappear.
- *"Open source is useless"* — false as stated. What is useless is **generality we do not call**.
  The public corpus is also how the model learned to specialise. Cite the licence, drop the fat.
- *IP collapse* — legally shaky. AI-assisted work can still attract protection where a human
  exercised creative control, and inventorship is being litigated. Never build a commercial plan
  on "nobody can enforce this".
- *Third Futamura projection = achieved recursive self-improvement* — a prediction with a date
  attached, not a result. Do not cite it as established.
- *"AI writes better code than 99.99% of engineers"* — unmeasured. Treat as a claim from a
  entertaining speaker, not as a benchmark.

## Pitfalls we have already hit

- **Residualising the wrong layer.** Our failures are paths and environments: a script that loads
  `$HOME/.hermes/scripts/x.py` on a host where scripts live in the profile dir. A dependency-free
  rewrite does not fix that unless the specialiser inlines the resolved path. Make paths part of
  the static parameter, and assert them at start-up.
- **Copying the config instead of specialising it.** If the bespoke artefact still reads the same
  config file and branches on it, you have cloned the general program. Bake it in, or accept that
  you have not specialised anything.
- **No oracle → silent divergence.** The golden must be captured *before* the rewrite, from the
  running system, not reconstructed afterwards from what the new one produces.
- **Two live codepaths.** Shadow mode must have an end date and a single commit that cuts over and
  deletes. Otherwise you have added a codepath, which is the opposite of the point.
- **Specialising a product.** Do not replace Postgres for a multi-tenant product because the tool
  uses five tables. The rule is about blast radius: internal tooling, yes; customer data plane, no.

## Worked example — our first slice

The podcast insight digest is the right first candidate: daily, one golden artefact
(`podcast_insights.md` + `.json`), 18 verified quotes as the oracle, and a 20-stage pipeline whose
primary failure mode is import path and environment.

Static parameter: our channel list, the insight prompt, the output schema, the quote-verification
rule. Residual: one file that reads transcripts from one table, calls one model, verifies quotes,
writes the same two artefacts. No scheduler, no vector DB, no dataframe library.

Acceptance: identical section structure and record counts for 3 consecutive days; ≥95% of quotes
verified verbatim; one failure mode (missing model response) that is reported, not swallowed.

## Reference

- `references/futamura-and-llm-specialisation.md` — the projections, why an LLM is a partial
  evaluator, and the residualisation checklist.
