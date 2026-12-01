<img src="docs/images/abmi_logo.png" alt="ABMI Logo" width="300" style="margin-top: 40px;">

# sc_skills
![In Development](https://img.shields.io/badge/Status-In%20Development-yellow)
![Languages](https://img.shields.io/badge/Languages-Markdown%20%7C%20Python%20%7C%20Shell-blue)

Claude skills for the ABMI Science Centre. Skills are called as `/sc_skills:<skill-name>` in claude.ai, the Claude desktop app, and Claude Code.

## Skills

| Skill | Purpose |
|---|---|
| `review-code-rubric` | Review a repository against the [Science Centre code standards](https://github.com/ABbiodiversity/code_standards) and return a summary and the filled code review rubric |

### review-code-rubric

```
/sc_skills:review-code-rubric [REPO] [SCOPE] [CONTEXT]
```

Run it from a repository root, or give a path or GitHub URL. It rates all 35 rubric standards (Meets / Needs Improvement / Not Met) with file-and-line evidence, and does not change or run the code.

Add to the command:

- `save` to write `code_review_<date>.md` and a CSV for the rubric sheet
- `quick` for a sampled review
- `execute <script>` to allow running a script
- `live rubric` to read the current rubric sheet instead of the bundled copy

## Install

1. In claude.ai, open **Customize → Plugins → Personal plugins**, click **+**, choose **Add marketplace**, and enter `OWNER/sc_skills`.
2. Install `sc_skills` and turn on automatic sync.
3. In Claude Code, sign in with the same account and reload the window. Don't also install the plugin with `claude plugin install`, or every skill appears twice.

## Update

1. Edit the skill, or run `bash scripts/sync_from_claude_skills.sh` to copy it from `claude_skills`.
2. Run `python3 scripts/skills.py check` until it passes.
3. Commit and push. claude.ai syncs from GitHub; to sync straight away, use **Manage marketplaces → ⋯ → Check for updates**.

To add a skill, copy [docs/skill_template.md](docs/skill_template.md) to `skills/<name>/SKILL.md` and follow [docs/skill_standard.md](docs/skill_standard.md).

## Scripts

- `scripts/skills.py`: lint skills (`check`), list them (`index`), or show help for one (`show <name>`)
- `scripts/sync_from_claude_skills.sh`: copy `review-code-rubric` from `claude_skills`
- `scripts/publish_to_github.sh OWNER`: one-time GitHub setup and first push
- `scripts/build_zip.sh`: build `dist/sc_skills.zip` for manual upload

## Contact

Brendan Casey, brendan.casey@ualberta.ca
