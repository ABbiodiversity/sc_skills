#!/usr/bin/env bash
# ---
# title: Sync review-code-rubric from claude_skills
# author: Brendan Casey
# created: 2026-12-01
# inputs: <claude_skills>/skills/review-code-rubric/
# outputs: skills/review-code-rubric/ (replaced)
# notes:
#   claude_skills (the personal bgc plugin) is the working copy of
#   the skill. Run this after changing it there to copy the skill
#   here, then lint it. Usage:
#     bash 1_code/shell/sync_from_claude_skills.sh [CLAUDE_SKILLS_DIR]
#   CLAUDE_SKILLS_DIR defaults to ../claude_skills. Review the diff
#   (git diff) before committing. Skip this script if sc_skills
#   becomes the working copy instead.
# ---

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
src_root="${1:-$repo_root/../claude_skills}"
src="$src_root/skills/review-code-rubric"

if [[ ! -f "$src/SKILL.md" ]]; then
  echo "Error: $src/SKILL.md not found" >&2
  exit 1
fi

rsync -a --delete --exclude '.DS_Store' --exclude '__pycache__' \
  "$src/" "$repo_root/skills/review-code-rubric/"

if grep -rn '/bgc:' "$repo_root/skills/review-code-rubric"; then
  echo "Warning: /bgc: references above; change them to /sc_skills:" >&2
fi

python3 "$repo_root/1_code/python/skills.py" check
git -C "$repo_root" status --short
