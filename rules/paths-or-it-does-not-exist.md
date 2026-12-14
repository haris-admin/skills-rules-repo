# A claimed path is verified by a script or it does not exist

**Status:** Canonical · **Created:** 2026-12-14 · **Applies to:** all agents writing indexes, architecture notes, runbooks, skill references or config

Any document, index or skill that names a file or directory is making a checkable claim. Ship the check with the claim: a script that resolves every path and exits non-zero when one does not. A path asserted in prose and never resolved is a defect waiting for the next reader to act on it.

## Why this exists
**December 2026, fleet tooling:** a router refused to start because it loaded `$HOME/.hermes/scripts/podcast_capture_verify.py` — a WSL-era path that does not exist on the Windows host where the scripts actually live, so the job failed every tick while the code "looked correct". The same day, a fixture harness passed `/c/Code/...` to a native binary, which read it as `C:\c\Code\...` and reported "file not found" — a path bug that presented as a missing file. Both were documents-and-scripts asserting locations nobody verified.

## Rules
1. When you write an index, architecture note or runbook that names paths, run a validator over it and keep the command and exit code next to the artefact. `arch-index` (`scripts/validate_index.py`) is the reference implementation: it checks every claimed path and exits 1 with the offending line.
2. Never hardcode a home directory, a skill directory or a shell default into a script. Resolve from the artefact's own location (`__file__`, `BASH_SOURCE`) and assert the result at start-up, so a moved checkout fails loudly instead of silently loading a neighbour.
3. Crossing the shell → native-binary boundary is a path conversion, not a rename: convert explicitly (`cygpath -w`), and treat "no such file" from a native tool as a possible path-form error before believing the file is gone.
4. A reference to another document is a link check: resolve it against the artefact's directory, then the category, then the root. If it does not resolve, neutralise the link to plain text — never leave it pointing at a target you did not verify.
5. A stale index is `STALE`, not "probably fine". When the pin or the commit behind a map is behind HEAD, every claim resting on it is unverified until re-run.
