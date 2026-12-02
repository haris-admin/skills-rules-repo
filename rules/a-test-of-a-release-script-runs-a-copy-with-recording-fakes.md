# A test of a release or founder script runs a copy with recording fakes, never the real tree

A test that starts a release, deploy or secret script must be unable to reach a real step even if the script's own refusal is removed.

**Scope:** shell tests of release, deploy, push, migration and secret scripts.

---

## Core Directives

1. **Do not rely on a variable being unset.** A refusal that depends on the caller's shell is one export away from a real deploy.
2. **Copy the script into a throwaway tree** where every downstream script and live tool is a recorder, and run it under `env -i` with an empty HOME.
3. **Require the expected refusal text and an empty record,** and prove once that the record does fill when the script runs through.
4. **On macOS bash 3.2, an EXIT trap can turn an abort into exit 0.** Set a finished flag on the last line and make the trap exit 1 without it.
5. **Look for every test of this shape,** not only the one found: the second one here faked only the cloud command.

---

## Why this exists

29 Nov 2026 (SonoVantage): a release test ran `release.sh apply` with the clean-tree check off, relying only on a confirmation variable being unset; with it set it would have deployed. A second suite started real deploy, push and secret scripts with only `aws` faked.
