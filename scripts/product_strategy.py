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

from statistics import median

OVERLAP = 0.3  # less than 30 % of target buyers already buy from the company (assumption)
CYCLE = 1.5  # own product cycle more than 1.5x the market's or rivals' (assumption)
NEW_BUYERS = 0.2  # less than 20 % of sales from first-time buyers (assumption)
AGE_GAP = 10  # buyers' median age 10 or more years above the market's (assumption)
YOUTH_AWARENESS = 0.5  # awareness in the youngest cohort below half that in the oldest (assumption)
PATHS = ("build", "buy", "partner", "license_in", "hire")


def company_fit(f: dict) -> tuple[bool | None, str]:
    """B81: is this business a fit for this company: a channel that reaches the buyers, customers in common,
    a brand that carries over, the decision maker reachable?"""
    fit = f.get("fit") or {}
    if not fit:
        return None, "fit with the company not described (facts.fit: channel to the target buyers, customer overlap, capabilities, brand)"
    why = []
    if fit.get("channel_to_target") is False and not fit.get("channel_plan"):
        why.append("no sales channel (commercial route) to the target buyers and no plan to get one")
    ov = fit.get("customer_overlap")
    if ov is not None and ov < OVERLAP and fit.get("channel_to_target") is not True:
        why.append(f"only {ov:.0%} of target buyers already buy from us: we start like a newcomer, without a newcomer's speed")
    if fit.get("brand_fit") is False:
        why.append("the brand does not carry over (or would be harmed)")
    if fit.get("decision_maker_reachable") is False:
        why.append("we do not reach the person who decides the purchase")
    miss = (fit.get("capabilities") or {}).get("missing") or []
    if miss:
        why.append(f"capabilities missing: {', '.join(c if isinstance(c, str) else c.get('name', '?') for c in miss)}")
    return bool(why), "; ".join(why) or "channel, customers, brand and capabilities fit the company"


def sourcing(f: dict) -> tuple[bool | None, str]:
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
    why = []
    own, mkt = pc.get("own_cycle_months"), pc.get("market_cycle_months")
    if own and mkt and own > CYCLE * mkt:
        why.append(f"own cycle {own} months against the market's {mkt}: each model arrives older than the rivals'")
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
    why = []
    nb = cb.get("new_customer_share")
    if nb is not None and nb < NEW_BUYERS:
        why.append(f"first-time buyers {nb:.0%} of sales: growth comes from new and light buyers, not from loyalty")
    ba, ma = cb.get("buyer_median_age"), cb.get("market_median_age")
    if ba and ma and ba - ma >= AGE_GAP:
        why.append(f"buyers' median age {ba} against the market's {ma}: the base ages out")
    aw = cb.get("awareness_by_age") or {}
    if len(aw) >= 2:
        ks = sorted(aw, key=lambda k: int(str(k).split("-")[0].rstrip("+")))
        young, old = aw[ks[0]], aw[ks[-1]]
        if old and young < YOUTH_AWARENESS * old:
            why.append(f"awareness {young:.0%} among {ks[0]} against {old:.0%} among {ks[-1]}: young buyers do not think of the brand")
    return bool(why), "; ".join(why) or "new buyers coming in at the market's age"


def cadence(f: dict) -> tuple[bool | None, str]:
    """B85: model changes and specification against rivals: is the product dating?"""
    rv = f.get("rivals") or []
    own = f.get("own_product") or {}
    if not rv or not own:
        return None, "rivals' model-change cycle, price and specification not compared"
    why = []
    cyc = [r["cycle_months"] for r in rv if r.get("cycle_months")]
    if cyc and own.get("cycle_months") and own["cycle_months"] > CYCLE * median(cyc):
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
    return {"B81": company_fit(f), "B82": sourcing(f), "B83": product_cycle(f), "B84": customer_renewal(f), "B85": cadence(f)}
