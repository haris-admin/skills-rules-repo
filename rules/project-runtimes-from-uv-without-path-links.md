# A project's Python comes from uv, without PATH links

Change a project's Python patch without changing any other project's.

**Scope:** development machines that host several projects using Homebrew's Python (or another shared interpreter).

## Why this exists

Smart Homes, 6 Dec 2026. To align the tests with the image's Python 3.14.10, upgrading Homebrew's `python@3.14` would have replaced the 3.14.7 that other projects' environments use. `uv python install 3.14.10` was used instead, but it also put a `python3.14` link in `~/.local/bin`, ahead of Homebrew on the PATH, silently switching every other caller of `python3.14`. Separately, something upgraded Homebrew's Python and the unversioned `python3` link vanished, so `python3` became macOS's 3.9.

## Core Directives

1. **Install with `uv python install <version> --no-bin`** (no PATH link), find it with `uv python find <version>`, and point the project's environment at that path (`poetry env use <path>`).
2. **Do not upgrade a shared Homebrew Python for one project.** If a shared tool must change (for example `uv` itself), say so and check `which -a python3 python3.x` before and after.
3. **Run project scripts with the project's interpreter** (`.venv/bin/python scripts/...`), not a bare `python3`, so a broken system link cannot change the result.
4. **If a link was added by your step, remove only that link** (compare its target first).
