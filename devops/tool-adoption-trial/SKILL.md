---
name: tool-adoption-trial
description: Use when the user shares a tool to evaluate or trial.
version: 1.0.0
author: mercury
license: MIT
metadata:
  hermes:
    tags: [evaluation, adoption, dev-tools, due-diligence]
    related_skills: [wsl-windows-interop, vendor-competitive-assessment, local-inference-hardware]
---

# Tool adoption trials

Someone sends a link to a tool, app or runtime and asks whether it is worth using. The deliverable is
**a decision**, not a summary of the article: what it is, whether its win exists on THIS machine, what
it would cost in risk, and a verdict plus the condition that would change it.

## When to Use

- "Check this and see if we can give this a try", "check X and make recommendations", "should we use X".
- A bare link to a product or video, where the implied question is always "is this real and does it
  help us".
- Any request to install, trial or switch to a third-party tool, runtime, CLI or desktop app.

## 0. Licence and stated scope, before any architecture praise

Two checks come before everything else in this skill, because either one ends the evaluation outright.

**Read `LICENSE` from the clone, not the API's licence field.** GitHub reports `spdx_id: NOASSERTION`
(`key: other`) for any licence it does not recognise, which hides the difference between a permissive
custom licence and a source-available noncommercial one. Open the file:

- Source-available but noncommercial (PolyForm Noncommercial, BUSL, SSPL, "research only") is a **hard
  stop for commercial work**. Say so first, plainly, and separate "read it as a study artefact" from
  "run it behind revenue". Star counts and clean architecture do not change this.
- When architecture is genuinely worth having but the licence blocks use, **take the patterns, not the
  code**: design ideas are not copyrightable, and a design rule can be reimplemented in your own stack
  in hours where adoption would have cost a licence negotiation.

**Read the author's own scope statement before the README's feature list.** Repos built as teaching
artefacts or demos usually say so in `INTENT.md`, `CONSTITUTION.md`, `ARCHITECTURE.md` or a
"non-goals" section — "educational tool", "does not need production hardening", "there are no
fallbacks". That sentence outranks the polished README and tells you what will break at 3am.

The same read answers "can we contribute": a repo that accepts only change *requests* and keeps
write access with its maintainers cannot receive your fixes, so a bug you hit is a bug you carry.

## 1. Resolve the link and identify the artifact first

Never answer from the headline. Shared links are redirects:

```bash
curl -sL -o /dev/null -w '%{url_effective}\n' -A 'Mozilla/5.0' '<share-url>'
```

- Vendor and blog pages often answer **403 to curl** (Cloudflare/WAF). That is not "down" — fetch with
  the page-extraction tool instead, and only fall back to a real browser when it needs JS or a login.
- YouTube links resolve to a watch URL with no useful body. oEmbed gives title and author
  (`https://www.youtube.com/oembed?url=<watch-url>&format=json`); the watch page HTML carries
  `"shortDescription"`, `"publishDate"`, `"lengthSeconds"` and `"ownerChannelName"` even with no
  transcript tool installed. Read the description before forming a view; the title is marketing.

## 2. Separate the claim from the baseline it was measured against

Marketing numbers are usually true and usually irrelevant. Read what the benchmark compares to, then ask
whether you pay that cost at all.

- A runtime advertised as 8x faster than Docker Desktop is being compared against a **VM hop chain you
  do not run** inside WSL2 or on a Linux host, where the engine is already native. The win exists on the
  vendor's target platform, not yours.
- When a README and a landing page quote different multiples for the same thing, both can be honest:
  they measure different points (CLI wall clock vs the engine API). Say which is which instead of
  picking the bigger number.

## 3. Health-check the project from the repo, not the article

Query the API directly (GitHub REST, unauthenticated is fine): age, `stargazers_count`, `forks_count`,
`subscribers_count`, `open_issues_count`, licence, release list, contributors, recent commit dates.

- **Stars are a marketing event; watchers are the honest signal.** A repo weeks old with thousands of
  stars and a handful of watchers has attention, not a community.
- **Contributor concentration is the bus factor.** One account holding the large majority of commits
  means a single person's interest decides the tool's future, whatever the star count says.
- **Release cadence in days is a maturity warning, not a virtue.** Ten releases in a fortnight is a
  project still finding its shape; you are the QA.
- Conversely, years of history, a hundred contributors, an OSI licence and commits in the last week is a
  genuinely safe thing to try.

Query this from Python (`urllib.request` + `json.load`), **not** `curl | python -c '...'`. Multi-line
Python inside a bash double-quoted string collapses newlines into a `SyntaxError` that looks like a
broken script rather than a quoting mistake.

## 4. Read the OPEN ISSUES for breakage in the substrate

This is the step that actually decides adoption, and the one skimming skips. Feature lists describe what
works in a demo; the issue tracker describes what breaks in use. Look for failures in the **primitives
the tool stands on**, not in its settings pane:

- data store integrity ("image store leaves trailing bytes on write")
- resource lifecycle ("mounts leak across a daemon restart, nothing starts after")
- the build path ("every `docker build` fails")
- network and name resolution ("`network create` fails without an explicit subnet")
- interoperability with tools the user already runs

A tool whose storage corrupts or whose build path is broken is not a candidate, whatever the benchmark
says. Name the specific open issues in the verdict: they are the reason, and the reader can check them.

## 5. Security and egress: an outward-facing feature is a disqualifier here

This operator runs payments and compliance workloads. A convenience feature that moves data outward
(public share links, cloud tunnels, telemetry upload, self-updating binaries phoning home) is a finding,
not a feature. Note it explicitly. Also note whether the project ships `SECURITY.md`, dependency auditing
and signature-verified updates: presence is evidence of intent, absence is evidence of a prototype.

## 6. Test fit against THIS machine before recommending

Verify the one capability that decides the answer, rather than trusting the feature list:

- A file manager is only relevant if it can reach the user's real working directory. Prove it:
  `\\wsl.localhost\<distro>\home\<user>` must resolve and enumerate. See `wsl-windows-interop` for the
  UTF-16 trap that makes this look broken when it is not.
- A dev runtime is only relevant if it fits what the machine already runs. Check what is installed and
  what is actually serving work: an installed-but-stopped Docker Desktop, with the engine supplied from
  inside WSL, means the "heavy VM" being replaced is not even in the path.

If the honest finding is "you already have the thing you are trying to replace", say that instead of
selling the trial.

**Price a multi-service stack against the RAM and toolchain you actually have.** Count the services the
thing starts (read the compose file, the service list in the task runner, the k8s manifests), then
compare to free memory and to the Go/Node/kubectl versions its docs require. A stack of a dozen-plus
pods plus a workflow engine and an observability store on a single-digit-GB workstation is a verdict,
not a caveat — it competes with the work you already run.

**Verify the integration it claims, not the one it demos.** Check what the thing actually writes to. A
self-hosted "git host", "demo registry" or bundled fake of an external service means its output never
reaches the real forge, so the pipeline is a loop inside its own sandbox.

## 7. Install reversibly, and verify the install

"Can we give this a try" is permission to install, not to reconfigure the machine.

- Prefer a package manager, unelevated (`winget install --id <Vendor.Package> --accept-package-agreements
  --accept-source-agreements --disable-interactivity`). Verify with the manager's own list command, not
  the exit code.
- **Never flip a default** (default file handler, shell replacement, default browser, default runtime
  context) during a trial. The user tries it; you do not enrol them.
- Record the one-line uninstall in the same message as the install, and say what state was left
  unchanged.
- Launch it so they can actually judge it, then measure the real footprint (working set, process count)
  and quote the number plainly.

## 8. Verdict shape

End with a decision, not options:

- **Use it now / trial it for N days / do not adopt yet** — one of the three, stated first.
- The measured reason, with numbers you observed yourself.
- What you did NOT test. If you read the repo and its issues rather than benchmarking it, say exactly
  that; do not let a code review masquerade as a performance test.
- A **revisit trigger** with a condition, not "later": which issues must close, which version must
  stabilise, what must become a distribution default.
- Offer the better alternative when one exists, usually a cleaner configuration of what is already
  installed.

## Pitfalls

- **Do not let a viral feature list hide a broken substrate.** The issue tracker outranks the landing page.
- **Do not answer the article.** The user is asking about their stack, so the analysis has to pass through
  what they actually run before it is worth anything.
- **Do not report a hedge as a verdict.** "It depends" without the condition that decides it is not an
  answer; the revisit trigger is what makes "not yet" useful.
- **Do not trial by changing defaults.** A trial that silently becomes the new file handler, runtime or
  gateway is an uninstall the user never asked for.
- **Do not lead with the architecture when the licence blocks use.** The reader will assume adoption is
  open the moment you describe something well. Licence verdict first, then the design ideas.

## Related

- `wsl-windows-interop` — the Windows-side mechanics: winget/MSIX installs, AUMID launches, the UTF-16
  and PowerShell quoting traps.
- `vendor-competitive-assessment` — adjacent but different: when the vendor is a competitor or partner
  rather than something to run.
- `local-inference-hardware` — the same discipline applied to hardware: read the claim, then price it
  against the real workload.
