# A shell snippet must not rely on word splitting of unquoted variables

zsh does not split an unquoted variable on spaces or newlines the way bash does, so a loop or a command built from a string variable breaks without an obvious error.

**Scope:** commands an agent runs through a tool that uses the user's login shell (zsh on macOS).

---

## Core Directives

1. **Use arrays or explicit lists** (`for f in a b c`) instead of a string variable that is split later.
2. **Put anything non-trivial in a script with a bash shebang** and run it with `bash`, then check it with `bash -n`.
3. **Read the first error literally**: "No such file" with several paths joined in one message means the variable was not split.
4. **Never hold a command and its flags in one variable** (`W="npx wrangler d1 execute db --local"; $W --file x.sql`): in zsh the whole string is looked up as one command name and the shell answers exit 127. Use a function or an array.
5. **A before-and-after comparison fails closed.** If either side could not be read, the comparison is a failure, never "equal": two failed reads print the same placeholder and look like a match.

## Why this exists

**21 Nov 2026 (HandleDispute):** two loops over a pair of values and a file list failed in zsh because the strings were not split (a database name was empty, and a path list reached `sed` as one argument). The fix was a helper script run with bash.

**5 Dec 2026 (KynexWorks migration rehearsal):** `W="npx --no-install wrangler d1 execute ... --local --persist-to ..."` then `$W --file prod.sql` returned exit 127, so the production export was never imported and the next steps ran on an empty scratch database. A second run's count query failed on both sides and the script printed "ROWS KEPT: yes" because two "unreadable" strings compared equal. Neither result was used; a bash script with a function and per-table counts gave the real numbers.
