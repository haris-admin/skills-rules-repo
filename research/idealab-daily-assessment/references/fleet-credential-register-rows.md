# Fleet credential / inspection-register rows

Row shape: "inspection & credential compliance desk" for a fleet (rego, CTP, safety inspection,
servicing, driver authorisations, expiry alerts, stored documents, evidence packs).
Canonical example: #1345801 Fleet Inspection Compliance Desk (screened 7 Dec 2026).

## Screen in this order (four fetches, no brief needed)

1. **Regulator obligation page** — establishes mechanism only. Taxi example: Service NSW
   `service.nsw.gov.au/transaction/renew-a-taxi-registration` (200, curl-able): *"All taxis need:
   a safety inspection once a year, regardless of the age of the vehicle; 12-month compulsory third
   party (CTP) insurance"*. An obligation is not a differentiator: every operator faces it.
2. **The TAXI-PLATFORM feature list** — the bundle the operator already buys. Wollopit
   (`wollopit.com.au/for/taxi-operators/`, 200) lists item 11: *"Fleet & compliance register —
   Rego, CTP, inspections, servicing and driver authorisations with expiry alerts and stored
   documents"* inside booking/dispatch/settlement/account-billing. When the exact object ships in
   the platform, differentiation floors (published by an incumbent) whatever our own gap is.
   Note also whether that vendor is a build-and-host competitor in our lane (Wollopit is: it
   builds and hosts dispatch + driver settlement + account billing for independent operators).
3. **General fleet vendors' PRICE pages** — the commodity band. Verified page bodies, 7 Dec 2026:
   AssetPass **A$7/asset/mo** (`assetpass.com.au`), Mekavo **A$5/vehicle/mo (21+), A$8 (≤20), free 3**
   (`mekavo.com/au/fleet`), Fleetcheck **A$50 / 100 / 150 per month by fleet band 0–30 / 31–80 /
   81–200** (`fleetcheck.net.au`). A 50-vehicle register therefore costs **A$100–350/mo**, with free
   tiers. Compute this before scoring: it decides build vs feature, not the adjectives.
   (`carman360.com.au` blocks curl — HTTP/2 PROTOCOL_ERROR, then empty reply — and the extractor
   times out; label it index-only and keep its price out of arithmetic.)
4. **Our own product page tokens** — `tapease.com.au/taxi`: `rego`/`registration`/`inspection`/`CTP`/
   `driver authority` = **0** each (7 Dec 2026), so no overlap and no leverage published.

## Outcome rule

A register priced at single-digit dollars per vehicle per month with free tiers cannot carry a
standalone subscription: it is a **zero-incremental-price retention feature** inside the platform
fee (same verdict shape as terminal rental, toll reconciliation and SETP reporting). Score it as
`au_demand_evidence` +1 at most (priced AU category — the *vendor's* WTP, never observed demand)
and `differentiation` −1 (table stakes); publish the pair as a **held** total, never as a move.
The residual worth keeping is the bundle we already hold (trips, fares, settlement sit next to the
deadlines) — a roadmap note, not a moat.

## What would actually move the row

A primary artefact binding *operators* (not drivers) to keep vehicle/driver records — an operator
accreditation condition, a network agreement, a regulator direction. Pre-register that as the
seven-day desk test; fail ⇒ hold. Customer evidence (a named fleet paying for a register, or a
fleet conversation) is the real gate and usually belongs to the owner, not the research run.
