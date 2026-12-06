#!/usr/bin/env python3
"""Checks for local, publicly funded and family-run businesses (B63-B66). Standard library only.

B63 public funding: revenue set by public prices, insurance fees or subsidies (no price lever; revision risk).
B64 governance and reputation: incidents, sanctions, turnover, third-party evaluation, published accounts.
    For welfare, care and education, reputation travels by word of mouth and incidents, not by buzz.
B65 owner and family pay: is it in line with the role, the profit and comparable firms (a family business
    can set pay freely; the review needs a yardstick).
B66 location and access: trade-area demand by the Huff model (Huff 1964) against break-even volume, and
    the access faults that close shops (no parking where people drive, entry only across oncoming traffic,
    no frontage or visibility).

Used by score_case.py; facts are described in references/local_business.md.
"""
from __future__ import annotations

PUBLIC_SHARE = 0.5  # more than half of revenue from public prices, insurance or subsidy (assumption)
TURNOVER = 0.25  # annual staff turnover above 25 % (assumption)
PAY_BAND = (0.5, 2.0)  # owner pay against the market wage for the role (assumption)
PAY_OF_PROFIT = 0.8  # owner pay above 80 % of profit before owner pay leaves nothing to reinvest (assumption)
HUFF_LAMBDA = 2.0  # distance-decay exponent; calibrate locally (Huff 1964)


def funding(f: dict) -> tuple[bool, str]:
    fm = f.get("funding_mix") or {}
    share = fm.get("public_share")
    why = []
    if share is not None and share > PUBLIC_SHARE:
        why.append(f"{share:.0%} of revenue from public prices, insurance or subsidy: no price lever")
        if not fm.get("sensitivity_tested"):
            why.append("no scenario for the next fee revision or subsidy change")
    for s in fm.get("sources") or []:
        if s.get("ends") and not s.get("replacement"):
            why.append(f"{s.get('name')} ends {s['ends']} with no replacement")
        if s.get("next_revision"):
            why.append(f"{s.get('name')}: next revision {s['next_revision']}")
    if share is None:
        why.append("funding mix not given")
    hit = (share is None) or (share > PUBLIC_SHARE and not fm.get("sensitivity_tested")) or any(s.get("ends") and not s.get("replacement") for s in fm.get("sources") or [])
    return hit, "; ".join(why) or f"public share {share:.0%}"


def governance(f: dict) -> tuple[bool, str]:
    gv = f.get("governance") or {}
    why = []
    for k, label in (("incidents", "incidents"), ("sanctions", "administrative sanctions"), ("owner_conduct_concerns", "concerns about the owner's conduct")):
        if gv.get(k):
            why.append(f"{label}: {'; '.join(gv[k]) if isinstance(gv[k], list) else gv[k]}")
    if gv.get("staff_turnover") is not None and gv["staff_turnover"] > TURNOVER:
        why.append(f"staff turnover {gv['staff_turnover']:.0%}")
    if gv and not gv.get("third_party_evaluation"):
        why.append("no third-party evaluation")
    if gv and not gv.get("accounts_published"):
        why.append("accounts not published")
    if gv and not gv.get("complaints_process"):
        why.append("no complaints process")
    if not gv:
        why.append("governance not described")
    return bool(why), "; ".join(why) or "evaluation, published accounts and complaints process in place; no incidents"


def owner_pay(f: dict) -> tuple[bool, str]:
    oc = f.get("owner_comp") or {}
    why = []
    amt, mkt, pre = oc.get("amount"), oc.get("market_wage_for_role"), oc.get("profit_before_comp")
    if amt is None:
        return True, "owner pay not given"
    if mkt:
        ratio = amt / mkt
        if not PAY_BAND[0] <= ratio <= PAY_BAND[1]:
            why.append(f"owner pay {ratio:.1f}x the market wage for the role ({amt:,} against {mkt:,})")
    else:
        why.append("no market wage for the role to compare (duties, profit, staff pay, comparable firms)")
    if pre and amt / pre > PAY_OF_PROFIT:
        why.append(f"owner pay takes {amt / pre:.0%} of profit before owner pay")
    for fm in oc.get("family_paid") or []:
        if not fm.get("works"):
            why.append(f"family member paid without a role ({fm.get('role', '?')}, {fm.get('amount', 0):,})")
    for rp in oc.get("related_party") or []:
        if rp.get("market_rate") and rp.get("amount", 0) > rp["market_rate"] * 1.2:
            why.append(f"related-party {rp.get('what')} {rp['amount']:,} above market {rp['market_rate']:,}")
    if oc.get("cash_from_donations_unrecorded"):
        why.append("pay drawn from offerings or cash without records")
    return bool(why), "; ".join(why) or "owner and family pay in line with roles and profit"


def huff(zones: list[dict], ours: float, rivals: list[float], lam: float = HUFF_LAMBDA) -> list[dict]:
    """Probability each zone's demand goes to us: (A/T^lam) / sum over all outlets (Huff 1964)."""
    out = []
    for z in zones:
        t_us = max(z["minutes_to_us"], 0.5)
        mine = ours / t_us ** lam
        theirs = sum(a / max(t, 0.5) ** lam for a, t in zip(rivals, z.get("minutes_to_rivals") or []))
        p = mine / (mine + theirs) if mine + theirs else 0.0
        demand = z["population"] * z.get("segment_share", 1.0) * z.get("usage_rate", 1.0)
        out.append({"zone": z.get("name"), "demand": demand, "share": p, "captured": demand * p})
    return out


def location(f: dict) -> tuple[bool, str, list[dict]]:
    lo = f.get("location") or {}
    if not lo:
        return True, "location not described (catchment population, competitors, travel times, access)", []
    why = []
    rows = huff(lo.get("zones") or [], lo.get("our_attractiveness", 1.0), lo.get("rival_attractiveness") or [], lo.get("lambda", HUFF_LAMBDA)) if lo.get("zones") else []
    captured = sum(r["captured"] for r in rows)
    be = lo.get("breakeven_volume")
    if rows and be and captured < be:
        why.append(f"trade area captures about {captured:,.0f} against break-even {be:,}")
    if not rows:
        why.append("no trade-area estimate")
    ac = lo.get("access") or {}
    if ac.get("car_dependent") and (ac.get("parking_spaces") or 0) < (ac.get("parking_needed") or 0):
        why.append(f"parking {ac.get('parking_spaces', 0)} where {ac.get('parking_needed')} are needed")
    if ac.get("entry_across_oncoming_traffic_only"):
        why.append("entry only across oncoming traffic (hard right turn in left-hand traffic)")
    if ac.get("main_road_frontage") is False and ac.get("visibility") == "low":
        why.append("no main-road frontage and low visibility")
    if ac.get("transit_minutes") and ac["transit_minutes"] > 15 and not ac.get("car_dependent"):
        why.append(f"{ac['transit_minutes']} minutes from transit")
    txt = "; ".join(why) or (f"trade area captures about {captured:,.0f}" + (f" against break-even {be:,}" if be else ""))
    return bool(why), txt, rows


def judge(case: dict) -> dict[str, tuple[bool, str]]:
    f = case.get("facts") or {}
    loc = location(f)
    return {"B63": funding(f), "B64": governance(f), "B65": owner_pay(f), "B66": (loc[0], loc[1])}


def location_md(case: dict) -> str:
    rows = location(case.get("facts") or {})[2]
    if not rows:
        return ""
    out = ["## Trade area (Huff model)", "", "| Zone | Demand | Our share | Captured |", "|---|---|---|---|"]
    out += [f"| {r['zone']} | {r['demand']:,.0f} | {r['share']:.0%} | {r['captured']:,.0f} |" for r in rows]
    out.append(f"\nTotal captured about {sum(r['captured'] for r in rows):,.0f}. Distance decay λ = "
               f"{(case['facts']['location'].get('lambda', HUFF_LAMBDA))}; calibrate with the operator's own customer addresses.")
    return "\n".join(out) + "\n"
