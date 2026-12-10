---
name: pluto-chamber-drift-audit
description: Audit ChromaDB chamber coverage against the Pluto Cross-Chamber Synthesis Engine config; detect phantom collections, fallback-bucket blind spots, misfiled chambers, and report bugs. Use after any synthesis run, or when chamber doc counts look wrong.
---

# Pluto Chamber Drift Audit

## When to use
- After `pluto_cross_chamber_synthesizer.py` runs (cron `ddceef1f9e5b`, 5:10 AM AEST).
- When a synthesis report shows `ERROR: Collection [x] does not exist`.
- When chamber doc counts look implausible.

## Ground truth database
```
/mnt/c/Users/habib/.mempalace/palace    # ChromaDB PersistentClient
```

## Procedure (3 commands)

**1. Real collections vs config — the core check**
```bash
/home/habib/.hermes/venv/bin/python3 -c "
import chromadb
c = chromadb.PersistentClient(path='/mnt/c/Users/habib/.mempalace/palace')
for n in sorted(x.name for x in c.list_collections()):
    try: print(n, c.get_collection(n).count())
    except Exception as e: print(n, 'CORRUPT:', str(e)[:120])
"
```
Compare against `CHAMBER_DOMAINS` in `/home/habib/.hermes/scripts/pluto_cross_chamber_synthesizer.py` (lines ~35-52).

**2. Is drift a regression?** Compare `chambers_with_data` across prior runs:
```bash
for f in /home/habib/.hermes/research_outputs/synthesis_*.json; do
  /home/habib/.hermes/venv/bin/python3 -c "
import json;d=json.load(open('$f'));cb=d['chamber_breakdown']
print('$f'.split('/')[-1], len([k for k,v in cb.items() if v.get('documents')]), 'of', len(cb))
"; done
```

**3. Misfiling spot-check** — dump titles per chamber and eyeball topical coherence:
```bash
/home/habib/.hermes/venv/bin/python3 -c "
import chromadb
c=chromadb.PersistentClient(path='/mnt/c/Users/habib/.mempalace/palace')
r=c.get_collection('CHAMBER').get(include=['metadatas','documents'])
for m in r['metadatas'][:30]: print('-', str(m.get('title',''))[:70])
"
```

## Known findings (as of 2026-10-31) — do NOT re-derive
1. **6 phantom chambers** declared in config but never created; zero-data since at least 04 Sep (not a regression):
   `data-sovereignty`, `sovereign-ai`, `regtech-tools`, `insurtech`, `agent-observability`, `voice-creative`.
   Their `CROSS_DOMAIN_PAIRS` entries can never fire → 4 of 10 configured pairs are dead.
2. **`pluto_research` blind spot** — 49+ docs. It is the *legacy fallback* bucket
   (`pluto_mempalace_feeder.py:203` → `return best_chamber if best_chamber else "pluto_research"`),
   i.e. exactly the docs the classifier could NOT place. It is NOT in `CHAMBER_DOMAINS`, so the
   synthesis engine never reads it. Unclassified research is invisible to cross-domain synthesis.
3. **`critical-infra` is a junk drawer** — 43/43 docs are generic `Podcast Insight:` items
   (Elon Musk, Ballerina Farm, CCNA, DTC businesses), no `type` metadata at all. Any "critical"
   signal attributed to the Critical Infrastructure chamber is noise, not critical-infra content.
4. **Contradiction labels are hardcoded-wrong** — `pluto_cross_chamber_synthesizer.py:243` always
   prints `"... pro-regulation vs ... anti-regulation signals"` regardless of which regex pair fired.
   AUDITED example: `theme_a='Australia', theme_b='offshore'` reported as "10 pro-regulation vs
   16 anti-regulation". Treat all contradiction *labels* as unreliable; use `theme_a`/`theme_b`.
5. **`mempalace_drawers` — REPAIRED 2026-09-21** (was: persistent failure on `.count()`:
   `Error executing plan: ... compactor ... Rust type 'u64' (as SQL type INTEGER) is not compatible
   with SQL type 'BLOB'`). Root cause was a MIXED `embeddings.seq_id` column — 2,274 rows written by
   legacy 0.6.x Chroma as an 8-byte big-endian BLOB alongside 4 rows written as INTEGER; the 1.5.9
   reader decodes column 0 as u64 and aborts on the BLOB rows. The sqlite file itself was sound
   (`PRAGMA integrity_check` = ok) and **all 2,278 documents were recoverable straight from sqlite**
   — zero overlap with the chambers, so dropping the collection would have destroyed 2,090 unique
   docs. Repair path: `export_drawers.py` (extract via `embedding_metadata` key `chroma:document`)
   → `rebuild_drawers.py` (delete + recreate + re-add). Palace is now 19/19 collections readable.
   **Lesson: when a Chroma collection will not decode, extract from `chroma.sqlite3` directly — do
   not assume the content is lost, and do not treat "no script reads it" as permission to drop it.**
6. **Cross-domain "shared concepts" contain junk tokens** — stopwords/artifacts like `Alice`,
   `Crowd`, `Hidden`, `April`, `Separately`, `September` appear as concepts. Pattern *strength* is
   more trustworthy than the concept list.
7. **Corpus skew** — `regulatory-ai` routinely supplies ~50%+ of all docs, often as many chunks
   from 1-2 sources (e.g. 49/102 from two "Claude Daily Research" dailies). Always report
   docs-analyzed alongside distinct-source count.
8. **Top signals are inflated twice over — AUDITED 2026-10-31 (real, reproducible)**
   Both live in `extract_themes()` (~line 241-250), in the booster loop
   `if booster.lower() in doc.lower() or booster.lower() in str(meta).lower()`:
   - **Substring false positives** — no word boundary, so `fine` fires on "refine"/"redefines".
     On 31 Oct the brief's `fine (2×) — AI Regulation` was **100% phantom**: zero regulatory
     fines in the corpus, both hits were one media-canvas sentence. (Same class as the `\bAU\b`
     phantom fixed 26 Oct, which only ever got fixed in `CONTRADICTION_PATTERNS`, never here.)
   - **Metadata label leakage** — the same test also matches `str(meta)`, and every
     regulatory-ai doc carries the classifier label `topic="AI Regulation & Compliance"`, so
     `compliance` scored **19× when only 8 documents actually said it**. `topic` is our own
     classifier output and `tags` is pipeline taxonomy; neither is evidence.
   Validated fix (patch NOT applied — reporting rule): match body + `title` only, anchored as
   `re.compile(r'(?<![A-Za-z])' + re.escape(b) + r'(?![A-Za-z])', re.I)`. Re-run on 31 Oct with
   it: `compliance` 19→8, `fine` 2→0, other signals unchanged.
   **Until fixed: treat every booster count as an upper bound, and never quote `fine`/`penalty`
   as evidence of enforcement activity without grepping the doc body.**
9. **Self-generated content is counted as external signal — 2026-10-31.** 12 of 48 docs (25%)
   in `fintech-aml` are our own `AMLHive Content Ideas` output (2 topics × 6 chunks). They are
   the **sole** source of `AUSTRAC` (3/3), `penalty` (1/1) and `enforcement` (1/1), and 12 of 19
   `compliance` hits. Top-signal rankings therefore partly echo our own drafts, not the market.
   Cross-check any "surfacing regulatory activity" claim against a non-`AMLHive Content` source
   before it reaches a briefing.
10. **Live-pair blind spot recurs — 2026-10-31.** Only 2 of 14 declared pairs were eligible
    (`regulatory-ai×fintech-aml`, `fintech-aml×payments-npp`); 10 of 16 chambers were empty, and
    `cloud-infra` (7) + `startup-vc` (6) + `agent-architecture` (7) = 20/48 docs (**41%**) sat in
    chambers whose every declared partner was empty, so they could not contribute to any pattern.
    Same class as the 25 Oct `critical-infra` fix, but the missing pairs here are
    `regulatory-ai×agent-architecture` and `cloud-infra×regulatory-ai` — the two most relevant to
    Haris's lane. **Do not add them blind:** a probe of the full active-pair matrix on 31 Oct
    returned only noise bridges (`Google`, `Anthropic`, `Separately`, `Series`), i.e. one shared
    token per pair. Adding pairs now would manufacture low-significance patterns; the corpus
    needs depth first. Note also that `Separately` is still absent from
    `SHARED_CONCEPT_STOPLIST` (finding 6) and `Series` is a truncated "Series A" fragment.

11. **`cloud-infra` — POISONED LOG TAIL, REPAIRED 2026-12-11.** Symptom: every read failed with
    `Error executing plan: Error sending backfill request to compactor: Failed to apply logs to the
    metadata segment`; the synthesizer logged `Querying cloud-infra... ERROR` and silently counted
    the chamber as 0 docs (a *read failure*, not an empty chamber). `PRAGMA quick_check` was also
    dirty (freelist size mismatch, `Rowid ... out of order` in tree 37) and unrelated opens could
    fail with `disk I/O error (code 2570/5898)` — both were **symptoms**, not the cause.
    Diagnosis: compare `max_seq_id` for the collection's METADATA segment against
    `max(seq_id)` in `embeddings_queue` filtered by `topic` = `persistent://default/default/<collection_id>`.
    Here 9 log rows (39457-39465) were un-applied and the compactor refused them, wedging the whole
    segment; other collections were fine.
    Repair (verified): back up `chroma.sqlite3`, then
    `DELETE FROM embeddings_queue WHERE seq_id > <max_seq_id> AND topic LIKE '%<collection_id>'`
    and `UPDATE max_seq_id SET seq_id = <max queue seq> WHERE segment_id = <metadata segment>`.
    Collection then read back 260 docs, all 23 collections `count()` OK, zero content loss — the
    quarantined rows were **duplicates** of findings already applied 3 minutes earlier (two feeder
    batches at 05:11 and 05:14). Archive the deleted rows to JSON before deleting
    (`research_outputs/quarantine_<chamber>_<date>.json`).
    **Operational rule learned the hard way: never issue an unscoped `DELETE` on the prod palace.**
    A first attempt filtered only on `seq_id` and removed 32 *other* chambers' pending logs while
    the mempalace inbox feeder was mid-write. Always scope by `topic LIKE '%<collection_id>'`,
    check `pgrep -f pluto_mempalace_feeder` first, and never repair while a feeder is running.
12. **Duplicate near-name collections** — `cloud-infra` (260 docs, live) and `cloud_infra` (0 docs)
    both exist; only the hyphenated one is in `CHAMBER_DOMAINS`. Do not "dedupe" by dropping either
    without checking `segments`/`embedding_metadata` first.

## Repair procedure — stuck log tail (finding 11)
```bash
# 0. confirm the diagnosis (read-only)
/home/habib/.hermes/venv/bin/python3 -c "
import sqlite3
c=sqlite3.connect('file:/mnt/c/Users/habib/.mempalace/palace/chroma.sqlite3?mode=ro',uri=True)
seg='8b6e08b8-fa74-4b2c-9df4-bb143bb666c6'  # cloud-infra METADATA segment
print('applied  ', c.execute('select seq_id from max_seq_id where segment_id=?',(seg,)).fetchone())
print('pending  ', c.execute(\"select count(*),min(seq_id),max(seq_id) from embeddings_queue where topic like '%c1328a47%'\").fetchone())"
# 1. back up (220 MB, ~5 s)   2. pgrep pluto_mempalace_feeder (must be empty)
# 3. archive pending rows -> JSON   4. scoped DELETE + max_seq_id bump   5. re-count all collections
```

## Reporting rules
- Separate **new** findings from **known/standing** ones — do not re-alarm on items 1, 3, 5.
- Never edit the shared synthesis script as part of a reporting run; report line-precise findings
  and let Haris/the owning session apply the fix.
- Note that chamber counts vary 37-275 docs/day; a low day is not necessarily a failure.
