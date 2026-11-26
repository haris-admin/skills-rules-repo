# Test the owner's path before saying it works

Before reporting that a build or a local run works, open it the way the owner will and click what the owner will click. Plan each step so there is something the owner can test, or say that there is not.

**Scope:** every agent, whenever a user interface or a local stack is built, changed or handed over.

## Why this exists

SonoVantage, 26 Nov 2026. Every component passed its own tests and three hosts answered 200, while the landing page's sign-in button pointed at a host the app rejected. Haris reported it several times, then said (verbatim): "Use your browser skills and test that yourself." Earlier the same day a day of specifications, a database and a language port had produced nothing he could sign in to: "Otherwise there's no point in running it."

## Core Directives

1. Before starting a step, say "you will be able to do X at address Y", or say that the step adds nothing you can test.
2. Open every documented address in a real browser and click every link that goes from one component to another. A status code or a green unit test is not this check.
3. When the owner says it does not work, read the server log for the requests they just made and reproduce their path before explaining. Do not assume they used your address.
4. Check that defaults pointing between components agree (one app's configured address for another against the hosts the other accepts), and add a test.
5. A console message is not automatically the cause. Read the log for a second error.
6. Report what was clicked, what was only requested, and what was not checked.
