# No data loss: every release upgrades safely from any released version

An installation on any released version must reach the newest version in one step, with every intermediate migration applied in order, and lose nothing.

**Scope:** every self-hosted or customer-installed product with a database that its owners upgrade at their own pace (SQLite or PostgreSQL), and every release of it.

## Why this exists

Smart Homes, 6 Dec 2026. Owners ran different versions (0.17.0 on one machine, 0.21.0 on another) while 0.26.0 shipped three new migrations that ran automatically on container start. The owner asked whether their data survives and said: "We cannot compromise with loss of data" and "we need to have a pathway clearly defined from any version to any version upgrade ... processing all of those as ... intermediate updates." The upgrade was proved by hand on a copy of real data, but nothing in the product or the release gate guaranteed it for the next release.

## Core Directives

1. **Release gate from every released version.** Keep a populated fixture database (or a recipe that builds one) at the schema of every released version; on each release, upgrade each to the new head and fail if any existing row is lost or changed (compare checksums of the original columns). Derive the head at run time; never pin it.
2. **A failing migration leaves the data untouched.** Run all pending migrations in one transaction and prove it with a test that injects a failure part way. On SQLite with Python's `sqlite3` driver, schema statements run outside any transaction unless the migration environment takes over: set the driver's `isolation_level` to `None`, begin with `BEGIN IMMEDIATE` and configure Alembic with `transactional_ddl=True` (Smart Homes 008a DS.04: without it, a failure left the earlier migration committed).
3. **Copy before migrating.** Before applying pending migrations, make a checked copy of the database (SQLite: the online backup API; compare integrity check and row counts) and refuse to migrate if the copy fails. Keep the last N copies (configurable).
4. **Migrations are additive.** Add tables, columns, indexes and triggers. Dropping or rewriting stored data needs the owner's written decision and a data step that keeps a copy.
5. **SQLite table rebuilds drop triggers.** Use plain `ADD COLUMN` where possible; any batch rebuild re-creates the table's triggers and a test checks they exist at head.
6. **Rehearse before release.** Upgrade a copy of real (or realistic) data from the oldest version still in use; report counts and checksums only, never the data.
7. **Going back is unsupported by default.** An older version on a newer database must refuse to start rather than guess; say so in the guides.

## Anti-patterns

- Testing only "upgrade an empty database to head".
- A migration test that pins today's head (see `migration-tests-derive-head-and-never-hide-lost-coverage.md`).
- Automatic migration on start with no copy taken first.
- `batch_alter_table` on a SQLite table that has append-only triggers.
