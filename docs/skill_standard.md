# Skill file standard

Every `skills/<name>/SKILL.md` in this plugin follows this layout. A fixed layout keeps skills predictable for the model and lets `1_code/python/skills.py` read their inputs, modifiers, and outputs. Start new skills from [skill_template.md](skill_template.md) in this folder.

Check all skills with:

```sh
python3 1_code/python/skills.py check          # lint every skill against this standard
python3 1_code/python/skills.py index          # one line per skill
python3 1_code/python/skills.py show add-task  # help for one skill
python3 1_code/python/skills.py index --json   # machine-readable
```

## Frontmatter

| Key | Required | Rule |
|---|---|---|
| `name` | yes | Kebab case, same as the folder name. |
| `description` | yes | One line, 1024 characters or fewer. What it does, then `Use when …`. Claude uses this to decide when to load an `auto` skill, so name the trigger plainly. Do not use `: ` (colon and space) unless the value is quoted; YAML reads it as a nested key. |
| `argument-hint` | yes | Quoted string shown in the `/` autocomplete. `<REQUIRED>` and `[OPTIONAL]`, using the input names from `## Inputs`. Always quote it: an unquoted value starting with `[` is parsed as a YAML list. |
| `disable-model-invocation` | manual skills only | `true` makes the skill run only from its slash command. Leave it out for `auto` skills. |
| `metadata.category` | yes | One of `writing`, `manuscripts`, `peer-review`, `code`, `spatial`, `vault`. |
| `metadata.runs-in` | yes | `any` (chat or Claude Code), `repo-root` (Claude Code at a repository root), or `vault-root` (Claude Code at the Obsidian vault root). |
| `metadata.source` | yes | The vault prompt the skill came from, or `none`. |

No other keys. `metadata` values are plain strings (Agent Skills spec).

## Body

One H1 (the skill title), then a summary paragraph, then H2 sections from this list, in this order. Inputs, Procedure, and Output are required. Other material goes under an H3 inside the closest section; do not add new H2s.

| H2 | Required | Holds |
|---|---|---|
| `## Role` | no | Persona and working stance. |
| `## Context` | no | Environment checks, where files live, background the rules depend on. |
| `## Inputs` | yes | The input list and the `$ARGUMENTS` block. |
| `## Modifiers` | no | Phrases the user can add to change one run. |
| `## Procedure` | yes | The steps, in order. |
| `## Rules` | no | Constraints that apply to every step. |
| `## Output` | yes | The deliverable list, then format detail. |
| `## Examples` | no | Worked examples, or a pointer to one in `reference/`. |
| `## Writing style` | no | The synced style block, verbatim. Always last. |

### Summary paragraph

The first paragraph after the H1. One to three sentences on what the skill does and what it hands back. No heading.

### Inputs

```markdown
- **NAME** (required): What it is.
- **NAME** (optional): What it is. Default: value.
```

- Names are `UPPER_SNAKE_CASE`, and the rest of the skill refers to them by that name.
- `$ARGUMENTS` appears once, inside `<arguments>` tags, under the list. Say what to do when it is empty (use the conversation or attachments, or ask).
- Skills that pick a mode from the first word (`audit` / `revise`) list it as an input such as `PASS`.

### Modifiers

```markdown
- **Label**: Say "phrase" to effect.
```

### Procedure

Either a numbered list or `### Step N: Title` subsections, numbered from 0 or 1. Mark every point where the skill must pause with a line starting `**Stop:**`, so help output can list them.

### Output

Start with the deliverable list, then any `### <Deliverable>` format sections.

```markdown
- **Name** (chat): Printed in the reply.
- **Name** (file): A new file, with its path.
- **Name** (edit): An existing file changed in place.
```

## Formatting

- Sentence-case headings, no bold or numbering in H2s, no ALL-CAPS headings.
- No XML tags as section wrappers. Use headings, and refer to other sections by name ("the Entry format section"). XML tags are fine for wrapping input material (`<arguments>`, `<worklog>`).
- No `---` horizontal rules between sections.
- Link bundled files relatively (`[reference/x.md](reference/x.md)`); run scripts as `python3 ${CLAUDE_SKILL_DIR}/scripts/x.py`.
- Canadian English (`-our`, `-re`, doubled *l*, `-ize`/`-yze`).
- Keep SKILL.md under about 500 lines; move long checklists, skeletons, and examples to `reference/`.
