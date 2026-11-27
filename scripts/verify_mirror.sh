#!/usr/bin/env bash
# Comprueba que el mirror de GitLab apunta al mismo commit que GitHub.
# Requiere gh y glab autenticados, además de jq.
set -euo pipefail

GH_REPO="${GH_REPO:-BENDER35/microsoft-iso-downloader}"
GL_PROJECT="${GL_PROJECT:-BENDER_5000/microsoft-iso-downloader}"
BRANCH="${BRANCH:-main}"

GH_SHA="$(gh api "repos/$GH_REPO/commits/$BRANCH" | jq -r .sha)"
GL_SHA="$(glab api "projects/$(printf '%s' "$GL_PROJECT" | sed 's|/|%2F|')/repository/branches/$BRANCH" | jq -r .commit.id)"

echo "GitHub: $GH_SHA"
echo "GitLab: $GL_SHA"
if [ "$GH_SHA" = "$GL_SHA" ]; then
  echo "OK: el mirror está sincronizado."
  exit 0
fi

echo "ERROR: el mirror no está sincronizado." >&2
exit 1
