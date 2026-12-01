# ABMI Science Centre code standards (condensed)

Condensed from the README of `github.com/ABbiodiversity/code_standards`, sections 1 to 7.
Snapshot taken 2026-12-01. The repository is the source of truth; if it is reachable and
differs from this file, follow the repository. The standards say every project is unique,
and a documented, reasoned departure from them is acceptable.

## 1. Script templates

Templates in [templates/](templates/): `r_module.R`, `r_function.R`, `python_module.py`,
`python_function.py`, `javascript_module.js`, `javascript_function.js`. New repositories
start from the `r_project_template` repository, which carries the directory structure in
section 5.

## 2. Code style

- R follows the tidyverse style guide (style.tidyverse.org). `styler::style_file(path,
  style = tidyverse_style)` auto-formats.
- File names are meaningful, have no special characters, and use one convention:
  `snake_case` (`1_your_code_name.R`), `kebab-case` (`1-your-code-name.R`), or `camelCase`
  (`1YourCodeName.R`).
- Numeric prefixes show the run order: `00_process_response_data.R`,
  `01_process_predictor_data.R`, … `10_visualize_results.R`.
- Object names are concise, descriptive, and consistent (`bird_data`, `pred_var`).
- Syntax: a space after commas; spaces around operators (`==`, `+`, `-`, `<-`); `{` ends a
  line and `}` starts one; `<-` for assignment; lines at most 80 characters; comments start
  with `# ` and explain purpose, inputs, outputs, and rationale.

## 3. Documenting code

Scripts start with a header:

```r
# ---
# title: "Title"
# author: "Your Name"
# created: "YYYY-MM-DD"
# inputs: [list the required input files]
# outputs: [list the output files produced by the script]
# notes:
#   "This script performs [main purpose]. The script uses [inputs] to
#   [main steps]. The script produces [final output]."
# ---
```

| Component | Content |
|---|---|
| Title | Brief, descriptive name summarizing the purpose |
| Author | Person or team responsible |
| Date | Creation or last modification date, `YYYY-MM-DD` |
| Inputs | Input data, files, or parameters, with paths or formats |
| Outputs | Output files, formats, and what they represent |
| Notes | What the code does and why; may list proposed improvements |

The body is divided into numbered, labelled sections:

- `# 1. Setup ----` first, with `## 1.1 Load packages ----` (each `library()` with a comment
  giving its use and version, e.g. `library(tidyverse) # data manipulation (version: 1.3.1)`)
  and `## 1.2 Import data ----` (describe the data loaded).
- Each later section has a numbered heading (`# 2. Data Cleaning ----`) followed by a
  comment describing its purpose, and numbered subheadings as needed (`## 2.1 Filter data
  ----`).
- Headings end with four trailing `-`, `=`, or `#` so RStudio can fold them and list them
  in Jump To.

## 4. Documenting functions

Functions use a roxygen2 header:

| Component | Content |
|---|---|
| Title | Brief, descriptive title |
| Description | What the function does |
| `@param` | Each argument: name, type, meaning |
| `@return` | Type and content of the return value |
| `@example` | Reproducible example: data, call, expected output |

Each major step in the body has a numbered comment (`# Step 1: …`) and the function ends
with an explicit `return()`.

## 5. Project directory structure

| Folder | Contents |
|---|---|
| `0_data/` | Raw and manipulated data (usually gitignored) |
| `0_data/external/` | Original, unprocessed data from external sources; never overwritten |
| `0_data/processed/` | Cleaned, analysis-ready data |
| `1_code/` | All code, by language or type (`r_scripts/`, `GEE/`, `python_scripts/`, `bash_scripts/`) |
| `2_pipeline/` | Intermediate files: checkpoints, logs, temporary and partial outputs (usually gitignored) |
| `3_output/` | Final outputs: `data/`, `figures/`, `maps/`, `models/`, `tables/` |
| `4_writing/` | `manuscript/`, `reports/` |
| `5_presentations/` | `slides/`, `posters/` |
| `6_bookdown/` | Bookdown documentation: `index.Rmd`, `_bookdown.yml`, chapter `.Rmd` files |
| `README.md` | Project goals and scope, environment setup (libraries, data sources, languages), how to run the steps and find key files |

Projects in languages other than R should keep a similar structure.

## 6. Code review

Reviews cover five areas: Code Formatting, Project Structure, Functional Correctness,
Efficiency, Intelligibility. The full rubric is in [rubric.md](rubric.md).

## 7. Science Centre GitHub policy

- Repositories used for ABMI work are private during development.
- Make a repository public when it holds no sensitive information (e.g., site locations,
  proprietary data products) and the associated data product has been released (or
  later). Repositories for internal processes (e.g., data cleaning) may stay private.
- Repositories may start under a personal account but are transferred to the
  `ABbiodiversity` organization account at public release, at private release of a
  completed internal product, or when the author leaves the ABMI.
- Archive (read-only) when active development has ended.
- Add a release tag when work is complete, versioned `vMAJOR.MINOR.PATCH` (e.g., v1.0.2).
- Name repositories in CamelCase (e.g., `StreamConnectivity`, `BirdModels`).
- Suggested topics: `documentation`, `internal-tool`, `species-distribution-models`,
  `project`, `r-package`.
