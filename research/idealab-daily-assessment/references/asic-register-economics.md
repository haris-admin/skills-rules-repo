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

## When a pre-registered test needs a quote you are not allowed to send

Outreach is prohibited in the daily run, so a "get a broker quote by <date>" test can stall for days
(see the TTSS/MPTP expiry). **Substitute: read the published price pages of broker-fed PRODUCTS.** A
product-tier resale price 3× retail answers the threshold question without a quote — early, cheap, and
it lets you apply the pre-registered consequence on day 1 instead of day 7. The quote then only
confirms; say so, and keep the wholesale number as an explicit evidence gap.
