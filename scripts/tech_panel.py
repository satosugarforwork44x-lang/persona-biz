#!/usr/bin/env python3
"""Derive the technical concerns a reviewer should raise from a case's materials, processes and domains,
and convene the technical panel (one archetype per discipline) that owns them.

Usage:
    python3 tech_panel.py case.json [--catalogue examples/tech_concerns/] [-o TECH_PANEL.md]

Tags come from facts.technology.tags plus facts.reliability.materials and loop_materials; the catalogue's
`implies` adds derived tags (sintering implies a reducing atmosphere and a heat treatment, liquid cooling
implies wetted parts). A concern applies when all its required tags are present. facts.technology.addressed
lists concern ids (or a dict id -> evidence) the case has answered. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
import i18n
from i18n import L, T, V

CATALOGUE = Path(__file__).resolve().parent.parent / "examples" / "tech_concerns"  # _index.json + one file per area
SEV = {"high": 0, "medium": 1, "low": 2}


def load(path: Path | None = None) -> dict:
    """Merge the catalogue directory: _index.json (implies, keywords, panel) and every other *.json (concerns)."""
    path = path or CATALOGUE
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    cat = json.loads((path / "_index.json").read_text(encoding="utf-8"))
    cat["concerns"] = [c for f in sorted(path.glob("*.json")) if f.name != "_index.json"
                       for c in json.loads(f.read_text(encoding="utf-8"))["concerns"]]
    return cat


def tags_of(case: dict, cat: dict) -> set[str]:
    f = case.get("facts", {})
    tags = set((f.get("technology") or {}).get("tags") or [])
    tags |= {f"market_{m.lower()}" for m in (f.get("markets") or case.get("markets") or [])}  # facts.markets: ["EU", "US", "CN", "JP", "KR"]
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
                      "group": "T", "source": "tech_concerns/; persona-tech " + (", ".join(p["from_tech"]) or "(new)"),
                      "concerns": [c["id"] for c in mine], "open_high": high_open})
    return {"tags": sorted(tags), "concerns": rows, "panel": panel, "addressed_given": addressed is not None,
            "missing_tags": missing_tags(case, cat, tags)}


def missing_tags(case: dict, cat: dict, tags: set[str]) -> list[str]:
    """Tags whose keywords appear in the case text but were not set: the panel stays silent on what is not tagged."""
    text = json.dumps(case, ensure_ascii=False).lower()

    def hit(w: str) -> bool:  # whole words for Latin script ("tin" must not match "testing"); substrings for CJK
        w = w.strip()
        return bool(re.search(rf"(?<![a-z0-9]){re.escape(w)}(?![a-z0-9])", text)) if w.isascii() else w in text
    return sorted(t for t, words in cat.get("keywords", {}).items() if t not in tags and any(hit(w) for w in words))


def to_md(res: dict, lang: str = "ja") -> str:
    out = [L("## Technical panel (derived from materials, processes and domains)", "## 技術の専門家（材料・工程・分野から選定）"), "",
           L(f"Tags: {', '.join(res['tags']) or '-'}. Concerns are what an experienced reviewer of each discipline would raise; "
           "they are questions until the case answers them (`facts.technology.addressed`). Catalogue: examples/tech_concerns/, references/tech_panel.md.", f"タグ：{V(', '.join(res['tags']) or '-')}。懸念は、各分野の経験者が聞くと考えられること。案件が答えるまでは質問として扱う（`facts.technology.addressed`）。一覧は examples/tech_concerns/ と references/tech_panel.md。"), "",
           L("| Panel member | persona-tech | Open (high) | Concerns |", "| 専門家 | persona-tech | 未対応（重大） | 懸念 |"), "|---|---|---|---|"]
    for p in res["panel"]:
        out.append(f"| {p['id']} {p['title'].get(lang) or p['title']['en']} | {', '.join(p['from_tech']) or '-'} | {', '.join(p['open_high']) or '-'} | {', '.join(p['concerns'])} |")
    if res.get("missing_tags"):
        out += ["", L(f"**Possibly untagged:** the case mentions terms for {', '.join(res['missing_tags'])}, but these tags are not set. Add them to `facts.technology.tags` (or `facts.markets`) if they apply; untagged areas raise no concerns.", f"**タグの付け忘れの可能性**：本文に {V(', '.join(res['missing_tags']))} に関する言葉があるが、タグがない。当てはまるなら `facts.technology.tags`（または `facts.markets`）に加える。タグがない分野の懸念は出ない。")]
    out += ["", L("| Concern | Severity | Discipline | What | Check | Status | Source |", "| 懸念 | 重さ | 分野 | 内容 | 確かめること | 状況 | 出典 |"), "|---|---|---|---|---|---|---|"]
    for c in res["concerns"]:
        src = re.sub(r"^assumption\b", T("assumption"), c["source"]) + (L(f" — **as of {c['as_of']}, verify current rules**", f" — **{V(c['as_of'])} 時点。最新の規則を確認**") if c.get("volatile") else "")
        out.append(f"| {c['id']} | {T(c['severity'])} | {T(c['discipline'])} | {T(c['text'])} | {T(c['check'])} | {T('addressed' if c['addressed'] else 'open')} | {src} |")
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("case", type=Path)
    ap.add_argument("--catalogue", type=Path)
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("--lang", default="ja", choices=["ja", "en", "de"])
    a = ap.parse_args()
    res = derive(json.loads(a.case.read_text(encoding="utf-8")), load(a.catalogue))
    with i18n.using(a.lang):
        md = to_md(res, a.lang)
    if a.out:
        a.out.write_text(md, encoding="utf-8")
        print(f"{len(res['concerns'])} concerns, {len(res['panel'])} panel members -> {a.out}")
    else:
        print(md)


if __name__ == "__main__":
    main()
