# ChromaDB Corruption Repair (verified 11 Dec 2026)

## Symptoms

- Feeder fails with `InternalError: Error in compaction: Failed to apply logs to the metadata segment`.
- Reads of one collection fail with `Error executing plan: Error sending backfill request to compactor` while every other collection reads fine.
- Earlier, transient `disk I/O error` (SQLite code 5898) on open/commit.
- Findings pile up in `embeddings_queue` and never reach `embeddings` — the chamber count stops moving while feeds appear to run.

## Diagnosis (read-only, safe with the DB live)

```python
import sqlite3
con = sqlite3.connect('file:/mnt/c/Users/habib/.mempalace/palace/chroma.sqlite3?mode=ro', uri=True, timeout=20)
c = con.cursor()
c.execute('PRAGMA integrity_check(10)').fetchall()   # look for: out of order rowid, missing from index, malformed inverted index
c.execute('select id,type,scope,collection from segments').fetchall()   # type suffix: segment/metadata/sqlite
c.execute('select seq_id,operation,topic,id from embeddings_queue order by seq_id desc limit 10').fetchall()
```

`malformed inverted index for FTS5 table main.embedding_fulltext_search` is the compaction blocker — the sqlite metadata segment cannot insert rows when the FTS5 index is broken. Missing rows in `embedding_metadata_string_value` are the same class of damage.

**Chroma's table names matter:** `segments` uses column `collection` (NOT `collections`); `embeddings(segment_id, embedding_id)`; `embedding_metadata.id` joins `embeddings.id` (integer), not `embedding_id`; `embeddings_queue.topic` is `persistent://default/default/<collection-uuid>`.

## Repair — always on a copy first

1. Consistent backup via the SQLite API, not `cp` (a live writer makes `cp` inconsistent):
   ```python
   src = sqlite3.connect('file:...?mode=ro', uri=True); dst = sqlite3.connect('/home/habib/.hermes/data/backup/chroma.sqlite3.<date>')
   src.backup(dst)
   ```
2. Prove the repair on the COPY and time it (≈14s on a 232MB / 550k-metadata-row DB):
   ```sql
   INSERT INTO embedding_fulltext_search(embedding_fulltext_search) VALUES('rebuild');
   REINDEX embedding_metadata_string_value;
   REINDEX embedding_metadata_int_value;  REINDEX embedding_metadata_float_value;
   ```
   Then `PRAGMA integrity_check` must return `ok` before touching the live file.

3. Apply to the live DB in a quiet window. **9p write rule: a large commit on /mnt/c fails with `disk I/O error` unless fsync is disabled.** Use:
   ```python
   con = sqlite3.connect(path, timeout=15, isolation_level=None)
   con.execute('PRAGMA synchronous=OFF'); con.execute('PRAGMA journal_mode=MEMORY'); con.execute('PRAGMA temp_store=MEMORY')
   con.execute('BEGIN IMMEDIATE'); ...repair statements...; con.execute('COMMIT')   # 19.4s live
   ```
   `synchronous=OFF` + `journal_mode=MEMORY` are connection-scoped, so the file's persistent journal mode is unchanged. Without them the same statements fail at COMMIT every time.

4. Verify: `PRAGMA integrity_check` = `ok`, then open the collection through chromadb and `.count()` — a previously failing chamber must read and increase.

## Finding a quiet window

The mempalace watcher cron holds the DB for up to its 240s budget and runs roughly every 5–10 min, so windows are short. Poll with `ps -eo args | grep -c "[m]empalace_watcher.py"` (the bracket stops the grep matching itself — a plain `ps aux | grep` returns 1 for your own shell and looks like a running watcher). The repair is one transaction, so a watcher starting mid-repair rolls it back harmlessly; retry in the next window.

## Two distinct failure modes (do not conflate)

1. **Queue poisoning** — several consecutive log rows the compactor refuses (e.g. two feeder batches
   writing overlapping findings 3 minutes apart). Symptom is identical to the FTS case. Check
   `max_seq_id` for the chamber's METADATA segment vs `max(seq_id)` of that `topic`: if there are a
   handful of un-applied rows and `integrity_check` is already `ok`, the tail is the problem.
   Repair: archive those rows to JSON, `DELETE ... WHERE seq_id > <max_seq_id> AND topic LIKE '%<uuid>'`,
   then bump `max_seq_id`. Verified 2026-12-11 on `cloud-infra`: chamber became readable at 260 docs,
   zero loss (the quarantined rows were duplicates of findings already applied). Archive:
   `~/.hermes/research_outputs/quarantine_cloud_infra_2026-12-11.json`.
2. **FTS5 index corruption** — `integrity_check` reports `malformed inverted index`; needs the
   rebuild above.

**Never issue an unscoped `DELETE` on the prod palace.** An attempt scoped only by `seq_id` on
2026-12-11 deleted 32 other chambers' pending logs while the inbox feeder was mid-write; check
`ps -eo args | grep "[p]luto_mempalace_feeder"` first and always scope by `topic`.

## Prevention

Every kill at the 240s budget during a write can corrupt the FTS index again. The durable fix is offset persistence in the watcher (resume mid-file instead of restarting at chunk 1) or moving the Chroma store off the 9p mount onto the Linux filesystem. Until then, expect recurrence and keep dated backups in `~/.hermes/data/backup/`.

After the FTS rebuild, `embeddings_queue` still holds rows whose effect is already in `embeddings` (261 rows on the repaired `cloud-infra`). They are harmless as long as integrity is ok and compaction continues, but the queue will grow — treat a rising queue-per-collection count as the early warning that compaction has stalled again.
