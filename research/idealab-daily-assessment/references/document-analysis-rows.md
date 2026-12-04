# Document-analysis rows: differentiation screens and runnable trials

Applies to any row shaped "ingest documents → build a graph/register → surface contradictions or gaps"
(#1326531 Regulatory Document Graph Auditor is the standing example).

## Differentiation screen order (fetch the page, quote the body)

1. **AU GRC platforms — not just the AML/CTF incumbents.** 6clicks (Melbourne; AU instance `app-au`;
   AI models deployed in Australia) publishes *"Compliance mapping – comparing authority documents …
   to identify similarities and differences"*, *"Policy gap analysis – comparing policies/control sets
   defined in 6clicks with authority documents to identify coverage and gaps"*
   (`knowledgebase.6clicks.com/6clicks-use-of-ai-technologies`), and *"A knowledge graph connects it
   all"* (`6clicks.com/ai/policy-gap-analysis`, `/pricing`). Pricing is **not published** (enterprise /
   partner-led) — so the vendor exists and willingness-to-pay does not.
2. **Legal-AI vendors with an AML frame.** Harvey: *"Legal AI compares new regulatory guidance against
   existing AML policies, onboarding procedures, and internal documentation, flags inconsistencies"*
   (`harvey.ai/blog/aml-ai-software`).
3. **Only then our own build.** Confirm absence with a production route probe (401 positive control vs
   404 on the target path) — `openspec` status is not release evidence.

**Rule:** "unpublished by both AU incumbents" means unpublished by the *AML/CTF* incumbents only —
never conclude the axis is unpublished. An axis published by an adjacent vendor and unbuilt by us is
**parity**, i.e. the differentiation floor (5), exactly as #1035601 was treated on 4 Dec 2026.

## Trials: never self-grade the judgement arm

When one operator authors the corpus, plants the contradictions and judges the output, the
judgement-heavy arm (graph/LLM, "reviewer labels useful vs wrong") cannot produce an unbiased
precision figure. **Say it was not run, record why in `_meta`, and run the objective baseline arm**
instead — a hand-anchored extractor (regex over amounts, percentages, durations, frequencies,
approval roles, lodging actors) that joins (anchor, entity) pairs across documents and flags unequal
values. Reproducible, cheap, and it answers the decision-relevant question.

Result on a self-authored 3-doc AU AML/CTF corpus (Programme Part A / Roles & Procedures / Review
record; 10 planted contradictions, 3 testable near-misses): 27 pairs, 12 flags, **9/10 caught**,
**0 near-miss false positives**, 1 miss = the derived date-interval pair ("at least annually" vs
reviews Nov 2023 → Oct 2026), 2/12 flags were transitive duplicate views of one conflict.

## Reading the result: product shape, never a score input

If the cheap extractor finds 9/10 on structured documents, **contradiction detection is not the
moat**. What remains is (a) date/interval arithmetic across documents, (b) transitive-duplicate
suppression, (c) recall on unstructured real PDFs (unmeasured here). That is a **review-assist
feature inside the programme builder**, not a standalone product — and technical feasibility moves no
score component (not demand, not differentiation).

Declare the biases every time: anchor vocabulary informed by the authored corpus flatters recall; the
judgement arm was unrun; one corpus, one operator; no customer, no reviewer independence, no real
AUSTRAC documents, no willingness-to-pay.
