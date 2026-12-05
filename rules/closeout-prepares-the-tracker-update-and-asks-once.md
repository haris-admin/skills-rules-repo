# The closeout prepares the tracker update and asks once

A closeout never leaves the tracker as "not updated" just because writes need the owner's word.

**Scope:** every session closeout in a project with a ticket tracker (Plane.so or another) whose writes need the owner's approval.

## Why this exists

Smart Homes, 6 Dec 2026. Three closeouts in one session reported "Tracker: not updated; Plane writes need your word", so the tracker drifted further each time while the work was built and released. The owner asked for a rule for that action.

## Core Directives

1. **Prepare the update as a dry run** with the project's own tracker tool (for Smart Homes `tools/plane/plane_tool.py`, which masks secrets and writes only with `--apply`): a short comment on each ticket the session's work touched (built in which version and commit, what is verified, what is not), and any text change the tool supports.
2. **Show the dry run to the owner in one question** with two options: "Apply" (recommended when the comments only state facts) and "Not now". Put the full planned text in the question or a file it names.
3. **Apply only on the owner's word**, then read back each ticket and report what was written.
4. **Say what the tool cannot do** (for example create tickets or move states) and record those as open items with how to close them.
5. **Record the owner's answer verbatim** with the decisions; a "Not now" keeps the prepared text in the handover for the next session.
