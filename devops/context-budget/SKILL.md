---
name: context-budget
category: devops
description: >-
  Measure the standing context tax of a profile — skill index, rule corpus, cron
  prompts, MCP tool schemas — and cut the largest offenders. Use when sessions feel
  slow or degrade late, before adding many skills or servers, or when asked what the
  skill library costs per turn.
version: 1.0.0
author: Pluto
---

# Context budget

Every session pays for the index before it does any work: one name + description line per skill,
one heading per rule, one schema per MCP tool. That cost is invisible until it is the reason
quality drops halfway through a long run — which is exactly the failure the fleet sees most, and
exactly the failure that looks like a model problem.

This skill is a **measurement**, not a checklist. Run the script; act on the numbers.

## Run it

```bash
python3 <SKILL_DIR>/scripts/audit_context.py \
  --repo C:/Code/github/haris-admin/skills-rules-repo \
  --profile "$LOCALAPPDATA/hermes/profiles/pluto"
```

`--json` emits the same data for a cron job or a diff between weeks.

Exit 0 always means "a report was produced". Over-budget is reported in the body, not raised as a
failure — a measurement that refuses to run once you exceed a threshold teaches people to lower the
threshold.

## Reading the output

| Line | What it is | What it costs |
|---|---|---|
| skill index | name + description for every skill in the repo | paid **every turn** |
| rules index | one heading per rule | paid when the category loads |
| skill bodies | full SKILL.md text | paid only when a skill is opened |
| cron prompts | name + prompt + script per enabled job | paid on **every firing** |
| mcp schemas | tool definitions | paid every turn the server is attached |

Standing cost is the first and last rows. Bodies are cheap until something loads all of them.

## The three rules that follow from the numbers

1. **The description is an index entry, not documentation.** Nothing past roughly 60 characters
   survives into the index, so the trigger has to be in the first sentence and the rest must earn
   its place in the file, not in the index.
2. **A body over ~15k chars moves its bulk into `references/`.** The SKILL.md keeps the decision
   procedure; the reference keeps the worked detail. A skill is loaded *because* it matched, so its
   body is read — that is the budget you are actually spending.
3. **A cron prompt that restates policy is paying for the same paragraph 48 times a day.** Cite the
   skill or the rule, and keep the prompt to the task, the window and the acceptance condition.

## Pitfalls

- **Counting duplicates as two.** The repo mirrors Hermes skills into category dirs and sometimes a
  flat `skills/` tree; identical copies inflate the total. The script skips `_archive/` but cannot
  tell a genuine duplicate from a variant — check before acting on a suspiciously large count.
- **Optimising bodies while the index stays bloated.** The index is the always-on cost. Cutting a
  3k body saves one skill-load; cutting 60 descriptions saves every session.
- **Treating the number as a target.** Below a point, the fix is deleting skills we do not use, not
  compressing the ones we do.
