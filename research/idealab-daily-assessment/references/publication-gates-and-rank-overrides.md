# Publication gates, rank overrides, and dating a marketing artefact

Lessons from closing the 4 Dec 2026 #1035601 publication gate. Read before scoring ANY row whose differentiation depends on "we publish / we don't publish" an artefact.

## 1. Point the gate at the whole public SURFACE, not at `llms.txt`

Three consecutive runs (2–4 Dec 2026) concluded "no ownership capability is published" from `amlhive.com.au/llms.txt` alone. On the gate's due date the capability turned out to be named on the **homepage feature card**: *"KYC & KYB Verification … Verify businesses via ASIC company registration, beneficial ownership mapping, and director screening. Starter+"*.

`llms.txt` is a **machine-readable capability index**, not the public surface. Enumerate these before recording "absent" (about 4 cheap fetches):

1. `/llms.txt` and `/llms-full.txt`
2. **homepage feature cards** (curl the HTML and regex the capability nouns — the cards are server-rendered; 0 hits on `llms.txt` proves nothing about them)
3. `/sitemap.xml` — count `<loc>` and grep for product-page slugs dedicated to the capability
4. `/version` — a deploy-version reading, not a publication reading

Record the byte size per URL and quote which surface carried the claim. "Absent from the capability index" and "absent from the product's public surfaces" are different claims.

## 2. A gate can be answered literally and fail substantively

- The gate worded the bar as "one public artefact **naming** the ownership capability", and a KYB card saying *beneficial ownership mapping* satisfies that adjective. Reporting "absent" would have been false.
- It still did **not** earn the differentiation rise, because the 7 branch required publishing **the distinction** (source-linked multi-layer graph, freshness/version metadata), while the incumbent publishes more: ManageAML = UBO org-trees + 25%+ detection + circular-ownership alerts; StructureGram/InfoTrack bundle the graph at A$26–27.50/extract. Category published by us, distinction published by them = **parity-or-below**.
- So: hold differentiation, take the **failure branch**, and state explicitly that the literal word of the rule ("absent") is untrue while the substantive branch (differentiation 7) is unmet. Never quietly extend the gate to a second date — that is the same failure as extending any expired calendar.

Wording that works: *"The artefact is not absent; it is published at category level. The 7 branch required the distinction, so the failure branch governs."*

## 3. A rank override is not a score change

When a pre-registered rule says "the row leaves the top three" but the score legitimately holds, do **not** lower a component to make the ranking arithmetically tidy. Instead:

- keep `score` and `score_contributions` untouched, assert `sum(contributions) == score` from disk;
- renumber ranks, and record on the row `rank_override: "rank 1 -> 4 by pre-registered <date> gate"` plus a `defer_*` disposition (e.g. `defer_parity`);
- write in the report that **rank is a decision, not a measurement**, and name what the new rank 1 now implies (here: the increment is unbuilt — prod route 404 — and demand unvalidated, so the top slot became a *build decision*).

Re-entry must be an **evidence trigger** (a published source-linked/versioned artefact), never a third calendar: a watch row whose only action never starts is a closed row with a date attached.

## 4. Dating a marketing-surface artefact: say "found", not "published today"

- `/version` unchanged (0.50.224 since 27 Nov) proves no **API** release; the homepage is a separately-deployed marketing surface, so it proves nothing about when copy changed.
- Wayback: `http://archive.org/wayback/available?url=<host>&timestamp=YYYYMMDD` and `http://web.archive.org/cdx/search/cdx?url=<host>&from=…&to=…&output=json` both returned empty for `amlhive.com.au` over Oct–Dec 2026 — no independent dating exists.
- Honest phrasing: *"a found artefact, undateable; it predates the gate by at least the period we were reading `llms.txt` instead."* Never imply the vendor published it this week.

## 5. A capability-index vs homepage disagreement is a CONTENT defect, not a build

When the homepage names a capability that `llms.txt` omits, the finding is a marketing-surface consistency issue and belongs to Haris as one artefact decision. Do not convert it into a roadmap item, and do not raise differentiation on the back of a copy edit that has not happened.
