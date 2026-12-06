---
name: amlhive-content-writing
description: "Write AMLHive public copy within brand and CTA guardrails. Use when producing or reviewing any public AMLHive copy — blog articles, compliance guides, landing pages, newsletters, or social drafts for amlhive.com.au — never for Haris Habib's personal brand content."
---

# AMLHive Content Writing

## When to use
Any task producing or reviewing public AMLHive copy: blog articles, compliance guides, landing pages, newsletter, or social drafts for amlhive.com.au. Deliberately separate from `pluto-content-firewall`, which governs Haris Habib's personal brand (harishabih.au / LinkedIn). The two streams must never cross or reference each other.

## Non-negotiable guardrails (AGENTS.md + C146 + brand voice)
1. **Offer:** the permanent eligible-account offer is a **14-day free trial**. Never "two-week", "30-day", or any other duration.
2. **Tagline:** "Your Virtual Compliance Officer" — verbatim and capitalised when used. It never implies AMLHive is a statutory officer, legal adviser, compliance certifier, or outsourced managed-compliance provider. Always keep the responsibility boundary: the reporting entity retains its AML/CTF decisions, risk judgement, legal responsibility and AUSTRAC lodgements. Reports are never auto-submitted.
3. **Implementation services:** only the four C146 services — Go-Live & Adoption, Secure Data Migration & Configuration, Integration Discovery and Delivery, Enterprise Rollout. Use "Contact for pricing"; remote delivery "where suitable". Never promise a delivery date, SLA, compliance outcome, or legal advice.
4. **Structure:** exactly one CTA per piece (normally the 14-day free trial), plus a closing disclaimer: general information only, not legal advice; check AUSTRAC's current guidance and consult a professional adviser.
5. **Facts:** never claim AUSTRAC approval, guaranteed compliance, automatic lodgement, or unavailable features. No invented dates, stats, or regulatory detail — use only task-given facts, repo-sourced facts (live `content.ts` files), or primary sources. Re-verify regulatory facts before publication; they go stale.

## Source of truth — read before writing
Repo map and exact paths: `references/amlhive-content-guardrails.md`. Key files: `AGENTS.md` guardrails section, `docs/branding.md`, `docs/outreach/brand_voice.md`, `docs/pluto_agent_instructions.md` (controlled facts), and `frontend/app/Compliance/*/content.ts` (live published facts safe to reuse, e.g. `austrac-tranche-2-guide/content.ts`).

## Voice
Direct, practical, urgent-but-calm, credible — a knowledgeable no-nonsense compliance expert, not a regulator or lawyer. Australian English (organise, enrolment, lodgement, program). Spell out first use: Customer Due Diligence (CDD), Suspicious Matter Report (SMR — never "SAR"), Threshold Transaction Report (TTR — never "CTR"), and define "designated service" (AUSTRAC's term) the first time.

## AUSTRAC accuracy rules (non-negotiable)
Full statutory-wording table, fetch playbook and citation conventions: `references/austrac-source-verification.md`. Read it before the citation pass.
- SMR obligation (s.41): triggered only where a reporting entity provides / proposes to provide / has provided a **designated service to a customer** AND holds a **suspicion on reasonable grounds** — both limbs. Fraud on the agency's own office funds (invoice redirection, BEC) has no such nexus and is a fraud-response matter (bank, ReportCyber, police), not an SMR.
- SMR timing (s.41(2)): within 24 hours of a terrorism-financing suspicion; within 3 business days for other suspicions; the clock runs from when the suspicion is formed. Business-day counts vary with state public holidays — say so. Lodged by the reporting entity via AUSTRAC Online; never auto-submitted.
- CDD records generally kept at least 7 years from the end of the business relationship or completion of an occasional transaction.
- Tipping off (s.123): the **reformed offence, in force from 31 March 2025**, applies where a disclosure **"would or could reasonably be expected to prejudice an investigation"** of a Commonwealth, State or Territory offence. Use that wording; do not describe s.123 only as "a criminal offence, treat seriously".
- Source of funds ≠ source of wealth. SoF = origin of the particular funds in a transaction; SoW = origin of the person's entire wealth (how much, and how acquired). A large/higher-risk deposit can need both — keep them labelled separately.
- Sanctions match = legal obligation: prohibition on dealing with the asset, obligation to freeze, mandatory report to the Australian Sanctions Office and the AFP. Not a risk-based judgement.
- PEP: a **foreign** PEP match makes enhanced CDD **mandatory** (senior-management approval, SoF + SoW, enhanced monitoring). A **domestic or international-organisation** PEP is **risk-based**. Never merge them, and a PEP match is never an automatic refusal.
- Do NOT reference "Part A / Part B" of AML/CTF programs — that structure was abolished (repo issue-023).
- Enrolment: general rule within 28 days of starting a designated service; AUSTRAC's transition enrolment date was 29 July 2026. Check current AUSTRAC guidance for the reader's circumstances.
- **Deadline ≠ enforcement date.** 29 July 2026 was the enrolment deadline; **30 September 2026 is when AUSTRAC began issuing infringement notices** to businesses that had not enrolled ($21,840 corporate / $4,368 individual, accruing daily), following s.167 information notices in August. Never describe 30 September as a deadline. That the fines are live *now* is the honest urgency hook.
- **Never quote a percentage of unenrolled businesses.** AUSTRAC publishes enrolment **counts** and no denominator (40,630 enrolments as at 17 Sep 2026: real estate 18,350; accounting/professional 13,780; lawyers 6,580; conveyancers 1,600; jewellers 320). Any "X% non-compliant" or "59,000 of ~100,000" framing is unsupportable — size the market on the counts and their sector mix, and cite the table, not a derived percentage.
- **Don't sell generic CDD checks.** PEXA Clear prices CDD at $40 + GST per individual transaction and from $65 + GST per business with no subscription, embedded in the CRMs and practice tools these firms already use. Copy that positions AMLHive as another screening/verification layer competes on price it cannot win; position the assurance, program and evidence work instead.

## Structure (answer-first)
H1 + first-paragraph direct answer ("Yes, it applies to you if..."). Question-phrased H2s. Obligations as numbered lists. Practical steps. Consequences of non-compliance. One CTA + disclaimer. Articles typically 1200–1500 words.

## After writing — verify
Run the sweep commands in `references/amlhive-content-guardrails.md`: grep banned trial durations and banned words (expect nothing), em-dash count = 0, body word count via awk excluding YAML frontmatter. Apply a `humanizer` pass: no em dashes, no AI-isms (seamless/robust/end-to-end/leverage/AI-powered), varied sentence rhythm, minimal bold.

## Delegated drafts (subagents) — always re-sweep yourself
When content is drafted by delegated subagents (parallel `delegate_task`), the
subagent's "all compliance checks pass" self-report is NOT trustworthy — the
2026-08-08 batch (3 AMLHive drafts) came back with 63 em-dashes across two
files despite each subagent claiming a clean pass. After delegation lands:
1. Re-run the full sweep yourself (em-dashes, banned words, trial durations)
   over the actual files — do not trust the summary.
2. Fix mechanically (`text.replace("\u2014", ",")`) rather than re-delegating.
3. Verify word counts against the spec; subagents trim/expand to fit but check.
4. If you asked for `//VERIFY:` markers on medium-confidence intel, grep for
   them and resolve each before publication — they are the paper trail for the
   claims Pluto must check against primary sources.
To get markers reliably, put the exact marker text in the delegation goal
(e.g. 'mark any claim from medium-confidence intel with a //VERIFY: comment').

## Before recommending or publishing: check the LIVE site, not the local record
Each bundle's `meta.json` / `cms-upload-instructions.md` and the repo's own publication register
(`assets/blog-admin-cms-publishing-instructions.md` in `amlhive1`) record a **local preparation state,
not what is live**. Articles still marked `LOCAL_APPROVAL_REQUIRED` have repeatedly been found already
published. Never tell the user a post is unposted, and never start a Create-post flow, without checking
the site first:
- **Definitive published list:** `curl -s https://amlhive.com.au/sitemap.xml`, filtered to
  `compliance-blog/`. The blog index page and its API are paginated; the sitemap is not.
- **Per URL:** HTTP 200 whose page carries a real `<title>` = live → **Edit only, never Create** (the slug
  is immutable and the CMS rejects a duplicate). 404 on the expected URL = genuinely unpublished.
- **Topic selection:** build the "already covered" list from the live sitemap, not the register — an idea
  is only new if no published slug covers it. Weight the unenrolled-market segments (real estate vs
  accounting/professional services) when a flagship is being chosen.

## Publication gates (per article, before Create post)
- **Approval belongs to the user, by name, for that exact article.** The admin CMS has **no draft or
  preview state — Create post publishes immediately** and needs an authorised `AMLHIVE_ADMIN` session with
  MFA. "Post something this week" is not approval for a specific article; prepare the bundle and ask.
- Close every open item in `claim-register.md` / `sign-off.md` against a **primary source fetched
  directly** (the austrac.gov.au page itself), not search-synthesis, before handing off.
- A regulatory figure with no locatable source is **removed from the copy, not hedged into it**. Where a
  law-firm source states a range ("can be as short as 14 days"), quote it as a range and attribute it.
- Move `meta.json`'s `date` to the **actual publish date** when it differs from the bundle date, and
  update the bundle's handoff table, `sign-off.md` and the register in the same pass. Re-check every
  field against the folder's contents too: a stale line such as a hero marked "not yet generated"
  misdirects the publisher even when the file is sitting right there.
- The human sign-off gate stands unless the user explicitly overrides it in-session for that article —
  record the override and any condition attached to it in the register.
- Each article normally carries a guard test (`frontend/tests/unit/<slug>-blog.test.ts`). If the slug has
  none, say so rather than implying one passed.

## Publication flow — IndexNow ping
After a post is published, ping IndexNow (`https://api.indexnow.org/indexnow?url=<page>&key=<KEY>`).
Key handling and the IndexNow-vs-Bing-Webmaster-API distinction are in
`references/bing-indexnow-verification.md` (both `.env` keys are IndexNow keys;
the Webmaster API rejects them).
