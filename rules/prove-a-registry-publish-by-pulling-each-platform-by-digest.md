# Prove a registry publish by pulling each platform by digest

A script's "Pushed." is not proof that an image can be installed.

**Scope:** every container image pushed to a registry for others to install, especially multi-platform images.

## Why this exists

Smart Homes, 5 to 6 Dec 2026. One layer upload timed out during a push, yet the script said "Pushed.". A plain `docker pull` of the tag on the build machine said "Image is up to date" because a local image of the same name existed, so it proved nothing.

## Core Directives

1. **Read the pushed index:** `docker buildx imagetools inspect <image>:<tag>` lists each platform and the digest.
2. **Pull each target platform by its own digest** (`docker pull --platform linux/amd64 <image>@<digest>`), which forces a download, then read the image's version label and run one command inside it (for example the app's version).
3. **Check visibility** (for example the package is still private) and that `latest` and the version tag have the same digest when they should.
4. **Remove the proof copy** afterwards, and record the digest in the release record.
