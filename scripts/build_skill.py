#!/usr/bin/env python3
"""Check SKILL.md and pack this repository as a Claude skill: dist/<name>.skill (a zip with one top folder).

Usage: python3 scripts/build_skill.py [--check]   (run from anywhere; --check validates without writing)

What is checked (the limits Claude applies when a skill is uploaded):
- SKILL.md at the repository root starts with YAML front matter holding `name` and `description`
- name: lowercase letters, digits and hyphens, at most 64 characters, without "claude" or "anthropic"
- description: one line, 1-1024 characters, no angle brackets
What is left out of the package: .git, .github, dist, caches, compiled Python, local scratch folders.

Install the result: in Claude, add dist/<name>.skill as a skill (where your organisation allows uploads);
in Claude Code, unzip it into ~/.claude/skills/ (personal) or .claude/skills/ (one project).
Standard library only.
"""
from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {"private", ".git", ".github", "dist", "__pycache__", ".pytest_cache", ".mypy_cache", "tmp", "node_modules", ".venv", "venv"}
SKIP_SUFFIX = {".pyc", ".pyo", ".skill", ".zip"}
SKIP_NAMES = {".DS_Store", "Thumbs.db"}


def front_matter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        raise SystemExit("SKILL.md must start with '---' (YAML front matter)")
    end = text.find("\n---", 3)
    if end < 0:
        raise SystemExit("SKILL.md: front matter is not closed with '---'")
    out = {}
    for line in text[3:end].splitlines():
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            raw = m.group(2).strip()
            if raw[:1] not in ('"', "'") and re.search(r":(\s|$)|\s#", raw):
                raise SystemExit(f"SKILL.md: {m.group(1)} is not valid YAML (contains ': ' or ' #'); reword or quote it")
            out[m.group(1)] = raw.strip('"').strip("'")
    return out


def check() -> tuple[str, list[str]]:
    skill = ROOT / "SKILL.md"
    if not skill.exists():
        raise SystemExit("SKILL.md not found at the repository root")
    fm = front_matter(skill.read_text(encoding="utf-8"))
    name, desc = fm.get("name", ""), fm.get("description", "")
    problems = []
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
        problems.append(f"name {name!r}: use lowercase letters, digits and hyphens, at most 64 characters")
    if re.search(r"claude|anthropic", name):
        problems.append(f"name {name!r}: must not contain 'claude' or 'anthropic'")
    if not desc:
        problems.append("description missing")
    if len(desc) > 1024:
        problems.append(f"description is {len(desc)} characters; the limit is 1024")
    if re.search(r"[<>]", desc):
        problems.append("description contains angle brackets")
    return name, problems


def files() -> list[Path]:
    out = []
    for p in sorted(ROOT.rglob("*")):
        rel = p.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts) or p.name in SKIP_NAMES or p.suffix in SKIP_SUFFIX:
            continue
        if ".private." in p.name:
            continue  # a real case must never be packed
        if p.is_symlink():
            raise SystemExit(f"{rel}: symbolic links cannot go into a skill package")
        if p.is_file():
            out.append(p)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="validate only")
    a = ap.parse_args()
    name, problems = check()
    for p in problems:
        print(p)
    if problems:
        sys.exit(1)
    fs = files()
    if a.check:
        print(f"{name}: SKILL.md valid; {len(fs)} files would be packed")
        return
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    target = dist / f"{name}.skill"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for f in fs:
            z.write(f, f"{name}/{f.relative_to(ROOT).as_posix()}")
    print(f"{target.relative_to(ROOT)}: {len(fs)} files, {target.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
