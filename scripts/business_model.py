#!/usr/bin/env python3
"""Business model: does the profit formula close, and does the chosen pattern have what it needs? (B74, B75)

A business model is how a firm creates value for a customer and keeps part of it: the customer value
proposition, the profit formula (revenue model, cost structure, margin per unit, resource velocity), and the
key resources and processes that deliver both (Johnson, Christensen & Kagermann 2008; Osterwalder & Pigneur
2010; Teece 2010). Most models recombine a few dozen known patterns (Gassmann, Frankenberger & Csik 2014);
each pattern has its own way of failing. This module names the pattern's prerequisites and checks the
numbers the case gives. Standard library only. See references/business_model.md.
"""
from __future__ import annotations

# Pattern -> (what has to be true, the metrics that show it). Limits are practitioner rules of thumb (assumptions).
PATTERNS = {
    "subscription": ("customers stay long enough to repay what it cost to win them", ["churn_monthly", "cac", "gross_margin_per_month"]),
    "saas": ("as subscription, plus net revenue retention and payback within about 18 months", ["churn_monthly", "cac", "gross_margin_per_month"]),
    "hardware_plus_subscription": ("the device is sold at or below cost only if enough buyers subscribe and stay", ["attach_rate", "churn_monthly", "hardware_margin"]),
    "marketplace": ("both sides find each other often enough, above all the scarce side; the take rate stays below what makes them deal around the platform", ["take_rate", "scarce_side_vs_leader", "gmv"]),
    "platform_ads": ("enough engaged users times revenue per user covers content and serving cost", ["users", "arpu", "cost_per_user"]),
    "freemium": ("enough free users convert to paid to carry the free ones", ["conversion_rate", "cost_per_free_user", "arpu_paid"]),
    "razor_blade": ("the consumable is bought from you, not from a compatible supplier, for the life of the device", ["consumable_share_of_profit", "lock_in"]),
    "franchise": ("the franchisee earns back the investment; the franchisor's fee does not eat the unit's margin", ["franchisee_payback_years"]),
    "asset_heavy_lease": ("the commitments you take (leases, loans) are no longer than the commitments customers give you", ["commitment_years", "customer_contract_years", "occupancy"]),
    "project_contract": ("each project is priced with its risks; the backlog covers fixed cost", ["backlog_months", "overrun_share"]),
    "direct_sales_product": ("the margin per unit covers the cost of selling it", ["price", "variable_cost"]),
    "commodity": ("cost position in the lower half of the industry cost curve", ["cost_quartile"]),
    "licensing": ("licensees pay on volume they would not reach without you; the IP holds", ["royalty_rate", "licensees"]),
    "balance_sheet_lender": ("funding stays when rates or confidence move: deposits that can leave fast do not fund assets that cannot be sold at par", ["duration_gap_years", "uninsured_deposit_share"]),
    "risk_pooling": ("premiums cover claims and expenses over the cycle; reserves and reinsurance cover the bad year", ["combined_ratio", "catastrophe_reinsured_share"]),
    "public_price_service": ("the public price covers cost at the staffing the rules require (B63, B67)", []),
}
CHURN = 0.03  # monthly churn above 3 % (assumption; consumer subscriptions run higher)
LTV_CAC = 3.0  # lifetime gross margin at least 3x acquisition cost (practitioner rule)
PAYBACK = 18  # months to repay acquisition cost (practitioner rule)
TAKE = 0.2  # take rate above 20 % on repeated pairs invites leakage (assumption)
REPEAT = 0.5  # more than half of transactions between the same pair (assumption)
CONVERSION = 0.02  # free-to-paid below 2 % (practitioner rule)
FRANCHISE_PAYBACK = 5  # franchisee payback above five years (assumption)


def _g(d: dict, *keys, default=None):
    for k in keys:
        if not isinstance(d, dict) or k not in d:
            return default
        d = d[k]
    return d


def profit_formula(m: dict) -> tuple[bool | None, str]:
    """B74: the formula closes: margin per unit positive, fixed cost covered at the stated volume."""
    u = m.get("unit") or {}
    price, var, vol, fixed = u.get("price"), u.get("variable_cost"), u.get("volume"), m.get("fixed_cost")
    if price is None or var is None:
        return None, ("price and variable cost per unit not given: write the profit formula (revenue per unit, cost per unit, "
                      "units, fixed cost) before judging the model")
    cm = price - var
    why = []
    if cm <= 0:
        why.append(f"each unit loses {var - price:,.4g}: growth makes it worse")
    elif fixed and vol is not None:
        be = fixed / cm
        if vol < be:
            why.append(f"volume {vol:,.0f} below break-even {be:,.0f} (fixed cost {fixed:,.0f} / margin per unit {cm:,.4g})")
    return bool(why), "; ".join(why) or f"margin per unit {cm:,.4g} ({cm / price:.0%}); fixed cost covered at the stated volume"


def pattern_fit(m: dict) -> tuple[bool | None, str]:
    """B75: the pattern's prerequisites, checked where the case gives the metric."""
    pat = m.get("pattern")
    if not pat:
        return None, "business model pattern not named (subscription, marketplace, razor and blade, franchise, asset-heavy lease, project contract, ...)"
    if pat not in PATTERNS:
        return None, f"pattern {pat} not in the catalogue; state what has to be true for it to work"
    need, metrics = PATTERNS[pat]
    u = m.get("unit") or {}
    why, unknown = [], [k for k in metrics if u.get(k) is None]
    churn, cac, gm = u.get("churn_monthly"), u.get("cac"), u.get("gross_margin_per_month")
    if pat in ("subscription", "saas", "hardware_plus_subscription"):
        if churn is not None and churn > CHURN:
            why.append(f"monthly churn {churn:.1%}: average life {1 / churn:.0f} months")
        if churn and cac and gm:
            ltv = gm / churn
            if ltv < LTV_CAC * cac:
                why.append(f"lifetime margin {ltv:,.0f} is {ltv / cac:.1f}x acquisition cost {cac:,.0f} (rule of thumb ≥ {LTV_CAC:g}x)")
            if cac / gm > PAYBACK:
                why.append(f"{cac / gm:.0f} months to repay acquisition cost")
    if pat == "hardware_plus_subscription" and u.get("hardware_margin") is not None and u["hardware_margin"] < 0 and (u.get("attach_rate") or 0) < 0.8:
        why.append(f"device sold at a loss ({u['hardware_margin']:.0%}) with only {u.get('attach_rate', 0):.0%} subscribing")
    if pat == "marketplace" and (u.get("take_rate") or 0) > TAKE and (u.get("repeat_share_same_pair") or 0) > REPEAT:
        why.append(f"take rate {u['take_rate']:.0%} on mostly repeat pairs ({u['repeat_share_same_pair']:.0%}): buyers and sellers will deal around the platform")
    if pat == "marketplace" and u.get("scarce_side_vs_leader") is not None and u["scarce_side_vs_leader"] < 0.5:
        why.append(f"the scarce side (e.g. employers, sellers) is {u['scarce_side_vs_leader']:.0%} of the leader's: users follow the side with more offers, so the gap widens")
    if pat == "freemium" and u.get("conversion_rate") is not None and u["conversion_rate"] < CONVERSION:
        why.append(f"conversion {u['conversion_rate']:.1%}")
    if pat == "razor_blade" and u.get("lock_in") is False:
        why.append("compatible consumables available: the profit pool leaks")
    if pat == "franchise" and (u.get("franchisee_payback_years") or 0) > FRANCHISE_PAYBACK:
        why.append(f"franchisees need {u['franchisee_payback_years']} years to pay back")
    if pat == "asset_heavy_lease" and u.get("commitment_years") and u.get("customer_contract_years") is not None:
        if u["commitment_years"] > 2 * max(u["customer_contract_years"], 0.1):
            why.append(f"commits for {u['commitment_years']} years against customer contracts of {u['customer_contract_years']}: "
                       "a downturn leaves the cost and takes the revenue")
    if pat == "balance_sheet_lender":
        if (u.get("uninsured_deposit_share") or 0) > 0.5 and (u.get("duration_gap_years") or 0) > 3:
            why.append(f"{u['uninsured_deposit_share']:.0%} of deposits uninsured funding assets {u['duration_gap_years']} years longer: a run meets assets that only sell at a loss")
    if pat == "risk_pooling" and (u.get("combined_ratio") or 0) > 1.0:
        why.append(f"combined ratio {u['combined_ratio']:.0%}: underwriting loses money before investment income")
    if pat == "project_contract" and (u.get("overrun_share") or 0) > 0.2:
        why.append(f"{u['overrun_share']:.0%} of projects overrun")
    if pat == "commodity" and u.get("cost_quartile") in (3, 4):
        why.append(f"cost position in quartile {u['cost_quartile']}: the first to lose money when prices fall")
    if why:
        return True, f"{pat}: needs that {need}; " + "; ".join(why)
    if unknown:
        return None, f"{pat}: needs that {need}; not given: {', '.join(unknown)}"
    return False, f"{pat}: prerequisites met on the figures given"


def trajectory(f: dict) -> dict:
    """Direction of the business from its own history: healthy, stagnating, declining (slow squeeze) or distressed."""
    h = f.get("history") or {}
    if isinstance(h, list):  # also accept [{"year": 2024, "revenue": ..., ...}, ...]
        h = {str(x["year"]): x for x in h if isinstance(x, dict) and "year" in x}
    yrs = sorted(h, key=int)
    if len(yrs) == 2:  # two years can show a fall, not a trend: only an operating loss on falling revenue counts
        (r0, o0), (r1, o1) = [(h[y].get("revenue"), h[y].get("operating_profit")) for y in yrs]
        if None not in (r0, o0, r1, o1) and o1 < 0 and r1 < r0:
            return {"state": "declining", "why": f"two years only: revenue {r1 / r0 - 1:+.1%}, operating result {o0:,.0f} → {o1:,.0f}; give a third year to tell a dip from a trend",
                    "cagr": r1 / r0 - 1, "margins": [o0 / r0, o1 / r1], "runway": None, "losses": 1}
        return {"state": "unknown", "why": "two years only; give three or more to judge the trend"}
    if len(yrs) < 2:
        return {"state": "unknown", "why": "fewer than three years of revenue and operating profit given"}
    rev = [h[y].get("revenue") for y in yrs]
    op = [h[y].get("operating_profit") for y in yrs]
    if None in rev or None in op:
        return {"state": "unknown", "why": "revenue or operating profit missing in some years"}
    n = len(yrs) - 1
    cagr = (rev[-1] / rev[0]) ** (1 / n) - 1 if rev[0] > 0 and rev[-1] > 0 else -1.0
    margins = [o / r if r else 0 for o, r in zip(op, rev)]
    losses = sum(1 for o in op[-3:] if o < 0)
    cash = [h[y].get("cash") for y in yrs]
    burn = cash[-2] - cash[-1] if None not in cash[-2:] else None
    runway = (cash[-1] / burn) if burn and burn > 0 else None
    why = [f"revenue {cagr:+.1%} a year over {n} years", f"operating margin {margins[0]:.1%} → {margins[-1]:.1%}"]
    if losses:
        why.append(f"operating loss in {losses} of the last 3 years")
    if runway is not None:
        why.append(f"cash lasts about {runway:.1f} years at last year's burn")
    if (runway is not None and runway < 1.5) or (losses >= 3):
        state = "distressed"
    elif losses >= 2 and op[-1] > 0 and margins[-1] > margins[0]:
        state = "recovering"  # back in profit after losses: fragile until revenue stops falling
        if cagr < 0:
            why.append("profit came back while revenue keeps falling: cost cuts end, a falling revenue trend does not")
    elif losses >= 2 or (cagr < 0 and margins[-1] < margins[0]):
        state = "declining"
    elif margins[0] > 0 and margins[-1] < 0.5 * margins[0] and margins[-1] < 0.03:
        state = "declining"  # revenue holds but the margin has more than halved to a thin one: a squeeze
        why.append("margin more than halved")
    elif abs(cagr) < 0.02 and margins[-1] <= margins[0]:
        state = "stagnating"
    else:
        state = "healthy"
    return {"state": state, "why": "; ".join(why), "cagr": cagr, "margins": margins, "runway": runway, "losses": losses}


def trajectory_check(f: dict) -> tuple[bool | None, str]:
    """B76: the business is on a slow squeeze (or worse) and the plan does not say what changes it."""
    t = trajectory(f)
    if t["state"] == "unknown":
        return None, t["why"]
    hit = t["state"] in ("declining", "distressed") and not (f.get("plan") or {}).get("what_changes")
    return hit, f"{t['state']}: {t['why']}" + ("; the plan does not say what changes the trend" if hit else "")


def judge(case: dict) -> dict[str, tuple[bool | None, str]]:
    f = case.get("facts") or {}
    m = dict(f.get("model") or {})
    if not m.get("pattern") and (f.get("industry") or {}).get("type"):  # the industry's usual pattern, if the case names none
        import industry
        m["pattern"] = (industry.catalogue().get(f["industry"]["type"]) or {}).get("pattern")
    return {"B74": profit_formula(m), "B75": pattern_fit(m), "B76": trajectory_check(f)}
