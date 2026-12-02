# Read the whole ticket before classifying it by its title (all agents)

Applies whenever an agent searches a tracker (Plane, Jira, GitHub issues) and reports what a ticket is, or says one is unrelated.

## Why this exists

**24 Nov 2026, Tap-Ease:** asked whether a ticket existed for a production email change, the agent listed TEWEB-62 "Correct the email address" as "a website text fix, unrelated" from the title alone. Its body was a second production email change request (user 132). The agent corrected itself only when the owner pasted a notification about that ticket. A real, unactioned request had been dismissed.

## Rules

1. Before saying a ticket is unrelated, open its body, comments and assignees. A title match is a lead, not a finding.
2. List every match with its state and assignee, and say which ones you read in full and which you did not.
3. If you called a ticket unrelated and later learn otherwise, say so plainly and name the earlier claim.
