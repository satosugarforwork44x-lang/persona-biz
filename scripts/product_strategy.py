#!/usr/bin/env python3
"""Fit with the company, sourcing what is missing, product cycles, customer renewal, cadence against rivals: B81-B85.

Two situations share these checks.
1. A new-business unit weighing a new business: does it fit this company (a channel that reaches the buyers,
   customers in common, capabilities on hand), how to source what is missing (build, buy, partner, license in),
   and can it follow its first product with the next ones, or is it a one-hit product?
2. Marketing for an existing product whose sales are fading while the market is still there: rivals renew
   faster, the technology dates, the brand is known to older buyers only, and new buyers do not come.

Sources: Teece 1986 and 2010 (complementary assets, profiting from innovation); Capron & Mitchell 2012
(build, borrow or buy); Christensen 1997 (incumbents and new entrants); Sharp 2010 and Romaniuk & Sharp 2016
(growth comes from new and light buyers, mental and physical availability); Keller 1993 (brand equity);
Fine 1998 (clockspeed); Chesbrough 2006 (licensing in and out). Standard library only. See
references/product_strategy.md.
"""
from __future__ import annotations

import json
from pathlib import Path
from statistics import median

OVERLAP = 0.3  # less than 30 % of target buyers already buy from the company (assumption)
CYCLE = 1.5  # own product cycle more than 1.5x the market's or rivals' (assumption)
NEW_BUYERS = 0.2  # less than 20 % of sales from first-time buyers (assumption)
AGE_GAP = 10  # buyers' median age 10 or more years above the market's (assumption)
YOUTH_AWARENESS = 0.5  # awareness in the youngest cohort below half that in the oldest (assumption)
PATHS = ("build", "buy", "partner", "license_in", "hire")
CATALOGUE = Path(__file__).resolve().parent.parent / "examples" / "industries.json"


def thresholds(f: dict) -> dict:
    """Thresholds for B83-B85: built-in defaults, then the product category's row in the catalogue
    (facts.product_category, else facts.industry.type), then facts.renewal_thresholds."""
    t = {"cycle_ratio": CYCLE, "new_buyers_min": NEW_BUYERS, "age_gap": AGE_GAP, "youth_awareness": YOUTH_AWARENESS,
         "market_cycle_months": None, "category": "default"}
    try:
        cat = json.loads(CATALOGUE.read_text(encoding="utf-8")).get("renewal", {})
    except (OSError, ValueError):
        cat = {}
    key = f.get("product_category") or (f.get("industry") or {}).get("type")
    row = cat.get(key) if key in cat and key != "note" else None
    if row:
        t.update({k: v for k, v in row.items() if k in t}, category=key)
    t.update({k: v for k, v in (f.get("renewal_thresholds") or {}).items() if k in t})
    return t


def company_fit(f: dict) -> tuple[bool | None, str]:
    """B81: is this business a fit for this company: a channel that reaches the buyers, customers in common,
    a brand that carries over, the decision maker reachable?"""
    fit = f.get("fit") or {}
    if not fit:
        return None, "fit with the company not described (facts.fit: channel to the target buyers, customer overlap, capabilities, brand)"
    why = []
    if fit.get("channel_to_target") is False and not fit.get("channel_plan"):
        why.append("no sales channel (commercial route) to the target buyers and no plan to get one")
    ov, note = fit.get("customer_overlap"), []
    if ov is not None and ov < OVERLAP and fit.get("channel_to_target") is not True:
        if fit.get("channel_plan"):  # few buyers in common is a newcomer's start, workable with a channel of its own
            note.append(f"only {ov:.0%} of target buyers already buy from us; the channel plan ({fit['channel_plan']}) has to carry it")
        else:
            why.append(f"only {ov:.0%} of target buyers already buy from us: we start like a newcomer, without a newcomer's speed")
    if fit.get("brand_fit") is False:
        why.append("the brand does not carry over (or would be harmed)")
    if fit.get("decision_maker_reachable") is False:
        why.append("we do not reach the person who decides the purchase")
    miss = (fit.get("capabilities") or {}).get("missing") or []
    if miss:  # missing capabilities are B82's question (how to source them); listed here for context only
        note.append(f"capabilities to source (B82): {', '.join(c if isinstance(c, str) else c.get('name', '?') for c in miss)}")
    return bool(why), "; ".join(why + note) or "channel, customers, brand and capabilities fit the company"


def sourcing(f: dict, outside_in: bool = False) -> tuple[bool | None, str]:
    """B82: every missing capability has a path (build, buy, partner, license in, hire) with time and cost,
    and the path is quicker than the market window."""
    fit = f.get("fit") or {}
    miss = (fit.get("capabilities") or {}).get("missing") or []
    if not fit:
        return None, "missing capabilities not listed"
    if not miss:
        return False, "no missing capability listed"
    why = []
    window = fit.get("window_months")
    if outside_in and not any(isinstance(c, dict) and c.get("path") for c in miss):
        return None, "sourcing paths are not public: ask how each missing capability will be obtained, and by when"
    for c in miss:
        c = {"name": c} if isinstance(c, str) else c
        path = c.get("path")
        if path not in PATHS:
            why.append(f"{c['name']}: no sourcing path chosen")
        elif window and c.get("months") and c["months"] > window:
            why.append(f"{c['name']}: {path} takes {c['months']} months, the window is {window}")
    return bool(why), "; ".join(why) or "each missing capability has a path within the window"


def recommend_paths(f: dict) -> list[dict]:
    """A first suggestion per missing capability (for the options section), from simple rules:
    a blocking patent -> license in; a missing channel -> partner or buy a distributor; a team and its
    customers needed fast -> buy (acqui-hire); slow to build and not core -> partner; core and time allows -> build."""
    fit = f.get("fit") or {}
    window = fit.get("window_months")
    out = []
    for c in (fit.get("capabilities") or {}).get("missing") or []:
        c = {"name": c} if isinstance(c, str) else c
        kind = c.get("kind", "")
        build_m = c.get("build_months")
        if c.get("path") in PATHS:  # a path already chosen: judge it, do not replace it
            late = window and c.get("months") and c["months"] > window
            out.append({"capability": c["name"], "suggest": f"{c['path']} (chosen)" + (" — slower than the window" if late else ""),
                        "why": (f"takes {c['months']} months against a {window}-month window: add a second path (partner, buy) or accept a later entry"
                                if late else "chosen path fits the window")})
            continue
        if kind == "patent" or c.get("blocking_ip"):
            s, why = "license in (or design around)", "a third party's patent blocks the product; a licence is faster than litigation or redesign"
        elif kind == "channel":
            s, why = "partner, or buy a distributor", "a channel is relationships and contracts, slow to build and quick to borrow"
        elif kind in ("team", "technology") and window and build_m and build_m > window:
            s, why = "buy (M&A or acqui-hire) or license in", f"building takes {build_m} months, longer than the {window}-month window"
        elif c.get("core"):
            s, why = "build", "core to the business: keep it in house so it cannot be copied or withdrawn"
        else:
            s, why = "partner", "not core: borrow it and keep the option to buy later"
        out.append({"capability": c["name"], "suggest": s, "why": why})
    return out


def product_cycle(f: dict) -> tuple[bool | None, str]:
    """B83: can the business follow its first product with the next ones at the market's pace,
    or is it a one-hit product?"""
    pc = f.get("product_cycle") or {}
    if not pc:
        return None, "product cycle not described (own and market cycle, follow-on products, platform reuse)"
    why, t = [], thresholds(f)
    own, mkt = pc.get("own_cycle_months"), pc.get("market_cycle_months")
    note = ""
    if mkt is None and t["market_cycle_months"]:
        mkt, note = t["market_cycle_months"], f" (usual for {t['category']}; give the market's own figure)"
    if own and mkt and own > t["cycle_ratio"] * mkt:
        why.append(f"own cycle {own} months against the market's {mkt}{note}: each model arrives older than the rivals'")
    if pc.get("pipeline_count") == 0:
        why.append("no follow-on product in the pipeline: one hit, then nothing to sell")
    if pc.get("platform_reuse") is False:
        why.append("no shared platform: every product starts from scratch, so the cycle cannot shorten")
    return bool(why), "; ".join(why) or "follow-on products at the market's pace on a shared platform"


def customer_renewal(f: dict) -> tuple[bool | None, str]:
    """B84: are new buyers coming, or is the loyal base just getting older?"""
    cb = f.get("customer_base") or {}
    if not cb:
        return None, "buyer base not described (share of first-time buyers, buyers' and market's median age, awareness by age)"
    why, t = [], thresholds(f)
    nb = cb.get("new_customer_share")
    if nb is not None and t["new_buyers_min"] is not None and nb < t["new_buyers_min"]:
        why.append(f"first-time buyers {nb:.0%} of sales: growth comes from new and light buyers, not from loyalty")
    ba, ma = cb.get("buyer_median_age"), cb.get("market_median_age")
    if ba and ma and t["age_gap"] is not None and ba - ma >= t["age_gap"]:
        why.append(f"buyers' median age {ba} against the market's {ma}: the base ages out")
    aw = cb.get("awareness_by_age") or {}
    if len(aw) >= 2 and t["youth_awareness"] is not None:
        ks = sorted(aw, key=lambda k: int(str(k).split("-")[0].rstrip("+")))
        young, old = aw[ks[0]], aw[ks[-1]]
        if old and young < t["youth_awareness"] * old:
            why.append(f"awareness {young:.0%} among {ks[0]} against {old:.0%} among {ks[-1]}: young buyers do not think of the brand")
    return bool(why), "; ".join(why) or "new buyers coming in at the market's age"


def cadence(f: dict) -> tuple[bool | None, str]:
    """B85: model changes and specification against rivals: is the product dating?"""
    rv = f.get("rivals") or []
    own = f.get("own_product") or {}
    if not rv or not own:
        return None, "rivals' model-change cycle, price and specification not compared"
    why, t = [], thresholds(f)
    cyc = [r["cycle_months"] for r in rv if r.get("cycle_months")]
    if cyc and own.get("cycle_months") and own["cycle_months"] > t["cycle_ratio"] * median(cyc):
        why.append(f"model change every {own['cycle_months']} months against rivals' {median(cyc):g}")
    spec = [r["spec_index"] for r in rv if r.get("spec_index") is not None]
    price = [r["price_index"] for r in rv if r.get("price_index") is not None]
    if spec and price and own.get("spec_index") is not None and own.get("price_index") is not None:
        if own["spec_index"] < median(spec) and own["price_index"] >= median(price):
            why.append(f"specification {own['spec_index']:g} below rivals' {median(spec):g} at a price of {own['price_index']:g} against {median(price):g}: "
                       "the brand is being asked to pay for the gap")
    return bool(why), "; ".join(why) or "cycle and specification keep up with rivals"


def judge(case: dict) -> dict[str, tuple[bool | None, str]]:
    f = case.get("facts") or {}
    return {"B81": company_fit(f), "B82": sourcing(f, case.get("perspective") == "outside_in"), "B83": product_cycle(f), "B84": customer_renewal(f), "B85": cadence(f)}
