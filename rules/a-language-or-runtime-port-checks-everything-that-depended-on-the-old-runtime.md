# A language or runtime port checks everything that depended on the old runtime

Parity tests for the application do not cover deploy probes, image checks, safeguard tests or documents that assumed the old runtime.

**Scope:** every agent porting a service to another language, runtime, base image or framework.

## Why this exists

SonoVantage, Node.js to Python, 26 Nov 2026. The application matched, and an independent review still failed the change: a cloud credential probe ran the old interpreter inside the new container, the image scan test expected the old package tools, a safeguard test compared protected scripts with the main branch, an import boundary could be bypassed, and a documented copy command would have overwritten the owner's settings file. The reuse of another product's code, given as a main reason to port, turned out to be small.

HandleDispute, Python 3.13 to 3.14.10, 6 Dec 2026. The pinned Bandit 1.8.6 crashed on 290 of 291 application files under 3.14 (`'Constant' object has no attribute 's'`) and still exited 0, so the security gate would have passed while scanning almost nothing. Bandit 1.9.4 scanned the same 66,683 lines with the same findings. The gate now runs through a wrapper that fails on any file the scanner could not read.

## Core Directives

1. Search scripts, infrastructure, CI, Dockerfiles, scan rules, allow lists and documents for the old runtime's commands and file names before declaring parity.
2. Run the release, deploy-script and image tests, not only the application suite. A probe that cannot run must fail visibly, never count as "blocked" or "safe".
3. A change to a protected script or its test needs the owner's recorded approval.
4. Keep a conformance suite that runs against the old and new service.
5. Treat expected code reuse as a hypothesis. Report what was actually reused.
6. Run every scanner and linter on the new runtime and prove it read everything: the same file or line count as on the old runtime. A tool that errors per file but exits 0 must fail the gate, so wrap it to fail on its per-file error line, with a test that feeds the wrapper that line.
