# Read Cloudflare Worker request metrics with a filtered live tail

Read a Worker's per-request CPU and wall time yourself, through the existing Wrangler login, printing only the fields you need.

**Scope:** any project with a Cloudflare Worker when a figure about live requests is needed (CPU time of a sign-in against the plan limit, wall time of an outbound call, status of a route after a deploy).

## Why this exists

KynexWorks, 6 Dec 2026 (OpenSpec 08 AD-54, the admin sign-in CPU against the Workers Paid limit). The agent first sent the owner to the dashboard; the owner answered: "You check it yourself. You already have a connection to Cloudflare." Wrangler 4.171.0 has `deployments list` and `tail` but no command that queries stored Workers Logs, and `tail` sees only new requests, so the 5 Dec sign-in could not be read; a live capture during a fresh sign-in was the safe route.

## Core Directives

1. **Use Wrangler, not a lifted token.** Do not read Wrangler's stored login token to call the Cloudflare API directly; that is credential handling the owner did not ask for. If only the API or the dashboard can answer, say so and give the dashboard path.
2. **Filter in memory, print only the needed fields.** Spawn `npx --no-install wrangler tail <worker> --format json [--method POST]` from the project folder, parse each event, and print only time, method, path, status, outcome, `cpuTime` and `wallTime` for the paths in question. Drop anything that does not parse. Never print or store headers, IP addresses, cookies, request bodies or logs.
3. **Run it as a monitor and have the owner trigger the request** (for example signing in). Tail cannot read requests from before it started; plan the capture with the owner present.
4. **Stop the tail afterwards** and record the figures with the event times in the project's build log or requirement record.
5. **Check the limit you compare against on the plan's own page;** do not quote a default limit as fact.

## Anti-patterns

- Telling the owner to read a figure the agent could read safely itself.
- Piping raw `wrangler tail` output to the screen or a file (it carries IPs, headers and logs).
- Claiming a past request's CPU from a live tail.

## Related

- Rules: `no-secret-fragments-in-tool-output.md`, `local-runs-must-not-report-to-production-observability.md`
- Skills: `cloudflare-worker-deploy`
