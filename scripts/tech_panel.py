#!/usr/bin/env python3
"""Derive the technical concerns a reviewer should raise from a case's materials, processes and domains,
and convene the technical panel (one archetype per discipline) that owns them.

Usage:
    python3 tech_panel.py case.json [--catalogue examples/tech_concerns.json] [-o TECH_PANEL.md]

Tags come from facts.technology.tags plus facts.reliability.materials and loop_materials; the catalogue's
`implies` adds derived tags (sintering implies a reducing atmosphere and a heat treatment, liquid cooling
implies wetted parts). A concern applies when all its required tags are present. facts.technology.addressed
lists concern ids (or a dict id -> evidence) the case has answered. Standard library only.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

CATALOGUE = Path(__file__).resolve().parent.parent / "examples" / "tech_concerns.json"
SEV = {"high": 0, "medium": 1, "low": 2}


def load(path: Path | None = None) -> dict:
    return json.loads((path or CATALOGUE).read_text(encoding="utf-8"))


def tags_of(case: dict, cat: dict) -> set[str]:
    f = case.get("facts", {})
    tags = set((f.get("technology") or {}).get("tags") or [])
    rel = f.get("reliability") or {}
    tags |= set(rel.get("materials") or []) | set(rel.get("loop_materials") or [])
    for k in ("wetted", "bias_voltage", "additive"):
        if rel.get(k):
            tags.add(k)
    changed = True
    while changed:  # close over implications
        new = {t for tag in tags for t in cat.get("implies", {}).get(tag, [])} - tags
        tags |= new
        changed = bool(new)
    return tags


def derive(case: dict, cat: dict | None = None) -> dict:
    cat = cat or load()
    tags = tags_of(case, cat)
    addressed = (case.get("facts", {}).get("technology") or {}).get("addressed")
    done = set(addressed) if isinstance(addressed, (list, dict)) else set()
    rows = [{**c, "addressed": c["id"] in done} for c in cat["concerns"] if all(t in tags for t in c["requires"])]
    rows.sort(key=lambda c: (c["addressed"], SEV[c["severity"]], c["discipline"]))
    by_disc: dict[str, list] = {}
    for c in rows:
        by_disc.setdefault(c["discipline"], []).append(c)
    panel = []
    for i, p in enumerate(cat["panel"], 1):
        mine = by_disc.get(p["discipline"])
        if not mine:
            continue
        high_open = [c["id"] for c in mine if c["severity"] == "high" and not c["addressed"]]
        panel.append({"id": f"T{i:02d}", "discipline": p["discipline"], "title": p["title"], "from_tech": p["from_tech"],
                      "weight": 3 if high_open else 2, "stance": "reviewer", "criteria": p["criteria"],
                      "likely_issues": ["B44", *p["issues"]], "scenes": ["new_business", "startup", "ma", "oem", "system"],
                      "group": "T", "source": "tech_concerns.json; persona-tech " + (", ".join(p["from_tech"]) or "(new)"),
                      "concerns": [c["id"] for c in mine], "open_high": high_open})
    return {"tags": sorted(tags), "concerns": rows, "panel": panel, "addressed_given": addressed is not None}


def to_md(res: dict, lang: str = "ja") -> str:
    out = ["## Technical panel (derived from materials, processes and domains)", "",
           f"Tags: {', '.join(res['tags']) or '-'}. Concerns are what an experienced reviewer of each discipline would raise; "
           "they are questions until the case answers them (`facts.technology.addressed`). Catalogue: examples/tech_concerns.json, references/tech_panel.md.", "",
           "| Panel member | persona-tech | Open (high) | Concerns |", "|---|---|---|---|"]
    for p in res["panel"]:
        out.append(f"| {p['id']} {p['title'].get(lang) or p['title']['en']} | {', '.join(p['from_tech']) or '-'} | {', '.join(p['open_high']) or '-'} | {', '.join(p['concerns'])} |")
    out += ["", "| Concern | Severity | Discipline | What | Check | Status | Source |", "|---|---|---|---|---|---|---|"]
    for c in res["concerns"]:
        out.append(f"| {c['id']} | {c['severity']} | {c['discipline']} | {c['text']} | {c['check']} | {'addressed' if c['addressed'] else 'open'} | {c['source']} |")
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("case", type=Path)
    ap.add_argument("--catalogue", type=Path)
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("--lang", default="ja", choices=["ja", "en", "de"])
    a = ap.parse_args()
    res = derive(json.loads(a.case.read_text(encoding="utf-8")), load(a.catalogue))
    md = to_md(res, a.lang)
    if a.out:
        a.out.write_text(md, encoding="utf-8")
        print(f"{len(res['concerns'])} concerns, {len(res['panel'])} panel members -> {a.out}")
    else:
        print(md)


if __name__ == "__main__":
    main()
