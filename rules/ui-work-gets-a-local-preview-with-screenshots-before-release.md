# UI work gets a local preview with screenshots before release

Source tests and rendered-markup tests prove what a page contains, not how it looks. Before a release that adds or changes a page, run it locally against scratch data and look at every screen.

**Scope:** any web page or admin area an agent builds or changes, before the release question is asked.

---

## Core Directives

1. **Run the real page on a scratch copy**: a throwaway build (public test keys where a widget needs a domain, for example Cloudflare Turnstile's test site key), the local server, a scratch database with made-up data that includes hostile values (markup in an email or a name) and long values (64-character hashes, long emails).
2. **Never touch production or the repository from the preview**: throwaway secrets, a fake mail key, seed data in a scratch folder, delete the copy afterwards.
3. **Walk every screen and state**: signed out, signed in, each tab, a revealed or expanded value, an opened detail panel, an error. Take screenshots and show them to the owner when they asked to see the page.
4. **Each fault found becomes a test first**, then the fix, then a second look. Record the review (what was seen, what was fixed) in the build log.
5. **Say what the preview skipped** (for example a bot check or an emailed code bypassed by a seeded session).

## Why this exists

**6 Dec 2026 (KynexWorks admin area, OpenSpec 08 AD-T9):** 279 tests passed, including hostile-value rendering tests. A local preview with seeded data found four faults no test caught: a revealed 64-character fingerprint widened its column until emails wrapped one letter per line and the table scrolled sideways; section headings used the marketing site's display size; admin status showed raw values; an opened timeline appeared below the table, out of view. Each was fixed test first in one commit.

## Related

- Rules: `the-release-gate-runs-the-production-build-not-only-component-tests.md`, `release-claims-and-spec-ticks-need-evidence.md`
- Skills: `ce-test-browser`, `claude-in-chrome`
