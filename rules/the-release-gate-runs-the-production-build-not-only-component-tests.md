# The release gate runs the production build, not only component tests and a type check

Type checks and component tests run everything in one simulated browser. They cannot see what only the production build enforces, such as the server and client boundary of a web framework or static export limits.

**Scope:** any release of a web frontend.

## Why this exists

**26 Nov 2026 (HandleDispute):** ten new admin pages passed TypeScript and 773 component tests and could not be built: a server page passed a function to a client component. No gate in CI or the deploy ran the build, so the website job would have failed on release day. The final gate run found it.

## Rules

1. CI and the deploy gate run the production build as a blocking step, with the public build settings set.
2. Open the new pages from the built output in a real browser, with a signed-in user, and fail on any page error.
3. When a build gate is added, write a test that the workflow still has it and that it cannot be made non-blocking.
