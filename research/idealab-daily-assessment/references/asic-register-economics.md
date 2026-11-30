# ASIC register economics (verified 27–30 Nov 2026)

Read this before scoring or scoping ANY ownership/UBO/company-register product row
(#1035601, C425, `05j-multi-layer-ubo-tracing`). Companion to the ASIC bullets in SKILL.md §4.

## What the register actually holds

- Paid **Current Company Extract** (sample PDF, Feb 2026, 3pp, text layer read): share structure
  (class, issued, paid/unpaid) **and** a Members table with name, address, number held and
  **`Beneficially Held` Yes/No**, plus Ultimate Holding Company. Officeholder addresses withheld.
- **Top 20 members per share class** is the recorded limit for a proprietary company — it is a
  *top-20 register*, not the member register.
- `Beneficially Held: No` means the register itself shows the holder is not the beneficial owner.
  So a declared-vs-register cross-check returns **match / mismatch / register-is-non-beneficial**,
  never clean verification. Say that; do not sell it as "verified ownership".

## Prices — quote a band, and check WHICH page

- ASIC Connect paid-products help: **$9** current / **$18** current+historical / **$36** roles &
  relationships; document copies $18/$36. Another ASIC page says $20/$50 for document copies.
- `asic.gov.au/.../all-fees/search-fees` **still rendered unresolved tokens** on 29 and 30 Nov 2026
  (`{EO}`, `{N02_ETM}`, `{EP}`, `{MAIL_FEE}`) — the official table publishes **no amounts at all**.
  A search-engine **index snippet** of that same URL shows "$10, $13"; that is index-only, not page
  content. Quote it as index-only or not at all.
- Defensible band: **$9–10 current / $18–21 current+historical / $36**.

## Broker-fed pricing — the number that decides the build (30 Nov 2026)

**StructureGram** (`structuregram.com.au/integrations/asic-direct`, 200) publishes per-extract
prices in its FAQ: **A$27.50 current / A$38.50 current+historical, AUD incl GST, pay per extract**,
via a *certified ASIC information broker*, no separate ASIC account.

- That is a **product-tier resale price**, not wholesale — an **upper bound** on broker-fed unit
  cost, and it is **~3× ASIC retail**, i.e. on the wrong side of any "bulk beats retail" assumption.
- It is the only published broker-fed price found. There is **no published sub-retail broker rate**,
  and broker APIs are quote-only (Acceleon: "available to approved businesses … talk to our team").

**Arithmetic to run every time** (chain = 1 + 4 + 16 = 21 extracts for 3 layers):

| Unit price | Per verification | 30 chains/month |
|---|---|---|
| $9 (ASIC retail) | **A$189** | A$5,670 |
| $27.50 (published broker-fed) | **A$577.50** | A$17,325 |

Against Propter **$49/check** and AML Assured **$759/mo** top tier, neither column clears. A $49
per-check product cannot carry 21 extracts. So the only viable scopes are **top-layer-only**,
**broker-bulk**, or **manual EDD-gated** — and the bulk leg has no published support.

## Machine access: a closed DSP gate is NOT a closed channel

- ASIC companies register APIs (EDGE) are free but need **digital-service-provider approval**, and
  *"we are not accepting new DSP applications at this time … reopen in 2027"*.
- **Acceleon** (`acceleon.com.au/resources/developers`, 200) — an approved ASIC information broker —
  publishes an **ASIC Web API**: OAuth, `GET /companies?q=`, purchase endpoint, ISO 27001.
  **Machine-readable ASIC access is available today through brokers.** The DSP closure blocks only
  the *direct* EDGE route.

**Rule:** before declaring a data channel blocked, check whether an approved intermediary already
resells it with an API. Then the constraint is **unit price**, not access — price it.

## The graph layer is a priced AU product

StructureGram also ships **extract → entity/relationship structure diagram**, merges duplicates
across several extracts, and **"interpose[s] trusts for non-bench ownership"** — i.e. the
multi-layer ownership graph with nominee/trust interposition, at that per-extract price.

Consequence for differentiation: **a competitor shipping the layer is a floor, not a raise.** Record
it as `differentiation_status: measured`, hold the score, and never argue "unoccupied" later.

## The four-broker price check — COMPLETED 1 Dec 2026 (closed 6 days early)

All four brokers read in one pass. Result splits into two halves — never collapse them into
"nothing beats $20":

| Broker | Published unit price | What the page says |
|---|---|---|
| Acceleon (approved, ISO 27001) | **none** | `/pricing` = "contact us … tailor the right model" |
| InfoTrack (approved) | **none** (demo/quote) | every extract bundles a CreditorWatch credit report **and a REVEAL relationship workspace** "at no additional charge" |
| Creditworks (official) | **none** | "fee is subject to account type … negotiated pricing arrangements" |
| Information Brokers (`ib.com.au`) | **retail** | business-name extract "starting from **$26.00**", personal name $40, banned/disqualified $32, credit report $159 |

1. **No broker publishes a wholesale rate at any volume.** Per-check product cannot be costed from
   published data; the 21-extract table above still fails.
2. **But one broker publishes the commercial MODEL:** Acceleon's developers page — *"No fees for
   searching under fair use, monthly billing rather than per extract, and an optional PDF with every
   extract"*, with *"access rights and download limits"* carried from the web app and access gated on
   *"approved businesses … talk to our team to provision credentials"*.

**Rule: distinguish "no published PRICE" from "no published MODEL".** A `/pricing` stub that says
"contact us" can sit beside a developer/API page that publishes the billing structure. When it does,
the binding constraint moves from **unit price** to **fair-use ceiling at our volume** — and that is
answerable only inside an approved account, i.e. an **outreach** action, which the daily run may not
take. Record it as a commercial decision for Haris, not as a calendar.

## The graph layer is bundled at TWO brokers, not one

InfoTrack's **REVEAL** workspace (bundled free with every extract) maps relationships between people,
companies and assets, shows **shareholder percentages**, and exports. With StructureGram that is
**two** approved AU brokers shipping extract → ownership graph at **$26–27.50**.

Consequence: the graph layer is a **floor, never a moat**. Hold differentiation where it stands and
state that it cannot be raised later on "unoccupied" grounds — and treat a second bundling vendor as
evidence that a differentiating artefact is being commoditised, not created.

## When a pre-registered test needs a quote you are not allowed to send

Outreach is prohibited in the daily run, so a "get a broker quote by <date>" test can stall for days
(see the TTSS/MPTP expiry). **Substitute: read the published price pages of broker-fed PRODUCTS.** A
product-tier resale price 3× retail answers the threshold question without a quote — early, cheap, and
it lets you apply the pre-registered consequence on day 1 instead of day 7. The quote then only
confirms; say so, and keep the wholesale number as an explicit evidence gap.
