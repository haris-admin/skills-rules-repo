# Shell blocks and test locks in a brief work in zsh and bash

A copied block runs in the implementer's shell, not the author's.

**Scope:** runner scripts and command blocks written into briefs and handovers.

---

## Core Directives

1. **Run each block under both shells** (`bash -n` and `zsh -n` are not enough: `status` is read only in zsh).
2. **A lock has a trap set only after the lock is taken**, so a waiter can never remove another run's lock.
3. **A wait counts only this project's real test processes** (check the process working directory), never any process whose command text matches.
4. **Take the exit code from the test runner**, write it to the log and read it there.
5. **`docker exec` does not forward signals**: a manual command that must stop on Ctrl-C needs `-it`.

## Why this exists

**28 Nov 2026 (HandleDispute):** a runner using `local status=$?` died in zsh, left the shared database lock and returned success. Its wait matched another project's tests and held the lock for 37 minutes.
