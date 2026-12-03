# LinkedIn generator defects — Dec 2026 (Rules 126+)

Extends `linkedin-generator-defects-oct2026b.md`. Record NEW defects here once that file and the
Rules 1–75 file are at the 100K patch ceiling.

## Rule 126 (1 Dec 2026) — a 10-day ledger window returns stale titles verbatim when the day has one pillar

**Defect.** The 1 Dec run was a single-pillar day (all six findings Cloud & Infrastructure), so
the blog matcher's pool was the Cloud candidates only. All three emitted blog ideas were
**verbatim repeats** of titles already in `.blog_title_history.jsonl`:

| Emitted title | First proposed | Age at re-emit |
|---|---|---|
| Power, Not Land: The Data Centre Constraint That Will Re-Price Your Cloud | 2026-10-16 | 46 days |
| FinOps as a Compliance Deliverable: Proving Cloud Cost Control, Not Just Reporting It | 2026-10-26 | 36 days |
| The Renewal Projection Is the Trigger: Running an Exit Test Before Your Cloud Contract Rolls | 2026-10-31 | 31 days |

Nothing in the pipeline failed. `_ledger_titles(days=10)` and `recently_proposed_blog_titles(days=10)`
both behaved as written — the titles were simply **outside the window**. On a one-pillar day the
fresh pool empties first, so the matcher falls through to candidates whose suppression has lapsed.

**Rule.** On any single-pillar day, run the ledger check *before* accepting the slate, not after:
`grep -i '<subject word>' .blog_title_history.jsonl` for every candidate's subject. A title that
returns with an age of 25–60 days is not fresh — it is a reprint that happens to be legal. Re-verify
its gap against today's corpus (Rule 123) and, if any fresh grounded candidate exists, it loses.

**Twins inside the same window count too** (Rule 74/81). Two further angles were rejected the same
run even though their titles were absent from the ledger, because the *gap* was already owned:

- the AEMC 30MW ride-through rule → "As a Machine, Not a Customer: The 30MW Threshold That Makes
  Your Data Centre a Grid Asset" (2026-11-16, 15 days) — same instrument, same claim;
- the ABS capex print → "Ten-Fold Investment, 0.2 Points of GDP: The Import Content Behind the Data
  Centre Boom" (2026-11-11, 20 days) — same thesis, new data print.

**Fix applied.** Three subject-bound candidates were added, each verified zero-hit across the whole
117-line ledger and grounded in that day's research JSON: permit durability (Victoria queue +
Queensland 60-day hold), repatriation decomposition (Maestra one-third/two-thirds), and the offtake
gap (IEEFA 174PJ/208PJ vs the 200PJ reservation cap). Ledger was backed up, then the three delivered
titles appended; the three stale repeats were **left in place** — their suppression is correct
behaviour, it buys 10 days of protection against another verbatim return.

**Practice note.** This was recurrence #11 of Rule 45 (never loosen a gate to fill a slot). Two blog
ideas would have been the honest count; the third came from an angle in the corpus that no ledger
title had claimed, not from relaxing the freshness test.

## Rule 127 (1 Dec 2026) — a generator gap can cite sources that exist nowhere in the corpus

Defect: the engine's third blog gap asserted "ZDNET's analysis … 37signals replaced $3.5M/yr of cloud
with ~$500K of hardware, Geico's bills rose 2.5x, 2,100-organisation benchmark data shows ~10% of
provisioned CPU" — every one of those terms returned **zero** against today's `research_*.json` and
the day's `mempalace-inputs/*.md`. The Maestra numbers were real; the supporting cast was not.

Rule: before shipping a gap, grep the corpus for each proper noun and figure it names. A gap is a
claim like any other (Rule 34/58/112) and must be restated onto the day's own sentences, not onto
the candidate's keyword match.

## Rule 128 (2 Dec 2026) — a gap carrying a PROCESS STAGE expires on its own schedule, and a bill NUMBER is not a subject

**Defect.** The single blog idea on 2 Dec was titled "The Trust Tax Is the Price of the CGT Package"
and its gap framed the week as a vote still to be won: *"the vote that decides whether the package
moves: the Treasury Laws Amendment (Tax Reform No. 4) Bill 2026 — a three-in-one package covering CGT,
the R&D Tax Incentive and expanded venture-capital incentives — passed the House and needs Senate
crossbench support, while a Labor-chaired Senate Economics Legislation Committee backed a 30% minimum
tax on discretionary trusts from 1 July 2028, which the Greens support subject to a public
beneficial-ownership register"*. Two independent faults:

1. **The stage had completed.** The 30% trust tax was *law*: Treasury Laws Amendment (Tax Reform
   **No. 3**) 2026 and the Income Tax Rates Amendment (Minimum Tax on Discretionary Trusts) Bill 2026
   passed the Senate on **26 November** (Accountants Daily 26 Nov, confirmed 30 Nov), with testamentary-trust
   amendments and no will-redraft requirement, awaiting royal assent. The gap described a decisive vote
   five days after it had been held.
2. **The instrument was conflated.** No. 3 (trust tax) and No. 4 (CGT discount / R&D / VC incentives)
   are different bills at different stages: No. 4 cleared the House 21 Nov and was referred to a Senate
   *inquiry* (InnovationAus 26 Nov, Startup Daily 27 Nov) with submissions to 8 Jan — it did **not** sit
   in the Senate awaiting a crossbench vote.

**Why the grounding gate missed it.** The gap was grounded — on `podcast-filter1-general-2026-10-04`,
`-11-01` and `-11-13`, i.e. transcripts 19–59 days old. Keyword grounding verifies *that a term exists
in the corpus*, never *that its status is still current*. A gap can be perfectly grounded and stale at
the same time — this is Rule 123's stage rule reached through a different door.

**Rule.** Every gap that names a bill, inquiry, consultation or deadline gets a dated status check
before delivery, not a keyword check: one Google News RSS query per instrument name + `when:30d`, sorted
by `<pubDate>`, looking specifically for *passes / clears / referred / commences / closes*. If an event
after the gap's authoring date changes the stage, the gap is rewritten onto the current stage or dropped.
And resolve bill numbers against the legislation itself — two related reform packages passed the House
the same fortnight under different numbers (No. 3 vs No. 4) and a gap that names the wrong one is wrong
in its most checkable particular.

**Reported from the cron run, not fixed in code.** This is a gap-content defect, not a gate defect: no
emitted hook, angle or CTA was broken, so no regression harness applies. The queue-level fix remains
"read the generator's gap, then verify its dated claims by hand" — the curated set is the delivery gate.

## Rule 129 (3 Dec 2026) — two of three gaps were grounded on a stale keyword and named sources absent from the corpus

**Defect.** An agent-security day (6 findings, 4 high) emitted three blog ideas; only one was usable.

| Emitted title | Verdict |
|---|---|
| Prove the Mark: The 2 December Watermarking Deadline… | peg had expired the day before, and repeats the 30 Nov idea "EU AI Act: 2 December 2026 is a double deadline" (Rules 120, 123) |
| The User-Agent String Is Not a Control: Defending an AML Firm at Machine Speed | gap named `Storm-3358`, `WISP`, `vshel`, `AdaptixC2`, ConnectWise 21 Oct, exposed-secrets 5 Nov — **every one ZERO** against today's `research_*.json` and the day's mempalace inputs |
| The First Autonomous Hack of a Government Website: What the ASD Threat Report Changes… | gap named the ASD 27 Oct report, `20 per cent`, `Abigail Bradshaw`, "first autonomous hack of a government website" — **all ZERO** in the corpus |

Rule 127 recurrence, one layer worse: those two gaps were not merely unverified, they were written
against a different day's news (the ARTEX/agent-security thread of 5–6 Nov and an October ASD report)
and shipped into a day whose real corpus was SOCRadar carding, Ghana, the RBA speech, ARTEX/GHSA and
MCP OAuth. Each gap had ONE keyword match in the corpus — enough to pass a presence test, nowhere near
enough to be about the day.

**Rule.** Presence != provenance. For every gap, list its proper nouns and figures and grep each one;
a gap keeps only the entities that appear in *today's* corpus, and the rest of the sentence is rewritten
onto today's findings. A gap whose supporting cast is all-zero is a **new candidate**, not a repairable
one — drop it. And apply the peg test separately from the grounding test: a dated instrument can be
grounded (the 30 Nov Article 50 research) while its peg has already fallen due.

## Rule 130 (3 Dec 2026) — completing a noun phrase past the limit should trim back, not ship the dangling modifier

**Defect.** Hook 5 shipped as `MCP OAuth: open client registration became one-click account takeover at
three of the largest online` — the noun phrase `largest online services` lost its head noun. Cause:
`_complete_tail`'s single-content-word completion WOULD have added `services`, and refused because the
result exceeded the length limit, so the unterminated slice survived. Every existing guard asks "is this
text broken" — a dangling adjective followed by nothing is grammatically invisible to them.

**Rule.** When the completion is available but would exceed the limit, do not keep the truncated slice:
trim BACK to the last clause boundary (here `…became one-click account takeover`) or re-cut at a
shorter title. A hook must never end on an adjective or determiner that is waiting for a noun. Same
class as Rule 85 (a slice one token short of a noun phrase) with the opposite remedy — there the token
was appended, here the phrase is abandoned.

**Practical:** the two defects above were caught by the curation read, not by a gate, and the delivered
slate replaced all three blog ideas with subject-bound candidates grounded in the day's own findings
(MCP OAuth consent binding, agent credential retention/ARTEX, RBA correlated-behaviour scenario test).
Never loosen a gate to fill a slot; five LinkedIn ideas from six findings is the honest count.

## Rule 131 (4 Dec 2026) — ledger suppression is an AGE window, so a single-pillar day reprints both slots

**Defect.** The 4 Dec run (Startup & VC, all six findings Startup & ESOP) emitted two blog ideas, and
**both were age-lapsed reprints of existing titles**: `startup-cgt-carveout-draft` (first proposed
19 Oct, 46 days) and `pre-ipo-access-distribution` (29 Oct, 36 days). The ledger's 10-day window had
simply lapsed on both, and the day's own pillar held no fresh grounded candidate. Nothing in the
matcher failed — `_fresh`, `_repeat` and the twin collapse all behaved as written.

Two compounding faults inside the older title:

1. **An aged peg.** The CGT gap still asserted *"as at 1 November, sits before the House and has NOT
   been assented"* while the day's actual finding was a **further exposure draft** with consultation to
   8 January 2027 (Rule 120 recurrence — the peg ages independently of the title).
2. **A context keyword.** `pre-ipo-access-distribution` fired on bare `pre-ipo`, lifted from the CGT
   finding's *"clients holding pre-IPO equity"*, while every one of its own anchors (`nonpublic`,
   `wholesale investors`, `form s-1`, `ticker ant`) was **ZERO** across the corpus (Rule 49/132).

**Rule.** On a single-pillar day, check the AGE of every candidate the matcher can reach before
accepting the slate: `grep -i '<subject>' .blog_title_history.jsonl` and compare the first date.
A title returning at 30–60 days is a reprint that happens to be legal, exactly as Rule 126 found on
1 Dec. Its gap must then be re-verified against today's corpus AND re-led onto today's sentences.

**Fix applied.** Three subject-bound candidates added, each verified by printing the firing sentence
and replaying **0 hits on the seven prior retained research days (27 Nov – 3 Dec)**:

| Candidate | Hits today | Gap anchored on |
|---|---|---|
| `listing-venue-split` | 7 | Zip's Nasdaq demerger / CDIs, Pay.com.au's shelved IPO, Blackbird's 40%-offshore tilt |
| `founder-funded-median` | 6 | Startup Muster 2026 (76% founder cash, 300-hour raise, 9.9-month runway) |
| `ibcc-transitional-window` | 4 | the exposure draft's Excluded Election Trust year, carried-interest phase-in, 11 Sep 2026 cut-off, 8 Jan 2027 close |

The CGT gap was also rewritten onto the exposure draft and its `before the house` keyword replaced
with `11 september 2026`.

**Practice note.** `ibcc-transitional-window` was added because the day's **critical** finding had only
a 46-day-old title to carry it and Rule 39 correctly dropped that repeat — leaving the most
portfolio-relevant signal with no idea. A fresh title for a NEW STAGE of the same instrument is the
fix; lowering the repeat gate is not.

## Rule 132 (4 Dec 2026) — a bare `pre-ipo` is context vocabulary on any equity day

Rule 49 recurrence #6. The candidate's subject is the **access route** (wholesale platform, IPO
allocation, secondary), not the fact that pre-IPO equity exists in a sentence. Bound to
`nonpublic`, `wholesale investors`, `form s-1`, `able to apply`, `ticker ant`, `ipo allocation`,
`pre-ipo allocation`; replay today 1 → 0 while its genuine prior grounding survives. General form:
if the count of hits is 1 and the matched term can appear in a sentence about something else,
the candidate is ungrounded regardless of the count.

## Rule 133 (4 Dec 2026) — the twin map was single-valued, so a third member silently rewrote a pair

**Defect.** Registering `ibcc-transitional-window` ↔ `startup-cgt-carveout-draft` both ways added a
**second** `"startup-cgt-carveout-draft"` key to the `_SUBJECT_TWINS` dict literal. Python literals
keep the LAST value, so the older `startup-cgt-carveout-draft` → `trust-tax-cgt-bargaining` pair
silently replaced the new one: the newer key still suppressed on the older title, the older key did
not suppress on the newer, and the pair was **half-registered** — the exact Rule 47/81 failure, this
time created by the fix rather than by omission.

**Rule.** A mapping key that is written twice in a literal is a silent override, not a merge. Where a
gap family has three or more members, let the map value be a LIST and consult every member through one
helper (`_twins_of(key)`), used by the history-repeat test, the intra-slate collapse, the padding gate
and the fallback gate. Verify after editing: `grep -c '<key>'` must be 1, and the emitted slate must
never contain two members of one family.

**Ledger hygiene on re-run.** Four generator runs in one session wrote four rows per delivered title.
Dedupe by title keeping the EARLIEST date (Rule 57 practice), then confirm the delivered titles appear
exactly once — `123` unique rows after dedupe on 4 Dec.

