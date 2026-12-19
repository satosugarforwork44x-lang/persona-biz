#!/usr/bin/env python3
"""Spec margin versus cost for an OEM quote: where is the sweet spot?

Usage:
    python3 margin.py case.json [-o MARGIN.md]

For each requirement (lower limit "min" or upper limit "max") with a design mean and a
spread (sigma, from prototypes or an assumption):

    Cpk      = (mean - L) / (3 sigma)          for a lower limit L
             = (U - mean) / (3 sigma)          for an upper limit U
    p_out    = Phi(-3 Cpk)                     share outside the limit, normal assumption
    mean*(c) = L + 3 sigma c  (or U - 3 sigma c) mean needed for capability c
    cost(c)  = sum_i k_i * max(0, distance from mean_i to mean*_i(c))

k_i ("cost_per_unit") is the unit cost of moving the mean by one unit of the requirement
(from the cost estimator; otherwise an assumption). The script then finds the highest
common capability that fits in the headroom (target price - quoted price): the sweet spot.
Moving the mean is only one lever; reducing sigma (process) is the other (references/oem.md).
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import i18n
from i18n import L, T, V

CPK_STEPS = (1.0, 1.33, 1.67)


def phi(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def one(req: dict) -> dict:
    lim, mu, sd = req["limit"], req["mean"], req["sigma"]
    lower = req.get("direction", "min") == "min"
    dist = (mu - lim) if lower else (lim - mu)
    cpk = dist / (3 * sd) if sd > 0 else math.inf
    return {**req, "distance": round(dist, 6), "cpk": round(cpk, 3),
            "p_out": phi(-3 * cpk) if sd > 0 else (0.0 if dist >= 0 else 1.0),
            "mean_fails": dist < 0}


def needed_mean(req: dict, c: float) -> float:
    lower = req.get("direction", "min") == "min"
    return req["limit"] + 3 * req["sigma"] * c if lower else req["limit"] - 3 * req["sigma"] * c


def cost_to(reqs: list[dict], c: float) -> float:
    total = 0.0
    for r in reqs:
        lower = r.get("direction", "min") == "min"
        gap = (needed_mean(r, c) - r["mean"]) if lower else (r["mean"] - needed_mean(r, c))
        total += r.get("cost_per_unit", 0.0) * max(0.0, gap)
    return total


def sweet_spot(reqs: list[dict], headroom: float) -> float | None:
    """Highest common Cpk whose extra cost fits in the headroom (bisection; cost rises with c)."""
    if headroom < 0 or any(r.get("cost_per_unit") is None for r in reqs):
        return None
    lo, hi = -2.0, 4.0
    if cost_to(reqs, lo) > headroom:
        return None
    if cost_to(reqs, hi) <= headroom:
        return hi
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cost_to(reqs, mid) <= headroom else (lo, mid)
    return round(lo, 2)


def analyse(case: dict) -> dict:
    oem = case.get("oem") or {}
    reqs = [one(r) for r in oem.get("requirements", [])]
    q = oem.get("quote", {})
    target, ours = q.get("target_price"), q.get("our_price")
    need = oem.get("cpk_required", 1.33)
    headroom = round(target - ours, 6) if (target is not None and ours is not None) else None
    steps = []
    for c in sorted({*CPK_STEPS, need}):
        extra = cost_to(reqs, c)
        steps.append({"cpk": c, "extra_cost": round(extra, 4),
                      "price_if_passed_on": round(ours + extra, 4) if ours is not None else None,
                      "within_target": (ours + extra <= target) if headroom is not None else None})
    sweet = sweet_spot(reqs, headroom) if headroom is not None else None
    return {"requirements": reqs, "cpk_required": need, "headroom": headroom, "target_price": target,
            "our_price": ours, "currency": q.get("currency", ""), "steps": steps, "sweet_cpk": sweet,
            "min_cpk": min((r["cpk"] for r in reqs), default=None),
            "mean_fails": [r["id"] for r in reqs if r["mean_fails"]],
            "below_required": [r["id"] for r in reqs if r["cpk"] < need]}


def to_md(a: dict) -> str:
    cur = a["currency"]
    out = [L("# Spec margin versus cost (estimate)", "# 仕様の余裕と費用（見積もり）"), "",
           L("Normal distribution and linear cost of moving the mean are **assumptions**; sigma from fewer than about 30 parts is uncertain (assumption).", "正規分布と、平均を動かす費用が比例することは**仮定**。約30個より少ない数から出したばらつきは不確か（仮定）。"), "",
           L("| Req | Name | Limit | Mean | Sigma | Distance | Cpk | Out of limit | Mean fails |", "| 番号 | 要求 | 規格 | 平均 | ばらつき | 余裕 | Cpk | 規格外 | 平均が規格外 |"), "|---|---|---|---|---|---|---|---|---|"]
    for r in a["requirements"]:
        sign = "≥" if r.get("direction", "min") == "min" else "≤"
        out.append(f"| {r['id']} | {r.get('name', '')} | {sign} {r['limit']} {r.get('unit', '')} | {r['mean']} | {r['sigma']} | {r['distance']} | "
                   f"{r['cpk']} | {r['p_out']:.2%} | {T('yes' if r['mean_fails'] else 'no')} |")
    out += ["", L(f"Required capability: Cpk ≥ {a['cpk_required']}. Target price {a['target_price']} {cur}, quoted {a['our_price']} {cur}, headroom {a['headroom']} {cur}.", f"必要な工程能力：Cpk ≥ {V(a['cpk_required'])}。目標価格 {V(a['target_price'])} {V(cur)}、見積 {V(a['our_price'])} {V(cur)}、余裕 {V(a['headroom'])} {V(cur)}。"), "",
            L("| Common Cpk | Extra cost per unit | Price if passed on | Within target |", "| 共通の Cpk | 1個当たりの追加費用 | 転嫁した価格 | 目標以内 |"), "|---|---|---|---|"]
    for s in a["steps"]:
        out.append(f"| {s['cpk']} | {s['extra_cost']} {cur} | {s['price_if_passed_on']} {cur} | {s['within_target'] if not i18n.japanese() else T('yes' if s['within_target'] else 'no')} |")
    sw = a["sweet_cpk"]
    out += ["", L(f"**Sweet spot**: highest common Cpk inside the target price ≈ **{sw}**", f"**抑えどころ**：目標価格内で最も高い共通の Cpk は約 **{V(sw)}**") if sw is not None else
            L("**Sweet spot**: none inside the target price — either quote above target (red flag) or take the capability gap (risk after award); see references/oem.md.", "**抑えどころ**：目標価格内にはない。目標を超えて見積もる（調達の危険信号）か、工程能力の不足を受け入れる（受注後の危険）。references/oem.md を参照。")]
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("case", type=Path)
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("--lang", default="ja", choices=["ja", "en"])
    a = ap.parse_args()
    res = analyse(json.loads(a.case.read_text(encoding="utf-8")))
    with i18n.using(a.lang):
        md = to_md(res)
    if a.out:
        a.out.write_text(md, encoding="utf-8")
        print(f"min Cpk {res['min_cpk']}, sweet spot {res['sweet_cpk']} -> {a.out}")
    else:
        print(md)


if __name__ == "__main__":
    main()
