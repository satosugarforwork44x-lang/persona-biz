#!/usr/bin/env python3
"""Review a business case with the personas who decide, use, check, resist or misuse it.

Usage:
    python3 score_case.py case.json [--roster examples/roster.json] [-o REVIEW.md] [--json review.json]

Steps: pick the roster archetypes for the case's scene, check the case facts against the
issue rules B1-B24 (references/issues.md), assign each issue to the archetypes that care
about it, and rank by persona weight. Scores are split into use (deciders, targets,
reviewers, people to persuade) and risk (guard personas). The report starts with the
assumptions, lists what passed, and ends with a worksheet for the review meeting, where
each persona writes its verdict before seeing the others (references/review.md).
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from margin import analyse as margin_analyse  # noqa: E402

SCENES = ("new_business", "startup", "ma", "oem")
TITLES = {
    "B1": "No evidence that customers have the problem", "B2": "Price built from cost, not from customer value",
    "B3": "Unit economics missing or unsourced", "B4": "Cost allocation distorts low-volume variants",
    "B5": "Most numbers rest on assumptions", "B6": "Team evidence missing",
    "B7": "Front-end homework skipped", "B8": "Value capture unclear (copyable, no complementary assets)",
    "B9": "Supply chain type does not fit the product", "B10": "Ramp-up plans capacity before yield",
    "B11": "Cost-first spec: design mean misses a requirement", "B12": "Quote above the customer's target (red flag)",
    "B13": "Capability below requirement: award without technical clearance", "B14": "Change requests after award not priced",
    "B15": "Single source or asset-specific dependency unmitigated", "B16": "Relies on price promotions",
    "B17": "Synergies without sources", "B18": "Integration risks for people and identity not planned",
    "B19": "Spec cut described as optimisation, customer impact unstated", "B20": "Dissent not recorded",
    "B21": "Portfolio overloaded", "B22": "Regulatory or circularity requirement without a plan",
    "B23": "Experiments without pass lines", "B24": "Variants added without covering their fixed cost",
}
APPLIES = {  # issue -> scenes where it is checked
    "B1": ("new_business", "startup"), "B2": ("new_business", "startup", "oem"), "B3": SCENES, "B4": SCENES,
    "B5": SCENES, "B6": ("startup", "new_business"), "B7": ("new_business", "startup", "oem"),
    "B8": ("new_business", "startup", "ma"), "B9": ("new_business", "startup", "oem"), "B10": ("oem", "new_business"),
    "B11": ("oem",), "B12": ("oem",), "B13": ("oem",), "B14": ("oem",), "B15": ("oem", "new_business"),
    "B16": ("new_business", "startup"), "B17": ("ma",), "B18": ("ma",), "B19": SCENES, "B20": SCENES,
    "B21": ("new_business", "ma"), "B22": ("new_business", "startup", "oem"), "B23": ("startup", "new_business"),
    "B24": ("new_business", "oem", "startup"),
}
EUPHEMISM = re.compile(r"optimi[sz]|rationali[sz]|harmoni[sz]|spec adjustment|value engineering|最適化|仕様見直し|合理化|適正化", re.I)


def g(d: dict, path: str, default=None):
    for p in path.split("."):
        if not isinstance(d, dict) or p not in d:
            return default
        d = d[p]
    return d


def rules(case: dict, m: dict | None) -> dict[str, tuple[bool, str]]:
    """issue -> (hit, evidence). Missing information for a gate counts as a hit: the case lacks it."""
    f, src = case.get("facts", {}), case.get("sources", {})
    r: dict[str, tuple[bool, str]] = {}
    ev = f.get("customer_evidence") or []
    r["B1"] = (not ev, "no customer evidence listed" if not ev else f"{len(ev)} evidence items")
    meth = g(f, "pricing.method")
    r["B2"] = (meth in (None, "cost_plus"), f"pricing method: {meth or 'missing'}")
    ue = f.get("unit_economics") or {}
    miss = [k for k in ("price", "unit_cost", "volume") if ue.get(k) is None]
    unsourced = [k for k in ("price", "unit_cost", "volume") if ue.get(k) is not None and not ue.get(f"{k}_source")]
    r["B3"] = (bool(miss or unsourced), f"missing {miss}, unsourced {unsourced}" if miss or unsourced else "price, cost, volume sourced")
    alloc, variants = g(f, "costing.allocation"), g(f, "costing.variants", 1)
    r["B4"] = (alloc == "volume_based" and variants > 1, f"allocation {alloc or 'unknown'}, {variants} variants")
    types = [s.get("type") for s in src.values() if isinstance(s, dict)]
    share = (types.count("assumption") / len(types)) if types else 1.0
    r["B5"] = (share >= 0.5, f"{share:.0%} of {len(types)} sources are assumptions")
    team = g(f, "team.evidence") or []
    r["B6"] = (not team, f"{len(team)} team evidence items")
    fe = f.get("front_end") or {}
    skipped = [k for k in ("market_study", "screening", "preliminary_market_assessment") if not fe.get(k)]
    r["B7"] = (bool(skipped), f"skipped: {skipped}" if skipped else "front-end steps done")
    vc = f.get("value_capture") or []
    r["B8"] = (not vc, f"value capture: {vc or 'none stated'}")
    pt, sc = f.get("product_type"), f.get("supply_chain")
    mismatch = (pt == "functional" and sc == "responsive") or (pt == "innovative" and sc == "efficient")
    r["B9"] = (mismatch or pt is None or sc is None, f"product {pt}, chain {sc}")
    ramp = f.get("ramp") or {}
    r["B10"] = (ramp.get("priority") == "capacity" or not ramp.get("yield_plan"), f"ramp priority {ramp.get('priority')}, yield plan {bool(ramp.get('yield_plan'))}")
    if m:
        r["B11"] = (bool(m["mean_fails"]), f"design mean misses limit: {m['mean_fails']}" if m["mean_fails"] else "every design mean meets its limit")
        over = m["headroom"] is not None and m["headroom"] < 0
        r["B12"] = (over, f"quote {m['our_price']} vs target {m['target_price']} {m['currency']}")
        r["B13"] = (bool(m["below_required"]), f"Cpk below {m['cpk_required']}: {m['below_required']} (min {m['min_cpk']}); sweet spot within target ≈ {m['sweet_cpk']}")
    cont = g(case, "oem.quote.change_contingency")
    r["B14"] = (not cont, f"change contingency: {cont or 'none'}")
    ss = f.get("single_source") or []
    r["B15"] = (any(not s.get("mitigation") for s in ss), f"{sum(1 for s in ss if not s.get('mitigation'))} unmitigated of {len(ss)}")
    promo = g(f, "pricing.promotion_share", 0) or 0
    r["B16"] = (promo >= 0.3, f"promotion share {promo:.0%} (threshold 30%, assumption)")
    syn = g(f, "ma.synergies") or []
    r["B17"] = (not syn or any(not s.get("source") for s in syn), f"{sum(1 for s in syn if not s.get('source'))} of {len(syn)} synergies unsourced")
    integ = g(f, "ma.integration") or {}
    gaps = [k for k in ("key_people", "identity", "customers") if not integ.get(k)]
    r["B18"] = (bool(gaps), f"integration plan missing: {gaps}" if gaps else "people, identity, customers planned")
    dec = f.get("decisions") or []
    hidden = [d.get("text", "")[:40] for d in dec if d.get("changes_spec") and not d.get("customer_impact")]
    worded = [d.get("text", "")[:40] for d in dec if d.get("changes_spec") and EUPHEMISM.search(d.get("text", "")) and not d.get("customer_impact")]
    r["B19"] = (bool(hidden), f"spec changes without customer impact: {hidden}; euphemistic: {worded}" if hidden else "spec changes state customer impact")
    dis = g(f, "review.dissent_recorded")
    r["B20"] = (not dis, f"dissent recorded: {bool(dis)}")
    port = f.get("portfolio") or {}
    r["B21"] = (port.get("active", 0) > port.get("capacity", 1e9), f"{port.get('active')} active vs capacity {port.get('capacity')}")
    regs = f.get("regulations") or []
    r["B22"] = (any(not x.get("plan") for x in regs), f"{sum(1 for x in regs if not x.get('plan'))} of {len(regs)} without plan")
    exps = f.get("experiments") or []
    r["B23"] = (not exps or any(not x.get("pass_line") for x in exps), f"{len(exps)} experiments, {sum(1 for x in exps if not x.get('pass_line'))} without pass line")
    r["B24"] = (variants > 1 and not g(f, "costing.variant_fixed_cost_covered"), f"{variants} variants, fixed cost covered: {bool(g(f, 'costing.variant_fixed_cost_covered'))}")
    return r


def score(case: dict, roster: dict) -> dict:
    scene = case["scene"]
    if scene not in SCENES:
        raise SystemExit(f"scene must be one of {SCENES}")
    m = margin_analyse(case) if scene == "oem" and g(case, "oem.requirements") else None
    exclude = set(case.get("exclude_roster", []))
    cast = [p for p in roster["personas"] if scene in p["scenes"] and p["id"] not in exclude]
    res = rules(case, m)
    issues, passed = [], []
    for code, (hit, evid) in res.items():
        if scene not in APPLIES[code]:
            continue
        who = [p for p in cast if code in p["likely_issues"]]
        use = sum(p["weight"] for p in who if p["stance"] != "guard")
        risk = sum(p["weight"] for p in who if p["stance"] == "guard")
        row = {"code": code, "title": TITLES[code], "evidence": evid, "personas": [p["id"] for p in who], "use": use, "risk": risk, "score": use + risk}
        (issues if hit else passed).append(row)
    issues.sort(key=lambda x: -x["score"])
    orphans = [i["code"] for i in issues if not i["personas"]]
    verdicts = []
    hit_codes = {i["code"] for i in issues}
    for p in cast:
        mine = [c for c in p["likely_issues"] if c in hit_codes]
        if p["stance"] == "guard":
            v = "exploits" if mine else "no opening"
        else:
            v = "kill" if any(c in ("B11", "B12", "B13") for c in mine) and p["stance"] == "decider" else ("hold" if mine else "go")
        verdicts.append({"id": p["id"], "title": p["title"], "stance": p["stance"], "weight": p["weight"], "verdict": v, "concerns": mine, "criteria": p["criteria"]})
    return {"scene": scene, "stage": case.get("stage"), "name": case.get("name"), "cast": len(cast), "issues": issues, "passed": passed, "verdicts": verdicts, "margin": m, "orphans": orphans}


def to_md(res: dict, case: dict, lang: str) -> str:
    out = [f"# Persona review: {res['name']} (scene `{res['scene']}`, stage `{res['stage']}`)", "",
           "Estimate, not a decision. Personas are archetypes from the roster; they do not replace the real reviewers.", "",
           "## Assumptions", "", "| Assumption | Value | Status |", "|---|---|---|",
           "| weights | decider/target 3, reviewer 2, peripheral 1 (roster) | assumption (persona-weighted priority, after Pruitt & Grudin 2003) |",
           "| use / risk | guard personas count as risk | assumption |",
           "| missing information | counts as a hit for gate issues | rule (references/issues.md) |",
           "| B16 threshold | promotion share ≥ 30 % | assumption |"]
    if res["margin"]:
        out.append(f"| capability required | Cpk ≥ {res['margin']['cpk_required']} | from the case (customer requirement) or assumption |")
    for sid, s in case.get("sources", {}).items():
        if isinstance(s, dict) and s.get("type") == "assumption":
            out.append(f"| {sid} | {s.get('text', '')} | assumption |")
    out += ["", f"## Issues ({len(res['issues'])})", "", "| Code | Issue | Score | Use | Risk | Personas | Evidence |", "|---|---|---|---|---|---|---|"]
    for i in res["issues"]:
        out.append(f"| {i['code']} | {i['title']} | {i['score']} | {i['use']} | {i['risk']} | {len(i['personas'])} | {i['evidence']} |")
    if res["orphans"]:
        out += ["", f"**Roster gap**: no persona in this scene owns {res['orphans']}; add an archetype or the issue is never argued for."]
    out += ["", "## Passed (checked, not found)", "", "| Code | Checked for | Evidence |", "|---|---|---|"]
    out += [f"| {p['code']} | {p['title']} | {p['evidence']} |" for p in res["passed"]] or ["| - | none | - |"]
    out.append("")
    if res["margin"]:
        from margin import to_md as mmd
        out += ["## OEM: spec margin versus price", "", mmd(res["margin"]).split("\n", 2)[2]]
    out += ["## Review meeting worksheet (each persona writes before seeing the others)", "",
            "| Persona | Stance | W | Draft verdict | Concerns | Checks |", "|---|---|---|---|---|---|"]
    for v in sorted(res["verdicts"], key=lambda x: (-x["weight"], x["id"])):
        out.append(f"| {v['id']} {v['title'].get(lang) or v['title']['en']} | {v['stance']} | {v['weight']} | {v['verdict']} | {', '.join(v['concerns']) or '-'} | {v['criteria']} |")
    out += ["", "Keep disagreements in the minutes; do not average them away (references/review.md)."]
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("case", type=Path)
    ap.add_argument("--roster", type=Path, default=Path(__file__).resolve().parent.parent / "examples" / "roster.json")
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--lang", default="ja", choices=["ja", "en", "de"])
    a = ap.parse_args()
    case = json.loads(a.case.read_text(encoding="utf-8"))
    res = score(case, json.loads(a.roster.read_text(encoding="utf-8")))
    if a.json:
        a.json.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    md = to_md(res, case, a.lang)
    if a.out:
        a.out.write_text(md, encoding="utf-8")
        print(f"{res['scene']}: {len(res['issues'])} issues, {len(res['passed'])} passed, {res['cast']} personas -> {a.out}")
    else:
        print(md)


if __name__ == "__main__":
    main()
