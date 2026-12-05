# Segment-position screens (multi-office, group, franchise rows)

Use when an IdeaLab row's adaptation is "serve a bigger/segmented buyer" — multi-office, branch network, group, franchise, enterprise tier. The question is not "does the idea work" but "is the *position* already occupied, and at what price".

## Order of work (cheapest first, 3 pages)

1. **Our own public index first.** `https://amlhive.com.au/llms.txt` — grep the segment tokens plus `attest` and `branch`. We may be the one publishing the position, in which case it is not a differentiator at all.
2. **Each AU incumbent's pricing page.** Tier *names* encode buyer positions better than any features page: a named tier is a priced position, not a claim.
3. **Features/FAQ** only to resolve one specific sub-question (e.g. who is liable at office level).

## Measured 6 Dec 2026 (all read via extractor; `amlassured.com` bare `curl` returns 308 → `www`)

| Vendor | Segment position | Mechanism published | Price |
|---|---|---|---|
| AML Assured | `Business — "Multi-office operations"`; `Enterprise — "Large networks & franchises"` | **Principal Office Hub** (12 mo complimentary from Professional); `$9/seat` extras; FAQ: *"Head office may provide tools or policies, but reporting entities still have their own obligations … what your office has to do locally"* | **$759/mo +GST** (1–20 users); band $79 / $149 / $349 / $759 / contact |
| ManageAML | *"For large organisations, franchise groups, and businesses requiring white-labeled compliance portals"* | *"Multi-user access with defined Roles"* — users + roles, **no per-office object** (`branch` 0, `attest` 0) | $66.70/mo (band from 24 Nov) |
| AML Hive | *"Enterprise: Custom pricing; Unlimited users; best for multi-office agencies, groups, and franchises"* | none (`attest` 0, `branch` 0 in `llms.txt`) | **no published price** at the multi-office tier |

## Rules

- **A named tier at a named price is an occupied position.** Multi-office/groups/franchises is table stakes across all three AU vendors — score differentiation at the floor (5), never above.
- **The 26 Nov "unpublished by both" rule includes us.** Check our own `llms.txt` before writing "unpublished by both sides"; on 6 Dec we were the third publisher of the segment line, which turned a would-be differentiator into parity.
- **A rank override is not a score change**, and a re-rank caused by *another* row's fall is not a re-score: record `rank_shift_only` with `score_unchanged: true` in that row's `review_history`.
- **Pricing architecture is a competitor datum, not demand evidence.** The same 6 Dec fetch yielded two new facts vs the 24 Nov band: **Client-Pay Verification** (*"$0 cost to your agency. Your client covers the cost of their own KYC checks directly. Every plan."*) and per-check rates ($13.20 KYC / $30.00 KYB +GST at Essentials and above). Any per-check economics argument on our side has to answer that the unit cost has been pushed to the consumer. Logo walls, "2,000+ professionals" and Trustpilot scores are unaudited marketing claims — record them as "the category is populated", never as observed paid demand.
- **What would legitimately raise a per-office row:** a customer artefact asking for office-level evidence (group RFP, franchise compliance manual) or AUSTRAC/industry guidance imposing office-level records. Pre-register that as the re-entry trigger instead of re-running the feature screen.
