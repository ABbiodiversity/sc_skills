#!/usr/bin/env bash
# ---
# title: Build the sc_skills plugin zip
# author: Brendan Casey
# created: 2026-12-01
# inputs: .claude-plugin/, skills/, README.md
# outputs: dist/sc_skills.zip
# notes:
#   Packages the plugin for a manual upload to claude.ai. Only the
#   plugin manifest, the skills, and the README go in the zip; the
#   project template folders (0_data/ to 4_writing/, 1_code/, docs/)
#   are left out. Not needed when claude.ai syncs from GitHub.
# ---

set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$repo_root"

mkdir -p dist
rm -f dist/sc_skills.zip

zip -r -q dist/sc_skills.zip .claude-plugin skills README.md \
  -x '*.DS_Store' '*__pycache__*'

echo "Built $repo_root/dist/sc_skills.zip"
listing="$(unzip -l dist/sc_skills.zip)"
if grep -q ' \.claude-plugin/plugin\.json$' <<< "$listing"; then
  echo "Check: .claude-plugin/plugin.json is at the zip root"
else
  echo "Error: .claude-plugin/plugin.json is not at the zip root" >&2
  exit 1
fi
