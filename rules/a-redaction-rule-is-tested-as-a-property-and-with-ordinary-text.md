# A redaction rule is tested as a property, and with ordinary text (all agents)

**Scope:** masking of card numbers, phones, IP addresses and secrets in logs and alerts.

## Why this exists

HandleDispute, 25 Nov 2026. A released redaction change said "any grouping" and "every notation". All tasks were ticked and green. An audit that ran the patterns alone found phones after a dot, IP addresses ending a sentence and card numbers after a bracket passing through. Two fix rounds later, a card with a group starting with 0 was still half exposed, because the phone pattern ran first and took part of it. Tests had only used the separators the patterns already allowed.

## Rules

1. If the requirement says "any", generate the cases: each separator, each prefix character, a leading zero in each group, mixed separators.
2. Test pattern order: no earlier pattern may take part of a longer secret and leave the rest.
3. Test ordinary text that must stay (versions, dates, ISO timestamps, UUIDs, hashes, case numbers, paths, code).
4. Write down what still leaks and what is now over-redacted, and give the owner the choice.
5. All test values are fictional.
6. Run the product's real email templates, notifications and provider payloads through the redactor. A sign-in code printed with a space in a real template was logged while made-up samples passed (SonoVantage, 26 Nov 2026).
7. Load-test the logger against a real server with large hostile bodies. Bound parse size, logged size and queue; over a limit log type and size only; mask off the request loop. Masking on the loop stalled a health check for about 4 seconds.
8. Repeat the full suite on the merged tree for anything concurrent. One flaky test was a real lost log line after a client disconnected, after a builder had reported all green.
