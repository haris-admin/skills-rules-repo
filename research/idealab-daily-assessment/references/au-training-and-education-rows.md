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

## Scoring shape that resulted

#813498: differentiation **6 → 3** (77 → 74) on the two facts above — free regulator package + a paid
AU vendor — with every other component unchanged. Rank 2 survived by **one point** over #1326531 (73),
which is a coin-flip, not a ranking: when a re-score lands inside ~1 point of the next row, say so.

Pre-registered next action kept cheap and credential-free: read `llms-full.txt` for the shipped
module's actual contents plus Alpha AML's published seat price; if the module already carries ≥3
scenario exercises, **fold the row into the existing training module and remove it from the
shortlist** rather than seating a second training build.
