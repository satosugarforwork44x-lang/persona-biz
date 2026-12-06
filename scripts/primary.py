#!/usr/bin/env python3
"""Primary industry checks (farming, livestock, indoor farming, fishing, aquaculture, forestry): B68-B73.

Nature sets the volume, the market sets the price, imports set the input cost, and the land, water or
quota decides whether the business may produce at all. A plan that takes a good year's yield at a peak
year's price hides all four. Standard library only. See references/primary.md.
"""
from __future__ import annotations

from statistics import mean, pstdev

PLAN_PCTL = 0.75  # a plan above the 75th percentile of the yield or price history is optimistic (assumption)
PEAK = 0.95  # a plan price within 5 % of the historic peak is anchored on the peak (assumption)
DOWNSIDE = 0.2  # a worst year 20 % below the mean needs insurance or a buffer (assumption)
PRICE_CV = 0.15  # price variation above 15 % (coefficient of variation) is volatile (assumption)
CONTRACTED = 0.3  # less than 30 % of sales at agreed prices leaves the price open (assumption)
INPUT_SHARE = 0.4  # purchased feed, fertiliser, fuel or energy above 40 % of cost (assumption)
FOREIGN = 0.3  # more than 30 % of the workforce on foreign-worker schemes (assumption)
SEASONAL = 0.5  # more than half of the labour seasonal (assumption)
SUCCESSION_AGE = 65  # owner age from which a successor must be named (assumption; average farmer age is near 68-69)
ANIMALS = ("livestock", "poultry", "aquaculture")


def _n(x: float) -> str:
    """Readable number: thousands separators for large values, three significant digits for small ones."""
    return f"{x:,.0f}" if abs(x) >= 100 else f"{x:.3g}"


def _series(d: dict | None) -> list[float]:
    return [float(v) for _, v in sorted((d or {}).items(), key=lambda kv: int(kv[0]))]


def _pctl(xs: list[float], q: float) -> float:
    s = sorted(xs)
    if not s:
        return 0.0
    i = q * (len(s) - 1)
    lo, hi = int(i), min(int(i) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (i - lo)


def yield_risk(p: dict) -> tuple[bool | None, str]:
    """B68: the plan's volume against the yield history; downside cover."""
    y = p.get("yield") or {}
    hist, plan = _series(y.get("history")), y.get("plan")
    ins = p.get("insurance") or {}
    if not hist or plan is None:
        return None, "yield history (10 years if possible) and planned yield not given; ask for the worst year and how it was covered"
    m, lo = mean(hist), min(hist)
    why = []
    if plan > _pctl(hist, PLAN_PCTL):
        why.append(f"planned yield {_n(plan)} above the 75th percentile of {len(hist)} years ({_n(_pctl(hist, PLAN_PCTL))}; mean {_n(m)})")
    down = (m - lo) / m if m else 0
    if down > DOWNSIDE and not (ins.get("revenue") or ins.get("yield")):
        why.append(f"worst year {down:.0%} below the mean with no revenue or yield insurance")
    return bool(why), "; ".join(why) or f"planned yield {_n(plan)} within the history (mean {_n(m)}, worst {_n(lo)}); downside covered"


def price_risk(p: dict) -> tuple[bool | None, str]:
    """B69: the plan's price against the price history; share sold at agreed prices."""
    pr = p.get("price") or {}
    hist, plan = _series(pr.get("history")), pr.get("plan")
    if not hist or plan is None:
        return None, "price history and planned price not given; ask which year's price the plan uses"
    m = mean(hist)
    cv = pstdev(hist) / m if m and len(hist) > 1 else 0
    why = []
    if plan >= PEAK * max(hist):
        why.append(f"planned price {_n(plan)} at the historic peak ({_n(max(hist))}); the mean is {_n(m)}")
    elif plan > _pctl(hist, PLAN_PCTL):
        why.append(f"planned price {_n(plan)} above the 75th percentile ({_n(_pctl(hist, PLAN_PCTL))})")
    cs = pr.get("contracted_share")
    if cv > PRICE_CV and (cs is None or cs < CONTRACTED) and not (p.get("insurance") or {}).get("revenue"):
        why.append(f"price varies {cv:.0%} year to year and {('only ' + format(cs, '.0%')) if cs is not None else 'an unknown share'} is sold at agreed prices, with no revenue insurance")
    return bool(why), "; ".join(why) or f"planned price {_n(plan)} near the mean {_n(m)}; variation {cv:.0%}"


def input_risk(p: dict) -> tuple[bool | None, str]:
    """B70: purchased inputs (feed, fertiliser, fuel, electricity) and whether their cost can be passed on.
    For indoor farming: energy cost per unit against what field-grown produce sells for."""
    inp, en = p.get("inputs") or {}, p.get("energy") or {}
    if not inp and not en:
        return None, "cost share of feed, fertiliser, fuel and energy not given"
    why = []
    sh = inp.get("share_of_cost")
    imported = [i["name"] for i in inp.get("items") or [] if i.get("imported")]
    if sh is not None and sh > INPUT_SHARE and not (inp.get("pass_through") or inp.get("hedged")):
        why.append(f"purchased inputs {sh:.0%} of cost" + (f" ({', '.join(imported)} imported: exchange rate and world prices)" if imported else "")
                   + ", not passed on or hedged")
    if en.get("cost_per_unit") is not None and en.get("field_price_per_unit"):
        if en["cost_per_unit"] > en["field_price_per_unit"]:
            why.append(f"energy alone {en['cost_per_unit']:g} per unit against a field-grown price of {en['field_price_per_unit']:g}: the premium has to hold for every unit")
    if not why and sh is None and en.get("cost_per_unit") is None:
        return None, ("cost share of purchased inputs not given" + (f" ({', '.join(imported)} imported)" if imported else "")
                      + "; ask how much of the cost they are and whether prices pass them on")
    return bool(why), "; ".join(why) or "input costs covered by pass-through, hedging or a margin over field-grown prices"


def bio_risk(p: dict) -> tuple[bool | None, str]:
    """B71: disease, pests and losses of the stock itself (avian influenza, swine fever, foot-and-mouth, red tide):
    one outbreak can mean culling the whole site."""
    kind = p.get("kind")
    b = p.get("biosecurity") or {}
    if kind not in ANIMALS and not b:
        return False, "no animal stock; crop pests fall under yield (B68)"
    if not b:
        return None, "sites, biosecurity plan, outbreaks in the area and insurance or compensation not given"
    why = []
    if (b.get("sites") or 1) <= 1:
        why.append("one site: one outbreak stops all production")
    if not b.get("plan"):
        why.append("no biosecurity plan (hygiene zones, vehicle and visitor control, wild-bird and wildlife barriers)")
    if not b.get("insurance"):
        why.append("no livestock mutual aid, insurance or check of what public compensation covers (it pays for culled animals, not lost sales)")
    if b.get("outbreaks_nearby"):
        why.append(f"outbreaks nearby: {'; '.join(b['outbreaks_nearby'])}")
    return bool(why), "; ".join(why) or "several sites, a biosecurity plan and cover in place"


def rights_risk(p: dict) -> tuple[bool | None, str]:
    """B72: the right to produce: farmland lease against payback, eligibility to own farmland, water rights,
    fishing rights or quota, forest boundaries."""
    ld = p.get("land") or {}
    if not ld:
        return None, "land tenure, lease terms, water rights or quota not given"
    why = []
    if ld.get("lease_years_left") is not None and ld.get("payback_years") and ld["lease_years_left"] < ld["payback_years"]:
        why.append(f"lease ends in {ld['lease_years_left']} years, investment pays back in {ld['payback_years']}")
    if ld.get("eligible_owner") is False:
        why.append("company may not own farmland (not an eligible farmland-owning corporation): lease only")
    if ld.get("water_rights") is False:
        why.append("no secured water rights")
    if p.get("kind") in ("fishery", "aquaculture") and not ld.get("quota_or_right"):
        why.append("fishing right or catch quota not stated")
    if p.get("kind") == "forestry" and ld.get("boundaries_fixed") is False:
        why.append("forest boundaries not fixed")
    return bool(why), "; ".join(why) or "tenure and rights cover the payback period"


def workforce_risk(p: dict) -> tuple[bool | None, str]:
    """B73: who will do the work: owner age and successor, foreign-worker schemes, seasonal labour."""
    w = p.get("workforce") or {}
    if not w:
        return None, "owner age, successor, foreign and seasonal share of labour not given"
    why = []
    if (w.get("owner_age") or 0) >= SUCCESSION_AGE and not w.get("successor"):
        why.append(f"owner {w['owner_age']} with no named successor")
    if (w.get("foreign_share") or 0) > FOREIGN and not w.get("scheme_change_plan"):
        why.append(f"{w['foreign_share']:.0%} of the work on foreign-worker schemes with no plan for scheme changes (Japan: technical intern training gives way to the employment-for-skill-development system from April 2027, in which workers may change employer: pay and conditions must keep them)")
    if (w.get("seasonal_share") or 0) > SEASONAL and not w.get("seasonal_source"):
        why.append(f"{w['seasonal_share']:.0%} seasonal labour with no secured source")
    return bool(why), "; ".join(why) or "workforce and succession covered"


def judge(case: dict) -> dict[str, tuple[bool | None, str]]:
    p = (case.get("facts") or {}).get("primary") or {}
    return {"B68": yield_risk(p), "B69": price_risk(p), "B70": input_risk(p), "B71": bio_risk(p), "B72": rights_risk(p), "B73": workforce_risk(p)}
