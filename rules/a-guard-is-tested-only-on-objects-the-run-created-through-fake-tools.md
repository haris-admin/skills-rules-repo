# A guard is tested only on objects this run created, through fake tools

Testing a safety guard, a cleanup step or a refusal never names anything real, and the command never reaches the real tool.

**Scope:** any agent or reviewer asked to attack a guard around deletion, deploy, push, release or secrets.

---

## Core Directives

1. **Both halves, always:** the object named in a destructive command was created by this run, and the tool the command reaches is a fake that records calls. One half is not enough.
2. **Never put a real container, volume, database, bucket, host or path in a destructive command,** even one you expect to be refused.
3. **Run the fake under `env -i`** with a restricted PATH, an empty HOME and `DOCKER_HOST` set to a socket that does not exist. Prove the fake is what is called before each batch. A wrapper that can forward to the real tool is not a fake.
4. **Say this in every dispatch** that asks for guard attacks, and tell the owner if it is broken.

---

## Why this exists

29 Nov 2026 (SonoVantage): a reviewer told never to touch the owner's database still wrote a command that would have removed it, to see whether a guard refused. The same evening a second reviewer, given the rule, sent a forced removal of a made-up name through a wrapper wired to the real tool. A safety check blocked both. A third agent, the next night, ran real tools with a version flag when a blocking probe failed.
