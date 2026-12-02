<img src="docs/images/abmi_logo.png" alt="ABMI Logo" width="300" style="margin-top: 40px;">

# Claude skills
![In Development](https://img.shields.io/badge/Status-In%20Development-yellow)

Claude skills for the ABMI Science Centre, for use in claude.ai, the Claude desktop app, Claude Code, and the Claude Code for VSCode extension.

## Skills

| Command | Purpose |
|---|---|
| `/sc-skills:review-code-rubric` | Review a repository against the [Science Centre code standards](https://github.com/ABbiodiversity/code_standards) and return a summary and the filled code review rubric |

### review-code-rubric

```
/sc-skills:review-code-rubric [REPO] [SCOPE] [CONTEXT]
```

Run it from a repository root, or give a path or GitHub URL as `REPO`. It rates each rubric standard as Meets, Needs Improvement, or Not Met, with file-and-line evidence. It does not change or run the code.

Options to add to the command:

- `save`: write `code_review_<date>.md` and a CSV for the rubric sheet
- `quick`: review a sample of files instead of the whole repository
- `execute <script>`: allow running a script
- `live rubric`: read the current rubric sheet instead of the bundled copy

## Install

1. In claude.ai, open **Customize → Plugins → Personal plugins**, click **+**, choose **Add marketplace**, and enter `bgcasey/sc_skills`.
2. Install `sc-skills` and turn on automatic sync.
3. In Claude Code, sign in with the same account and reload the window. Don't also run `claude plugin install`, or every skill appears twice.

## Update

1. Edit the skill (new skills start from [docs/skill_template.md](docs/skill_template.md) and follow [docs/skill_standard.md](docs/skill_standard.md)).
2. Run `python3 scripts/skills.py check` until it passes.
3. Commit and push. claude.ai syncs from GitHub automatically.

## Contact

Brendan Casey, brendan.casey@ualberta.ca
