#!/usr/bin/env python3
"""Check that the rules, the roster, the presets, the catalogue and the documentation agree.

Usage: python3 scripts/check_repo.py   (run from the repository root; exit code 1 on any problem)
Catches the drift that creeps in when a check, a group or a reference is added in one place only.
Standard library only.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import cast as cast_mod  # noqa: E402
import gen_docs  # noqa: E402
import local_business  # noqa: E402
from score_case import (APPLIES, GATE_HINTS, GATES, SCENES, SOLO_SKIP, TITLES,  # noqa: E402
                        TYPE_TRAPS)


def problems() -> list[str]:
    out: list[str] = []
    codes = set(TITLES)

    # 1. every check has scenes, a documented rule, and an entry in issues.md
    out += [f"{c}: no APPLIES entry" for c in codes - set(APPLIES)]
    out += [f"{c}: APPLIES entry without a title" for c in set(APPLIES) - codes]
    out += [f"{c}: unknown scene {sc}" for c, scs in APPLIES.items() for sc in scs if sc not in SCENES]
    out += [f"{c}: no rule text in gen_docs.RULE" for c in sorted(codes - set(gen_docs.RULE))]
    issues_md = (ROOT / "references/issues.md").read_text(encoding="utf-8")
    out += [f"{c}: missing from references/issues.md (run scripts/gen_docs.py)" for c in sorted(codes) if not re.search(rf"\b{c}\b", issues_md)]

    # 2. tables keyed by code only use known codes
    for name, keys in (("GATES", GATES), ("GATE_HINTS", GATE_HINTS), ("SOLO_SKIP", SOLO_SKIP)):
        out += [f"{name}: unknown code {c}" for c in keys if c not in codes]
    out += [f"GATES {c}: no GATE_HINTS entry (a gated check should say which words hint it matters)" for c in GATES
            if c not in GATE_HINTS and not c.startswith(("B37", "B38", "B39", "B40", "B41", "B42", "B43", "B44", "B45"))]
    out += [f"TYPE_TRAPS {t}: unknown code {c}" for t, cs in TYPE_TRAPS.items() for c in cs if c not in codes]

    # 3. roster: groups exist, issues exist, every check has someone who raises it
    roster = json.loads((ROOT / "examples/roster.json").read_text(encoding="utf-8"))
    groups = set(roster["groups"])
    ids = [p["id"] for p in roster["personas"]]
    out += [f"roster: duplicate id {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    for p in roster["personas"]:
        if p["group"] not in groups:
            out.append(f"{p['id']}: unknown group {p['group']}")
        out += [f"{p['id']}: unknown issue {c}" for c in p["likely_issues"] if c not in codes]
        out += [f"{p['id']}: unknown scene {sc}" for sc in p["scenes"] if sc not in SCENES]
    raised = {c for p in roster["personas"] for c in p["likely_issues"]}
    out += [f"{c}: no persona in the roster raises it" for c in sorted(codes - raised)]
    src = (ROOT / "scripts/cast.py").read_text(encoding="utf-8")
    fit = src[src.index("def group_fit"):src.index("\ndef ", src.index("def group_fit") + 1)]
    out += [f"cast.py group_fit: group {gname} not in roster" for gname in sorted(set(re.findall(r'"([A-Z])"', fit)) - groups)]

    # 4. presets: thresholds name known keys; examples name known presets
    presets = json.loads((ROOT / "examples/demand_presets.json").read_text(encoding="utf-8"))["types"]
    for name, pr in presets.items():
        out += [f"preset {name}: unknown threshold {k}" for k in (pr.get("thresholds") or {}) if k not in local_business.DEFAULTS]
    for ex in sorted((ROOT / "examples").glob("case*.json")):
        case = json.loads(ex.read_text(encoding="utf-8"))
        pn = ((case.get("facts") or {}).get("demand") or {}).get("preset")
        if pn and pn not in presets:
            out.append(f"{ex.name}: unknown preset {pn}")
        out += [f"{ex.name}: unknown threshold {k}" for k in ((case.get("facts") or {}).get("thresholds") or {}) if k not in local_business.DEFAULTS]
    out += [f"cast.py: preset {n} not in demand_presets.json" for n in sorted(cast_mod.WELFARE | cast_mod.RELIGIOUS | cast_mod.TOURISM) if n not in presets]

    # 5. technical catalogue: implications point at known tags
    cat = ROOT / "examples/tech_concerns"
    idx = json.loads((cat / "_index.json").read_text(encoding="utf-8"))
    used = set()  # tags some concern needs
    for f in cat.glob("*.json"):
        if f.name.startswith("_"):
            continue
        for c in json.loads(f.read_text(encoding="utf-8")).get("concerns", []):
            for key in ("requires", "any", "requires_any"):
                used |= set(c.get(key) or [])
    for t, imp in idx.get("implies", {}).items():
        out += [f"catalogue: {t} implies {u}, which no concern uses and implies nothing" for u in imp
                if u not in used and u not in idx.get("implies", {})]

    # 5b. industry catalogue: traps are known checks, patterns are known patterns
    import business_model
    inds = json.loads((ROOT / "examples/industries.json").read_text(encoding="utf-8"))["industries"]
    for k, v in inds.items():
        out += [f"industry {k}: unknown trap {c}" for c in v["traps"] if c not in codes]
        if v["pattern"] not in business_model.PATTERNS:
            out.append(f"industry {k}: unknown pattern {v['pattern']}")
        out += [f"industry {k}.{n}: no min or max" for n, d in v["kpis"].items() if "min" not in d and "max" not in d]

    # 6. documentation: every reference and script is listed
    for md in sorted((ROOT / "references").glob("*.md")):
        for readme in ("README.md", "README.en.md", "README.de.md"):
            if md.name not in (ROOT / readme).read_text(encoding="utf-8"):
                out.append(f"{readme}: does not list references/{md.name}")
    nb, np_, ng = len(codes), len(roster["personas"]), len(groups)
    for readme in ("README.md", "README.en.md", "README.de.md", "SKILL.md"):
        t = (ROOT / readme).read_text(encoding="utf-8")
        for m in re.findall(r"B1[–〜-]B(\d+)", t):
            if int(m) != nb:
                out.append(f"{readme}: says B1–B{m}, the rules have B1–B{nb}")
        for m in re.findall(r"(\d+)の判定|(\d+) issue rules|(\d+) Prüfregeln", t):
            n = int(next(x for x in m if x))
            if n != nb:
                out.append(f"{readme}: says {n} rules, there are {nb}")
        for m in re.findall(r"(\d+) (?:business )?(?:archetypes|Archetypen|Geschäfts-Archetypen)|(\d+)種類の", t):
            n = int(next(x for x in m if x))
            if n != np_:
                out.append(f"{readme}: says {n} archetypes, the roster has {np_}")
    ncase = len(list((ROOT / "examples").glob("case.*.json")))
    for readme in ("README.md", "README.en.md", "README.de.md"):
        for m in re.findall(r"(\d+) fictional cases|(\d+) fiktive Fälle|案件(\d+)件", (ROOT / readme).read_text(encoding="utf-8")):
            n = int(next(x for x in m if x))
            if n != ncase:
                out.append(f"{readme}: says {n} example cases, examples/ has {ncase}")
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    out += [f"SKILL.md: does not list scripts/{py.name}" for py in sorted((ROOT / "scripts").glob("*.py")) if py.name not in skill]
    for src in [ROOT / "SKILL.md", *(ROOT / "references").glob("*.md"), *(ROOT / "scripts").glob("*.py")]:
        for ref in set(re.findall(r"references/([a-z_]+\.md)", src.read_text(encoding="utf-8"))):
            if not (ROOT / "references" / ref).exists():
                out.append(f"{src.name}: points to missing references/{ref}")
    return out


if __name__ == "__main__":
    found = problems()
    for p in found:
        print(p)
    print(f"{len(found)} problem(s)" if found else "repository consistent")
    sys.exit(1 if found else 0)
