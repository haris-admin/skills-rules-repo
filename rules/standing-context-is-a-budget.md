# Standing context is a budget, and it is spent before the task starts

**Status:** Canonical · **Created:** 2026-12-14 · **Applies to:** all agents adding a skill, a rule, a cron job or an MCP server

Everything attached to a profile is paid for on every turn: one name-plus-description line per skill, one heading per rule, one schema per tool. Measure the total before adding to it, and write every description so its first sentence alone justifies its cost.

## Why this exists
**14 Dec 2026, measured:** the skills-rules-repo carries 438 skills and 263 rules; the skill index alone is 116,084 characters — roughly 29,000 tokens paid before any task begins, against a 60,000-character budget. Skill bodies total 4.3M characters and 101 enabled cron jobs carry 91,600 characters of prompt text. The cost was invisible because nobody counted it; the symptom is quality decaying late in a long run, which reads as a model problem.

## Rules
1. Before adding a skill, a rule, an MCP server or a large cron prompt, run `context-budget` (`scripts/audit_context.py`) and record the before/after number. An addition with no measured cost is an assumption.
2. The description is an index entry, not documentation. The trigger must be in the first sentence because the index truncates around 60 characters; the rest of the reasoning belongs in the file body.
3. A SKILL.md body over roughly 15k characters moves its bulk into `references/` and links it. The body is read on match; the reference is read on demand.
4. A cron prompt states the task, the window and the acceptance condition. Policy is cited by file and section, not pasted — the same paragraph in 101 prompts is the same paragraph paid 101 times a day.
5. When the budget is over, delete or merge skills we do not use before compressing the ones we do. Compression preserves the cost of maintaining something that earns nothing.
