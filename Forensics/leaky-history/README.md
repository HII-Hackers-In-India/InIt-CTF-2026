# leaky-history

**Flag:** `InIt{d4ngl1ng_c0mm1t_l34k}`

| Field      | Value |
|------------|-------|
| Category   | forensics (git / source control) |
| Difficulty | Medium |
| Platforms  | Windows / Linux / macOS |

## Description

> A developer on the Halcyon deploy team realised they'd committed a secrets file
> to the `halcyon-deploy` repo. In a panic they "cleaned it up" — dropped the
> commit, scrubbed their tracks. The repo looks spotless now:
> `git log` shows nothing out of place.
>
> We recovered a copy of the repository. The secret isn't in the history anymore…
> but git rarely throws anything away. Get it back.

**Files given to players:** `dist/repo.tar.gz` (extracts to `halcyon-deploy/`, a
real git repo — `.git` included)

## What you'll learn

- How version control stores history, and why "removed" commits can still linger.
- Investigating a repository beyond what the current branch shows you.
- Recovering data that someone believed they had cleaned up.

## Hints

1. The history looks clean. But is the history all that git keeps?
2. Deleting something isn't the same as destroying it.

## Rebuild

```
cd challenge && ./generate.sh
```
Edit the `FLAG` value at the top of the generator to set your own flag.
