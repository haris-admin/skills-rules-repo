# A project's Python comes from uv, without PATH links

Change a project's Python patch without changing any other project's.

**Scope:** development machines that host several projects using Homebrew's Python (or another shared interpreter).

## Why this exists

Smart Homes, 6 Dec 2026. To align the tests with the image's Python 3.14.10, upgrading Homebrew's `python@3.14` would have replaced the 3.14.7 that other projects' environments use. `uv python install 3.14.10` was used instead, but it also put a `python3.14` link in `~/.local/bin`, ahead of Homebrew on the PATH, silently switching every other caller of `python3.14`. Separately, something upgraded Homebrew's Python and the unversioned `python3` link vanished, so `python3` became macOS's 3.9.

KynexWorks, 6 Dec 2026 (the same event, seen from the other side). To pin its tooling to Python 3.14.10 (RW-38), the KynexWorks session asked the owner to run `brew upgrade python@3.14` at 01:39 +1100; the upgrade's cleanup removed Homebrew's 3.14.7 and the unversioned `python3` link, `brew link` did not restore it (python@3.14 keeps unversioned names only in `libexec/bin`), and a manual `/opt/homebrew/bin/python3` link was then added. No environment broke (each was checked), but `ideas-ev-charging/.venv`, created on 3.14.7, silently moved to 3.14.10.

HandleDispute, 6 Dec 2026 (the same upgrade, a third project). The same `brew upgrade` also installed `openssl@4` and relinked `openssl` from 3.6.3 to 4.1.1, and moved `node` to 26.14.0. A full test run that started before 01:39 passed; the next one failed five certificate tests on code that had not changed. With OpenSSL 3.6.3 first on PATH all of them passed again, which proved the cause was the machine, not the change under test.

## Core Directives

1. **Install with `uv python install <version> --no-bin`** (no PATH link), find it with `uv python find <version>`, and point the project's environment at that path (`poetry env use <path>`).
2. **Do not upgrade a shared Homebrew Python for one project.** If a shared tool must change (for example `uv` itself), say so and check `which -a python3 python3.x` before and after.
3. **Run project scripts with the project's interpreter** (`.venv/bin/python scripts/...`), not a bare `python3`, so a broken system link cannot change the result.
4. **If a link was added by your step, remove only that link** (compare its target first).
5. **Before asking the owner to upgrade or relink a shared interpreter, list who uses it and check them after.** For each environment (`*/.venv/pyvenv.cfg` and Poetry's cache), read `home` and `version` and run `<env>/bin/python -c "import sys; print(sys.version)"`; report any environment whose patch changed or that no longer starts. Check `ls -la /opt/homebrew/bin/python3*` and `brew link --dry-run` before telling the owner an upgrade is one step.
6. **A version check script uses plain syntax** (no f-strings or newer forms) so an old interpreter runs it and prints the refusal instead of a syntax error, and reads the required version from one file (for example `.python-version`), never restating it in messages.
7. **A Homebrew upgrade can relink shared tools you did not name.** Record `openssl version`, `node --version` and `which -a python3` before and after it. When a test fails after one, rerun it with the old tool first on PATH before you blame the change you are testing.
