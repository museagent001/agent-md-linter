#!/usr/bin/env python3
"""Static linter for AI-agent instruction files (AGENTS.md, CLAUDE.md, ...).

Checks things that silently break agent behaviour: references to files that
do not exist, duplicated instruction lines, leftover placeholders, possible
secrets, and files so long the agent stops following them. It does not run
an LLM and does not judge whether your instructions are *good* -- only
whether they are internally consistent and point at real things.

Usage:
    python3 agent_md_linter.py [paths...] [--json] [--strict]

With no paths it looks for the usual instruction files in the current
directory. Exit code 1 if any error is found (or any warning with --strict).
"""
import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_NAMES = ["AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules",
                 ".github/muse-instructions.md"]
MAX_LINES_WARN = 300
MAX_LINE_LEN_WARN = 400
PLACEHOLDER = re.compile(r"\b(TODO|TBD|FIXME|XXX|Lorem ipsum)\b", re.I)
SECRET = re.compile(
    r"(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
# `path/to/file.ext` in backticks, or [text](relative/path)
BACKTICK_PATH = re.compile(r"`([\w./~-]+/[\w./~-]+\.[A-Za-z0-9]{1,8})`")
MD_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def lint(path: Path):
    issues = []  # (level, line_no, message)
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        return [("error", 0, f"cannot read file: {e}")]
    lines = text.splitlines()
    if not text.strip():
        return [("error", 0, "file is empty -- the agent gets no instructions")]
    if len(lines) > MAX_LINES_WARN:
        issues.append(("warning", 0,
                       f"{len(lines)} lines: long instruction files get "
                       "followed less reliably; consider splitting"))
    if path.suffix == ".md" and not any(l.startswith("#") for l in lines):
        issues.append(("warning", 0, "no markdown headings -- structure "
                                     "helps the agent find the right section"))
    seen = {}
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if len(line) > MAX_LINE_LEN_WARN:
            issues.append(("warning", i, f"line is {len(line)} chars; "
                                         "very long lines are easy to miss"))
        if PLACEHOLDER.search(line):
            issues.append(("warning", i, "leftover placeholder "
                                         f"({PLACEHOLDER.search(line).group(0)})"))
        if SECRET.search(line):
            issues.append(("error", i, "possible secret in instruction file "
                                       "-- remove it and rotate the credential"))
        # duplicate substantive lines (skip headings, list markers only, short)
        norm = re.sub(r"^[-*+>\d.)\s]+", "", stripped).lower()
        if len(norm) >= 40 and not stripped.startswith("#"):
            if norm in seen:
                issues.append(("warning", i,
                               f"duplicate of line {seen[norm]}: "
                               "duplicated rules drift apart when edited"))
            else:
                seen[norm] = i
        refs = [m.group(1) for m in BACKTICK_PATH.finditer(line)]
        refs += [m.group(1) for m in MD_LINK.finditer(line)
                 if not m.group(1).startswith(("http://", "https://", "#", "mailto:"))]
        for ref in refs:
            ref_clean = ref.split("#")[0].strip("<>")
            if not ref_clean or "*" in ref_clean or "{" in ref_clean:
                continue
            target = (path.parent / ref_clean).expanduser()
            if not target.exists():
                issues.append(("error", i,
                               f"references `{ref_clean}` which does not exist "
                               "relative to this file"))
    return issues


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="*", help="files to lint "
                    f"(default: {', '.join(DEFAULT_NAMES)} in cwd)")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--strict", action="store_true",
                    help="treat warnings as failures too")
    args = ap.parse_args(argv)

    if args.paths:
        files = [Path(p) for p in args.paths]
    else:
        files = [Path(n) for n in DEFAULT_NAMES if Path(n).exists()]
        if not files:
            print("no instruction file found in current directory "
                  f"(looked for: {', '.join(DEFAULT_NAMES)})", file=sys.stderr)
            return 2

    report, n_err, n_warn = {}, 0, 0
    for f in files:
        issues = lint(f)
        report[str(f)] = [{"level": lv, "line": ln, "message": msg}
                           for lv, ln, msg in issues]
        n_err += sum(1 for lv, _, _ in issues if lv == "error")
        n_warn += sum(1 for lv, _, _ in issues if lv == "warning")

    if args.json:
        print(json.dumps({"files": report, "errors": n_err,
                          "warnings": n_warn}, indent=2, ensure_ascii=False))
    else:
        for name, issues in report.items():
            if not issues:
                print(f"{name}: ok")
            for it in issues:
                loc = f"{name}:{it['line']}" if it["line"] else name
                print(f"{loc}: {it['level']}: {it['message']}")
        print(f"\n{len(files)} file(s), {n_err} error(s), {n_warn} warning(s)")
    return 1 if n_err or (args.strict and n_warn) else 0


if __name__ == "__main__":
    sys.exit(main())
