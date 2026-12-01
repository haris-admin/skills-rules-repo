# Account recovery must not rely only on a channel the attacker can change

When designing closure, erasure, export or recovery, walk the case where someone else already controls the account and has changed its contact details.

**Scope:** specs, standards and reviews for accounts and privacy requests.

## Why this exists

A design review found a recovery path that proved identity only through a contact address the account holder could change. Whoever had taken over the account would have been the only one able to prove identity, and the first fix added a notice that gave its reader nothing to do.

## Core Directives

1. **A notice to the previous address carries an action** (freeze the account and pending requests until an admin reviews), not only information.
2. **Hold every irreversible or outward action after a contact change,** data copies as well as erasure and deletion.
3. **For each new guard, ask who gains if the attacker meets its test first.**
4. **Review the fix and the owner's new answers as new scope;** a first review does not cover them.

## Patterns to Avoid

- A waiting period that delays only deletion while an export leaves at once.
- Treating "we told the old address" as recovery.
