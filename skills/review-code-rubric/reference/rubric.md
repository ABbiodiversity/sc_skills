# ABMI Science Centre code review rubric

Source: the `code_review_rubric` Google Sheet (Sheet1, A1:F36) linked from section 6 of
`github.com/ABbiodiversity/code_standards`. The sheet is the up-to-date version; where the
README table words a standard differently, the sheet wording is used here. Snapshot taken
2026-12-01. If the sheet has changed, use the sheet.

Sheet columns: `Section | Standard | Meets | Needs Improvement | Not Met | Comments`.

The `ID` column and the "How to judge" notes are additions for this skill; they are not in
the sheet. The IDs let the summary cite standards briefly. Strip them when pasting back
into the sheet.

## Ratings

| Rating | Use when |
|---|---|
| Meets | The standard holds across the reviewed code, with at most isolated, trivial lapses. |
| Needs Improvement | The standard is partly met: followed in some files or sections but not others, or met in form but weak in substance. |
| Not Met | The standard is absent or broken across most of the reviewed code, or a single lapse makes results wrong or the code unrunnable. |
| N/A | The standard does not apply (for example, no compute-heavy step for parallel processing, no manuscript yet for `4_writing/`). Not a sheet column: leave all three rating cells blank in the sheet and write "N/A: <reason>" in Comments. |
| Not assessed | There is not enough evidence to rate it (for example, visibility unknown, code not executed). Leave the rating cells blank and say why in Comments. |

Every rating needs evidence in Comments: a file and line (`1_code/r_scripts/02_fit.R:44`), a
scan count ("212 of 1,940 lines over 80 characters, 9 of 11 files"), or the check that was
run. A rating with no evidence is not allowed.

## Standards

### Code formatting

| ID | Standard | How to judge |
|---|---|---|
| CF1 | Styled according to a standard guide (e.g., tidyverse style guide) | R: tidyverse (spaces around operators and after commas, `<-` assignment, `{` ends a line, `}` starts one). Python: PEP 8. JS/GEE: a consistent style. If `styler`/`lintr` or `black`/`ruff` is installed, a dry-run check is strong evidence; do not rewrite files. |
| CF2 | Consistent indentation, spacing, and line length (e.g., 80-character limit) | Scanner: lines over 80, tab vs space indentation, mixed indentation. A few long URLs or paths are minor. |
| CF3 | Variable and function names are concise, descriptive, and consistently named | One case convention per language; no `df2`, `temp`, `x1` for long-lived objects; no mixed `camelCase` and `snake_case` in one file. |
| CF4 | Code is free of commented-out, unused, or duplicate lines | Scanner's commented-out code estimate, then confirm by reading. Example code inside a roxygen `@example` or a header does not count. Objects created and never used count. |
| CF5 | Functions and code blocks are ordered logically, with consistent structure across files | Setup first (packages, data), then numbered steps; functions defined before use or sourced from a functions file; the same skeleton across scripts. |

### Project structure

| ID | Standard | How to judge |
|---|---|---|
| PS1 | File names follow a consistent naming convention (e.g., snake_case, camelCase, kebab-case) | Scanner's naming-convention tally for code files. One dominant convention, no spaces or special characters. |
| PS2 | File names describe their purpose and use numeric prefixes (e.g., 01_clean_data.R) | Run-order scripts carry prefixes with no collisions or unexplained gaps. Helper/function files may be unprefixed if they are not run directly; say so. |
| PS3 | Data is organized in a `0_data/` folder with clear subfolders such as `external/` and `processed/` | Folder present with raw vs processed split. Data is often gitignored: check `.gitignore` and any README description of the layout before rating Not Met. |
| PS4 | Code is stored in 1_code/, grouped by language if needed (e.g., r_scripts/, python_scripts/) | Code files outside `1_code/` (other than an R package's `R/`, top-level runners, or `6_bookdown/` chunks) count against it. |
| PS5 | Intermediate or temporary files (e.g., transformed data, intermediate rasters, logs, checkpoints) are stored in `2_pipeline/` | Look for intermediates written to `0_data/`, `3_output/`, or the repo root; check write paths in the code, not only the folder list. |
| PS6 | Outputs are in 3_output/ and organized into subfolders (e.g., figures/, models/, tables/, maps/) | Check where scripts write final products. |
| PS7 | Manuscripts and reports are stored in 4_writing/ | N/A if the project has no written products. |
| PS8 | Includes a README.md that explains the project structure, setup steps, and dependencies | All three parts: structure, setup, dependencies. A README with only a title is Not Met. |
| PS9 | Repository visibility follows ABMI policy (private during development, public when appropriate) | Policy: private during development; public once there is no sensitive information (e.g., site locations, proprietary products) and the data product is released; internal-process repos may stay private; transfer to the ABbiodiversity organization account at release or when the author leaves; add a release tag (vX.Y.Z) when work is complete; repo names in CamelCase. Visibility needs `gh` or the user; otherwise Not assessed. Flag committed sensitive data (site coordinates, credentials) whatever the visibility. |

### Functional correctness

| ID | Standard | How to judge |
|---|---|---|
| FC1 | Inputs are validated for type, length, and missing values | Functions check their arguments (`stopifnot`, `stop()`, `checkmate`, `assert`, `raise`); scripts check loaded data (expected columns, row counts, CRS, NA counts). |
| FC2 | Input edge cases (e.g., nulls, empty, extreme values) are handled appropriately | Read joins, filters, divisions, `na.rm`, empty subsets, zero-length loops, rasters with all-NA cells. Cite the specific line where an edge case breaks or is handled. |
| FC3 | Environment and dependencies are reproducible and documented | `renv.lock`, `DESCRIPTION`, `requirements.txt`, `environment.yml`, or `pyproject.toml`; package versions in `library()` comments; no `install.packages()` in analysis scripts; no `setwd()` or absolute paths; `set.seed()` before stochastic steps. |
| FC4 | Code runs without runtime errors | Only rate Meets if the code was run or there is a recent run log. Otherwise rate on a syntax check (`parse()`, `python -m py_compile`) plus static evidence (undefined objects, missing files, unloaded packages) and write "not verified by execution" in Comments. |
| FC5 | Logic is sound and does what's intended | Compare each section against its header, comments, and README. Flag silent row loss in joins, wrong grouping, misaligned rasters, CRS mismatches, off-by-one indexing, thresholds applied inconsistently. |
| FC6 | Outputs are validated against expected results | Tests (`testthat`, `pytest`), assertions on outputs, sanity summaries, comparisons with a known baseline. |
| FC7 | Outputs are logically correct given the inputs | Only judgeable from code if outputs are not available. Check units, ranges, and that saved objects match what the header says is produced. Usually "Needs Improvement" or "Not assessed" without outputs. |
| FC8 | Logging and error handling support debugging and provide informative messages | `message()`/`cat()` progress, section timers, `tryCatch` with informative messages, `logging` in Python. Silent `try()` that swallows errors counts against it. |

### Efficiency

| ID | Standard | How to judge |
|---|---|---|
| EF1 | Avoids redundant computations | Repeated reads of the same file, recomputation inside loops, growing objects in loops (`rbind` in a `for`), re-running heavy steps that could be cached to `2_pipeline/`. |
| EF2 | Uses appropriate data structures for the task (e.g., data frames, lists, matrices, rasters) | `terra`/`sf` for spatial data rather than converting to data frames and back; matrices for numeric algebra; lists for heterogeneous results. |
| EF3 | The code can scale with larger datasets without significant performance issues | Whole-raster `values()` into memory, cartesian joins, nested loops over rows, `apply` over large data frames. |
| EF4 | Uses parallel processing when appropriate | N/A if nothing is compute-heavy. Otherwise look for `future`, `furrr`, `parallel`, `foreach`, `mclapply`, `terra` cores, `multiprocessing`, `joblib`, GEE server-side mapping. |
| EF5 | Uses batch processing when appropriate | Many similar inputs (species, tiles, years) handled by iteration over a list, not by copy-pasted blocks or one script per item. |
| EF6 | Reuses existing code or functions instead of duplicating code | Scanner's duplicate function definitions; copy-pasted blocks differing only in a name or path. |

### Intelligibility

| ID | Standard | How to judge |
|---|---|---|
| IN1 | Code has a commented header with the following components: Title, Author, Date, Inputs, Outputs, and Notes | Scanner's header table. `created:` counts as Date. Function files use the roxygen header (title, description, `@param`, `@return`, `@example`) instead. |
| IN2 | Code is easy to read and understand | Overall judgement from reading: short lines of reasoning, clear names, no deeply nested pipes or one-liners that hide logic. |
| IN3 | Code is modular, with each part serving a clear, single purpose | Scripts that do one stage; functions under roughly 50 lines with one job; no 1,000-line scripts mixing cleaning, modelling, and plotting. |
| IN4 | Includes comments that explain why, not just what | Sample comments: do they give reasons (why this threshold, why this filter) or only restate the code? |
| IN5 | Documentation (README, headers, inline comments) is complete and helpful | README, script headers, and inline comments agree with the code; folder READMEs where useful. |
| IN6 | Code is located in the appropriate file, folder, or package | Functions in a functions file or package, not buried in analysis scripts; scripts in the right `1_code/` subfolder. |
| IN7 | The overall flow of the code is logical and easy to follow, with descriptive, numbered section headers that guide the reader | Scanner's numbered section header counts. R headers end with `----` (or `====`, `####`) so RStudio can fold them; each section has a comment saying what it does. |
