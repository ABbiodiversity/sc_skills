#!/usr/bin/env python3
"""Parse, check, and summarize the skills in this plugin.

Reads skills/<name>/SKILL.md files written to docs/skill_standard.md and
prints a lint report, a one-line-per-skill index, or help for one skill.
Standard library only.

Usage:
    python3 1_code/python/skills.py check [NAME ...]
    python3 1_code/python/skills.py index [--json]
    python3 1_code/python/skills.py show NAME [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SKILLS_DIR = REPO / "skills"

ALLOWED_KEYS = {"name", "description", "argument-hint", "disable-model-invocation", "metadata"}
REQUIRED_KEYS = {"name", "description", "argument-hint", "metadata"}
METADATA_KEYS = {"category", "runs-in", "source"}
CATEGORIES = {"writing", "manuscripts", "peer-review", "code", "spatial", "vault"}
RUNS_IN = {"any", "repo-root", "vault-root"}

SECTION_ORDER = [
    "Role", "Context", "Inputs", "Modifiers", "Procedure",
    "Rules", "Output", "Examples", "Writing style",
]
REQUIRED_SECTIONS = {"Inputs", "Procedure", "Output"}

INPUT_RE = re.compile(r"^- \*\*([A-Z][A-Z0-9_]*)\*\* \((required|optional)\): (.+)$")
MODIFIER_RE = re.compile(r"^- \*\*([^*]+)\*\*: (.+)$")
OUTPUT_RE = re.compile(r"^- \*\*([^*]+)\*\* \((chat|file|edit)\): (.+)$")
XML_SECTION_RE = re.compile(r"^</?([a-z_]+)>\s*$")
XML_ALLOWED = {"arguments", "worklog", "work_log", "input", "assignments",
               "decision_letter", "reviewer_comments", "concordance_table", "manuscript"}
LINK_RE = re.compile(r"\]\(((?:reference|scripts)/[^)#\s]+)\)")


# --- parsing ---------------------------------------------------------------

def parse_frontmatter(text: str) -> tuple[dict, str, list[str]]:
    """Split a SKILL.md into a frontmatter dict and body.

    Handles the flat keys and one-level `metadata:` map this standard allows.
    """
    errors: list[str] = []
    if not text.startswith("---\n"):
        return {}, text, ["missing frontmatter"]
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text, ["unterminated frontmatter"]
    block, body = text[4:end], text[end + 5:]
    fm: dict = {}
    parent = None
    for line in block.splitlines():
        if not line.strip():
            continue
        if line.startswith("  ") and parent:
            key, _, value = line.strip().partition(":")
            fm[parent][key.strip()] = _unquote(value.strip())
            continue
        key, sep, value = line.partition(":")
        if not sep:
            errors.append(f"frontmatter line not key: value: {line!r}")
            continue
        key, value = key.strip(), value.strip()
        quoted = len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'"
        if value and not quoted and (": " in value or " #" in value or value[0] in "[]{}&*!|>%@`"):
            errors.append(f"frontmatter: '{key}' value needs quoting (YAML would misread it)")
        if value == "":
            fm[key] = {}
            parent = key
        else:
            fm[key] = _unquote(value)
            parent = None
    return fm, body, errors


def _unquote(value: str):
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    if value in ("true", "false"):
        return value == "true"
    return value


def strip_code(lines: list[str]) -> list[tuple[int, str]]:
    """Return (line number, text) pairs outside fenced code blocks."""
    out, fence = [], None
    for i, line in enumerate(lines, 1):
        m = re.match(r"^\s*(```+|~~~+)", line)
        if m:
            marker = m.group(1)[:3]
            if fence is None:
                fence = marker
            elif marker == fence:
                fence = None
            continue
        if fence is None:
            out.append((i, line))
    return out


def parse_skill(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    fm, body, fm_errors = parse_frontmatter(text)
    offset = text[: len(text) - len(body)].count("\n")
    lines = body.splitlines()
    visible = strip_code(lines)

    h1 = [(n, l[2:].strip()) for n, l in visible if l.startswith("# ")]
    h2 = [(n, l[3:].strip()) for n, l in visible if l.startswith("## ")]

    sections: dict[str, list[str]] = {}
    current = None
    visible_set = {n for n, _ in visible}
    for n, line in enumerate(lines, 1):
        if n in visible_set and line.startswith("## "):
            current = line[3:].strip()
            sections[current] = []
        elif current:
            sections[current].append(line)

    summary = ""
    if h1:
        after = lines[h1[0][0]:]
        para = []
        for line in after:
            if line.startswith("#"):
                break
            if line.strip():
                para.append(line.strip())
            elif para:
                break
        summary = " ".join(para)

    def grab(section, regex):
        return [m.groups() for m in (regex.match(l) for l in sections.get(section, [])) if m]

    stops = [l.split("**Stop:**", 1)[1].strip()
             for l in sections.get("Procedure", []) if "**Stop:**" in l]

    meta = fm.get("metadata", {}) if isinstance(fm.get("metadata"), dict) else {}
    return {
        "name": fm.get("name", ""),
        "folder": path.parent.name,
        "path": str(path.relative_to(REPO)),
        "description": fm.get("description", ""),
        "argument_hint": fm.get("argument-hint", ""),
        "invocation": "manual" if fm.get("disable-model-invocation") is True else "auto",
        "category": meta.get("category", ""),
        "runs_in": meta.get("runs-in", ""),
        "source": meta.get("source", ""),
        "title": h1[0][1] if h1 else "",
        "summary": summary,
        "inputs": [{"name": a, "required": b == "required", "description": c}
                   for a, b, c in grab("Inputs", INPUT_RE)],
        "modifiers": [{"label": a, "description": b} for a, b in grab("Modifiers", MODIFIER_RE)],
        "outputs": [{"name": a, "kind": b, "description": c} for a, b, c in grab("Output", OUTPUT_RE)],
        "stops": stops,
        "sections": [t for _, t in h2],
        "_fm": fm,
        "_fm_errors": fm_errors,
        "_body": body,
        "_offset": offset,
        "_h1": h1,
        "_h2": h2,
        "_visible": visible,
        "_sections": sections,
    }


# --- checks ----------------------------------------------------------------

def check_skill(s: dict) -> list[str]:
    p = []
    fm = s["_fm"]
    p += s["_fm_errors"]
    for k in fm:
        if k not in ALLOWED_KEYS:
            p.append(f"frontmatter: unknown key '{k}'")
    for k in REQUIRED_KEYS - fm.keys():
        p.append(f"frontmatter: missing '{k}'")
    if s["name"] != s["folder"]:
        p.append(f"frontmatter: name '{s['name']}' does not match folder '{s['folder']}'")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", s["name"] or "x_"):
        p.append("frontmatter: name is not kebab case")
    d = s["description"]
    if len(d) > 1024:
        p.append("frontmatter: description over 1024 characters")
    if "Use when" not in d:
        p.append("frontmatter: description lacks a 'Use when …' trigger")
    if "disable-model-invocation" in fm and fm["disable-model-invocation"] is not True:
        p.append("frontmatter: disable-model-invocation should be true or absent")
    meta = fm.get("metadata")
    if isinstance(meta, dict):
        for k in meta:
            if k not in METADATA_KEYS:
                p.append(f"metadata: unknown key '{k}'")
        for k in METADATA_KEYS - meta.keys():
            p.append(f"metadata: missing '{k}'")
        if meta.get("category") and meta["category"] not in CATEGORIES:
            p.append(f"metadata: category '{meta['category']}' not in {sorted(CATEGORIES)}")
        if meta.get("runs-in") and meta["runs-in"] not in RUNS_IN:
            p.append(f"metadata: runs-in '{meta['runs-in']}' not in {sorted(RUNS_IN)}")
    elif "metadata" in fm:
        p.append("metadata: must be a map")

    off = s["_offset"]
    if len(s["_h1"]) != 1:
        p.append(f"body: expected one H1, found {len(s['_h1'])}")
    if not s["summary"]:
        p.append("body: no summary paragraph after the H1")

    titles = [t for _, t in s["_h2"]]
    for n, t in s["_h2"]:
        if t not in SECTION_ORDER:
            p.append(f"line {n + off}: H2 '{t}' is not a standard section")
    known = [t for t in titles if t in SECTION_ORDER]
    if len(known) != len(set(known)):
        p.append("body: a standard H2 appears more than once")
    if known != sorted(known, key=SECTION_ORDER.index):
        p.append(f"body: H2 order {known} differs from the standard order")
    for r in REQUIRED_SECTIONS - set(titles):
        p.append(f"body: missing required '## {r}'")
    if "Writing style" in titles and titles[-1] != "Writing style":
        p.append("body: '## Writing style' must be the last section")

    for n, line in s["_visible"]:
        ln = n + off
        if re.match(r"^#{1,6} .*\*\*", line):
            p.append(f"line {ln}: bold inside a heading")
        if re.match(r"^#{1,3} [A-Z0-9 /&—–-]{4,}$", line) and re.search(r"[A-Z]{4,}", line):
            p.append(f"line {ln}: ALL-CAPS heading")
        if line.strip() == "---":
            p.append(f"line {ln}: horizontal rule between sections")
        m = XML_SECTION_RE.match(line.strip())
        if m and m.group(1) not in XML_ALLOWED:
            p.append(f"line {ln}: XML tag <{m.group(1)}> used as a section wrapper")

    body = s["_body"]
    n_args = body.count("$ARGUMENTS")
    if n_args != 1:
        p.append(f"body: $ARGUMENTS appears {n_args} times (expected 1)")
    inputs_text = "\n".join(s["_sections"].get("Inputs", []))
    if "$ARGUMENTS" not in inputs_text:
        p.append("body: $ARGUMENTS is not inside '## Inputs'")
    if "Inputs" in titles and not s["inputs"]:
        p.append("body: no '- **NAME** (required|optional): …' lines in Inputs")
    if "Output" in titles and not s["outputs"]:
        p.append("body: no '- **Name** (chat|file|edit): …' lines in Output")
    if "Modifiers" in titles and not s["modifiers"]:
        p.append("body: no '- **Label**: …' lines in Modifiers")

    skill_dir = REPO / s["path"]
    for target in LINK_RE.findall(body):
        if not (skill_dir.parent / target).exists():
            p.append(f"body: link target '{target}' does not exist")
    return p


# --- commands --------------------------------------------------------------

def load(names: list[str] | None = None) -> list[dict]:
    paths = sorted(SKILLS_DIR.glob("*/SKILL.md"))
    if names:
        wanted = set(names)
        paths = [p for p in paths if p.parent.name in wanted]
        missing = wanted - {p.parent.name for p in paths}
        if missing:
            sys.exit(f"Unknown skill(s): {', '.join(sorted(missing))}")
    return [parse_skill(p) for p in paths]


def public(s: dict) -> dict:
    return {k: v for k, v in s.items() if not k.startswith("_")}


def cmd_check(args) -> int:
    failed = 0
    for s in load(args.names):
        problems = check_skill(s)
        if problems:
            failed += 1
            print(f"FAIL {s['folder']}")
            for msg in problems:
                print(f"     {msg}")
        elif not args.quiet:
            print(f"ok   {s['folder']}")
    total = len(load(args.names))
    print(f"\n{total - failed}/{total} skills pass.")
    return 1 if failed else 0


def cmd_index(args) -> int:
    skills = load()
    if args.json:
        print(json.dumps([public(s) for s in skills], indent=2, ensure_ascii=False))
        return 0
    by_cat: dict[str, list[dict]] = {}
    for s in skills:
        by_cat.setdefault(s["category"] or "uncategorized", []).append(s)
    for cat in sorted(by_cat):
        print(f"\n{cat}")
        for s in by_cat[cat]:
            req = " ".join(i["name"] for i in s["inputs"] if i["required"]) or "-"
            print(f"  /sc_skills:{s['name']:<26} {s['invocation']:<6} {s['runs_in']:<10} needs: {req}")
    return 0


def cmd_show(args) -> int:
    s = load([args.name])[0]
    if args.json:
        print(json.dumps(public(s), indent=2, ensure_ascii=False))
        return 0
    print(f"/sc_skills:{s['name']} {s['argument_hint']}".rstrip())
    print(f"{s['title']}  [{s['category']}, {s['invocation']}, runs in: {s['runs_in']}]\n")
    print(s["summary"] + "\n")
    print("Inputs")
    for i in s["inputs"]:
        tag = "required" if i["required"] else "optional"
        print(f"  {i['name']} ({tag}): {i['description']}")
    if s["modifiers"]:
        print("\nModifiers")
        for m in s["modifiers"]:
            print(f"  {m['label']}: {m['description']}")
    print("\nOutputs")
    for o in s["outputs"]:
        print(f"  {o['name']} ({o['kind']}): {o['description']}")
    if s["stops"]:
        print("\nStops for you")
        for st in s["stops"]:
            print(f"  - {st}")
    print(f"\nSource: {s['path']}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="lint skills against docs/skill_standard.md")
    c.add_argument("names", nargs="*")
    c.add_argument("-q", "--quiet", action="store_true", help="only print failures")
    i = sub.add_parser("index", help="one line per skill")
    i.add_argument("--json", action="store_true")
    s = sub.add_parser("show", help="help for one skill")
    s.add_argument("name")
    s.add_argument("--json", action="store_true")
    args = ap.parse_args()
    return {"check": cmd_check, "index": cmd_index, "show": cmd_show}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
