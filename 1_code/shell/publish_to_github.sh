#!/usr/bin/env bash
# ---
# title: Publish sc_skills to GitHub (first time)
# author: Brendan Casey
# created: 2026-12-01
# inputs: OWNER (GitHub user or organization), local sc_skills repo
# outputs: GitHub repository OWNER/sc_skills with the main branch
# notes:
#   One-time setup. Sets the repository URL in plugin.json, makes
#   the first commit, then either creates the private GitHub repo
#   with the gh CLI or, without gh, waits while you create an empty
#   repo on github.com and then pushes. Usage:
#     bash 1_code/shell/publish_to_github.sh OWNER
#   e.g. OWNER=bgcasey or OWNER=ABbiodiversity. The repo is created
#   private, per the Science Centre GitHub policy; make it public
#   later if appropriate.
# ---

set -euo pipefail

owner="${1:-}"
if [[ -z "$owner" ]]; then
  echo "Usage: bash 1_code/shell/publish_to_github.sh OWNER" >&2
  exit 1
fi
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$repo_root"
url="https://github.com/$owner/sc_skills"

# 1. Check the plugin before publishing ----
python3 1_code/python/skills.py check
python3 -c "import json; [json.load(open(f)) for f in \
  ('.claude-plugin/plugin.json', '.claude-plugin/marketplace.json')]"

# 2. Point plugin.json at the repository ----
sed -i.bak "s#https://github.com/[^\"]*/sc_skills#$url#" \
  .claude-plugin/plugin.json && rm .claude-plugin/plugin.json.bak
grep '"repository"' .claude-plugin/plugin.json

# 3. First commit ----
[[ -d .git ]] || git init -b main
git add -A
if git rev-parse --verify HEAD >/dev/null 2>&1; then
  git diff --cached --quiet || git commit -m "Update plugin repository URL"
else
  git commit -m "Initial commit: sc_skills plugin with review-code-rubric"
fi

# 4. Create the GitHub repo and push ----
if git remote get-url origin >/dev/null 2>&1; then
  echo "Remote origin already set: $(git remote get-url origin)"
elif command -v gh >/dev/null 2>&1; then
  gh repo create "$owner/sc_skills" --private --source . --remote origin \
    --description "ABMI Science Centre Claude skills"
else
  echo
  echo "gh is not installed. On github.com, create an EMPTY private repo:"
  echo "  owner: $owner   name: sc_skills   no README, .gitignore, or licence"
  read -r -p "Press Enter once it exists... "
  git remote add origin "$url.git"
fi
git push -u origin main
echo "Pushed to $url"
