# sc_skills

Claude plugin for the ABMI Science Centre. The repository root is the plugin root.

- Skills live in `skills/<name>/SKILL.md` and follow `docs/skill_standard.md`. Start new skills from `docs/skill_template.md`.
- Run `python3 scripts/skills.py check` after any skill change; it must pass before committing.
- Keep `.claude-plugin/` and `skills/` at the top level. Do not add a `version` field to `plugin.json`.
- `review-code-rubric` is also kept in the `claude_skills` repo; `scripts/sync_from_claude_skills.sh` copies it here.
- Use Canadian English.
