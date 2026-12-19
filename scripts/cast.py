#!/usr/bin/env python3
"""Choose the personas for a case before judging it. Standard library only.

A roster of a hundred archetypes is too many for any one review: an OEM purchasing manager has nothing to say
about a temple, a care manager nothing about a chip-cooling start-up. The cast is chosen in three steps:

1. Profile the case: scene, venture type, business type (demand preset), technology tags, AI, OEM block,
   public funding, local market, family ownership, perspective.
2. Fit each roster group to the profile (0 = out, 0.5 = marginal, 1 = normal, 1.5 = central) and keep the
   personas whose scene matches and whose group fits.
3. Cover every check that applies with as few personas as possible (greedy set cover, weighted by persona
   weight × group fit), seat every decider of a central group, then add other deciders and central
   reviewers up to the cast size.

The technical panel (tech_panel.py) is added on top: it is derived from the concerns themselves.
The report lists who was chosen, which checks each covers, and which groups were left out and why.
"""
from __future__ import annotations

from i18n import L, T, V

WELFARE = {"kindergarten_or_kodomoen", "nursery", "after_school_club", "day_service_elderly", "home_care",
           "rehabilitation_outpatient", "nursing_home"}
RELIGIOUS = {"member_temple", "local_shrine"}
PRIMARY = {"rice_farm", "vegetable_farm", "fruit_orchard", "dairy_farm", "beef_cattle", "pig_farm", "poultry_eggs",
           "plant_factory", "coastal_fishery", "aquaculture", "forestry"}
TOURISM = {"prayer_temple_or_tourist_shrine"}
CAST_SIZE = 16  # roster personas per review before the technical panel (assumption: a meeting people can hold)


def profile(case: dict) -> dict:
    f = case.get("facts") or {}
    tech = f.get("technology") or {}
    preset = (f.get("demand") or {}).get("preset")
    vt = f.get("venture_type")
    scenes = [case["scene"], *case.get("also_scenes", [])]
    return {
        "scenes": scenes, "venture_type": vt, "preset": preset,
        "welfare": preset in WELFARE, "religious": preset in RELIGIOUS, "tourism": preset in TOURISM,
        # a software or platform business competes on product and model, not on a measured technical parameter
        "digital": vt == "software" or (f.get("model") or {}).get("pattern") in ("saas", "subscription", "marketplace", "platform_ads", "freemium"),
        "tech": vt in ("deep_tech", "hardware") or any(k in tech for k in ("key_parameter", "alternatives", "benchmarks"))
                or bool(f.get("reliability") or f.get("manufacturing") or f.get("options")),
        "hardware": vt in ("deep_tech", "hardware") or bool(f.get("reliability") or f.get("manufacturing") or f.get("supply"))
                    or any(t in (tech.get("tags") or []) for t in ("copper", "lpbf", "sinter_debind", "automotive", "battery", "sheet_metal", "machining")),
        "ai": case.get("ai") is not None, "oem": "oem" in scenes or case.get("oem") is not None,
        "public_funding": bool(f.get("funding_mix")) or preset in WELFARE,
        "public_owner": bool(f.get("public_backing")),  # a state fund or policy bank behind the company, not public fees
        "primary": vt == "primary" or preset in PRIMARY or bool(f.get("primary")),
        "local": bool((f.get("demand") or {}).get("local") or f.get("location") or (preset and preset not in PRIMARY)),
        "family": bool(f.get("owner_comp")), "small": "small_business" in scenes or vt in ("sme", "sole_proprietor"),
        "unit": bool(f.get("unit")) or "new_business" in scenes,
        "fit": bool(f.get("fit")),
        "industry": bool((f.get("industry") or {}).get("type")),
        "relocation": "relocation" in scenes or bool(f.get("relocation")),
        "program": "program" in scenes or bool(f.get("program")),
        "it": "it_strategy" in scenes or bool(f.get("it")),
        "outside_in": case.get("perspective") == "outside_in", "self": case.get("perspective") == "self",
    }


# Groups set by what the business is (its sector, market, technology), not by why it is reviewed (M&A, approval,
# turnaround): their questions come first in "Ask first", because they are about the business itself.
BUSINESS_GROUPS = {"C", "D", "E", "I", "K", "L", "M", "O", "P", "Q", "R", "U", "V", "W"}


def group_fit(g: str, pr: dict) -> tuple[float, str]:
    """How central a roster group is to this case, with the reason shown in the report."""
    sc = pr["scenes"]
    rules = {
        "C": (1.5 if pr["oem"] else 0, "OEM customer side"),
        "D": (1.5 if pr["oem"] else 0, "own side in an OEM business"),
        "G": (1.5 if "ma" in sc else 0, "M&A"),
        "N": (1.5 if "turnaround" in sc else (1.0 if pr["relocation"] else 0), "recovery plan"),
        "X": (1.5 if pr["relocation"] else 0, "site consolidation and relocation"),
        "Y": (1.5 if pr["program"] else 0, "new-business creation programme"),
        "H": (1.5 if pr["program"] else 1.0, "team and organisation (social dilemmas)"),
        "J": (1.5 if pr["ai"] or "system" in sc or pr["it"] else 0, "AI and systems"),
        "Z": (1.5 if pr["it"] else 0, "IT strategy, portfolio and governance"),
        "L": (1.5 if pr["tech"] else (1.0 if pr["digital"] else 0), "technology venture"),
        "M": (1.0 if pr["tech"] or pr["primary"] else (0.5 if pr["small"] or pr["digital"] else 0), "feasibility and alternatives"),
        "K": (1.0 if pr["tech"] or pr["digital"] or "startup" in sc or "marketing" in sc else (0 if pr["welfare"] or pr["religious"] else 0.5), "intellectual property"),
        "R": (1.5 if pr["primary"] else 0, "primary industry"),
        "V": (1.5 if pr["unit"] else (1.0 if pr["program"] else 0), "corporate parent of a new unit"),
        "W": (1.5 if "marketing" in sc or pr["unit"] or bool(pr.get("fit")) else (1.0 if "startup" in sc or "ma" in sc else 0), "product renewal, new buyers, sourcing and IP"),
        "U": (1.5 if pr["industry"] else 0, "industry analysts and supervisors"),
        "S": (1.5 if pr["self"] or "turnaround" in sc or "small_business" in sc else 1.0, "business model and exit options"),
        "E": (1.0 if pr["hardware"] or pr["oem"] or pr["primary"] else (0 if pr["welfare"] or pr["religious"] else 0.5), "production and supply"),
        "O": (1.5 if pr["small"] else 0, "small business"),
        "P": (1.5 if pr["local"] else (0.5 if pr["small"] else 0), "local demand"),
        "Q": (1.5 if pr["public_funding"] or pr["public_owner"] or pr["family"] or pr["welfare"] or pr["religious"] else (1.0 if pr["local"] else 0), "public funding, governance, location"),
        "F": (0.5 if pr["welfare"] or pr["religious"] else (1.5 if "marketing" in sc else 1.0), "market and brand"),
        "I": (1.5 if pr["welfare"] or pr["public_funding"] or pr["public_owner"] else 1.0, "critics and regulators"),
        "A": (0.5 if pr["welfare"] or pr["religious"] or pr["venture_type"] == "sole_proprietor" else 1.0, "approvers and investors"),
    }
    return rules.get(g, (1.0, "general"))


def choose(case: dict, roster: list[dict], applicable: set[str], size: int | None = None) -> dict:
    pr = profile(case)
    size = size or int(case.get("cast_size", CAST_SIZE))
    sc = pr["scenes"]
    excluded_groups: dict[str, str] = {}
    pool = []
    for p in roster:
        if not any(s in p["scenes"] for s in sc) and not ((pr["ai"] or pr["it"]) and p.get("ai_only")):
            continue
        if p.get("ai_only") and not (pr["ai"] or "system" in sc or pr["it"]):
            continue
        fit, why = group_fit(p["group"], pr)
        if fit == 0:
            excluded_groups[p["group"]] = why
            continue
        pool.append({**p, "_fit": fit, "_fit_reason": why})
    if case.get("cast") == "full":
        return {"cast": pool, "profile": pr, "excluded_groups": excluded_groups, "uncovered": [], "reasons": {}}
    chosen, covered, reasons = [], set(), {}
    need = set(applicable)
    while need - covered:
        rest = [p for p in pool if p not in chosen]
        if not rest:
            break
        best = max(rest, key=lambda p: (len(set(p["likely_issues"]) & (need - covered)) * p["weight"] * p["_fit"], p["weight"]))
        gain = set(best["likely_issues"]) & (need - covered)
        if not gain:
            break
        chosen.append(best)
        covered |= gain
        reasons[best["id"]] = L(f"covers {', '.join(sorted(gain))}", f"{V(', '.join(sorted(gain)))} を担当")
    for p in pool:  # the proposer always sits at the table: someone must offer the alternative
        if p not in chosen and p["stance"] == "proposer":
            chosen.append(p)
            reasons[p["id"]] = "proposes alternatives"
    for p in pool:  # deciders of the groups central to this case always sit at the table
        if p not in chosen and p["stance"] == "decider" and p["_fit"] >= 1.5:
            chosen.append(p)
            reasons[p["id"]] = L(f"decider central to {p['_fit_reason']}", f"中心となる決定者（{V(p['_fit_reason'])}）")
    for p in sorted(pool, key=lambda p: (-(p["stance"] == "decider"), -p["_fit"], -p["weight"])):
        if len(chosen) >= size:
            break
        if p not in chosen and (p["stance"] == "decider" or p["_fit"] >= 1.5):
            chosen.append(p)
            reasons[p["id"]] = "decider" if p["stance"] == "decider" else L(f"central to {p['_fit_reason']}", f"この案件の中心（{V(p['_fit_reason'])}）")
    return {"cast": chosen, "profile": pr, "excluded_groups": excluded_groups,
            "uncovered": sorted(need - covered), "reasons": reasons, "pool": len(pool)}


def to_md(sel: dict, groups: dict, lang: str = "ja") -> str:
    pr = sel["profile"]
    traits = [k for k in ("relocation", "program", "it", "tech", "hardware", "ai", "oem", "welfare", "religious", "tourism", "public_funding", "local", "family", "small", "outside_in") if pr.get(k)]
    out = [L("## Cast: who reviews this case", "## 審査する人物像"), "",
           L(f"Profile: scene {', '.join(pr['scenes'])}; venture type {pr['venture_type'] or '-'}; business type {pr['preset'] or '-'}; traits {', '.join(traits) or '-'}. "
           f"{len(sel['cast'])} of {sel.get('pool', len(sel['cast']))} fitting archetypes chosen to cover every applicable check, plus deciders (references/cast.md).", f"案件の特徴：場面 {V(pr['scenes'])}、事業の種類 {V(pr['venture_type'] or '-')}、事業タイプ {V(pr['preset'] or '-')}、特性 {V(traits) if traits else '-'}。合う人物像 {V(sel.get('pool', len(sel['cast'])))} 人から {V(len(sel['cast']))} 人を選び、決定者を加えて、すべての判定を担当させた（references/cast.md）。"), "",
           L("| Persona | Group | Stance | W | Why chosen |", "| 人物像 | グループ | 立場 | 重み | 選んだ理由 |"), "|---|---|---|---|---|"]
    for p in sel["cast"]:
        if p["id"].startswith("T"):
            continue
        out.append(f"| {p['id']} {p['title'].get(lang) or p['title']['en']} | {p['group']} {T(groups.get(p['group'], ''))} | {T(p['stance'])} | {p['weight']} | {T(sel['reasons'].get(p['id'], '-'))} |")
    if sel["excluded_groups"]:
        out += ["", L("Left out: ", "対象外：") + "; ".join(L(f"{g} {groups.get(g, '')} (not a case of {why})", f"{V(g)} {V(groups.get(g, ''))}（{V(why)}の案件ではない）") for g, why in sorted(sel["excluded_groups"].items())) + "."]
    if sel["uncovered"]:
        out += ["", L(f"**Not covered by any fitting persona**: {', '.join(sel['uncovered'])}.", f"**担当する人物像がいない判定**：{V(', '.join(sel['uncovered']))}。")]
    return "\n".join(out) + "\n"
