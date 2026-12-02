# Training / drills / education rows (verified 1 Dec 2026)

Read before scoring any row whose product is **training, drills, simulation, certification or
awareness content** — especially "adversarial AML drills", "conversation practice", "role-play
simulation" (#813498 is the standing shortlist row of this shape; ranked 2 until 1 Dec 2026).

## The regulator already gives the content away

**AUSTRAC publishes *The Smart Agent's Guide to AML/CTF*** (REI Education package) free to exactly our
buyer, and its `smart-real-estate-agents-guide-amlctf` page (200) carries, in the page body:

- 3 modules; **Module 3 "AML/CTF in practice"** = *"client conversation role plays"*, *"conversation
  practice"*, managing objections and avoiding tipping off;
- **"interactive activities and role plays"** plus participant exercises and worksheets;
- self-paced videos covering *"the same content, learning outcomes, practical activities and
  real-world scenarios as the workshop-based training"*.

So for an AU real-estate buyer, **scenario/role-play content is table stakes at zero price.** Any row
whose differentiation is "better scenarios" scores as table stakes.

## Demand is statutory — and the obligation sits on the ENTITY

AUSTRAC's `amlctf-training` guidance (200): training is required initially and ongoing; AUSTRAC's own
e-learning *"can't be relied on solely"* because training must be tailored to the person's functions
and risks; entities are expected to *"periodically assess"* and *"continuously monitor"* effectiveness.

That is the **only residual hook**: not content, but **evidence that training happened and worked** —
completion records, assessment results, refresher dates, tied into the audit trail. Score the evidence
layer, never the content layer.

## Who else sells it

**Alpha AML Training** (Sydney, `alphaamltraining.com/au/tranche-2/real-estate`, 200 after a 301 from
the non-trailing-slash URL): AU real-estate AML/CTF courses, role-based modules, seat-based annual
subscription, demo-gated pricing — **no published price**. A paid AU vendor in the exact segment:
this is *category populated*, not observed paid demand.

## Our own surface — prove the route, then admit the gap

- `amlhive.com.au/llms.txt` lists **"Staff training and certification"** as a core capability.
- Production **v0.50.224**: `GET /api/v1/training/modules` → **401** `{"detail":"Not authenticated"}`
  while `/api/v1/training`, `/api/v1/courses` and a control route → **404**. The collection route is
  **registered in the deployed build**.
- **Gap to state explicitly:** route registration is not content depth. Nobody has read the shipped
  module without credentials, so "we already ship scenario exercises" is unproven. Say so.

## The shipped content IS readable without credentials — read `backend/seeds/` (2 Dec 2026)

When the row's question is *"what does our own module actually contain"*, the answer is in the repo,
not behind the 401: **`amlhive1/backend/seeds/training_modules.json`** (main @ 30 Nov 2026) defines
**6 modules × 12 sections = 72 sections**, including **11 `Real Estate Scenario:` worked cases**
(1 in Module 1, 2 in each of Modules 2–6; 849–3,061 chars each, mean ≈1,400, with an operational response) and **60 quiz questions, 10 per module,
80% pass threshold** — scenario-shaped stems (`"A buyer changes purchasing entity twice … What is the
first action?"`). The evidence chain the hook needs also ships: per-enrolment `completed_at`,
`renewal_due_date`, certificate, RAG status (amber within 30 days / red overdue) and a CSV export with
one row per staff member per module (`training.py` T33). Label this **repo evidence at main HEAD**, not
a live-database read — and say the seed/live gap out loud.

## `llms.txt` is a capability list, not a content spec

`llms.txt` (13,392 B) and `llms-full.txt` (16,114 B) publish the product map and **no module count, no
scenario detail** — do not try to answer a content-depth question from them. They *are* the right
place to test a **publication** artefact (e.g. #1035601's ownership line): grep both for
`ownership|beneficial|ubo|shareholder|graph` and quote the token count.

## A published price can live at a different path than the course pages (correction, 2 Dec 2026)

1 Dec recorded Alpha AML as "demo-gated pricing — no published price". The **course** pages are
demo-gated; **`alphaamltraining.com/au/pricing/` (200, `lang="en-AU"`) publishes
A$8.25 per seat per month, billed annually** (~A$99/seat/yr), Standard plan = full course library +
12-month access + automated reminders + admin dashboard + **training register** + certificates;
Enterprise = volume discounts, assign by department/role/duties. GST treatment is not stated.
Rule: before writing "no published price", try `/pricing/`, `/plans/` and `/pricing` — and keep the
regional variant straight (`/pricing` without `/au/` redirected to the homepage, `lang="en-NZ"`).

## Scoring shape that resulted

#813498: differentiation **6 → 3** (77 → 74) on the two facts above — free regulator package + a paid
AU vendor — with every other component unchanged. Rank 2 survived by **one point** over #1326531 (73),
which is a coin-flip, not a ranking: when a re-score lands inside ~1 point of the next row, say so.

**Folded out 2 Dec 2026** on the pre-registered rule below: content ✔ (11 worked scenarios), graded
assessment ✔ (60 items, 80% pass), effectiveness evidence ✔ (completion/renewal/certificate/export),
low-price competitor ✔ (A$8.25/seat/mo) — the only residue is **multi-turn conversation practice**,
which the regulator gives away free. Disposition `fold_into_existing`, entry moved to `history[]` with
`prior_rank`/`removed_reason`, remaining entries **renumbered**, and the register bucket moved
**live 14 → 13 / fold 32 → 33** (recompute the funnel from disk afterwards).

Pre-registered next action kept cheap and credential-free: read `llms-full.txt` for the shipped
module's actual contents plus Alpha AML's published seat price; if the module already carries ≥3
scenario exercises, **fold the row into the existing training module and remove it from the
shortlist** rather than seating a second training build.

## The CREDENTIAL / CPD register is a sibling family — and it is priced (verified 3 Dec 2026)

Any row shaped like "agent credential watch / licence-expiry register / CPD tracker" (#1496359,
retired 3 Dec) is a **different product from training content** and screens on three facts:

1. **The obligation sits on our buyer.** NSW Fair Trading CPD page (updated 20 Nov 2026): CPD year
   **1 Jul – 30 Jun**; class 1/2 licence + certificate-of-registration holders each year; penalty to
   **$11,000** or suspension. **Supervision Guidelines s 2.4.2** (Property and Stock Agents Act 2002)
   requires the agency's procedures to include an **annual training plan** aligned to the CPD year and
   *"a procedure for monitoring and recording in the training plan the licensed agents and certificate
   holders who have completed their CPD, including by obtaining and reviewing records"*, plus logbook
   tracking for assistant/class 2 agents.
2. **The register is served and priced in AU** (pricing pages read, all 200): **TRACit** A$88/agent/yr
   standard, $120 IC, $150 multi-region incl GST; **accre** TAS A$195/agent/yr (Board-approved units),
   VIC office A$79/agent/yr with A$395 office minimum; **REA Hub** A$99 / A$249 / A$369 per month per
   agency (5/40/80 people, never per seat) bundling licence+CPD alerts at 90/60/30/7 days, audit-pack
   export, policy library and trust accounting; **Sentrient** quote-based with an AML/CTF course.
   Quote **fetched** prices — a search snippet gave REA Hub $99/189/349 against the page's $99/249/369.
3. **We cannot claim CPD.** `openspec/changes/35a-training-certificate-enrichment` is `implemented`
   and deliberately keeps the seal at *"AML/CTF TRAINING · VERIFIED"* — *"deliberately NOT 'Accredited'
   or 'CPD', which would imply an external accreditation AMLHive does not hold (a misrepresentation
   risk on a compliance document)"*. NSW's conditions of approval agree: *"All CPD training in the
   property sector can only be delivered by an approved provider."* Class 1 holders must also complete
   AUSTRAC's *Smart real estate agent's guide to AML/CTF* (all 3 modules) and retain the evidence.

**Result:** reject as `reject_competitor_core` (or fold) and keep one sales line — *we hold the AML/CTF
training evidence; your CPD platform holds the register; our certificate is training evidence, not CPD
credit*. Never propose a CPD/credential register build for agencies we already serve. Gap to state:
NSW is the only CPD regime verified; competitors' capability claims are their own pages, no trial run.
