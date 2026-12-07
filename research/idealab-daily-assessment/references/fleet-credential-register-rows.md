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

## The obligation test PASSED on day 1 — and the artefact is the guidance PDF (8 Dec 2026)

The fact sheet only states the condition; the **self-assessment/guidance PDF** is the document that
names the record categories *and* the delivery constraints. Both fetched 200, quoted from body:

1. **Commissioner fact sheet** `pointtopoint.nsw.gov.au/learning-centre/fact-sheets/becoming-an-authorised-service-provider-0`:
   condition of authorisation for **both** TSPs and BSPs — *"keeping records required under point to
   point transport law or NSW taxation law, in a form that may be accessed from or made available in
   NSW"*; Sydney TSPs *"must upload, and keep current, the registration numbers of each vehicle in
   their fleet on the Commission's Driver Vehicle Dashboard"*.
2. **`Self-Assessment_Guide_FA2_AA_0.pdf`** (30 pp, text layer, 2024): §1.2.2 *Keeping records* lists
   *vehicle registration · vehicle maintenance · vehicle safety check inspections · vehicle insurance
   (third-party property) · drivers · affiliated providers · passenger service transactions*, kept
   *"in a form: that is approved by the Commissioner · so that they can be accessed from within NSW"*;
   §1.4.1 *"Keep specified information about drivers and vehicles and provide to the Commissioner if
   necessary"* names *"the name and driver licence number of each driver who provides passenger
   services for me"* and *"the registration number of each vehicle"*. The duty is on the **provider**.

**Why this is the right artefact to hunt:** a generic obligation page proves the pain; this class of
guidance proves (a) the provider (not the driver) carries the record duty, (b) the fields match the
row's object, and (c) three build constraints — **approved form**, **accessible from within NSW**,
**produce on request**. Those three are the delivery leg; quote them into the row's dependencies
before estimating effort. Score the pass exactly as pre-registered (`au_demand_evidence` +1) and
leave `differentiation` alone: a universal duty is table stakes even when mandatory.

**Fetch pitfalls (cost 3 calls, 8 Dec):** `legislation.nsw.gov.au` returns **403** to curl, and both
`/view/whole/html/...` and fragment URLs (`#pt.3-div.4`) come back **paginated/partial** through the
extractor — the authorisation-records Division was simply absent, and one fragment request returned
a cached *older* version date. Quote the regulator's fact sheet + guidance PDF and **do not assert
clause numbers** you did not read. As-made amendment PDFs (`/view/pdf/asmade/sl-…`) sit behind a
Cloudflare JS challenge — record the amendment as a dated watch item instead.

**Follow-up test that replaces the closed one:** does the Commissioner publish an *approved form or
format* for the records (template, schema, portal/DVD field list)? Pass ⇒ the generated register must
emit it (build spec known); fail ⇒ build to our own export and the only constraint is producing a
legible copy on request. That is the delivery-leg question, not another demand argument.

**Programme-page defects change between runs — re-quote, never carry.** ai.gov.au's stale
*"Applications are open now and close on 24 September 2026"* block (quoted live on 7 Dec) was gone on
8 Dec with the key-dates list unchanged. Report the page change as a fact about the page, not as an
opening (or closing) of the programme.
