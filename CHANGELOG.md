# Changelog

## Unreleased

- Create the `sc_skills` plugin.
- Add `review-code-rubric`, copied from the `bgc` plugin (`claude_skills`): reviews a repository against the ABMI Science Centre code standards and rates all 35 standards of the section 6 code review rubric.
- Add `scripts/skills.py` (skill linter, adapted from `claude_skills`), the skill authoring standard and template in `docs/`, and build, sync, and publish scripts in `scripts/`.
- Flatten the layout: drop the `project_template` analysis folders (`0_data/` to `4_writing/`), `AGENTS.md`, and `.gitattributes`; move tooling from `1_code/` to `scripts/`.
