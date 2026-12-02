# Code that a host runs with its own interpreter is tested on that interpreter

An app image can use a new language version while scripts copied to the host run on an older one. A linter or formatter that targets the app's version can silently rewrite those scripts so they no longer run there.

**Scope:** deploy scripts, helpers copied out of an image, cron and systemd scripts.

## Why this exists

**26 Nov 2026 (HandleDispute):** a linter upgrade rewrote `dt.timezone.utc` to `dt.UTC` (Python 3.11) in a helper that the production host runs with Python 3.9. Every test replaced the helper with a fake or ran it on 3.13. The deploy failed halfway in production. A blind review of the same deploy had checked the shell script on the host's system, not the Python it copies.

## Rules

1. List every file the host runs with its own interpreter. Run each one for real on the host's operating system image in CI (for example `docker run --network none <host image> python3 -I script.py` with fake external calls), as a blocking step. Importing is not enough: exercise the main path.
2. Give those files their own linter target version, and review automatic lint fixes to them by hand.
3. A fake in a test hides the interpreter. Say which tests use fakes for code that runs elsewhere.
4. A reviewer of a deploy is asked explicitly what runs on the host and on which version.
