# A one-off production script uses the shell's AWS identity, not the app config (all agents)

Applies when an agent writes a short script for the owner to run against production (a guarded data change, a read-only check, a log pull) in a repo whose `.env` holds AWS keys.

## Why this exists

**24 Nov 2026, Tap-Ease:** the first user-74 email script imported `app.config`. The settings loader reads the repo `.env`, which held stale AWS keys, so every Secrets Manager lookup failed with `UnrecognizedClientException`. The loader then fell back to a wrong database password and the run ended in `InvalidPasswordError`. Nothing was written, but the owner lost two runs. The shell's own AWS login could read the same secret.

## Rules

1. Do not import the application settings in a one-off production script. Read the secret directly with boto3 (or the CLI) under the shell's AWS identity, and never print it.
2. Make the script safe by default: dry run first, `--apply` only after the owner has seen the current value, and the `UPDATE` guarded by the old value and exactly one affected row.
3. Production logs are on the box in UTC. Convert the owner's local day to UTC before filtering. SSM output is capped near 24 KB, so fetch in line chunks and check the saved line count against the count on the box.
4. Give the owner one short `~/name.sh`, and delete the script and any output file holding personal data when the work is done.
