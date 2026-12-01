---
name: skill-name
description: <Verb phrase saying what the skill does and what it produces>. Use when <the request or situation that should trigger it>.
argument-hint: "<REQUIRED_INPUT> [OPTIONAL_INPUT]"
disable-model-invocation: true
metadata:
  category: manuscripts
  runs-in: any
  source: prompt_source_file.md
---

# Skill title

<One to three sentences: what the skill does and what it hands back. `1_code/python/skills.py show` prints this as the summary.>

## Role

You are <persona>. <What you care about and how you work.>

## Context

<Optional. Facts needed before starting: where files live, environment checks ("If `5_system/tags.md` is not in the working directory, stop and say …"), background the rules depend on. Delete this section if not needed.>

## Inputs

Take inputs from the text after the command, the conversation, or attached files. Ask for any required input that is missing.

- **REQUIRED_INPUT** (required): <What it is and what form it can take.>
- **OPTIONAL_INPUT** (optional): <What it is.> Default: <value>.

Text after the command:

<arguments>
$ARGUMENTS
</arguments>

## Modifiers

<Optional. Delete if not needed.>

- **<Label>**: Say "<phrase>" to <effect>.

## Procedure

### Step 1: <Title>

<What to do.>

### Step 2: <Title>

<What to do.>

**Stop:** <What to wait for before continuing.>

### Step 3: <Title>

<What to do.>

## Rules

- <Constraint that holds across all steps.>
- Do not invent citations, datasets, parameters, or results. Write `[citation needed]` or `[not stated in provided text]` instead.

## Output

- **<Deliverable>** (chat): <What is printed in the reply.>
- **<Deliverable>** (file): <Path and contents of a new file.>
- **<Deliverable>** (edit): <Which existing file changes, and how.>

### <Deliverable>

<Format detail: sections, table columns, length.>

## Examples

<Optional. A short worked example, or a pointer such as: Read [reference/worked_example.md](reference/worked_example.md) for a full example. Delete if not needed.>

## Writing style

<Optional. For prose skills, paste a style block here. Delete this section otherwise.>
