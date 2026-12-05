# Tests assert the exact expected value

A test that accepts more than one answer can pass while the code is wrong.

**Scope:** every new or changed test, unit and browser alike.

## Why this exists

Smart Homes, 5 to 6 Dec 2026. Four tests in one session were first written with `assert a == x or b > 0`, an `- 0`, or a fixed cap of starting points with skips for the rest; each would have let a wrong answer pass. A browser step waited for any text containing "Saved.", which also matched a save of the wrong value; tightened to the exact sentence, it caught a real bug (the page could save the previous choice).

## Core Directives

1. **One exact expected value per assertion.** No `or` between expectations, no arithmetic that is a no-op, no "or it is non-empty" fallbacks.
2. **Derive what grows, never cap it.** Walk the real list (for example every migration revision) instead of a fixed range with skips; a skip is not a pass.
3. **Browser waits name the exact text or response they depend on**, and wait for the response that produces it, not for an element already on the page.
4. **Read every new assertion once more before green** and ask: what wrong answer would still pass?
