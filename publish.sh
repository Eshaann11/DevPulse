#!/usr/bin/env bash
set -euo pipefail

REPO="Eshaann11/DevPulse"

if ! command -v gh >/dev/null 2>&1; then
  echo "GitHub CLI (gh) is required. Install it from https://cli.github.com/" >&2
  exit 1
fi

gh auth status
if [ ! -d .git ]; then
  git init
fi

git branch -M main

git add .
if ! git diff --cached --quiet; then
  git commit -m "Initial DevPulse MVP"
fi

if ! git remote get-url origin >/dev/null 2>&1; then
  gh repo create "$REPO" --public --source . --remote origin --push
else
  git push -u origin main
fi

echo "Published: https://github.com/$REPO"
