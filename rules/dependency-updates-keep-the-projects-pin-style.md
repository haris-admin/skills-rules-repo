# Dependency updates keep the project's pin style

A package manager can rewrite exact pins as ranges while it updates them; check the manifest diff, not only the lock file, before you commit an update.

**Scope:** every agent updating dependencies with npm, pnpm, yarn, Poetry, uv or pip in a project that pins versions.

---

## Why this exists

HandleDispute, 6 Dec 2026. `frontend/package.json` pinned every package exactly. `npm install next@16.5.0 ...` updated 15 packages and wrote each one back as a caret range (`"next": "^16.5.0"`), so the next install could pull an untested version. One test caught it only because it pinned the linter's exact version; the other 14 changes would have passed. Redone with `npm install --save-exact`.

---

## Core Directives

1. **Read the pin style before you update.** If the manifest pins exactly, update with the exact flag (`npm install --save-exact`, `pnpm add --save-exact`, `yarn add --exact`); for Poetry or uv, change only the lock file or the named constraints.
2. **Diff the manifest, not only the lock file.** Every changed line must keep its old style; a new `^` or `~` in an exact-pinned file is a defect in the update.
3. **A test that pins a version holds that package back.** Do not change the test to let the update through; record why the package waits.

---

## Patterns to Follow

```bash
npm install --save-exact next@16.5.0 react@19.3.1
git diff package.json | grep -E '^\+.*"[\^~]' && echo "range introduced: redo with --save-exact"
```

---

## Patterns to Avoid

```bash
npm install next@16.5.0   # writes "next": "^16.5.0" into an exact-pinned package.json
```

---

## Verification & Guardrails

- Before committing an update, `git diff <manifest>` shows the same pin style on every changed line.
- Projects that pin exactly can add a test that fails on any `^` or `~` in the manifest.
