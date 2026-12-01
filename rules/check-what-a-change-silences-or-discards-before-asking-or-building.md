# Check what a change silences or discards before asking or building (all agents, all repos)

Applies to any change to alerting, logging, error reporting, session handling or retries.

## Why this exists
**1 Dec 2026, Tap-Ease C97 / PI-017:** the owner was asked to approve "do not report cancelled calls" without being told that cash payment requests were among them. A blind review found it and the owner narrowed the rule. The same work found that a rejected session discards a screen that holds the only retry copy of a cash payment (PI-018, found by reading code).

## Rules
1. Before asking an owner to approve dropping a log, alert or report, list every call or event it covers, money and data changing ones first, and put that list in the question.
2. Prefer silencing a named safe set (for example reads) over silencing a whole class.
3. Before changing session loss, navigation or retry behaviour, trace what each payment path holds only in memory and what happens to it.
4. Test the negative: a plausible wrong implementation that silences too much must fail a test.
5. A task card for a smaller agent is built from tested changes: rehearse its own commands in fresh shells, use full fixed paths, and have a small model restate it before use.
