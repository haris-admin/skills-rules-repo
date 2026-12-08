---
name: podcast-knowledge-base
description: Podcast transcript ingestion pipeline — YouTube channels → Supabase pgvector knowledge base with AU relevance scoring. Use when building, querying, or maintaining the podcast knowledge base, setting up new podcast sources, or debugging the yt-dlp ingestion pipeline.
allowed-tools: [terminal, file, read_file, write_file, execute_code, memory]
---

# Podcast Knowledge Base — Supabase + pgvector

## When to Use
- Ingesting new podcast episodes into the knowledge base
- Adding a new podcast source
- Debugging the yt-dlp + transcript pipeline
- Querying the knowledge base for Australian-relevant podcast insights
- Setting up monitoring crons for podcast ingestion
- The user mentions an episode the KB does not have → **run the capture audit first** (`python3 ~/.hermes/scripts/podcast_capture_audit.py` — see "Capture-chain integrity"), then go to the source (`references/transcript-sources-and-fallback.md`). Never answer "the KB has nothing on that" without first reporting whether the episode is missing, un-chunked, or unread.

## Measured baseline (Nov 2026 — quote these numbers, not an estimate)

2,382 episodes · 23,552 chunks · **63.5% unreachable by learning** (YouTube IP-block) · **119 false-green ingests** (runs that reported success while storing no usable transcript). This replaces every earlier "~63%" estimate: the coverage figure is now **measured**, and the improvement target is judged against these numbers. Never claim full coverage, and never present the unreachable share as a retrieval or model failure — it is an upstream access block.

**Re-measured 2026-11-07 (supersedes the cause, not the magnitude):** 2,577 rows · **1,053 full transcripts (41%) with `length(transcript_text) > 5000`** · **1,524 stubs (59%) in the 201–5,000-char band** · 0 rows contain a "YouTube is blocking" marker · 0 rows contain a "no transcript"/"not available" marker. So the ~59% gap is **not** currently an upstream IP block being recorded — it is short/partial transcript records stored **with no error marker at all** (silent partial ingest). Consequences: (a) `length(transcript_text) > 200` is **not** a usable test for "has a transcript" — a 573-char episode is a description, not a transcript; use `> 5000`; (b) per-window coverage is typically ~45–50% (2026-11-07 window: 54 of 115), so any insight report must state full-transcript counts, not row counts; (c) the "119 false-green ingests" class is still live in this form — validate on length, not on exit code.

## Architecture

```
┌──────────────────────────────────────┐
│  Podcast Sources (YouTube channels)   │
│  All-In, a16z, MFM, Acquired,         │
│  Lenny, Moonshots + 14 more           │
└──────────────┬───────────────────────┘
               │ yt-dlp + transcript-api
               ▼
┌──────────────────────────────────────┐
│  Supabase (vyqagemgwxfscppkfswq)     │
│  ap-southeast-2 (Sydney)             │
│                                      │
│  podcast_kb schema:                  │
│  ├── podcasts (20 shows)             │
│  ├── episodes (title, transcript,    │
│  │   au_relevance_score, frameworks) │
│  ├── chunks (vector embeddings, FTS) │
│  ├── cross_references                │
│  ├── au_keywords (30 keywords)       │
│  ├── ingest_log                      │
│  └── hybrid_search() function        │
└──────────────────────────────────────┘
               │
               ▼
┌──────────────────────────────────────┐
│  Daily Learning Cron (0fb6bf47f704)  │
│  6:15 AM AEST — random episode →     │
│  teach concept + quiz Haris          │
│  ⚠️ Depends on frameworks[] — only   │
│  Moonshots populated. See Pitfalls.  │
│                                      │
│  ⚠️ Ingestion: FIXED Jun 13. YouTube API v3 live.       │\n│  Was fabab82f804a (now removed).     │\n│  REASON: YouTube IP-blocked both     │\n│  yt-dlp and transcript-api.          │\n│  FIX: YouTube Data API v3 wrapper    │\n│  ready (see youtube_api_wrapper.py). │\n│  Add YOUTUBE_DATA_API_KEY to .env    │\n│  to restore ingestion.               │\n└──────────────────────────────────────┘
```

## Supabase Connection

**Project:** `vyqagemgwxfscppkfswq` (ap-southeast-2)
**Connection:** Use the session pooler at port 6543 for write operations

```python
host = 'aws-1-ap-southeast-2.pooler.supabase.com'
port = '6543'
user = 'postgres.vyqagemgwxfscppkfswq'
dbname = 'postgres'
# Password is embedded in SUPABASE_OPERATOR_SPOOLER_DATABASE_URL (NOT a separate env var).
# Extract it from /mnt/c/Users/habib/.hermes/.env:
#   import re
#   match = re.search(r'postgres\.vyqagemgwxfscppkfswq:([^@]+)@', line)
#   password = match.group(1)  # contains '!' — always use Python subprocess, never bash
# Connection string for psql:
#   postgresql://postgres.vyqagemgwxfscppkfswq@aws-1-ap-southeast-2.pooler.supabase.com:6543/postgres
#   (set PGPASSWORD env var for the password — avoids '!' issues in connection strings)
```

**Critical: IPv6 from WSL.** The `db.vyqagemgwxfscppkfswq.supabase.co` hostname resolves to IPv6 only. WSL cannot route IPv6. Always use the pooler endpoint `aws-1-ap-southeast-2.pooler.supabase.com` which has IPv4.

**pgvector version:** 0.8.0 (IVFFlat + HNSW access methods)

**Reusable helper (added 2026-09-16):** `python3 ~/.hermes/scripts/podcast_kb_query.py <file.sql>` — runs SQL through the pooler with the password derived at runtime from `SUPABASE_OPERATOR_SPOOLER_DATABASE_URL` (never printed, never inlined, no shell pipes). Pass SQL as a file argument: piping into a Python interpreter trips the security scanner (`tirith:pipe_to_interpreter`).

**⚠️ Live breakage (2026-09-16) — read before trusting ingestion freshness.** A 2026-09-15 de-hardcoding pass replaced hardcoded Supabase creds in `podcast_ingestor.py` (14:20) and `pluto_chamber_refresh.py` (15:03) with `_required_env("SUPABASE_HOST"|"SUPABASE_PORT"|"SUPABASE_USER"|"SUPABASE_PASS")`. **Those four keys do not exist in either Hermes `.env`** — only `SUPABASE_OPERATOR_DATABASE_URL` / `SUPABASE_OPERATOR_SPOOLER_DATABASE_URL`, and line 50 of the Windows `.env` is malformed (`SUPABASE_OPERATOR_SPOOLER_DATABASE_URL=="postgresql://…"`, double `=`), so the ingestor's naive `key=value` loader cannot recover them either. Result: the 2026-09-16 04:00 ingestion run (`d4d77c41f6c0`) died at import with `RuntimeError: Missing required environment variable: SUPABASE_HOST` (failure_streak=1) and wrote no `podcast_kb.ingest_log` row; the chamber refresh has the same defect. Remediation is either (a) add the four keys to `/mnt/c/Users/habib/.hermes/.env`, or (b) derive them in code from the pooler URL. Diagnostic tell: `podcast_kb.ingest_log` has no `daily_ingest` row for the day (query `SELECT * FROM podcast_kb.ingest_log ORDER BY id DESC LIMIT 5`), and `episodes.created_at` stops advancing.

**✅ Fixed 2026-09-16 06:05 AEST (option b, code-side).** Both `podcast_ingestor.py` and `pluto_chamber_refresh.py` now resolve creds via a `_supabase_creds()` helper: it uses `SUPABASE_HOST|PORT|USER|PASS` if present, else derives host/port/user/password from `SUPABASE_OPERATOR_SPOOLER_DATABASE_URL` in the Hermes `.env` files (regex over the raw file text, so the double-`=` malformed line 50 no longer matters). Verified: `run_sql("SELECT count(*) FROM podcast_kb.episodes")` returns 1185 through both modules. **Any future de-hardcoding pass must keep a derive-from-DSN fallback** — adding `_required_env("SUPABASE_*")` alone will hard-fail every ingestion run because those four keys are not in either `.env`.

## Schema

### Tables
- `podcast_kb.podcasts` — registered shows (name, channel_id, youtube_handle, tier, relevance_au)
- `podcast_kb.episodes` — individual episodes (title, published_date, youtube_id, transcript_text, au_relevance_score, tags[], frameworks[], key_quotes[])
- `podcast_kb.chunks` — transcript chunks with vector embeddings (1536-dim) and tsvector FTS
- `podcast_kb.cross_references` — links between related chunks across episodes
- `podcast_kb.au_keywords` — 30 Australian-specific keywords with weights for relevance scoring
- `podcast_kb.ingest_log` — audit trail of ingestion runs

### Key Indexes
- `idx_episodes_published_date` — date-based queries
- `idx_chunks_embedding` — IVFFlat cosine vector index (lists=100)
- `idx_chunks_fts` — GIN full-text search index

### Hybrid Search Function
```sql
podcast_kb.hybrid_search(
    query_text TEXT,
    query_embedding VECTOR(1536),
    match_threshold NUMERIC DEFAULT 0.5,
    match_count INT DEFAULT 10,
    au_filter BOOLEAN DEFAULT FALSE
)
```
Combines vector similarity + full-text search + optional AU relevance filter.

## Ingestion Pipeline

**Script:** `~/.hermes/scripts/podcast_ingestor.py`
**Python venv:** `/tmp/podcast_venv/` (yt-dlp, youtube-transcript-api, psycopg2-binary)
  - **`/tmp/podcast_venv` also disappears through systemd-tmpfiles, not only reboots** (found gone 19 Nov 2026 with no reboot). The durable pair now lives on the Hermes venv: `~/.hermes/venv/bin/yt-dlp` (2026.10.26) and `youtube_transcript_api` on the same interpreter. Use those for one-off work instead of rebuilding /tmp every time.
  - **One-off video that is not in the KB:** `python3 ~/.hermes/scripts/fetch_one_transcript.py --video <ID> --out <path>` — tries English, then any track, then translates an available track to English, and exits 3 on a block so "no transcript" is never confused with thin data.
  - **UNLISTED videos cannot be enumerated.** Channel uploads, all channel playlists and `ytsearch` miss them completely; a session-5-style video reports `availability: unlisted` from yt-dlp metadata. Do not burn turns searching for siblings — the link has to be handed over (usually from program/cohort emails). Report "unlisted, needs the link" rather than "not found".
  - **Turn a program email into ids before anything else.** The CTA links in those emails are JS click-wrappers (the sender's tracker), so `curl -L` on them reports the wrapper as the final URL and looks like a dead link. Resolve the whole series first — every video *and* every deck PDF — into a `label → url` JSON, then work from that map. Recipe: skill `devops/web-data-acquisition` -> `references/tracking-link-resolution.md`. A series email carries ~2 links per session; check the count matches 2N before starting.
  - **Clean the VTT before you read it.** YouTube's auto-caption VTT is a rolling transcript: each cue
    repeats the tail of the one before, so a naive line-join triples the text and inflates word counts.
    Drop timestamps/headers, then drop a cue when it equals the previous one or the previous one ends with
    it (`out[-1].endswith(t)`). Keep the timestamped copy as well — it is what lets a brief cite `[hh:mm:ss]`
    — and expect captions to spell numbers out ("nine different staging environments"), which breaks
    exact-string quote matching downstream.
  - **Try the captions BEFORE the audio+whisper path on every new asset.** `--write-auto-subs --sub-langs "en.*" --sub-format vtt --skip-download` returns an hour of talk in seconds when it is not rate-limited, and an unlisted upload still has auto-captions. Only fall back to audio + whisper on 429/empty — and treat that as "blocked right now", never as "no transcript".
  - For a series, the batch path is `~/.hermes/scripts/baa_masterclass_add.py --video <ID> --session <N> --title "<title>"`, which transcribes and creates the Notion page in one command.
  - **A one-off talk the user hands over is filed in THREE stores, not one** — vault brief + raw transcript, Notion page, Honcho session — and each store is read back before success is reported. Procedure, frontmatter contract, and the cheap way to analyse 100k chars of captions: `references/single-talk-intake.md`.
  - Rebuild if missing: `python3 -m venv /tmp/podcast_venv && /tmp/podcast_venv/bin/pip install yt-dlp youtube-transcript-api psycopg2-binary`
  - Note: `/tmp` is cleared on reboot — the venv will need rebuilding after restarts

### Rate-Limiting Strategy (June 2026)

The daily ingestion script at `~/.hermes/scripts/podcast_ingestor.py` is designed to go **little by little** to avoid triggering YouTube's IP blocks:

- **Max 3 new episodes per show per run** (not 10 — too aggressive)
- **5-second delay between transcript downloads** within a show
- **3-second delay between shows** 
- **Auto-abort is PER-SHOW since 2026-11-23** (was run-wide: `consecutive_failures >= 5` anywhere in the loop
  `return`ed from `main()` and left every later channel unscanned). A single show with a cluster of
  caption-lagging fresh uploads therefore killed the whole morning. See "Run-wide abort" below.
- **Dynamic SINCE_DAYS=7** — only fetches episodes from the last week, computed as `(datetime.now() - timedelta(days=SINCE_DAYS))`
- **15 videos per channel** max discovery (not 50) — keeps yt-dlp date-fetching fast

**A 0-chars transcript is a BLOCK, never "thin data"** — `download_transcript()` returns an empty string
rather than raising, so an IP block looks exactly like a short clip. Classify it: consecutive empty
fetches (>=3) must be counted as BLOCKED and returned as **exit 3**, so the retry driver keeps cycling
instead of declaring success. Without this, a newly registered channel reports `inserted=0, rc=0` and the
retry stops — the row exists, no episodes ever arrive, and nothing looks wrong.

This allows the 4:00 AM ingestion cron to finish with buffer before the 5:02 AM insight extractor.

### Run-wide abort — the 2026-11-23 false-green (FIXED, keep the guard honest)

The 2026-11-23 04:00 run (`d4d77c41f6c0`) reported `status: ok` and ingested **0** episodes while 7 new
uploads were waiting. `Lenny's` + `All-In` + `Masters of Scale` all had fresh 2026-11-21/22 uploads whose
captions had not appeared yet (`download_transcript` returns `None`, not an exception, for those), which
tripped the **run-wide** `consecutive_failures >= 5` guard after show 10 of 39 — the remaining 29 channels
were never scanned, and the exit code was still 0.

Detection (do this before trusting any "0 new episodes" morning):
```bash
# 1. last row inserted, and whether it advances
psql ... -c "SELECT max(created_at) FROM podcast_kb.episodes;"
# 2. what the run actually printed — the cron keeps stdout here
tail -30 ~/.hermes/cron/output/d4d77c41f6c0/$(ls -t ~/.hermes/cron/output/d4d77c41f6c0 | head -1)
```
A run that stops mid-list ("🛑 … Stopping" / "Ingested so far: 0") is a stoppage, **not** a quiet Sunday.

Fix (applied 2026-11-23 to `podcast_ingestor.py`): `consecutive_failures` resets per show, and the only
run-wide stop is `barren_shows >= 6` — six *consecutive shows that had new videos but produced zero
transcripts*. Recovery: just re-run the script; caption lag resolves within hours and the 3-day lookback
re-attempts the same videos. The same-day re-run recovered **37 episodes** across all 39 channels, then
`podcast_chunker.py` → 13 episodes / 321 chunks (thin clips are flagged, not chunked).

### A just-published episode: captions lag, and the sweep may have run minutes early

The daily sweep looks back 3 days, so an episode published shortly AFTER the run is picked up on a later
run — **delayed, not lost**, so do not "fix" a missing episode by widening the lookback. But when the
user asks for a specific new episode, do not wait for tomorrow: write it in directly.

```bash
/home/habib/.hermes/venv/bin/python3 ~/.hermes/scripts/ingest_one_episode.py \
    --video <VIDEO_ID> --podcast-id <N> --title "<EXACT title>" --date <YYYY-MM-DD>
python3 ~/.hermes/scripts/podcast_chunker.py        # then embed it
```

`--podcast-id` is `podcast_kb.podcasts.id`; title and date must be EXACT because together they form the
upsert key. Run it on the Hermes venv (`~/.hermes/venv/bin/python3`) — that is the one that has
`youtube_transcript_api`.

**A fresh video usually has NO English captions yet, but it HAS ~18 auto-generated tracks in other
languages, all flagged translatable.** An English-only fetch returns `None` for those, so a brand-new
episode looks transcript-less when it is merely un-subtitled-in-English. `download_transcript()` now
falls back to translating an available track to English. `IpBlocked` is a RATE LIMIT, not a verdict —
retry with backoff and read it as "fetch again later", never as "this episode has no transcript".

### Two-Phase Video Discovery (CRITICAL)
yt-dlp without `--flat-playlist` crawls full metadata per video, timing out at 60s with 0 results. The fix is two-phase:

1. **Phase 1 — Fast listing:** `--flat-playlist --playlist-end 30 --print '%(title)s||%(id)s'` (~3-5s per channel)
2. **Phase 2 — Per-video dates:** `--print '%(upload_date)s' <video_id>` (~2s per video)
3. Filter to Jan 2026+ before downloading transcripts

**Per-channel isolation is mandatory (patched 2026-11-16).** `list_channel_videos()` ran its Phase-1
`subprocess.run(yt-dlp …, timeout=30)` unguarded, so ONE slow channel raised `TimeoutExpired` all the way
to `__main__` → `CRITICAL: Podcast ingestor failed`, exit 1, and every show after it went unscanned for
that day (seen on `@a16zcrypto`; the 09:00 chain assertion `7e4a2379157d` then reported the ingest leg
FAILED while all seven downstream legs were ✅). It now catches `TimeoutExpired`/`Exception`, warns, and
returns `[]` so the 3-day lookback re-attempts that channel next run. Give any new per-channel yt-dlp
call the same guard — a listing failure is never a reason to abort the run.
**`yt-dlp` exiting 0 with EMPTY stdout means "unreadable right now"** (IP block or stale cookies at
`~/.hermes/youtube_cookies.txt`), never "channel has no videos" — the YouTube API returned `0 videos`
for the same channel on the same run. Never record an empty listing as zero episodes published.

### Batch Date Fetching for Large Channels (>100 episodes)

For channels with 300+ episodes (e.g., @aiDotEngineer with 386), fetching per-video dates one-at-a-time via `execute_code` hits the 50-tool-call limit before completing. **Use a subprocess-based script run in `terminal(background=true, notify_on_complete=true)` instead.**

The script should:
- Use `subprocess.run()` to call yt-dlp (avoids Hermes tool-call count)
- Save progress to a JSON state file every 25 videos (resume-safe)
- Process newest videos first (playlist order)
- Filter to a date cutoff (e.g., 12-month window)

Template: `scripts/batch_fetch_dates.py` in this skill.
See session June 6, 2026 for the @aiDotEngineer run that fetched 386 dates in ~8 minutes this way.

### YouTube Handle Verification
Channel handles must be verified before ingestion. Wrong handles silently return wrong channels:
- All-In Podcast: `@allin` (NOT `@allinpodcast` — that's a D&D channel)
- a16z: `@a16z`
- My First Million: `@MyFirstMillionPod`
- Acquired: `@AcquiredFM`
- Lenny's Podcast: `@lennyspodcast`
- Moonshots: **`@moonshotsclips` is the CLIPS channel, NOT the show** — pointing the row there silently stopped ingest while the main show kept publishing; see "A podcast row can silently watch the WRONG channel" and re-point it at the main handle before expecting new episodes.
- **Silicon Valley Girl:** `@siliconvalleygirl` (added June 4, 2026)
- **AI Engineer:** `@aiDotEngineer` (added June 6, 2026) — Channel ID `UCLKPca3kwwd-B59HNr-_lvA`. ~1 ep/day, 372 in 12-month window. Covers agents, MCP, LLM ops, evals, coding agents. Tier 1, relevance 0.85. Dedicated MemPalace `aie-podcast` chamber. **Ingestion started June 8: 14/372 captured before IP block.** Resume with yt-dlp android client + cookies.
- **Sabrina Ramonov:** `@sabrina_ramonov` (added Aug 30, 2026) — Channel ID `UCiGWNa6QK6CiKPvv5-YPv8g`. 364K subs, 2.2K videos, daily uploads, top-5% AI-coding educator. Solo founder of Blotato (AI SaaS content repurposing). Traction/distribution playbook: solve own problem → validate via content → film MVP build → launch to audience → watch PostHog → copy proven hooks → one-day content engine. Tier 1, relevance 0.60.
- **Product Faculty:** `@productfaculty` (added Aug 30, 2026) — Channel ID `UCZBH6VRbAUIAV_wvJA7xRMw`. AI/product founder interview series (host of the Sabrina Ramonov Blotato episode). Tier 2, relevance 0.45.
- **Alex Finn:** `@AlexFinnOfficial` (added Aug 30, 2026) — Channel ID `UCfQNB91qRP_5ILeu_S_bSkg`. "#1 vibe coding channel" — Claude Code, Codex, AI agents, creator economy. Tier 1, relevance 0.55.
- **Alex Kantrowitz (Big Technology):** `@Alex.kantrowitz` (added Aug 30, 2026) — Channel ID `UCye1YedIypHffYb8k6Gp9wg`. Big Technology Podcast — tech industry journalism, CEO interviews (Zuckerberg, Altman, Hassabis). Tier 1, relevance 0.45.
- **NetworkChuck:** `@NetworkChuck` (added Aug 30, 2026) — tier 3, category tech/education, relevance 0.30.
- **This Week in Startups:** `@startups` (added Aug 30, 2026) — Channel ID `UCkkhmBWfS7pILYIk0izkc3A`. Jason Calacanis / Alex Finn OpenClaw agent demos live here (E2246 Ultron, E2247 Clawdbot, E2272 3 AI agents). Tier 2, relevance 0.45.
- **Beyond Coding:** `@beyondcoding` (added Aug 30, 2026) — Patrick Akil, 264 episodes, CTO/principal-engineer interviews + AI. Tier 3, category software-engineering/ai, relevance 0.30.

**oEmbed 404 ≠ invalid handle (Aug 2026):** `https://www.youtube.com/oembed?url=https://www.youtube.com/@HANDLE` returns 404 for some VALID handles (`@startups`, `@beyondcoding`) due to handle-redirect quirks. Don't trust oEmbed for verification — confirm via web search / Apple Podcasts / the channel's own site instead. Channel IDs resolve from search results or the skill's `podcast-directory-full.md` reference.

**Double `@` URL bug:** The database stores handles WITH the `@` prefix. If the script also adds `@`, the URL becomes `https://www.youtube.com/@@handle` — which returns 0 results silently. Always `.lstrip('@')` before constructing URLs. This took 3 pipeline runs to diagnose (June 4, 2026).

### yt-dlp Android Client Workaround (UPDATED June 8, 2026)

**The web client requires solving YouTube's "n challenge" (JavaScript bot detection).** Even with `yt-dlp-ejs` installed, the n challenge may still fail in the Hermes sandbox. **The Android client bypasses this entirely:**

```bash
/tmp/podcast_venv/bin/yt-dlp \
  --extractor-args "youtube:player_client=android" \
  --write-auto-subs --sub-lang en --sub-format srt --skip-download \
  -o "/tmp/transcript" "<video_id>"
```

**Dependencies:**
```bash
# yt-dlp + ejs challenge solver (needed for web client, optional with android)
/tmp/podcast_venv/bin/pip install yt-dlp yt-dlp-ejs
```

**Version note:** yt-dlp 2026.03.17 is the latest stable (June 2026). Nightly builds exist up to 2026.6.6.234447.dev0 but require `--pre` flag to install. Stable is sufficient for the android client approach.

**Why android client works:**
- Mobile APIs don't enforce the n challenge that the web client requires
- Subtitles are found reliably (confirmed June 8 with _B4Pv9ttFgY)
- Works WITHOUT cookies for basic operations
- COOKIES NOT SUPPORTED with android client — cookies are web-client-only. Use android client for transcript-only downloads.

**The subtitle endpoint has SEPARATE rate limiting from video download.** You can successfully download video formats but get HTTP 429 on subtitle download. This is a different rate limit than the main IP block. **Workaround:** use longer delays (8-10s between requests) and the android client which hits a different endpoint.

**youtube-transcript-api v1.2.4 note:** The API changed from older versions. Use instance methods:
```python
api = YouTubeTranscriptApi()        # create instance
result = api.fetch(video_id)        # NOT YouTubeTranscriptApi.get_transcript()
segments = [s.text for s in result] # FetchedTranscriptSnippet objects
```
This library does NOT support browser cookies. Use yt-dlp android client for transcript extraction when the IP is blocked.

### AU Relevance Scoring
Auto-scored during ingestion by keyword density matching against 30 Australian-specific terms:
- Regulatory: AUSTRAC, AML, ASIC, APRA, ATO, Treasury, RBA, OAIC, Privacy Act, ASD Essential Eight
- Market: ASX, Australia, Australian, Sydney, Melbourne
- Sector: fintech, regtech, superannuation, NDIS
- Licensing: PSP, payment service, AFSL, Australian financial services licence
- Tax: CGT, capital gains, ESOP, employee share scheme
- Crypto: digital asset, cryptocurrency, DLT

Score = min(1.0, matches × 0.15). Episodes with score > 0.5 are flagged for AU relevance.

### Podcast Tiers
- **Tier 1 (7 shows):** All-In, a16z, My First Million, Acquired, Moonshots, Lenny's Podcast, AI Engineer — AU relevance 0.50-0.85
- **Tier 2 (7 shows):** Masters of Scale, Prof G, Knowledge Project, Logan Bartlett, We Study Billionaires, How I Built This, HBR IdeaCast, a16z Crypto — AU relevance 0.40-0.55
- **Tier 3 (7 shows):** Diary of a CEO, Foundr, The Pitch, Best One Yet, Girls That Invest, Marketing School — AU relevance 0.30-0.50

## Chunking + Embedding Pipeline

The chunking pipeline was built on June 8, 2026 to fix the "0 vector chunks" problem. The ingestion script stores full transcripts but never generated embeddings — meaning `hybrid_search()` could never return results.

**Script:** `~/.hermes/scripts/podcast_chunker.py`
**Cron:** `bc60994e5592` — Daily 04:30 AEST, `no_agent`, **fail-closed** (re-created 2026-09-26).
History: `79c8ad5b9465` was PRUNED June 13, 2026 and **nothing downstream was adjusted for it — that is the single biggest capture defect in this pipeline.**

**The 3.5-month outage was a HANG, not a prune (root-caused 2026-09-26).** `chunk_text()` ended with
`start = end - overlap; if start >= len(text): break`. Once the remaining tail was <= the overlap,
`end` pinned at `len(text)` and `start` oscillated at `len(text) - overlap` **forever** — the process
spun, appending 200-char tail chunks, and never finished. Newest chunk ever written: **2026-06-08
13:20 UTC**, matching the script's own mtime (Jun 8 23:23 AEST). So the producer died mid-run that
night; the job was removed five days later for "stability", and the real defect was never seen.
**Fix:** `if end >= len(text): break` before advancing, plus a belt-and-braces
`new_start = max(end - overlap, start + (chunk_size - overlap))` so start can never fail to advance.
Regression test: chunk lengths 100 … 120,000 chars must all terminate (50k → 29 chunks, 120k → 68).

**The prune starved every reader.** The daily-learning cron draws episodes with `>= 8` chunks; with chunking gone, only the June-and-earlier episodes ever qualified, so the corpus that the reader can reach is a rounding error of the corpus that exists (measured: 22 of 1,364 episodes; 194 had any chunks at all; newest chunk written 8 June 2026). Symptoms look like a *content* problem, not a pipeline problem: the digest teaches something stale/off-topic and the user's own episode "is not in the KB".

**Rules that keep this from recurring:**
- Restoring chunking is a **prerequisite** for any other capture work — there is no point improving extraction while the reader cannot select the episode. To re-create the job: `no_agent: true` script running `podcast_chunker.py`, timeout >= 900s.
- **Never prune a producer without checking its consumers.** Before removing any stage, grep what selects on its output (here: the daily-learning query's `>= 8` chunks filter, `hybrid_search()`, the insight extractor) and either re-satisfy them or change them in the same change.
- Verify with the capture audit (`references/capture-chain-audit.md`) rather than assuming the prune was harmless.
**Embedding model:** `openai/text-embedding-3-small` via OpenRouter (1536-dim, $0.02/1M tokens)
**Chunking:** 2,000 chars per chunk + 200-char overlap, sentence-boundary aware

**Flow:**
1. Find episodes with transcripts but no chunks
2. Split transcripts into overlapping chunks
3. Batch-embed via OpenRouter (100 inputs/batch)
4. Store in `podcast_kb.chunks` with embeddings + AU keywords
5. Log to `podcast_kb.ingest_log`

**Cost:** ~$0.003 for 198 episodes (139K tokens). Ongoing: ~$0.0002/day for new episodes.

For small-scale (<100 docs, single source), ChromaDB via `pluto_mempalace_feeder.py` works for one-off channel knowledge bases (e.g., Moonshots with 15 episodes, aiDotEngineer with 372 episodes). For 500+ episodes across 30+ podcasts, Supabase + pgvector is the right choice: remote access from any system, hybrid search (SQL full-text + vector), cross-podcast JOINs, auto-generated REST API via PostgREST.

### Dedicated Chamber Pattern (for single high-value channels)

When a podcast channel merits its own MemPalace chamber (rather than mixing into domain chambers):
1. Create chamber via feeder: `python3 pluto_mempalace_feeder.py --input seed.json --chamber <name>`
2. Register in Supabase (for tracking, even if transcripts live in ChromaDB)
3. Batch-fetch all upload dates via two-phase yt-dlp (flat-playlist → per-video dates)
4. Filter to 12-month window (or desired range)
5. Ingest newest→oldest with 3s rate limit between episodes
6. Each episode becomes a ChromaDB document with title, transcript (if available), source URL, and published date

Chambers created this way: `aie-podcast` (aiDotEngineer, 372 episodes, June 2026).
Scripts used for that run were one-off `/tmp/aie_chamber_ingest.py` + `/tmp/aie_continue.py` (main ingestion newest-first with `--limit`/`--dry-run`; offset-based resumption, both auto-abort at 5 consecutive transcript failures). **Both are gone — `/tmp` does not survive a reboot.** Do not cite the `/tmp` path as a runnable command: re-ingest a channel with `podcast_ingest_channels.py` (or re-create the helper from this section's spec), and confirm via `scripts/probe_palace_landed.py`.

## Capture-chain integrity — measure each link before theorising

The chain is `episode → transcript → chunks → insights → curated knowledge`. **A break anywhere
produces the same symptom**: the KB "has nothing" on an episode the user heard, and the daily digest
teaches something else. Absence of knowledge is not evidence of a bad summary — a summariser that
never received the episode produces exactly the same result as one that summarised it badly.

**Always run the audit before answering "the KB does not have it":**

```bash
python3 ~/.hermes/scripts/podcast_capture_audit.py                        # totals + capture gaps
python3 ~/.hermes/scripts/podcast_capture_audit.py --by-podcast --ledger   # per show + last 60 days
python3 ~/.hermes/scripts/podcast_capture_audit.py --json                  # machine-readable
```

**The audit's integrity counters are only as good as `~/.hermes/cache/scratch/transcript_integrity.jsonl`, and NOTHING schedules the sweep that writes it.** `podcast_transcript_integrity.py` takes ~1.1 s/episode (~55 min for 2 984) and is resumable via `--shard K/N`, so a hand-run covers only what it reached (254 of 2 984 on 2026-11-23). Scratch is pruned after 24 h idle, so the file then disappears — and before the 2026-11-23 fix every bucket defaulted to `0`, printing `content we cannot vouch for: 0 (0.0%)` as an ALL-CLEAR on the same screen as `1895 unreachable`. The audit now prints `UNKNOWN` when the file is missing and divides by `integrity_swept`, not the corpus: **quote the swept denominator** (`68.1% of the 254 swept`, coverage 8.5%) — never the corpus-wide rate — and treat `unreachable by learning` (chunks < 8) as a REACH metric, not a loss rate (57 of those are legitimately short clips, 24 were verified complete). Fragments cluster at exactly 10 000 transcript chars → the store truncates transcripts at 10 k, so the repair is a re-fetch (`podcast_transcript_repair.py`), not re-chunking.

**Landing reconciliation is a standing UNKNOWN, not a zero (added 1 Dec 2026, month-end rule refresh #5).** The reconciliation that proves captured audio/markdown actually *landed* has been paused since September 2026: **441 filter files have no landing status**. Sidecars are still generated (~19.6 MB/day) and that is **not** evidence the mechanism works — it proves the writer runs, not that anything consumed its output. Rules: (a) every review that mentions podcast volume states the reconciliation gap explicitly as **UNKNOWN**; (b) never convert "not observed" into 0 lost, 0 missed or a clean ratio; (c) sidecar/file generation counts are output-volume metrics only — never cite them as delivery or landing evidence.

Read-only, and **exits 1 whenever any episode is unreachable** — so it can be scheduled fail-closed.
It reports, per link: episodes with a transcript, with any chunks, meeting the reader's `>= 8` chunk
threshold, the newest chunk timestamp (proves whether the chunk writer is alive), false-green ingest
runs, and the extractor's own window accounting (`episodes_in_window` vs `episodes_read`).

**Read the newest-chunk timestamp first.** It is the fastest tell that a producer died: a chunk date
months behind `episodes.created_at` means the reader has been blind since that date regardless of how
healthy every cron's `last_status` looks.

**Coverage must be stated as MEASURED, with its date (measured 1 Oct 2026):** **1,439 episodes ·
806 with any chunks · 539 selectable (>= 8 chunks) · 900 unreachable by learning = 62.5%** and **88
false-green ingests** (a run logged `success` with zero chunks created). Never describe this corpus as
fully captured, and never quote an episode count as coverage. Re-run the audit before restating any
figure.

**An insight window that reads `None` is a FAILURE CONDITION, not a cosmetic gap.** The extractor's
`episodes_in_window` / `episodes_read` pair must both be integers; `None` means the reader was blind
for that window, so the day's "no insights" result is *unmeasured* — report it as a failed leg, never
as "nothing new in the feeds".

**Coverage queries (the audit's core):**

```sql
-- how much of the corpus can the reader actually select?
select count(*) total,
       count(*) filter (where exists (select 1 from podcast_kb.chunks c where c.episode_id=e.id)) chunked,
       count(*) filter (where (select count(*) from podcast_kb.chunks c where c.episode_id=e.id) >= 8) selectable
from podcast_kb.episodes e;

-- did any producer claim success while producing nothing?
select count(*) from podcast_kb.ingest_log where coalesce(chunks_created,0) = 0 and status = 'success';
```

### The gate set a repair must satisfy (implementation status varies — check before claiming done)

| Gate | Must assert | Not yet built as of the last audit |
|---|---|---|
| P0 ingest | episode has a *real* transcript | **built** — `--min-chars 2000`, thin runs logged `skipped_thin` (not skipped silently) |
| P1 raw leg | immutable per-episode capture record | **built** — `alexandria-ops/podcast-capture/<YYYY-MM>/episode-<id>.json` |
| P2 chunks | chunks exist, coverage verified, `ch=0` is never success | **built** — chunker re-scheduled `bc60994e5592`; it re-counts rows in the DB and fails the episode if the write didn't land |
| P3 extract | key points stored **per episode** with verbatim quotes | **built** — `jsonb` per episode in `podcast_kb.capture_ledger.key_points` |
| P4 verify | independent pass re-reads the transcript, lists what the maker MISSED, then locks | **built** — `podcast_capture_verify.py` (job `4ef6e889e8d6`) |
| P5 curate | only `locked` episodes reach the curated layer | **built** — `podcast_curated_export.py` (job `b0826b3b4123`) exports `locked` rows only into `mempalace-inputs` → the vault sync carries them to `alexandria`; everything else is reported as an explicit unverified count |

**Operational fixes applied 2026-09-29 — each was a daily red that hid its own cause:**

- **`mempalace_health.py` (job `0e14d2e1095f`) ran on an interpreter WITHOUT chromadb**, so it printed
  `chromadb client failed: No module named 'chromadb'` and `collections read 0, docs 0` every morning
  while the palace actually held 580+ documents. That single false red also masks any real palace fault.
  Fix: the script self-heals — when `find_spec('chromadb')` is None it re-execs on
  `/home/habib/.hermes/venv/bin/python3`. **Never accept a health job's verdict on the palace without
  checking a direct collection count first**; "0 docs" from a monitor is a claim about the monitor.
- **`podcast_capture_verify_daily.sh` ran `--limit 60`** — at the measured 2-4 min/episode that is a 2-4
  HOUR job, so the 7200s cron timeout killed it having locked nothing (job `4ef6e889e8d6` red daily,
  misread as a broken verifier). Now `--limit 12 --deadline 6300` inside `timeout 6900`
  (2026-09-30 run: 29 min, exit 0 — locked=4, needs_human=8). Size the batch to the CRON
  TIMEOUT, not to the episode count.
- **Any script that imports `chromadb` — directly or transitively via `pluto_mempalace_feeder` — must
  self-heal its interpreter AT IMPORT TIME.** `pluto_mempalace_feeder` imports chromadb at module scope,
  so a caller sitting on the wrong venv dies before it can probe anything; resolving the interpreter in
  the PARENT is too late. Put this immediately before the feeder import — and never inside the feeder
  itself, because a LIBRARY must not re-exec or every importer re-execs:
  ```python
  _vpy = "/home/habib/.hermes/venv/bin/python3"
  if os.path.exists(_vpy) and os.path.realpath(sys.executable) != os.path.realpath(_vpy):
      os.execv(_vpy, [_vpy, os.path.abspath(__file__), *sys.argv[1:]])
  ```
  Find the whole affected class in one pass: `grep -ln '^import chromadb\|^from pluto_mempalace_feeder
  import' scripts/*.py`, then check each for the self-heal — only the cron-wired ones can fail
  unattended. A script that imports the feeder without it reports a failure that has nothing to do with
  the work it was asked to do.

**The self-heal guard is NOT proof the fault is live — a mixed-ABI import is a SECOND failure mode
(seen 2026-10-02).** Three jobs (`0959371eec17` chamber refresh, `d941471b7fc8` S&C→MemPalace feed, and
`7e4a2379157d`'s palace leg) went red with `No module named 'pydantic_core._pydantic_core'`: chromadb
resolved from `~/.hermes/venv/lib/python3.13/site-packages` while pydantic resolved from a PM env's
`lib/python3.14/site-packages` — i.e. TWO interpreters' trees on one `sys.path`. That is NOT the plain
`No module named 'chromadb'` red, and it is not cured by adding a `PYTHONPATH` (leakage is what creates
it). **PM dependency-env generation hashes rotate**, so a bootstrap that is clean today can be the one
that mixed yesterday, and the fault self-clears without anyone fixing anything:

1. Confirm the venv itself is healthy: `~/.hermes/venv/bin/python3 -c "import chromadb"` (expect OK on
   the venv's own minor version — 3.13.13 as of 2026-10-02).
2. Re-run the EXACT cron bootstrap and only call it live if it still fails — the `no_agent` path is
   `python <PM venv python3> -c "…sys.path[0:1] = [dirname(script), repo] … exec(compile(...))"`.
   On 2026-10-02 this re-run printed `nothing new to feed` exit 0, so the red was stale, not live.
3. Report the PM env generation dir (`~/.hermes/installs/<install>/environments/<hash>/venv`) from the
   traceback alongside the current one; a differing hash is the explanation.

Still lacking the self-heal as of 2026-10-02: `gumby_mempalace_query.py`, `mempalace_dedup_podcast.py`,
`pluto_mempalace_feeder.py`, `rebuild_drawers.py`, `seed_chambers.py` — none are cron-wired, so they are
safe until one of them is.

Watchdog job `cc76c11d35d2` (daily 06:25) runs the capture audit and is **silent when healthy** —
it speaks only when episodes cannot reach the reader, so the next silent outage announces itself.

The maker must never be its own verifier (P4) — a self-check passes by construction. Use a different
model family for the verify pass than for the extract pass, and keep the raw leg (P1) on
`alexandria-ops` with the curated layer on `alexandria` so the two can be compared.

### Pitfalls

- **A time-window query plus an end-of-run state save is a silent-loss pair — fix both halves.** The chamber refresh (`pluto_chamber_refresh.py`) selected episodes with `created_at > now()-24h` and persisted `podcast_ids` only after the whole loop. So a mid-batch timeout (60 s, later 180 s) discarded the record of everything already fed AND left the remainder to age out of the window unfed: measured 2026-11-18, 10 episodes returned, **1 fed into regulatory-ai, 9 lost permanently**, and the very next run honestly reported "Podcast: No new transcripts to process" — a green line over lost work. Rules: persist the seen-id set after EVERY successful feed (not once at the end), and widen the lookback (7 days) because the id set dedupes — a wide window only re-queries, it never re-feeds. Diagnostic: "0 new" immediately after a run that failed mid-batch is a LOSS signal, not an idle queue; query the source directly for rows created in the last week and diff against the recorded ids. **Recovery:** after the fix, run the refresh once by hand (the widened lookback re-selects exactly the dropped rows), then prove each item landed in the STORE — `scripts/probe_palace_landed.py --chamber <name> --probe "<title fragment>"`. Never accept the refresh's own `✅ Fed N new item(s)` line as evidence: it is a SUBMISSION count. The feeder dedupes on `quote_hash` or exact document text and skips items already present, so a re-run over the same day's research file re-counts those items every time while storing nothing new.
- **`status = 'success'` with zero output is a false green.** An ingest run that reports success while
  writing 0 chunks hides a dead producer for months: assert the stage's own output count and fail
  non-zero on zero. Any "N processed" line must carry the count of what it actually created.
- **An append-only ledger that can go idle belongs in `state/`, never `cache/scratch`.** Scratch has a 24h
  IDLE retention, so a queue that drains deletes its own ledger (2026-11-21: `three_filters.jsonl` pruned
  at 07:40, report returned 1, tick reported a script failure). The router's ledgers now resolve through
  `scripts/podcast_state.py` to `~/.hermes/state/`; a missing ledger is a red condition, a drained queue is
  not. Recovery: `scripts/rebuild_three_filters_ledger.py --date YYYY-MM-DD` (see
  `references/chamber-router.md`).
- **A rolling-window output is not storage.** A JSON/markdown that keeps only the last N days of
  extracted key points discards everything older on every run. If the user expects to ask about an
  episode weeks later, persist one durable record per episode keyed by episode id.
- **Short "transcripts" are YouTube descriptions, not content.** Entries of ~400-1,700 chars are
  shownotes/Shorts, not talk; they cannot yield chunks or key points. Flag them as `transcript_thin`
  rather than counting them as captured.
- **Never match short acronyms with bare substring `ILIKE`.** `transcript_text ILIKE '%AMA%'` matches
  *Amazon* (and "drama", "Kamath"); an episode search that silently returns unrelated rows reads as
  "no such episode". Anchor with a word-boundary regex (`~* '\mAMA\M'`) or search the title.
- **A corpus sweep for a tool or capability name returns PROSE, not captures.** Grepping the vault for
  `semgrep|codeql|trivy|nuclei|promptfoo|garak` hits any note that merely *mentions* the word — biology
  "nuclei", the mineral "pyrite" — and a count of hits reads as "we already captured this framework"
  when we captured nothing. Before reporting coverage, OPEN the top files and check the claim: a capture
  is a note that states what the tool does and how to run it, not a note containing the string.
- **Sweep with ONE ripgrep pass, never a bash loop over `/mnt/c`.** N sequential `grep -r` invocations
  across the 9p vault mount blow the 300 s tool timeout and return nothing (22 terms was enough to do
  it). Use the search tool once with an alternation pattern (`semgrep|codeql|…`) and `output_mode=count` —
  a single traversal, sorted by hit count, which is also the signal you actually wanted.
- **Aggregate-in-`GROUP BY` fails in psql.** `to_char(created_at,'YYYY-MM') || count(*) ... GROUP BY 1`
  errors with "aggregate functions are not allowed in GROUP BY"; bucket in a subquery and concatenate
  outside it.
- **`created_at` is UTC — never judge "did today's ingest run" with `created_at::date = current_date`.**
  The 04:00 AEST ingest lands on the PREVIOUS UTC date (04:52 AEST = 18:52 UTC), so a perfectly healthy
  run reads as **0 inserted today** and the newest row looks a day old. Compare against a window
  (`created_at > now() - interval '12 hours'`) or state the timezone. The failure mode is nasty because
  it looks EXACTLY like a dead ingest — the tie-breaker is the run LOG (per-show `New: N episodes`),
  which is in local time and shows the work that landed.

### The maker/checker verifier (`podcast_capture_verify.py`)

`python3 ~/.hermes/scripts/podcast_capture_verify.py [--episode-id N | --since DAYS | --limit N]`
(runs daily at 05:35 via `podcast_capture_verify_daily.sh`, job `4ef6e889e8d6`).

| Pass | Model | Job |
|---|---|---|
| MAKER | `deepseek-flash` (DeepSeek direct) | 6-14 key points, each with a **verbatim quote** + context |
| CHECKER | `qwen/qwen3.8-flash` (OpenRouter, fallback `google/gemini-3.8-flash`) | per point: quote verbatim? claim supported? **plus the point of the whole exercise — what is MISSING** |
| MAKER round 2 | `deepseek-flash` | returns **only the missing points** (ask for the merged list and the JSON comes back truncated) |
| verdict | code | `locked` only if every point passes the token-window check AND no material point is missing; otherwise `needs_human` |

Measured 2026-09-26 on a 24.6k-char episode: **$0.005-0.010 per episode**, ~2-4 min. Qwen is
~8x cheaper than Gemini on output ($0.47 vs $3.75 per 1M); Gemini runs as the fallback because Qwen
upstream rate-limits (HTTP 429) intermittently. The model actually used is stored per episode
(`checker_model`), so verification provenance is never ambiguous.

- **Size the daily batch to the cron timeout, not to the episode count.** `podcast_capture_verify_daily.sh`
  ran `--since 10 --limit 60` in Sep 2026 (now `--limit 12 --deadline 6300` under `timeout 6900`); at the measured 2-4 min per episode that is a 2-4 HOUR job, so the first
  live run (2026-09-27) was killed by the 7200s cron timeout having locked nothing — a red job that looks
  like a broken verifier but is only an oversized batch. Cap the pass at what fits comfortably (roughly
  20-25 episodes / 60-90 min), or bound the wrapper with `timeout <secs>` so it exits with a partial
  result and a readable message instead of being killed mid-run. Locking is per-episode in
  `capture_ledger`, so a short run is always safely resumable.

**Why the vendor split matters — with the receipt.** On the first full run the DeepSeek maker produced
14 points; the independent checker accepted all 14 quotes and then listed **3 material points the maker
had missed** (Iger's crisis-leadership posture, autocrat/democrat decision balance, quality-vs-volume).
A self-check would have passed by construction.

**Pitfalls that cost real debugging time:**

- **DeepSeek spends the budget on `reasoning_content` first.** With `max_tokens` too small the call
  returns an **empty `content`** and `finish_reason=length` — which reads as "the model said nothing".
  Allow 3 attempts with 8k → 16k → 32k, and treat empty content as retryable, not as an answer.
- **`str.format()` on a prompt containing JSON braces raises `KeyError: '"points"'`.** Use
  `.replace("{transcript}", ...)` instead of `.format()`.
- **`podcast_kb_query.run_sql()` returns the raw stdout TEXT, not rows.** The splitting version lives in
  `podcast_chunker.py`. Iterating the helper's return value walks the string one CHARACTER at a time and
  silently yields digit-characters as "rows" (it reported *54 episodes* for a single-episode query).
  Wrap it: `[line.split("|||") for line in raw.strip().splitlines()]`.
- **A character-exact verbatim check cries wolf.** Models normalise curly quotes/dashes and YouTube
  captions carry speaker labels mid-quote, so compare **word-token windows** (a contiguous 12-word
  window must appear in the transcript) after folding typography to ASCII. A char comparison rejected 6
  genuinely-verbatim quotes out of 14.
- **The length floor must run AFTER the substring test, and stutters/punctuation must be folded
  (2026-11-02).** `quote_verified()` used to reject any quote under 40 chars *before* checking it, so a
  genuine 38-char line ("The best marketers are allergic to AI.") was published as unverified, and a
  speaker stutter ("my my thesis") broke the substring match on another. Both were reported as
  *fabrication* when they were verifier artefacts — the metric then understates fidelity and invites
  someone to "fix" a correct extractor. Order is now: verbatim (>= 20 chars) → stutter-collapsed →
  punctuation-stripped → word-window prefixes → fail. Keep a negative control in the test
  (an invented sentence must still return `NOT FOUND`).
- **`\copy ... from stdin` swallows every SQL statement after it** in the same psql session, and a TEMP
  staging table dies with the session. Stage into a permanent table and `\copy` from a FILE.
- **Transcripts contain newlines** (154 episodes do). A `|`-delimited or line-per-row psql read breaks on
  them: transfer `json_build_object(...)::text` (escapes newlines) and split rows on the separator only.
- **Sub-$0.01 is the right order of magnitude for embeddings too:** `text-embedding-3-small` is $0.02/1M
  tokens; a 50k-char episode was 13,354 tokens ≈ $0.00027. A 1,169-episode backfill is pennies.

### Transcript integrity: a transcript can exist and still be a fragment

`scripts/podcast_transcript_integrity.py` fetches each video's real duration and compares the stored text
against this corpus's own speech rate (**~1,100 chars per minute**; measured 981-1,225 across complete
episodes). Classes: `ok` · `clip` (video < 180s — a short transcript is CORRECT, not a loss) ·
`LOSS` (fragment) · `nodef` (couldn't judge — never counted as OK).

Found on first run: **165 fragments, all in episode ids 1-508** (an older ingest era) — e.g. a 2h48m
episode holding 5,000 chars (2.7%), a 77-minute episode holding 1,784 chars. Damage is confined to the
early ids, so check ids first before assuming the current path is broken.

**Repair (`podcast_transcript_repair.py`, driven by `podcast_repair_retry.sh`):** re-fetch the best
English track (manual before auto-generated), accept ONLY if the new text is >= 1.5x stored and >= 2,000
chars, then **clear that episode's chunks** so the chunker rebuilds them — the chunker selects chunkless
rows only, so stale chunks from the fragment would otherwise survive forever. Never overwrite with a
shorter text: leave it and log it, so the fragment stays visible.

**NEVER parallelise YouTube scraping.** Six concurrent shards earned **HTTP 429** on the watch page and
`IpBlocked` on the transcript endpoint, plus yt-dlp's "Sign in to confirm you're not a bot" — 143 rows
got poisoned as `unrecoverable` before this was caught. Cap concurrency at 1-2, pace with a delay, and
treat `IpBlocked` / 429 / "Sign in" as **retry later** (abort the run after 3 consecutive strikes) —
never as "no transcript available". A blocked IP also breaks the nightly ingest fallback (yt-dlp), so
re-check access before the 4:00 AM job.

### A podcast row can silently watch the WRONG channel

`podcast_kb.podcasts` id=5 was named **"Moonshots Podcast"** while its handle was **`@moonshotsclips`** —
a clips channel (last upload 2026-08-05) rather than the main show, so ingest stopped while the podcast
kept publishing. This is why the AMA material never arrived at all.

**An odd TITLE is not evidence of a wrong channel — read the transcript head first.** Acquired publishes
its main episodes as `… (Audio)` uploads, so rows like `Seinfeld - Full Episode (Audio)` look like junk
but open with the hosts talking to "David" about researching the episode; the ~1,000-char rows with the
same shape are its YouTube Shorts (descriptions, classified thin). Confirm with the first 300 chars of
`transcript_text` plus the show's normal duration before calling a row wrong-channel ingest.

**Check when a show goes quiet:** compare the newest episode's **duration** against what that show normally
publishes. 8-15 minute "episodes" from a 60-90 minute show means you are watching its clips channel.
Verify `youtube_handle` identity, not just the display name.

**Resolve handle → channel_id without the watch page** (the watch page is the first thing a rate limit
kills; the listing path keeps working):

```bash
/tmp/podcast_venv/bin/yt-dlp --flat-playlist --playlist-end 1 --no-warnings \
  --print '%(channel_id)s|%(title).60s' "https://www.youtube.com/@HANDLE/videos"
```

`scripts/survey_channels.sh HANDLE...` does this for a list of candidates and prints the newest three
titles per handle — use it before inserting a row, so the handle is confirmed to be the SHOW and not a
clips/archive/namesake channel.

**Repointing vs replacing — a data-integrity decision, not a rename.** When a row turns out to watch a
clips channel, do NOT repoint that row at the main channel: the row already owns episodes that were
*correctly* captured as clips, and repointing retro-labels them as full episodes and breaks the
attribution of anything already verified from them. Instead **rename the row to what it actually is**
(e.g. `Moonshots Clips`) and **INSERT a new row** for the real show. Both stay in the table; the audit's
per-show view then reads honestly. Generalise: a row's `name` is provenance — changing what a row points
at invalidates every episode already attached to it.

### Curation gate: only `locked` reaches Alexandria

`scripts/podcast_curated_export.py` (job `b0826b3b4123`, 06:10) reads `podcast_kb.capture_ledger` and
publishes **only `status='locked'` rows** into `~/.hermes/mempalace-inputs/`, which the 06:15 vault sync
carries into `alexandria/vault/inputs`. It always states the unverified count, so a gap reads as
*unverified: N*, never as "nothing important in that episode". Silent when it curated nothing.

### The vault podcast tree and its lens views (`podcast_alexandria_export.py`)

`alexandria_sync.py` runs this export before its commit. It writes `vault/podcasts/` in the vault: one
canonical note per episode, `index/` (by-show, by-lens, coverage) and `lenses/<lens>/<YYYY-MM-DD>.md`
views built from the router sidecars. Nothing else reads the lens files — they are a derived, regenerable
projection, which is what makes them safe to exclude from git.

- **Lens views are partitioned DAILY, never monthly.** A monthly rollup grows without bound: one month of
the `general` lens reached 102 MiB and exceeded GitHub's 100 MiB per-file push limit, so EVERY vault sync
was rejected (`GH001: Large files detected`) while the commits piled up local-only. The lens dir is now
gitignored and untracked (`/vault/podcasts/lenses/`) and each file is bounded by one day of episodes.
- **The export is slow by nature** — it walks thousands of episode notes over the 9p mount, so a 260 s
foreground run does not finish. Run it via `alexandria_sync.py` (which allows 900 s) or in the background
with `notify`; do not conclude it is broken because a short run prints nothing.
- **Changing a derived artefact's partition requires a reconciliation proof.** After switching a rollup
from month to day, sum the new files' item counts and compare against the old file's own stated total —
they must match EXACTLY — and only then delete the old artefact. A migration that silently drops items
produces the same clean-looking directory as a correct one, and the old file is the only witness.

### Verifying the corpus without wasting money

`scripts/podcast_verify_backfill.sh WORKERS LIMIT SINCE_DAYS` runs the maker/checker across many episodes in
parallel; it uses `--list-pending --clean-only`, which **excludes fragments and unjudged rows**, so money is
never spent verifying a transcript that is about to be re-fetched (a fragment would be verified, marked
needs_human, and then invalidated by the repair anyway). Measured: ~$0.005-0.010 and 2-4 min per episode.

### Chamber router, free-tier routing, and the three stores

Moved to `references/chamber-routing-and-stores.md` (2026-10-11) to keep this file under the 100,000-char
ceiling. That reference holds the chamber-router build + calibration rules, the free-tier pacing model
(`podcast_free_router_stagger.sh`), and the three-stores / palace CONTRACT (queue honesty, NAMED-exception
rule, reconcile invariants). Load it before touching routing, spend, or the mempalace sync path.

#### Chamber feed livelock — a stalled inbox is not a slow inbox (2026-12-06)

The palace chambers (`podcast-knowledge` / `-australia` / `-projects`) are fed by the 5-minute
`mempalace_watcher.py` (`5678a363ce3b`), which slices each input into 400-finding chunks under a
240 s per-run budget. It does NOT persist a chunk offset: an oversized file needs more chunks than
fit in one run, the run returns `status: failed` and writes no `.done` marker, and the next run
starts again at chunk 1. Those first 400 findings are already in the chamber, so every retry reports
`findings_stored=400, findings_skipped_dedup=400, findings_added=0` — no error, no progress.
Measured 2026-12-06: `podcast-filter1-general-2026-09-29` = 3,803 findings / 10 chunks / only 3
complete; 564 files in the inbox, 177 with no marker back to September; `podcast-knowledge` newest
doc 2026-11-24, which tripped the health check (`0e14d2e1095f`) and the chain's `palace` leg.
**Triage a stale chamber by `findings_added`, never by `findings_stored`** — a healthy feed adds; a
livelocked one only re-reads. Fix = per-file chunk-offset persistence (or a per-run budget sized for
the largest file). Do not mark files done to "unblock" the queue: that discards the unread chunks.


## Lenny's Podcast — Credential Integration

Lenny Rachitsky's podcast does deep interviews on product, growth, and AI. Haris has elevated "insider" access (may include private RSS feed, premium content, or early transcript access). Channel discovery is blocked until the credential format is confirmed — flag to Haris to provide the private RSS URL or credential location. Store credential reference at `~/.hermes/research_outputs/.lenny_credentials.md`.

## Portfolio Cross-Reference

When the daily learning cron surfaces a podcast framework, connect it to Haris's portfolio:

| Framework Theme | Portfolio Project |
|----------------|-------------------|
| CGT, taxation, exits | ExitLens AU |
| PSP, payments licensing | PayLicence AU |
| AI governance, agent security | FinAI File AU |
| AML, AUSTRAC, compliance | AML Hive |
| Digital assets, DLT, crypto | TokenPilot AU |
| Cloud infrastructure | CloudProof AU |
| Market operations | Tapease |

### Daily Monitoring Cron

A dedicated cron monitors all tracked podcast YouTube channels for new episodes, downloads transcripts, and stores to Supabase. **Type:** `no_agent: true` script (June 12, 2026 — was LLM-driven, fixed broken pipe by converting to script mode).

**Schedule:** Daily 4:00 AM AEST (`0 4 * * *`) — first job in the chain, 1+ hours before briefing
**Job ID:** `d4d77c41f6c0`
**Type:** `no_agent: true` script — runs as standalone Python, no LLM dependency
**Timeout:** 3600s (set via `cron.script_timeout_seconds` in config.yaml — was 120s, causing 9 days of silent failures)
**Verification:** Jun 14 test: all 16 channels scanned, **12 episodes ingested in 872 seconds, 0 errors**. Worst-case runtime ~15 min, but the script is rate-limited (5s between episodes, 3s between shows) so headroom is adequate.

### Podcast Chunking — restored as `bc60994e5592` (04:30 daily, fail-closed)
**Schedule:** Daily 04:30 AEST. **Job ID:** `bc60994e5592` — `no_agent` script running `podcast_chunker.py`.

History: the original job `79c8ad5b9465` was deleted in June 2026 and documented at the time as
"removed for stability". **That framing was wrong and cost 3.5 months of capture**: the producer did not
become unstable, it HUNG on a non-advancing loop in `chunk_text()`, and the removal left every consumer
(the daily-learning `>= 8` chunks filter, `hybrid_search()`, the insight extractor) permanently starved.
Treat the old wording as a lesson in how a plausible-sounding reason for a prune hides an unfixed defect:
when a job is removed, record what its OUTPUT consumers do next, or the outage arrives silently months
later. Full root cause and the regression test: "The 3.5-month outage was a HANG, not a prune".

### Podcast Insight Extractor (feeds BOTH synthesis AND morning briefing)
**Schedule:** Daily 5:02 AM AEST (`2 5 * * *`) — after ingestion, before synthesis
**Job ID:** `67319a9b2606`
**Delivery:** `origin` (June 12, 2026) — sent directly to Telegram AND saved to `research_outputs/`

Queries Supabase for episodes from last 3 days, extracts key themes/frameworks/quotes, writes to `~/.hermes/research_outputs/podcast_insights.json`. **Two consumers pick up this file:**
1. **Cross-Chamber Synthesis (5:10 AM)** — uses themes for cross-domain pattern detection
2. **Briefing Improver (5:20 AM)** — reads directly, adds dedicated 🎧 Podcast Insights section to morning briefing with portfolio mapping via `_map_podcast_connections()` in `briefing_improver.py`

**Portfolio mapping for the briefing:** Connection strings like `"FinAI/AI-gov - description"` are parsed and mapped to portfolio projects via keyword matching (FinAI→FinAI File AU, ExitLens→ExitLens AU, etc.). If you change the connection string format, update both the extractor AND `_map_podcast_connections()` in `briefing_improver.py`.

**Runner (current):** `python3 ~/.hermes/scripts/podcast_insights_daily.py` — Supabase window query →
keyword-dense transcript sampling (~30k chars/ep) → parallel DeepSeek Flash extraction → verbatim quote
verification against stored transcripts → md + json. `--publish` re-publishes from `/tmp/podcast_insights_raw.json`
and re-verifies quotes (no LLM calls).

**Empty-row repair:** a long multi-talk compilation can come back with a *parseable but entirely empty* JSON
(`error: null`, log line `ok`, blank Key Theme in the md). Re-extract it block-wise — coverage instead of
density — with `python3 ~/.hermes/scripts/podcast_insights_re_extract.py <youtube_id> [--empty] [--publish]`
(promoted from the 2026-10-17 AI Engineer NYC `jiUC6IUMdvc` repair; `--empty` auto-selects blank rows in the
raw snapshot). See `references/insight-extractor-workflow.md`.

Optional curation layer `/tmp/podcast_insights_overrides.json`
(quote selection, project-label normalisation, rationale completion) is auto-applied at publish and archived
per-day so it cannot bleed across runs. The `new_since_last_run` / 🆕 baseline resolves defensively
(a publish timestamp from today is ignored → the raw snapshot's `prev_run_cutoff` on a same-day re-run →
a rolling 24h cutoff), so a hand-edit or a re-run can no longer silently mark everything as "not new" —
see `references/insight-extractor-workflow.md`.

**Portfolio mapping for the briefing:** Connection strings like `"FinAI/AI-gov - description"` are parsed and mapped to portfolio projects via keyword matching (FinAI→FinAI File AU, ExitLens→ExitLens AU, etc.). If you change the connection string format, update both the extractor AND `_map_podcast_connections()` in `briefing_improver.py`.

**Full workflow documented at:** `references/insight-extractor-workflow.md` — rewritten 2026-09-20: pipeline
position with live cron timings, runner/CLI, curation-layer keys and rules, known extractor defects + fixes,
post-run verification checklist, recent run metrics. (The older Claude-era steps in git history are historical.)

**State tracking:** `~/.hermes/research_outputs/.podcast_monitor_state.json` belongs to the **INGESTOR**
(new/blocked/backlog counters — overwriting it destroys ingest state; it has not been written since
June 2026). The INSIGHT EXTRACTOR keeps its own state elsewhere: `generated_at` in
`podcast_insights.json` and the `prev_run_cutoff` field in `/tmp/podcast_insights_raw.json`. There is no
separate extractor state file to update.

## YouTube Data API v3 — Live (June 14, 2026)

The YouTube Data API v3 wrapper (`scripts/youtube_api_wrapper.py`) is **live with an API key.** Key added to WSL `~/.hermes/.env` on June 14.

**Ingestion cron restored:** `d4d77c41f6c0` at 4:00 AM AEST daily (`no_agent`, script: `podcast_ingestor.py`)

**What changed:**
1. `list_channel_videos()` — now tries YouTube API first (search_channel → playlistItems.list), falls back to yt-dlp
2. `download_transcript()` — updated to use `YouTubeTranscriptApi()` instance + `.fetch()` (new v2 API, works, not IP-blocked)
3. The ingestor auto-detects `YOUTUBE_DATA_API_KEY` in the environment — no code changes needed when key is present

**Cron jobs (current):**
| Job ID | Name | Schedule | Purpose |
|--------|------|----------|---------|
| `d4d77c41f6c0` | Podcast KB Ingestion | 4:00 AM AEST daily | YouTube API + transcript download |
| `67319a9b2606` | Podcast Insight Extractor | 5:02 AM AEST daily | Extract insights for briefing |
| `0fb6bf47f704` | Daily Learning | 6:15 AM AEST | Random episode → teach + quiz |

**Testing:** Verified June 14 — @aiDotEngineer channel search OK, video listing OK, transcript download OK (599 entries, 20K chars). First run ingested Acquired SpaceX episode.

- **Python buffers stdout — background processes go silent.** Running `python3 scripts/podcast_ingestor.py` in background mode produces ZERO output (even after 4+ minutes with psql and yt-dlp working fine). Even `-u` (unbuffered) doesn't fix it — the Hermes process manager captures background stdout differently. **The workaround: run in foreground with a generous timeout, using smaller chunks (e.g. `--limit 40`) to stay under the 600s foreground cap.** Each episode takes ~8-12s, so `--limit 40` = ~5-7 minutes. Chain multiple foreground runs to process a large backlog.

- **`youtube-transcript-api` may be MISSING even when the venv exists.** The rebuild command `pip install yt-dlp youtube-transcript-api psycopg2-binary` should install all three, but the venv may have been created before `youtube-transcript-api` was added to the requirements. **ALWAYS verify:** run `/tmp/podcast_venv/bin/python3 -c "import youtube_transcript_api; print('OK')"`. If it fails, reinstall. This was the root cause of silent transcript failures from June 7–12, 2026 — the script was running, listing channels, but returning None for every transcript download because the library was absent.

- **`/tmp/podcast_venv` evaporates — NOT just on reboot.** `/tmp` is cleared on system restart AND can be cleaned by systemd-tmpfiles or other mechanisms on long-running systems (confirmed: venv disappeared after 10-day uptime, June 15, 2026). When the venv is missing, rebuild it:
  ```bash
  python3 -m venv /tmp/podcast_venv && /tmp/podcast_venv/bin/pip install yt-dlp youtube-transcript-api psycopg2-binary
  ```
  **Verify:** `/tmp/podcast_venv/bin/yt-dlp --version` and `/tmp/podcast_venv/bin/python3 -c "import youtube_transcript_api; print('OK')"`.
  The script hardcodes `/tmp/podcast_venv/bin/yt-dlp` and `/tmp/podcast_venv/bin/python3` — if the venv is gone, the script fails with "No such file or directory."
  **Daily maintenance should check this.** Include in the daily maintenance health check: `ls /tmp/podcast_venv/bin/yt-dlp || rebuild`. Moving to a persistent location (`~/.hermes/venvs/podcast/`) would eliminate this recurring failure mode.

- **yt-dlp without --flat-playlist times out.** Must use two-phase approach. The `--playlist-end N` flag forces full metadata crawl which hits 60s timeout → 0 results.

- **Double `@` in YouTube URLs returns 0 results silently.** DB stores handles with `@` prefix (`@allin`). If URL construction adds another `@`, you get `https://www.youtube.com/@@allin` — yt-dlp returns empty output with zero errors. Always `.lstrip('@')` before constructing channel URLs. This took 3 pipeline runs to diagnose (June 4, 2026).

- **ON CONFLICT target must match the unique constraint.** The `podcasts` table has a unique constraint on `name`, NOT on `youtube_handle`. Using `ON CONFLICT (youtube_handle)` fails with "there is no unique or exclusion constraint matching the ON CONFLICT specification." Use `ON CONFLICT (name)` for upserts, or check for existence with a SELECT first (June 6, 2026).

- **YouTube channel handles can be wrong.** `@allinpodcast` is a D&D channel, `@allin` is the All-In Podcast with Chamath/Sacks/Calacanis/Friedberg. Always verify with yt-dlp test fetch before registering.

### YouTube transcript blocking — WORKAROUND FOUND (June 9, 2026)

- **The timedtext API is PERSISTENTLY blocked.** All methods return 429 regardless of cookies, auth headers, or TLS fingerprinting. The block has been active since at least June 8, 2026.

- **WORKAROUND: Audio download + local whisper transcription.** YouTube's video/audio CDN is on a DIFFERENT rate limit from the timedtext API. Audio downloads work reliably even when transcripts are blocked.

- **Production pipeline:** `/tmp/aie_whisper_ingest.py` — full automated pipeline:
  1. yt-dlp (web client) downloads format 140 (m4a audio) — only endpoint that works
  2. ffmpeg (Windows binary) converts to 16kHz mono WAV
  3. faster-whisper tiny model transcribes at 35-52x realtime
  4. Feeds to MemPalace chamber via `/home/habib/.hermes/venv/bin/python3`
  
- **Usage:** `python3 /tmp/aie_whisper_ingest.py [OFFSET] [LIMIT]` (LIMIT=0 for all remaining)
- **Dependencies:** faster-whisper in `/tmp/podcast_venv/`, chromadb in `/home/habib/.hermes/venv/`, ffmpeg at Windows path
- **Speed:** ~35-40s per 20-minute episode. 372 episodes = ~4 hours.
- **Results (June 9, 2026):** 339/372 AI Engineer episodes ingested. 33 failed (download timeouts on very long episodes >2 hours).
- **Progress tracking:** `/tmp/aie_progress.json` — resume-safe, saves after each episode.

- **Methods that FAIL while an IP block is active — re-test, do not permanently avoid:** the block is
time-boxed, so these are symptoms of the window, not dead ends. If auto-captions 429, wait and retry
later in the day rather than concluding the endpoint is unusable forever.
  - `youtube-transcript-api`: returns "YouTube is blocking requests from your IP"
  - `yt-dlp --write-auto-subs`: HTTP Error 429: Too Many Requests  
  - `yt-dlp` with `--extractor-args "youtube:player_client=android"`: HTTP Error 429
  - INNERTUBE `get_transcript`: "Precondition check failed"
  - Timedtext API with SAPISIDHASH auth: still 429

- **SAPISIDHASH Cookie Auth:** Still works for INNERTUBE player API (metadata) but timedtext is separately rate-limited. Useful for getting video titles/metadata, not transcripts.

- **Repair script:** `~/.hermes/scripts/podcast_repair_transcripts.py` — re-downloads transcripts for episodes where `transcript_text LIKE '%YouTube is blocking%'`. Run manually after cookies are available.

### Database / connection pitfalls

- **Supabase ap-southeast-2 is IPv6-only for direct connections.** Always use the pooler endpoint. The DIRECT_URL may not resolve from WSL — use `aws-1-ap-southeast-2.pooler.supabase.com` explicitly.

- **pgvector IVFFlat needs data.** The index was created with `lists=100` but warns on empty tables. It auto-optimizes as data grows.

- **Password with `!` breaks bash.** The Supabase password contains `!` (bash history expansion). Always use Python's subprocess or single-quote the password.

- **HEREDOCs time out in terminal().** For any pipeline that pipes to himalaya or other CLI tools, use the file-based pipe pattern: write to temp file → `cat file | command`.

### Other

- **`youtube_api_wrapper.py` knows about the API key from env** — when `YOUTUBE_DATA_API_KEY` is set in the environment, it auto-switches to API mode. No code changes needed. Add the key to `.env` and the next script run uses API calls.
- **YouTube Data API v3 quota is 10,000 units/day free.** Our pipeline needs ~3,915. The `YouTubeAPI.get_quota_estimate(num_videos)` method helps stay under budget. Monitor usage in Google Cloud Console.
- **YouTube handles with `@` prefix** — The DB stores handles WITH the `@`. The `YouTubeAPI.search_channel()` does `.lstrip('@')` internally. No double-`@` bug, unlike the yt-dlp approach.

- **Quiz question quality matters.** Questions must test understanding, not recall. Good: "Why is GDP fundamentally broken in the age of AI?" Bad: "What are the six dimensions of personhood?"

- **Only Moonshots has frameworks — daily learning query always returns Moonshots.** As of July 2026, the `frameworks[]` column is populated for 15/20 Moonshots episodes but **0 episodes across all 14 other podcasts** (Lenny's, AI Engineer, Acquired, My First Million, a16z, All-In, Prof G, Knowledge Project, HBR IdeaCast, Logan Bartlett, We Study Billionaires, a16z Crypto, Masters of Scale, Silicon Valley Girl). — daily learning query always returns Moonshots.** As of July 2026, the `frameworks[]` column is populated for 15/20 Moonshots episodes but **0 episodes across all 14 other podcasts** (Lenny's, AI Engineer, Acquired, My First Million, a16z, All-In, Prof G, Knowledge Project, HBR IdeaCast, Logan Bartlett, We Study Billionaires, a16z Crypto, Masters of Scale, Silicon Valley Girl). The daily learning cron query filters on `frameworks IS NOT NULL AND array_length(frameworks, 1) > 0`, so `ORDER BY RANDOM()` will ALWAYS return Moonshots. This breaks the "alternate podcasts — don't repeat the same show two days in a row" rule.
  **Workaround:** Query non-Moonshots episodes by transcript availability instead, then manually extract the concept from the transcript text:
  ```sql
  SELECT p.name, e.title, e.published_date, LEFT(e.transcript_text, 6000) as preview, e.key_quotes
  FROM podcast_kb.episodes e JOIN podcast_kb.podcasts p ON e.podcast_id = p.id
  WHERE e.transcript_text IS NOT NULL AND p.name != 'Moonshots Podcast'
  ORDER BY RANDOM() LIMIT 1;
  ```
  Read the transcript preview, identify the core framework/idea, and compose the daily learning from scratch. This uses more agent tokens but produces diverse, cross-podcast learning sessions. The long-term fix is to populate `frameworks[]` for all podcasts — either via the insight extractor cron (`67319a9b2606`) or a dedicated backfill script.

- **youtube-transcript-api v1.2.4 API changed from older versions.** Don't use `YouTubeTranscriptApi.get_transcript()` (doesn't exist). Use: `api = YouTubeTranscriptApi(); result = api.fetch(video_id)`. The `fetch()` method returns `FetchedTranscriptSnippet` objects with `.text`, `.start`, `.duration`. See `fetch_transcript.py` for canonical usage.

## Adding a New Podcast

**Answer requests for "what else covers this?" with VERIFIED candidates, not a list of names.** Survey
them live and report only the handles that answered, each with what it actually publishes:

```bash
bash ~/.hermes/skills/research/podcast-knowledge-base/scripts/survey_channels.sh HANDLE1 HANDLE2 ...
```

Group the findings by which lens they feed (frontier AI / startups-VC / payments-fintech / the
portfolio's own domains), and **state the marginal cost before adding any of them**: each new show is
roughly its upload rate per day, and every episode carries the measured verify+route cost. A fleet of
candidate channels is a recurring-bill decision, so offer a tiered recommendation (a small high-signal
core set vs the high-volume reaction channels) and let the user pick.

**Not every domain has a YouTube presence — check before inventing a row.** Australian regulators
(AUSTRAC, APRA, the RBA) publish on their own websites/PDFs and have no channel to watch. For a lens
whose sources are documents, the answer is the web/regulatory ingestion path, not a podcast row; say so
explicitly rather than adding a row that will never produce an episode.

1. Find the YouTube channel handle and ID:
```bash
curl -sL -A "Mozilla/5.0" "https://www.youtube.com/@HANDLE" | grep -oP 'channel_id=([a-zA-Z0-9_-]+)' | head -1
# preferred — works even while the watch page is rate-limited:
/tmp/podcast_venv/bin/yt-dlp --flat-playlist --playlist-end 1 --no-warnings \
  --print '%(channel_id)s' "https://www.youtube.com/@HANDLE/videos"
```

2. Register in Supabase. The unique constraint is on `name`, but **`id` has no working default or sequence** — a plain INSERT that omits `id` fails with `duplicate key value violates unique constraint "podcasts_pkey"` as soon as the table has rows. Compute the id and make the insert idempotent on the handle/channel instead of on the name:
```sql
with base as (select coalesce(max(id),0) as m from podcast_kb.podcasts),
vals(name,handle,cid,tier,cat,rel) as (values
  ('Podcast Name','@handle','UC...',1,'Category',0.60)
)
insert into podcast_kb.podcasts (id,name,youtube_handle,channel_id,tier,category,relevance_au)
select base.m + row_number() over (order by v.name), v.name, v.handle, v.cid, v.tier, v.cat, v.rel
from vals v, base
where not exists (select 1 from podcast_kb.podcasts p
                  where p.youtube_handle = v.handle or p.channel_id = v.cid);
```
Batch every channel from one request into that single `values` list: one transaction, and re-running it is a no-op. Never repoint an existing row at a different channel to "fix" a wrong handle — rename that row to what it actually watched and insert a new one (see "A podcast row can silently watch the WRONG channel").

3. Run ingestion:
```bash
/tmp/podcast_venv/bin/python3 /home/habib/.hermes/scripts/podcast_ingestor.py
```

To backfill just the sources you added, use the targeted per-channel ingest
(`podcast_ingest_channels.py <handle>...`) instead of a full-corpus sweep — it retries until transcripts
unblock. **A newly-added row produces NO episodes until transcripts are reachable**: if `IpBlocked`/429
is active (see "Transcript integrity"), the row is registered and waiting, so say *registered, waiting on
transcript access* rather than reporting the channel as captured; the nightly 04:00 ingest collects it
automatically once access returns.

**Give every ingest/repair CLI an argparse with `--dry-run`.** A script that reads source names as bare
positional args treats an unrecognised flag (`--help`, `--limit`) as a source name and **starts the
work** — you get a live ingest instead of usage text.

## Reference Files
- `scripts/probe_palace_landed.py` — prove an item actually landed in a MemPalace chamber (the refresher's "Fed N" line is a submission count; the feeder dedupes and skips silently). Run on `~/.hermes/venv/bin/python3`.
- `scripts/survey_channels.sh` — live vetting of candidate channels before adding a row (prints each handle's channel_id + 3 newest titles, or NOT FOUND)
- `references/supabase-schema.md` — Complete DDL for the podcast_kb schema (all 6 tables, indexes, hybrid_search function)
- `references/podcast-directory-full.md` — All 31 tracked podcasts with YouTube handles, channel IDs, tiers, and RSS feed status
- `references/youtube-cookies-export.md` — How to export YouTube cookies from Chrome (June 2026)
- `references/yt-dlp-android-transcript.md` — Android client workaround for n challenge bypass (June 8, 2026)
- `references/aie-ingestion-log.md` — AI Engineer ingestion session log (June 8, 2026)
- `references/capture-chain-audit.md` — the capture chain (episode → transcript → chunks → insights → curated), the coverage queries, the audit script's output fields, and the gate set a repair must satisfy
- `references/insight-extractor-workflow.md` — Full podcast insight extractor workflow: extraction steps, 7-project portfolio mapping, dual-consumer pattern, production track record. (The June 2026 Claude-era draft — incl. the 8-macro-trend methodology — is archived as `insight-extractor-workflow-june2026.md`.)
- `references/youtube-data-api-setup.md` — YouTube Data API v3 setup and quota reference
- `references/youtube-sapisidhash-auth.md` — YouTube cookie + SAPISIDHASH auth workaround for transcript fetching
- `references/chamber-routing-and-stores.md` — chamber router (build + calibration rules), free-tier pacing/routing model, and the three-stores / palace CONTRACT (queue honesty, NAMED-exception rule, reconcile invariants). Extracted 2026-10-11 to clear the 100k SKILL.md ceiling.
- `references/scanning-status-report.md` — answering "is the YouTube scanning still running and what did it produce?": the funnel from run logs, the API→yt-dlp fallback health tell, where the insight output lands, and the coverage caveat to state with it
- `references/transcript-sources-and-fallback.md` — where to get a transcript or summary when the KB is stale (podscripts.co / finance.biggo.com / Apple-Podbean), the freshness query to run first, and the quote-attribution rules (confirm the speaker; check the on-record wording before repeating a paraphrase)
- `references/single-talk-intake.md` — end-to-end for one supplied video: fetch, cheap structure analysis of a 100k-char transcript (term census → 9-window sampling → ordinal extraction), vault frontmatter/body contract, Notion and Honcho landing, and the read-back checklist

## The daily pipeline (the chain, and the thing that asserts it)

The chain runs as time-sequenced legs. Each leg is a separate cron, which is the failure mode it
also creates: on 2026-09-29 an audit found FIVE legs red, one for 11 days, and nothing surfaced it —
a dead leg looks identical to an idle one when every leg reports only to itself.

   04:00  d4d77c41f6c0  ingest    episodes + transcripts -> Supabase podcast_kb
   04:30  bc60994e5592  chunk     embed chunks into podcast_kb (pgvector)
   every 2h  e736e32679ab  route  three filters on the DeepSeek-DIRECT lane (40 eps/tick)
   05:35  4ef6e889e8d6  verify    maker(deepseek-flash) / checker(qwen3.8-flash, OpenRouter)
   06:10  b0826b3b4123  export    curated export
   every 5m  5678a363ce3b  feed   mempalace_watcher -> vector chambers
   6-hourly  fc726783497f  sync   alexandria
   09:00  7e4a2379157d  ASSERT   podcast_pipeline_daily.py  <-- the only job that judges the CHAIN

**Assert the chain, not the legs.** `podcast_pipeline_daily.py` is a watchdog: silent when every leg
ran inside its cadence AND its effect exists, one block + exit 1 otherwise. Freshness alone is not
evidence — the Aug 2026 silent failure had every cron reporting ok while writes journalled
`result:null`. So it also runs reconcile + health and checks the palace for a routed-count regression.
**Never quiet a failing leg by adding it to an accepted baseline**: fix the leg, or record an explicit
named exception with a reason.

**Why reconcile/health crons are paused:** they are now CHECKS INSIDE the orchestrator, so there is one
consolidated status instead of three independent ones. Re-run them manually when investigating.

### Cost: the VERIFY leg, not the router, is the spend

Measured 2026-09-29. The router (the leg that actually PRODUCES the knowledge) costs ~$0.0026/episode.
The verify gate costs up to **~$0.017/episode** — roughly 6x more — because its cost is dominated by
INPUT: it sends the transcript (up to `MAKER_TRANSCRIPT_CAP`) to BOTH the maker and then the checker on
a DIFFERENT provider (qwen3.8 via OpenRouter). It is therefore the OpenRouter spend driver, not routing.

Two consequences measured the same day:
- **120000-char cap is too generous for a daily gate.** A 98,742-char episode (Lenny's, 2026-09-29) went
  in whole: the maker could not fit its point list at 8k tokens, so `finish_reason=length` retried
  16k -> 32k, and that ONE episode is what blew the 6600s window (run exited 124 at 19/20).
- **Thin transcripts burned 15% of queue slots** (3 of 20: 1201 / 309 / 623 chars) and were skipped only
  AFTER being selected. Thin rows are now excluded in `fetch_episodes`' SQL, and the run is `--limit 12`.

Open levers (NOT yet applied — each changes verification semantics, so decide deliberately):
- Lowering `MAKER_TRANSCRIPT_CAP` to ~45000 roughly halves the checker's input tokens and with it the
  OpenRouter bill. Both maker and checker see the same window, so the check stays internally coherent —
  but it only covers part of a long episode, and the router (which sees the FULL transcript) is the leg
  that matters for knowledge. Record the truncation either way (it already is, in `notes`).
- Verifying a SAMPLE (e.g. 5/day) rather than every new episode keeps the fidelity assurance at a
  fraction of the cost; the ledger already makes partial runs safe to resume.

### DeepSeek's HIDDEN reasoning tokens — a real cost, but NOT the 4x it first looked like

Measured 2026-09-29 on a single DeepSeek-direct call (`deepseek-flash`, same prompt, same episode):

    reasoning ON  (no param)                 15.8s  content=1620 chars  reasoning=15911  out=3835
    reasoning OFF (`reasoning:{enabled:false}`) 5.7s content=1029 chars  reasoning= 4387  out=1153

`reasoning_content` bills as OUTPUT. So on this lane MOST of what you pay for is a hidden thinking pass
you never see: ~4x the tokens and ~3x the latency of the visible answer. Three consequences:

1. **It silently truncates long episodes.** With a small `max_tokens` the reasoning pass eats the WHOLE
   budget and the call returns an EMPTY `content` with `finish_reason=length`. That is the real cause of
   the verify leg's `8k -> 16k -> 32k` retry spiral and the 6600s timeouts (exit 124 at 9/12 and 19/20,
   ~730s per episode). Raising the budget treats the symptom; turning reasoning off treats the cause.
2. **DeepSeek ACCEPTS `reasoning:{enabled:false}`** — no 400, unlike Z.AI's GLM endpoint which rejects
   the parameter outright. Do not assume the parameter is OpenRouter-only.
3. **It is a quality trade, so measure it on the PRODUCER lane.** `scripts/probe_reasoning_ab.py` runs
   the real router prompt over real episodes with reasoning ON vs OFF and reports kept items, verbatim
   drops, lens split, latency, cost and the hidden reasoning tokens. Never switch the producer on
   latency alone: reasoning may be doing real extraction work, and only the kept-item count tells you.
   The verify gate's maker already defaults reasoning OFF (its job is bounded).

**Measured verdict, n=8 real episodes (2026-09-29) — reasoning is OFF on BOTH lanes now:**

    reasoning ON  kept 29.0  dropped 0.0  au 5.5  out_tok 9834  41.3s  $0.00314/ep   2/8 failed
    reasoning OFF kept 28.4  dropped 0.0  au 5.4  out_tok 8413  35.8s  $0.00276/ep   1/8 failed

**CORRECTION — do not repeat the 4x claim.** A single degenerate test prompt made reasoning look like
the dominant cost (15911 reasoning vs 1620 content chars). On real episodes reasoning is only ~30-40% of
output tokens, so the true saving is **~12%**, not 4x. Quote the n=8 table, never the single call.

**The recall difference is NOISE.** 0.6 items separate the means, but single episodes ranged 16-33 kept
in BOTH modes, so the between-episode spread swamps the between-mode difference. The stable effects are
cost (-12%), latency (-13%), fewer failures, and no empty-content truncation at a tight budget.

**LESSON (the reason for the n>=8 floor):** the n=3 run said reasoning OFF was better on EVERY axis
(kept 30.3 vs 28.3, au 6.7 vs 5.7). At n=8 it said the opposite on recall. A small sample did not just
lose precision — it inverted the sign. `probe_reasoning_ab.py` is the harness; keep the floor.

### Two verify-leg failures worth not repeating

**1. The empty-content trap was on the CHECKER, not the maker.** After reasoning was disabled on the
maker the leg STILL died (19/20 -> 9/12 -> 6/12). The tell was the ORDER of the log lines:
`openrouter key source: ...` (a checker call) immediately followed by
`↻ empty content (finish_reason=length)`. The maker was never the culprit — the checker (qwen via
OpenRouter) reasons its budget away, then walks 16k->32k and falls back to the next model. Read the
line ORDER in a log before assuming which call misbehaved; "the leg is broken" is not a diagnosis.

**2. Killing a run with a timeout destroys the evidence.** A SIGKILLed run reports a hard failure and
hides the episodes that DID land (three runs in a row reported only the timeout, while the ledger had
already accepted episodes). `--deadline SECONDS` now stops the run CLEANLY after the episode in flight
and exits 0 with a real summary; the wrapper passes `--deadline 6300` under `timeout 6900`. Per-episode
ledger locking means a short run is always safe to resume. **Bound every batch job by a deadline it can
honour, not by an outer timeout that kills it.**

**3. A 400 that names `reasoning` is a wiring failure** (Z.AI GLM refuses the parameter). `llm()` now
retries once without it instead of recording a working model as broken — the same rule the bake-off
harness needed.

### A daily gate must exclude work it has already judged

`fetch_episodes` selected the newest N episodes with a usable transcript and NO ledger filter, so the
daily run re-verified the SAME episodes every day — same episodes, same verdicts, **~$0.11/day of
duplicated spend**, indefinitely. Worse, a `needs_human` verdict could never settle: the maker misses
the same points every night, so the row stayed pending and the cost repeated while the verdict never
changed. The selection now excludes any episode already carrying a `locked` OR `needs_human` row.
**Rule: a scheduled gate selects UNJUDGED work. If a job's selection does not consult its own verdict
store, it is re-buying the same answer forever.** To re-run one deliberately, update or clear its row.

### A review FINDING is not a job FAILURE

The leg returned exit 1 whenever any episode was not `locked`, which counted `needs_human` as failure.
With 7 of 12 episodes genuinely needing review, the cron would have been RED EVERY DAY FOREVER — the
"permanently red alarm" that trains everyone to ignore it, and it would have made the chain assertor
report the pipeline broken daily. The gate DID its job: it ran, produced verdicts, recorded them. Only a
real script/LLM failure exits non-zero now; `needs_human` prints as a review queue and stays in the
ledger. **Distinguish 'the job failed' from 'the job found something' before wiring an exit code.**

**A manual repair does NOT turn the 09:00 assert green the same day — by design, not by failure.** The
assertor (`7e4a2379157d`) judges the verify leg from its last CRON EXECUTION status, not from the ledger.
So after re-running one episode by hand to clear a transient error, the verify job's most recent execution
is still the morning's `failed` row and the assert keeps reporting the chain broken until the next scheduled
05:35 run. Confirm the repair from the LEDGER (`status`, `notes`, and `error` count in the last 24h) and say
explicitly that the assert will read green on the next scheduled leg — never re-run the assertor to "check",
which reproduces the same stale verdict and looks like the fix failed.

**Reading that exit code next morning — the log the cron shows you is TRUNCATED.** The daily wrapper pipes
the verifier through `| tail -60`, so the execution's error field holds only the LAST 60 lines: a page of
`needs_human` verdicts, the `↻ empty content … retrying` notices, and the summary
`locked=N | needs_human=N | thin=N | error=N`. The exit code is 1 only when `error>0`, so read the summary's
`error=` instead of inferring failure from the verdicts around it, and get the offending episode from
`podcast_kb.capture_ledger` (`status='error'`; `notes` carries the raw exception) — the per-episode
`❌ error:` line was printed ABOVE the tail window and is gone. Measured 2026-10-12: exit 1 with
locked=4 / needs_human=7 / error=1, the error being ep 1791 `RuntimeError: unparseable response`
(malformed maker/checker JSON). The 09:00 chain assertor then reported the leg red correctly, and the row
re-queues by itself because `fetch_episodes` excludes only `locked` and `needs_human`. A malformed-JSON
error is transient — do not widen the model pool or the timeout on account of one.

## Daily insight digest (05:02 cron) — run the extractor, then CURATE it

`python3 ~/.hermes/scripts/podcast_insights_daily.py` (unset `PYTHONPATH` first) does the whole leg:
3-day window → keyword-dense transcript sampling (~30k chars/ep) → DeepSeek extraction in 5 threads →
per-episode quote verification → `podcast_insights.md` + `.json`. Measured 2026-11-12: 18 episodes,
~135k tokens, ~90s, 18/18 quotes verified. It auto-applies `/tmp/podcast_insights_overrides.json` and
shelves stale `/tmp` artefacts into `/tmp/podcast_insights_run_<YYYYMMDD>/` on a new day.

**The raw run is a draft, not the deliverable.** Three defects recur and must be fixed by hand each run:

1. **Quote of the Day is chosen badly.** The picker takes the first verified quote and can surface filler
   ("if it's the same price, if it's within 10 minutes, I'll probably just take it" — nonsense as a headline).
   Pick the quote that carries a portfolio thesis, and check WHOSE mouth it came from: the Daily Brief host
   reads other reviewers' words, so a quote attributed to "Dan Shipper" there is reported speech.
2. **Frameworks duplicate and bloat** (36 emitted, ~15 real: "bundling/unbundling/rebundling" appeared twice,
   and yesterday's frameworks get re-served as new). Dedupe, cut to the load-bearing ones, and list
   carried-over frameworks separately instead of re-explaining them.
3. **No continuity, coverage caveat, or adversarial layer.** All three are editorial and must be written:
   how many of the read episodes are repeats (compress those to one line), whether any AU-domestic regulator
   appeared at all, and what the strongest claim's interest alignment is.

**Verifying quotes: normalise BOTH sides, never trust the model's cleanup.** Auto-captions have no
punctuation, are full of fillers ("uh", "like", "you know") and duplicated words ("we we"), and psql renders
embedded apostrophes as `''`. A raw substring test therefore MISSES every quote containing an apostrophe or a
removed filler — which reads as four fabricated quotes. Normalise: casefold → drop apostrophes → non-alnum to
space → drop filler tokens → collapse repeats → substring match on the first N words. Also watch caption
numerals: "Opus 5.5" is transcribed "Opus 55", so never let a model name sit inside the verified span.

**AU claims need a grep, not a summary.** The extractor will happily assert "Revolut recently secured an
Australian licence" or "Stripe Capital expanded into Australia" — both true here, but each was confirmed by
grepping the transcript for the country name. Naive `ILIKE '%ASIC%'` returns dozens of false positives from
"basic"/"classic"; when reporting "no AU regulator item", say the substring hits were noise, or the caveat
looks like a missed search.
