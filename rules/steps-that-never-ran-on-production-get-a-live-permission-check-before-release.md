# Steps that have never run on production get a live check before the release, including cloud permissions

Infrastructure code in the repository is not what is applied. A new deploy step can need a permission the live role does not have, and fakes in tests accept every call.

**Scope:** a release that adds a deploy, backup, migration or job step that production has not run before.

## Why this exists

**26 and 27 Nov 2026 (HandleDispute):** after a failed deploy, the next step (a pre-migration backup that lists and reads back the uploaded version) had never run on the host. The live role lacked `s3:ListBucketVersions` and `s3:GetObjectVersion`: the Terraform that granted them had never been applied. The next deploy would have failed too.

## Rules

1. Before the release, list the steps production has never run (compare the deploy script with the deployed commit).
2. For each cloud call, check the live decision (for AWS, `iam simulate-principal-policy` with the real resource and condition keys). Reading the policy in the repository proves nothing.
3. Fix drift with a saved plan limited to that one resource, show every resource it changes, and let the owner apply it.
4. After one failure in a chain of untried steps, assume the later ones are broken too and review them before the retry.
