#!/usr/bin/env bash
#
# Generator for the git-forensics challenge "leaky-history".
#
# Builds a small, realistic repo in which a secrets file (holding the flag) was
# committed and then DROPPED from the branch with `git reset --hard`, leaving a
# dangling commit/blob. The flag is not on any branch or tag -- it survives only
# as an unreferenced object, recoverable with git fsck / reflog / object walk.
#
# Produces: dist/repo.tar.gz
set -euo pipefail
FLAG="InIt{d4ngl1ng_c0mm1t_l34k}"            # change freely
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/dist"; mkdir -p "$OUT"
WORK="$HERE/_repo"
rm -rf "$WORK"; mkdir -p "$WORK"; cd "$WORK"

export GIT_AUTHOR_NAME="Dana Okoro" GIT_AUTHOR_EMAIL="dana@halcyon.example"
export GIT_COMMITTER_NAME="Dana Okoro" GIT_COMMITTER_EMAIL="dana@halcyon.example"
d() { export GIT_AUTHOR_DATE="2026-09-$1T$2+00:00" GIT_COMMITTER_DATE="2026-09-$1T$2+00:00"; }

git init -q -b main
git config commit.gpgsign false

# --- commit 1: project skeleton ---
d 18 09:03:11
cat > README.md <<'EOF'
# halcyon-deploy

Deployment tooling for the Halcyon web tier.

## Usage
    ./deploy/deploy.sh staging
EOF
cat > app.py <<'EOF'
from flask import Flask
app = Flask(__name__)

@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    app.run("0.0.0.0", 8000)
EOF
echo "flask==3.0.0" > requirements.txt
git add -A; git commit -qm "init: flask skeleton + readme"

# --- commit 2: deploy scripts ---
d 19 14:22:40
mkdir -p deploy
cat > deploy/deploy.sh <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
ENVIRON="${1:-staging}"
echo "deploying to $ENVIRON ..."
# loads deploy/secrets.env in CI
EOF
chmod +x deploy/deploy.sh
git add -A; git commit -qm "deploy: add deploy.sh"

# --- the mistake: secrets.env committed with real creds (incl. the flag) ---
d 20 02:11:57
cat > deploy/secrets.env <<EOF
# DO NOT COMMIT -- loaded by CI
AWS_ACCESS_KEY_ID=AKIAZZ7FAKE4EXAMPLE1
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
DEPLOY_TOKEN=$FLAG
DB_PASSWORD=pr0d-db-9f3a21
EOF
git add -A; git commit -qm "ci: wire up deploy secrets"

# --- the "scrub": drop that commit off the branch (it becomes dangling) ---
d 20 02:19:05
git reset --hard -q HEAD~1          # branch no longer references the secret commit
rm -f deploy/secrets.env            # ensure it's gone from the working tree

# --- commit 3: do it the right way with a template ---
d 20 09:40:12
cat > deploy/.env.example <<'EOF'
# copy to secrets.env locally; never commit the real one
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
DEPLOY_TOKEN=
DB_PASSWORD=
EOF
cat > .gitignore <<'EOF'
deploy/secrets.env
__pycache__/
*.pyc
EOF
git add -A; git commit -qm "deploy: add .env.example, gitignore secrets.env"

# --- commit 4: innocuous doc change ---
d 21 11:05:33
cat >> README.md <<'EOF'

## Notes
Secrets are injected by CI from the vault; see deploy/.env.example.
EOF
git add -A; git commit -qm "docs: note secret handling"

# Scrub the reflog too, the way a "cleaned" repo looks: now the dropped commit is
# referenced by nothing and becomes a true DANGLING object. We deliberately do NOT
# run `git gc --prune=now`, so the loose object survives and is recoverable with
# `git fsck --lost-found` / an object walk.
git reflog expire --expire=now --all
git reflog expire --expire-unreachable=now --all 2>/dev/null || true

cd "$HERE"
tar czf "$OUT/repo.tar.gz" -C "$WORK/.." "$(basename "$WORK")" --transform "s/^$(basename "$WORK")/halcyon-deploy/"
rm -rf "$WORK"
echo "[+] wrote $OUT/repo.tar.gz"
echo "[+] flag = $FLAG"
