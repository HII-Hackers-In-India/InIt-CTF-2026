# leaky-history — writeup

1. Extract: `tar xzf repo.tar.gz && cd tanvoro-deploy`. `git log` looks clean and
   the reflog is empty.
2. The dropped commit was never garbage-collected, so it survives as a dangling
   object: `git fsck --lost-found` → a *dangling commit*.
3. Read it: `git show <hash>` reveals `deploy/secrets.env`; `DEPLOY_TOKEN` is the flag.

```bash
git fsck --lost-found                 # -> dangling commit <hash>
git cat-file -p <hash>:deploy/secrets.env
```

**Flag:** `InIt{d4ngl1ng_c0mm1t_l34k}`
