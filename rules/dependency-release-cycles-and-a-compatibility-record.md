# Dependency release cycles and a compatibility record on every release

Every release checks the external packages it depends on and records which versions it was built and tested with.

**Scope:** every product release that ships third-party packages, base images or companion services (Python and npm lockfiles, Docker base images, pinned service images such as Home Assistant, the language runtimes themselves).

## Why this exists

Smart Homes, 6 Dec 2026. The owner, while securing upgrades for installations on different versions: "Especially the packages that we are using (external packages), they may have their own release cycles, so we need to be mindful of those as well. What works with what version?" The first image scan of the same project had found 8 critical vulnerabilities with fixes in the base image's bundled packages, which no step had looked at.

## Core Directives

1. **Check on every release.** List available updates and known vulnerabilities for every dependency source (for example `poetry show --outdated`, `pip-audit`, `npm outdated`, `npm audit`, the image scanner, the pinned service image's release notes).
2. **Take updates deliberately.** One reviewed change per dependency group, with the full test gates; never update a package silently as a side effect of other work. Security fixes come first.
3. **Keep a compatibility record.** A file (for example `docs/COMPATIBILITY.md`) lists, per release, the runtime versions, the key packages and the companion service versions it was tested with. A check fails when the record is out of step with the lockfiles.
4. **Respect the companion's cycle.** A pinned companion (such as Home Assistant) is upgraded only after its release notes are read for breaking changes to the integrations the product uses.
5. **Say what could not be checked.** If an audit tool could not run, the release notes say so.

## Anti-patterns

- `^` ranges with no lockfile, or a lockfile refreshed as a side effect.
- A release with "dependencies: unknown".
- Upgrading the companion service and the product in the same untested step.
