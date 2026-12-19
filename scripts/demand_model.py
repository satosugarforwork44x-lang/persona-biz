#!/usr/bin/env python3
"""Estimate demand from the statistics that drive it, and how many providers a shrinking local market can keep.

Three tools, all standard library:

1. Driver model (`facts.demand.driver`): an outcome (enrolment, visitors, orders) explained by a driver
   (births, households, deaths, population) with an optional lag. Fits a ratio and, with three or more
   paired years, a least-squares line with Pearson r; projects the outcome from the driver's forecast.
2. Stock model (`facts.demand.stock`): a customer base that only shrinks or grows by entries and exits
   (member households, subscribers, graves). Exits can accelerate (for example grave relocations rising
   every year); revenue lines are per unit of stock, plus a one-off fee per exit.
3. Consolidation (`facts.demand.market`): local demand against the providers that share it. How many can
   reach their minimum viable size, and what structure is left (a few large, several small).

Usage:
    python3 demand_model.py case.json            # prints the estimate
Used by score_case.py for B61 (plan against drivers) and B62 (providers against shrinking demand).
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import i18n
from i18n import L, T, V

PRESETS = Path(__file__).resolve().parent.parent / "examples" / "demand_presets.json"
PLAN_TOLERANCE = 0.10  # plan above the driver-based projection by more than 10 % needs a stated reason (assumption)


def _years(d: dict) -> dict[int, float]:
    return {int(k): float(v) for k, v in (d or {}).items() if v is not None}


def fit(pairs: list[tuple[float, float]]) -> dict:
    """Ratio y/x and, with n >= 3, least squares y = a + b x with Pearson r."""
    n = len(pairs)
    if n == 0:
        return {"n": 0}
    ratio = sum(y / x for x, y in pairs if x) / max(1, sum(1 for x, _ in pairs if x))
    out = {"n": n, "ratio": ratio}
    if n >= 3:
        mx = sum(x for x, _ in pairs) / n
        my = sum(y for _, y in pairs) / n
        sxx = sum((x - mx) ** 2 for x, _ in pairs)
        syy = sum((y - my) ** 2 for _, y in pairs)
        sxy = sum((x - mx) * (y - my) for x, y in pairs)
        if sxx > 0:
            b = sxy / sxx
            out.update({"slope": b, "intercept": my - b * mx, "r": sxy / math.sqrt(sxx * syy) if syy > 0 else 0.0})
    return out


def driver_projection(dm: dict) -> dict:
    """Project the outcome from the driver's forecast. Ratio model unless `model` is "linear" and r is usable."""
    drv_hist, drv_fc = _years(dm.get("history")), _years(dm.get("forecast"))
    out_hist = _years((dm.get("outcome") or {}).get("history"))
    lag = int(dm.get("lag_years", 0))
    pairs = [(drv_hist[y - lag], v) for y, v in sorted(out_hist.items()) if (y - lag) in drv_hist]
    f = fit(pairs)
    drv_all = {**drv_hist, **drv_fc}
    use_linear = dm.get("model") == "linear" and "slope" in f and abs(f.get("r", 0)) >= 0.7
    proj = {}
    for y in sorted(drv_all):
        t = y + lag
        if t in out_hist and t <= max(out_hist, default=0):
            continue
        x = drv_all[y]
        proj[t] = max(0.0, f["intercept"] + f["slope"] * x) if use_linear else (f.get("ratio", 0) * x)
    return {"fit": f, "model": "linear" if use_linear else "ratio", "lag": lag, "projection": proj,
            "driver": dm.get("name"), "outcome": (dm.get("outcome") or {}).get("name")}


def stock_projection(sm: dict, years: int | None = None) -> dict:
    """Customer base with entries and (accelerating) exits; revenue per unit plus one-off fee per exit."""
    stock = float(sm["stock"])
    entry, exit_r, accel = sm.get("entry_rate", 0.0), sm.get("exit_rate", 0.0), sm.get("exit_rate_growth", 0.0)
    lines, fee = sm.get("lines") or [], sm.get("one_off_per_exit", 0.0)
    years = years or int(sm.get("years", 15))
    start = int(sm.get("start_year", 2026))
    rows = []
    for i in range(years + 1):
        exits = stock * exit_r
        recurring = sum(stock * ln.get("per_unit", 0.0) for ln in lines)
        rows.append({"year": start + i, "stock": round(stock, 1), "exits": round(exits, 1),
                     "recurring": round(recurring), "one_off": round(exits * fee), "revenue": round(recurring + exits * fee)})
        stock = stock * (1 + entry) - exits
        exit_r *= 1 + accel
    return {"rows": rows, "unit": sm.get("unit", "units"), "fixed_cost": sm.get("fixed_cost")}


def consolidation(mk: dict) -> dict:
    """How many providers the demand can keep at their minimum viable size, and the structure left."""
    demand = float(mk["demand"])
    providers, mvs = int(mk.get("providers", 0)), float(mk["min_viable"])
    sustainable = int(demand // mvs)
    large, small, max_large = float(mk.get("large_size", 0) or 0), float(mk.get("small_size", mvs) or mvs), int(mk.get("max_large", 2))
    n_large = min(max_large, int(demand // large)) if large else 0
    rest = demand - n_large * large
    n_small = int(rest // small) if small else 0
    return {"demand": round(demand, 1), "providers": providers, "min_viable": mvs, "sustainable": sustainable,
            "exits_expected": max(0, providers - sustainable),
            "structure": {"large": n_large, "large_size": large, "small": n_small, "small_size": small,
                          "unserved": round(rest - n_small * small, 1)}}


def preset(d: dict) -> dict:
    """Business-type defaults: driver, price type, reputation, buzz (examples/demand_presets.json)."""
    name = d.get("preset")
    if not name:
        return {}
    return json.loads(PRESETS.read_text(encoding="utf-8"))["types"].get(name, {})


def analyse(case: dict) -> dict:
    d = (case.get("facts") or {}).get("demand") or {}
    out: dict = {}
    pr = preset(d)
    if pr:
        out["preset"] = {"name": d["preset"], **pr}
        if pr.get("price") in ("public", "insurance", "subsidy_fee") and "price" not in d:
            out["price_regulated"] = True
    if d.get("driver"):
        out["driver"] = driver_projection(d["driver"])
    if d.get("stock"):
        out["stock"] = stock_projection(d["stock"])
    if d.get("market"):
        mk = dict(d["market"])
        if mk.get("demand") is None and mk.get("demand_from_year") and out.get("driver"):
            # local catchment = a share of the projected outcome in a target year
            mk["demand"] = out["driver"]["projection"].get(int(mk["demand_from_year"]), 0) * mk.get("share", 1.0)
        out["market"] = consolidation(mk)
    plan = _years(d.get("plan"))
    if plan and out.get("driver"):
        proj = out["driver"]["projection"]
        gaps = {y: (v / proj[y] - 1) for y, v in plan.items() if proj.get(y)}
        out["plan_gap"] = gaps
        out["plan_reason"] = d.get("plan_reason")
    if d.get("price", {}).get("regulated"):
        out["price_regulated"] = True
    return out


def judge(case: dict) -> dict[str, tuple[bool, str]]:
    """B61 plan against drivers; B62 providers against shrinking demand."""
    d = (case.get("facts") or {}).get("demand") or {}
    a = analyse(case)
    r: dict[str, tuple[bool, str]] = {}
    why = []
    if not (a.get("driver") or a.get("stock")):
        pr = a.get("preset")
        why.append(L(f"no demand driver modelled: for {pr['name']} add the series for {pr['driver']}", f"需要の要因を計算していない：{V(pr['name'])} では {V(pr['driver'])} の統計を加える") if pr
                   else L("no demand driver modelled (population, births, deaths, households: whichever the revenue follows)", "需要の要因を計算していない（人口・出生・死亡・世帯など、売上が連動するもの）"))
    if a.get("driver"):
        f = a["driver"]["fit"]
        if f.get("n", 0) < 3:
            why.append(L(f"only {f.get('n', 0)} paired years: the link to the driver is assumed, not shown", f"対応する年が {V(f.get('n', 0))} 年分だけ：要因との関係は仮定で、証明されていない"))
        elif abs(f.get("r", 0)) < 0.5:
            why.append(L(f"weak link to {a['driver']['driver']} (r = {f.get('r', 0):.2f}): find the real driver", f"{V(a['driver']['driver'])} との関係が弱い（r = {f.get('r', 0):.2f}）：本当の要因を探す"))
    for y, gap in sorted((a.get("plan_gap") or {}).items()):
        if gap > PLAN_TOLERANCE and not a.get("plan_reason"):
            why.append(L(f"plan {y} is {gap:+.0%} above what {a['driver']['driver']} supports, with no stated reason (share gain, new catchment)", f"{V(y)} 年の計画は、{V(a['driver']['driver'])} が支える水準より {gap:+.0%} 高く、理由がない（シェアの増加、新しい商圏など）"))
    basis = " ".join(d.get("plan_basis") or []) if isinstance(d.get("plan_basis"), list) else str(d.get("plan_basis") or "")
    if any(w in basis.lower() for w in ("buzz", "media", "tv", "sns", "viral", "バズ", "報道")) and (a.get("preset") or {}).get("buzz") != "core":
        why.append(L("plan counts on media attention or buzz: that is marketing, not a demand base", "計画が話題性や報道に頼っている：それは宣伝で、需要の土台ではない"))
    tiers = (a.get("preset") or {}).get("tiers")
    if tiers and a.get("stock"):
        base = a["stock"]["rows"][-1]["stock"]
        if base < tiers["near_closure"]:
            why.append(L(f"base ends at {base:g}, below {tiers['near_closure']} (near-closure tier, practitioner estimate)", f"顧客の土台は最後に {base:g}、{V(tiers['near_closure'])} を下回る（閉鎖寸前の水準、実務家の目安）"))
        elif base < tiers["part_time"]:
            why.append(L(f"base ends at {base:g}: supports a part-time operator only (practitioner estimate)", f"顧客の土台は最後に {base:g}：兼業でしか成り立たない（実務家の目安）"))
    if a.get("stock"):
        rows = a["stock"]["rows"]
        first, last = rows[0], rows[-1]
        fc = a["stock"].get("fixed_cost")
        drop = 1 - last["recurring"] / first["recurring"] if first["recurring"] else 0
        if drop > 0.3:
            why.append(L(f"recurring revenue falls {drop:.0%} by {last['year']} as the base shrinks from {first['stock']:g} to {last['stock']:g} {a['stock']['unit']}", f"{V(last['year'])} 年までに継続収入が {drop:.0%} 減る。土台が {first['stock']:g} から {last['stock']:g} {V(a['stock']['unit'])} に縮むため"))
        if fc and last["revenue"] < fc:
            yr = next(rw["year"] for rw in rows if rw["revenue"] < fc)
            why.append(L(f"revenue below fixed cost {fc:,} from {yr}", f"{V(yr)} 年から売上が固定費 {fc:,} を下回る"))
    hit = bool(why)
    if hit and a.get("price_regulated"):
        why.append(L("price is regulated or subsidy-based: the volume decline is the revenue decline", "価格は公定か補助金なので、数量の減少がそのまま売上の減少になる"))
    r["B61"] = (hit, "; ".join(why) if why else L("plan consistent with its demand drivers", "計画は需要の要因と合っている"))
    if a.get("market"):
        m = a["market"]
        s = m["structure"]
        txt = (L(f"demand {m['demand']:g} keeps {m['sustainable']} providers at {m['min_viable']:g} each; {m['providers']} today"
               f" → about {m['exits_expected']} exit or merge; likely structure {s['large']} × ~{s['large_size']:g} and {s['small']} × ~{s['small_size']:g}", f"需要 {m['demand']:g} で成り立つのは、1社 {m['min_viable']:g} として {V(m['sustainable'])} 社。現在は {V(m['providers'])} 社 → 約 {V(m['exits_expected'])} 社が撤退か合併。見込みは大手 {V(s['large'])}（各約 {s['large_size']:g}）と小規模 {V(s['small'])}（各約 {s['small_size']:g}）"))
        r["B62"] = (m["exits_expected"] > 0, txt)
    else:
        r["B62"] = (bool(d.get("local")), L("local market: providers and minimum viable size not compared", "地域の市場：事業者の数と、成り立つ最小の規模を比べていない") if d.get("local") else L("not a local market", "地域の市場ではない"))
    return r


def to_md(a: dict) -> str:
    out = [L("## Demand from its drivers", "## 需要の要因から見た見通し"), ""]
    if a.get("driver"):
        dv, f = a["driver"], a["driver"]["fit"]
        out.append(L(f"{dv['outcome']} from {dv['driver']} (lag {dv['lag']} years, {dv['model']} model, n = {f.get('n')}", f"{V(dv['driver'])} から見た {V(dv['outcome'])}（遅れ {V(dv['lag'])} 年、{V(dv['model'])} モデル、n = {V(f.get('n'))}")
                   + (f", r = {f['r']:.2f}" if "r" in f else "") + L(f", ratio {f.get('ratio', 0):.3f}).", f"、比率 {f.get('ratio', 0):.3f}）。"))
        out += ["", L("| Year | Projected ", "| 年 | 見通し ") + str(dv["outcome"]) + " |", "|---|---|"] + [f"| {y} | {v:,.0f} |" for y, v in sorted(dv["projection"].items())]
        if a.get("plan_gap"):
            out += ["", L("Plan against projection: ", "計画と見通しの差：") + ", ".join(f"{y} {g:+.0%}" for y, g in sorted(a["plan_gap"].items()))]
    if a.get("stock"):
        rows = a["stock"]["rows"]
        out += ["", L(f"Customer base ({a['stock']['unit']}) with entries and accelerating exits:", f"顧客の土台（{V(a['stock']['unit'])}）。加入と、増えていく離脱を計算："), "",
                L("| Year | Base | Exits | Recurring | One-off on exit | Revenue |", "| 年 | 土台 | 離脱 | 継続収入 | 離脱時の一時収入 | 売上 |"), "|---|---|---|---|---|---|"]
        out += [f"| {r['year']} | {r['stock']:g} | {r['exits']:g} | {r['recurring']:,} | {r['one_off']:,} | {r['revenue']:,} |" for r in rows[::max(1, len(rows) // 6)]]
    if a.get("market"):
        m, s = a["market"], a["market"]["structure"]
        out += ["", L(f"Local market: demand {m['demand']:g} against {m['providers']} providers; {m['sustainable']} can reach {m['min_viable']:g}. "
                f"Likely structure: {s['large']} large (~{s['large_size']:g}) and {s['small']} small (~{s['small_size']:g}); unserved {s['unserved']:g}.", f"地域の市場：需要 {m['demand']:g} に対し事業者 {V(m['providers'])}。{m['min_viable']:g} を確保できるのは {V(m['sustainable'])}。見込みは大手 {V(s['large'])}（各約 {s['large_size']:g}）と小規模 {V(s['small'])}（各約 {s['small_size']:g}）。満たされない需要 {s['unserved']:g}。")]
    if a.get("price_regulated"):
        out += ["", L("Price is regulated or subsidy-based: there is no price lever, so the volume decline is the revenue decline.", "価格は公定か補助金なので値上げの手段がなく、数量の減少がそのまま売上の減少になる。")]
    if a.get("preset"):
        pr = a["preset"]
        out += ["", L(f"Business type `{pr['name']}`: driver {pr['driver']}; price {pr['price']}; reputation {pr['reputation']}; buzz {pr['buzz']}. {pr['notes']}", f"事業タイプ `{V(pr['name'])}`：要因 {V(pr['driver'])}、価格 {V(pr['price'])}、評判 {V(pr['reputation'])}、話題性 {V(pr['buzz'])}。{V(pr['notes'])}")]
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("case", type=Path)
    ap.add_argument("--lang", default="ja", choices=["ja", "en"])
    a = ap.parse_args()
    case = json.loads(a.case.read_text(encoding="utf-8"))
    with i18n.using(a.lang):
        print(to_md(analyse(case)))
    for k, (hit, ev) in judge(case).items():
        print(f"{k}: {'ISSUE' if hit else 'ok'} — {ev}")


if __name__ == "__main__":
    main()
