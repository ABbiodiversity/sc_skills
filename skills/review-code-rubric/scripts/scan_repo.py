#!/usr/bin/env python3
"""Gather static evidence for an ABMI code review. Read-only.

Usage:
    python3 scan_repo.py [REPO_ROOT] [--scope PATH ...] [--json] [--max-files N]

Reports facts for the rubric in ../reference/rubric.md: the folder layout against the
ABMI project structure, code file naming and numeric prefixes, per-file line length,
indentation, header components, numbered section headers, likely commented-out code,
reproducibility red flags, and duplicate function definitions. It never runs, edits, or
moves anything. Every count is a heuristic: confirm by reading the code before rating.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

CODE_EXT = {".R": "R", ".r": "R", ".py": "Python", ".js": "JavaScript",
            ".Rmd": "Rmd", ".qmd": "Quarto", ".sh": "Shell"}
SKIP_DIRS = {".git", ".Rproj.user", "renv", "node_modules", "__pycache__", ".venv",
             "venv", ".ipynb_checkpoints", "_book", "_site", ".quarto", "site-libs"}
EXPECTED = {
    "0_data": ["external", "processed"],
    "1_code": [],
    "2_pipeline": [],
    "3_output": ["data", "figures", "maps", "models", "tables"],
    "4_writing": ["manuscript", "reports"],
    "5_presentations": [],
    "6_bookdown": [],
}
ENV_FILES = ["renv.lock", "DESCRIPTION", "requirements.txt", "environment.yml",
             "pyproject.toml", "setup.py", "Pipfile", "package.json", ".Rprofile"]
HEADER_KEYS = {
    "title": r"\btitle\s*:",
    "author": r"\bauthors?\s*:",
    "date": r"\b(created|date|modified|updated)\s*:",
    "inputs": r"\binputs?\s*:",
    "outputs": r"\boutputs?\s*:",
    "notes": r"\b(notes?|description)\s*:",
}
# Numbered section header: "# 2. Data cleaning ----" or "## 2.1 Filter ----"
R_SECTION = re.compile(r"^\s*#{1,4}\s*\d+(\.\d+)*\.?\s+\S.*(-{4,}|={4,}|#{4,})\s*$")
ANY_NUM_SECTION = re.compile(r"^\s*(#{1,4}|//+)\s*\d+(\.\d+)*\.?\s+[A-Za-z\[]")
CODEY_COMMENT = re.compile(
    r"^\s*#+\s*("
    r"[\w.$]+\s*(<-|<<-|=(?!=))\s*\S"            # assignment
    r"|library\(|require\(|source\(|import\s|from\s+\S+\s+import"
    r"|.*%>%|.*\|>\s*$|.*\)\s*$|.*\{\s*$|^\}\s*$"  # pipes, trailing ) { }
    r"|(print|cat|write\w*|save\w*|plot|ggplot|mutate|filter|select)\("
    r")"
)
ROXY_OR_DOC = re.compile(r"^\s*(#'|##'|#\s*@|#\s*Example|#\s*e\.g\.)", re.I)
FLAGS = {
    "setwd": re.compile(r"\bsetwd\s*\("),
    "absolute_path": re.compile(r"[\"'](/Users/|/home/|[A-Za-z]:[\\/]|\\\\)"),
    "install_packages": re.compile(r"\binstall\.packages\s*\(|pip install"),
    "rm_list_ls": re.compile(r"rm\s*\(\s*list\s*=\s*ls\s*\("),
    "set_seed": re.compile(r"\bset\.seed\s*\(|np\.random\.seed|random\.seed|default_rng\("),
    "input_checks": re.compile(r"\bstopifnot\s*\(|\bstop\s*\(|checkmate::|assert_|\bassert\b|\braise\b|validate_that"),
    "error_handling": re.compile(r"\btryCatch\s*\(|\btry\s*\(|^\s*try\s*:|\bexcept\b|withCallingHandlers"),
    "logging": re.compile(r"\bmessage\s*\(|\bcat\s*\(|\blogger::|\blog_\w+\(|\blogging\.|\bprint\s*\(|print\("),
    "parallel": re.compile(r"\b(future|furrr|parallel|foreach|doParallel|mclapply|parLapply|multiprocessing|joblib|concurrent\.futures|dask)\b|cores\s*="),
    "for_loop": re.compile(r"^\s*for\s*\("),
    "growing_object": re.compile(r"(\w+)\s*<-\s*(rbind|c|bind_rows)\s*\(\s*\1\b"),
    "tests": re.compile(r"\btest_that\s*\(|\bexpect_\w+\(|def test_\w+\("),
}
LIB_CALL = re.compile(r"^\s*(library|require)\s*\(([^)]+)\)(.*)$")
R_FUNDEF = re.compile(r"^\s*([A-Za-z.][\w.]*)\s*(<-|=)\s*function\s*\(")
PY_FUNDEF = re.compile(r"^\s*def\s+(\w+)\s*\(")
JS_FUNDEF = re.compile(r"^\s*(?:var|let|const)?\s*(\w+)\s*=\s*function\s*\(|^\s*function\s+(\w+)\s*\(")


def naming_style(stem: str) -> str:
    s = re.sub(r"^\d+[_\-]?", "", stem)
    if not s:
        return "numeric-only"
    if re.search(r"[^\w\-.]", s):
        return "special-characters"
    if re.fullmatch(r"[a-z0-9]+(_[a-z0-9]+)*", s):
        return "snake_case"
    if re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", s):
        return "kebab-case"
    if re.fullmatch(r"[a-z]+([A-Z0-9][a-z0-9]*)*", s):
        return "camelCase"
    if re.fullmatch(r"[A-Z][a-z0-9]+([A-Z][a-z0-9]*)*", s):
        return "PascalCase"
    return "mixed"


def walk(root: Path, scopes: list[Path]):
    for base in scopes:
        if base.is_file():
            yield base
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
            for f in sorted(filenames):
                yield Path(dirpath) / f


def scan_file(path: Path, lang: str) -> dict:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        return {"error": str(e)}
    lines = text.splitlines()
    n = len(lines)
    long_lines = [i + 1 for i, l in enumerate(lines) if len(l.rstrip("\n")) > 80]
    tab_indent = sum(1 for l in lines if l.startswith("\t"))
    space_indent = sum(1 for l in lines if l.startswith("  "))
    head = "\n".join(lines[:40])
    header = {k: bool(re.search(p, head, re.I)) for k, p in HEADER_KEYS.items()}
    roxygen = bool(re.search(r"^\s*#'\s*@param|^\s*#'\s*@return", text, re.M))
    py_doc = lang == "Python" and bool(re.search(r'"""[\s\S]*?(Args|Parameters|Returns)[\s\S]*?"""', text))
    sections = sum(1 for l in lines if R_SECTION.match(l))
    num_sections = sum(1 for l in lines if ANY_NUM_SECTION.match(l))
    in_header = False
    commented_code = []
    for i, l in enumerate(lines):
        if re.match(r"^\s*#\s*---\s*$", l) or re.match(r'^\s*"""', l):
            in_header = not in_header if i < 40 else in_header
        if in_header or ROXY_OR_DOC.match(l):
            continue
        if lang in ("R", "Python", "Shell", "Rmd", "Quarto") and CODEY_COMMENT.match(l):
            commented_code.append(i + 1)
        elif lang == "JavaScript" and re.match(r"^\s*//\s*(var|let|const|\w+\s*=|\w+\(|Map\.|Export\.|print\()", l):
            commented_code.append(i + 1)
    flags = {}
    is_comment = [bool(re.match(r"^\s*(#|//|\*|/\*)", l)) for l in lines]
    for k, rx in FLAGS.items():
        hits = [i + 1 for i, l in enumerate(lines) if not is_comment[i] and rx.search(l)]
        if hits:
            flags[k] = {"count": len(hits), "lines": hits[:8]}
    libs = [(i + 1, m.group(2).strip(), "version" in m.group(3).lower())
            for i, l in enumerate(lines) if (m := LIB_CALL.match(l))]
    fundefs = []
    for i, l in enumerate(lines):
        m = R_FUNDEF.match(l) or PY_FUNDEF.match(l)
        if lang == "JavaScript":
            m2 = JS_FUNDEF.match(l)
            if m2:
                fundefs.append((m2.group(1) or m2.group(2), i + 1))
        elif m:
            fundefs.append((m.group(1), i + 1))
    return {
        "lines": n,
        "long_lines": len(long_lines),
        "long_line_examples": long_lines[:8],
        "tab_indented": tab_indent,
        "space_indented": space_indent,
        "header": header,
        "roxygen": roxygen,
        "python_docstring": py_doc,
        "foldable_numbered_sections": sections,
        "numbered_sections": num_sections,
        "commented_code_lines": len(commented_code),
        "commented_code_examples": commented_code[:8],
        "flags": flags,
        "libraries": [{"line": a, "pkg": b, "version_comment": c} for a, b, c in libs],
        "functions": fundefs,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--scope", nargs="*", default=None,
                    help="Folders or files (relative to root) to limit the code scan to")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-files", type=int, default=400)
    a = ap.parse_args()
    root = Path(a.root).resolve()
    if not root.is_dir():
        print(f"Not a directory: {root}", file=sys.stderr)
        return 2
    scopes = [root / s for s in a.scope] if a.scope else [root]

    top = sorted(p.name for p in root.iterdir())
    layout = {}
    for d, subs in EXPECTED.items():
        p = root / d
        layout[d] = {
            "present": p.is_dir(),
            "subfolders": sorted(x.name for x in p.iterdir() if x.is_dir()) if p.is_dir() else [],
            "expected_subfolders": subs,
        }
    gi = (root / ".gitignore")
    gitignore = gi.read_text(errors="replace").splitlines() if gi.exists() else None
    readmes = sorted(str(p.relative_to(root)) for p in walk(root, [root])
                     if p.name.lower() in ("readme.md", "readme.txt", "readme.rmd", "readme.qmd"))
    env = [f for f in ENV_FILES if (root / f).exists()]

    files = []
    for p in walk(root, scopes):
        lang = CODE_EXT.get(p.suffix)
        if lang:
            files.append((p, lang))
    truncated = len(files) > a.max_files
    files = files[: a.max_files]

    per_file = {}
    naming = Counter()
    prefixes = defaultdict(list)
    outside_code = []
    fun_index = defaultdict(list)
    for p, lang in files:
        rel = str(p.relative_to(root))
        info = scan_file(p, lang)
        info["language"] = lang
        info["naming"] = naming_style(p.stem)
        naming[info["naming"]] += 1
        m = re.match(r"^(\d+)", p.stem)
        info["numeric_prefix"] = m.group(1) if m else None
        if m:
            prefixes[str(p.parent.relative_to(root))].append((int(m.group(1)), p.name))
        if not rel.startswith("1_code") and not rel.startswith("6_bookdown"):
            outside_code.append(rel)
        for name, line in info.get("functions", []):
            fun_index[name].append(f"{rel}:{line}")
        per_file[rel] = info

    prefix_issues = {}
    for folder, items in prefixes.items():
        nums = sorted(n for n, _ in items)
        dup = sorted({n for n in nums if nums.count(n) > 1})
        gaps = [x for x in range(nums[0], nums[-1] + 1) if x not in nums] if nums else []
        if dup or gaps:
            prefix_issues[folder] = {"duplicate_prefixes": dup, "missing_numbers": gaps}
    duplicates = {k: v for k, v in fun_index.items() if len(v) > 1}

    totals = Counter()
    for info in per_file.values():
        totals["lines"] += info.get("lines", 0)
        totals["long_lines"] += info.get("long_lines", 0)
        totals["commented_code_lines"] += info.get("commented_code_lines", 0)
        if info.get("long_lines"):
            totals["files_with_long_lines"] += 1
        h = info.get("header", {})
        if all(h.values()):
            totals["files_full_header"] += 1
        elif any(h.values()):
            totals["files_partial_header"] += 1
        if info.get("numbered_sections"):
            totals["files_with_numbered_sections"] += 1
        if info.get("tab_indented") and info.get("space_indented"):
            totals["files_mixed_indent"] += 1

    report = {
        "root": str(root),
        "top_level": top,
        "layout": layout,
        "readmes": readmes,
        "gitignore": gitignore,
        "environment_files": env,
        "code_files": len(per_file),
        "code_files_truncated_at": a.max_files if truncated else None,
        "naming": dict(naming),
        "prefix_issues": prefix_issues,
        "code_outside_1_code": outside_code,
        "duplicate_function_names": duplicates,
        "totals": dict(totals),
        "files": per_file,
    }
    if a.json:
        print(json.dumps(report, indent=1, default=str))
        return 0

    out = [f"# Scan of {root}", ""]
    out.append("## Layout")
    for d, v in layout.items():
        subs = ", ".join(v["subfolders"]) or "-"
        out.append(f"- {d}: {'present' if v['present'] else 'MISSING'} (subfolders: {subs})")
    out.append(f"- READMEs: {', '.join(readmes) or 'none'}")
    out.append(f"- .gitignore: {'present' if gitignore is not None else 'none'}"
               + (f" (mentions 0_data: {any('0_data' in l for l in gitignore)},"
                  f" 2_pipeline: {any('2_pipeline' in l for l in gitignore)})" if gitignore else ""))
    out.append(f"- Environment files: {', '.join(env) or 'none'}")
    out.append(f"- Other top-level items: {', '.join(t for t in top if t not in EXPECTED) or '-'}")
    out += ["", "## Code files"]
    out.append(f"- Count: {len(per_file)}" + (f" (truncated at {a.max_files})" if truncated else ""))
    out.append(f"- Naming: {dict(naming)}")
    out.append(f"- Prefix issues: {prefix_issues or 'none'}")
    out.append(f"- Code outside 1_code/: {', '.join(outside_code) or 'none'}")
    out.append(f"- Duplicate function names: {duplicates or 'none'}")
    out.append(f"- Totals: {dict(totals)}")
    out += ["", "## Per file", "",
            "| file | lang | lines | >80 | commented code | header (T A D I O N) | numbered sections | flags |",
            "|---|---|---|---|---|---|---|---|"]
    for rel, i in per_file.items():
        if "error" in i:
            out.append(f"| {rel} | read error: {i['error']} | | | | | | |")
            continue
        h = i["header"]
        hdr = " ".join("Y" if h[k] else "-" for k in HEADER_KEYS)
        if i["roxygen"]:
            hdr += " roxygen"
        fl = ", ".join(f"{k}:{v['count']}" for k, v in i["flags"].items())
        nolv = sum(1 for x in i["libraries"] if not x["version_comment"])
        if nolv:
            fl += f", library_no_version:{nolv}"
        out.append(f"| {rel} | {i['language']} | {i['lines']} | {i['long_lines']} | "
                   f"{i['commented_code_lines']} | {hdr} | {i['numbered_sections']} | {fl} |")
    out += ["", "Heuristic counts. Confirm by reading before rating. Use --json for line numbers."]
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
