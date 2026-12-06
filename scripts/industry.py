#!/usr/bin/env python3
"""Industry fundamentals (B77): the few indicators each industry lives or dies by, against their usual range.

Each industry has its own handful of numbers that decide it: capital and deposits for a bank, overruns and
receivables for a contractor, load factor and cost per seat for an airline, rent after sale-leasebacks for a
hospital, the patent cliff for a drug maker. The catalogue (examples/industries.json) names them with a usual
range; this module compares the case's values and turns missing ones into questions. Regulatory minima are
marked critical: below them the business may not continue. Standard library only. See references/industry.md.
"""
from __future__ import annotations

import json
from pathlib import Path

CATALOGUE = Path(__file__).resolve().parent.parent / "examples" / "industries.json"


def catalogue() -> dict:
    return json.loads(CATALOGUE.read_text(encoding="utf-8"))["industries"]


def _fmt(v: float) -> str:
    return f"{v:.0%}" if isinstance(v, float) and abs(v) <= 3 and v != int(v) else f"{v:,.4g}"


def check(f: dict) -> dict:
    ind = f.get("industry") or {}
    name = ind.get("type")
    cat = catalogue()
    if not name:
        return {"state": "none"}
    if name not in cat:
        return {"state": "unknown_type", "why": f"industry {name} not in the catalogue ({', '.join(sorted(cat))})"}
    spec, vals = cat[name], ind.get("kpis") or {}
    out, missing, ok = [], [], []
    for k, d in spec["kpis"].items():
        v = vals.get(k)
        if v is None:
            missing.append(d["label"])
            continue
        lo, hi = d.get("min"), d.get("max")
        if (lo is not None and v < lo) or (hi is not None and v > hi):
            bound = f"≥ {_fmt(lo)}" if lo is not None and v < lo else f"≤ {_fmt(hi)}"
            out.append({"kpi": k, "label": d["label"], "value": v, "bound": bound, "critical": bool(d.get("critical")), "source": d["source"]})
        else:
            ok.append(d["label"])
    return {"state": "checked", "industry": spec["label"], "breaches": out, "missing": missing, "ok": ok, "notes": spec["notes"],
            "pattern": spec.get("pattern"), "traps": spec.get("traps", [])}


def judge(case: dict) -> dict[str, tuple[bool | None, str]]:
    r = check(case.get("facts") or {})
    if r["state"] == "none":
        return {"B77": (None, "industry not named (facts.industry.type); see examples/industries.json")}
    if r["state"] == "unknown_type":
        return {"B77": (None, r["why"])}
    why = [("CRITICAL " if b["critical"] else "") + f"{b['label']} {_fmt(b['value'])} (usual {b['bound']}; {b['source']})" for b in r["breaches"]]
    if why:
        tail = f"; not given: {', '.join(r['missing'])}" if r["missing"] else ""
        return {"B77": (True, f"{r['industry']}: " + "; ".join(why) + tail)}
    if r["missing"] and not r["ok"]:
        return {"B77": (None, f"{r['industry']}: key indicators not given: {', '.join(r['missing'])}. {r['notes']}")}
    if r["missing"]:
        return {"B77": (None, f"{r['industry']}: within range on {', '.join(r['ok'])}; not given: {', '.join(r['missing'])}")}
    return {"B77": (False, f"{r['industry']}: all key indicators within the usual range")}


def critical(case: dict) -> list[str]:
    """Regulatory minima breached: shown as a knock-out in the overall verdict."""
    r = check(case.get("facts") or {})
    return [b["label"] for b in r.get("breaches", []) if b["critical"]]
