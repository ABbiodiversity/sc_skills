<img src="docs/images/abmi_logo.png" alt="ABMI Logo" width="300" style="margin-top: 40px;">

# sc_skills
![In Development](https://img.shields.io/badge/Status-In%20Development-yellow)
![Languages](https://img.shields.io/badge/Languages-Markdown%20%7C%20Python%20%7C%20Shell-blue)


## Table of Contents
- [About](#about)
- [Skills](#skills)
- [Install](#install)
- [Update](#update)
- [Directory Structure](#directory-structure)
- [Methodological Workflow](#methodological-workflow)
- [Script Summary Table](#script-summary-table)
- [Contact](#contact)

---

## About

`sc_skills` is a Claude plugin of skills for the ABMI Science Centre. Skills are called as `/sc_skills:<skill-name>` in claude.ai, the Claude desktop app, and Claude Code.

## Skills

| skill | purpose | invocation |
|---|---|---|
| review-code-rubric | Review a repository against the [Science Centre code standards](https://github.com/ABbiodiversity/code_standards) and rate all 35 standards of the section 6 code review rubric; returns a summary and the filled rubric | manual |

### review-code-rubric

`/sc_skills:review-code-rubric [REPO] [SCOPE] [CONTEXT]`, run from the repository root or given a path or GitHub URL.

- Rates each standard Meets / Needs Improvement / Not Met (plus N/A and Not assessed) with file-and-line evidence.
- Returns a summary (verdict, scorecard, strengths, ranked fixes, confidence) and the filled rubric in the rubric sheet's columns.
- Read-only. Runs nothing beyond syntax checks unless you say `execute <script>`.
- Say `save` to write `code_review_<date>.md` and a CSV you can paste into a copy of the rubric sheet.
- Say `quick` for a sampled review, or `live rubric` to read the current Google Sheet instead of the bundled snapshot.

Bundled material, to update when the standards change:

- `reference/rubric.md`: snapshot of the rubric sheet, with an ID and a "how to judge" note per standard.
- `reference/code_standards.md`: the standards README, condensed.
- `reference/templates/`: copies of the upstream script and function templates.
- `scripts/scan_repo.py <repo>`: read-only scanner for static evidence (layout, naming, prefixes, line length, headers, numbered sections, commented-out code, reproducibility flags, duplicate functions).

## Install

Install once, on claude.ai. Claude Code picks the plugin up from your claude.ai account.

1. In claude.ai or the desktop app, open **Customize → Plugins**.
2. In **Personal plugins**, click **+**, then **Add marketplace**, and enter `OWNER/sc_skills` (the GitHub owner the repo was published under).
3. Install `sc_skills` from the marketplace, and turn on automatic sync.
4. Start a new chat. The skills appear as `/sc_skills:<skill-name>`.
5. In Claude Code (VS Code), sign in with the same account and reload the window. Do not also install the plugin with `claude plugin install`; two copies make every skill appear twice.

For a private repository, claude.ai needs access to it through its GitHub connection.

## Update

Changes flow one way: GitHub → claude.ai → Claude Code.

1. Edit the skill (or run `bash 1_code/shell/sync_from_claude_skills.sh` if the working copy lives in `claude_skills`).
2. Run `python3 1_code/python/skills.py check` until it passes.
3. Commit and push.
4. Wait for claude.ai to sync, or sync manually: **Customize → Plugins → Manage marketplaces**, then **⋯ → Check for updates** on `sc-skills`, and confirm the synced commit matches `git rev-parse --short HEAD`.
5. Start a new chat, and reload the VS Code window.

`plugin.json` has no `version` field, so every pushed commit counts as a new version.

### Adding a skill

Copy [docs/skill_template.md](docs/skill_template.md) to `skills/<name>/SKILL.md`, follow [docs/skill_standard.md](docs/skill_standard.md), and run `python3 1_code/python/skills.py check` until it passes. Add a row to the Skills table above.

## Directory Structure

| **Item**                 | **Description**                        |
| ------------------------ | -------------------------------------- |
| **.claude-plugin/**      | Plugin and marketplace manifests       |
| **skills/**              | One folder per skill (`SKILL.md`, `reference/`, `scripts/`) |
| **0_data/**              | Not used by the plugin (template)      |
| **1_code/**              | Repository tooling                     |
| ├── python/              | Skill linter and help (`skills.py`)    |
| └── shell/               | Build, sync, and publish scripts       |
| **2_pipeline/**          | Not used by the plugin (template)      |
| **3_output/**            | Not used by the plugin (template)      |
| **4_writing/**           | Not used by the plugin (template)      |
| **docs/**                | Skill authoring standard and template; images |
| **README.md**            | Project overview and instructions      |

The plugin root is the repository root, so `.claude-plugin/` and `skills/` must stay at the top level.

## Methodological Workflow

1. Write or change a skill in `skills/<name>/`.
2. Lint it with `1_code/python/skills.py check`.
3. Commit and push; claude.ai syncs the plugin from GitHub.

## Script Summary Table

| Script | Purpose |
|---|---|
| `1_code/python/skills.py` | `check` lints skills against `docs/skill_standard.md`; `index` lists skills; `show <name>` prints help for one skill |
| `1_code/shell/publish_to_github.sh` | One-time: set the repo URL, make the first commit, create the private GitHub repo, and push |
| `1_code/shell/sync_from_claude_skills.sh` | Copy `review-code-rubric` from the `claude_skills` repo and lint it |
| `1_code/shell/build_zip.sh` | Build `dist/sc_skills.zip` for a manual upload to claude.ai |
| `skills/review-code-rubric/scripts/scan_repo.py` | Read-only evidence scanner used by the review skill |

## Contact

For any questions regarding the contents of this repository, please contact Brendan Casey at brendan.casey@ualberta.ca.
