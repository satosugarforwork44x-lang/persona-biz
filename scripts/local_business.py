#!/usr/bin/env python3
"""Checks for local, publicly funded and family-run businesses (B63-B66). Standard library only.

B63 public funding: revenue set by public prices, insurance fees or subsidies (no price lever; revision risk).
B64 governance and reputation: incidents, sanctions, turnover, third-party evaluation, published accounts.
    For welfare, care and education, reputation travels by word of mouth and incidents, not by buzz.
B65 owner and family pay: is it in line with the role, the profit and comparable firms (a family business
    can set pay freely; the review needs a yardstick).
B67 where the margin comes from in publicly funded welfare: part-time staffing, staffing ratios, wage add-ons
    meant for workers (totals and officer pay have firm rules; allocation among staff is flexible).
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
PART_TIME = 0.6  # more than 60 % of staff part-time (assumption)
MANAGER_SKEW = 0.5  # more than half of a wage add-on to managers (assumption; rules forbid markedly skewed allocation)
OFFICER_TO_STAFF = 4.0  # officer pay above 4x the average staff wage (assumption)
MARGIN_MULTIPLE = 2.0  # planned margin above twice the sector average needs an explanation (assumption)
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


def labour(f: dict) -> tuple[bool, str]:
    """B67: in publicly funded welfare, margin comes from somewhere: part-time staffing, staffing ratios,
    or wage add-ons meant for workers. Totals and officer pay have firm rules; allocation among staff is flexible."""
    lb = f.get("labour") or {}
    if not lb:
        return True, "staffing and wage add-ons not described"
    why = []
    pt = lb.get("part_time_share")
    if pt is not None and pt > PART_TIME:
        why.append(f"{pt:.0%} of staff part-time (continuity, training, staffing ratio)")
    req, act = lb.get("staffing_ratio_required"), lb.get("staffing_ratio_actual")
    if req and act is not None and act < req:
        why.append(f"staffing {act} below the required {req}")
    wa = lb.get("wage_addon") or {}
    if wa.get("amount"):
        if wa.get("spent_on_staff") is not None and wa["spent_on_staff"] < wa["amount"]:
            why.append(f"wage add-on {wa['amount']:,} but only {wa['spent_on_staff']:,} spent on staff wages (must exceed the add-on: refund risk)")
        if wa.get("to_officers"):
            why.append(f"{wa['to_officers']:,} of the add-on to officer pay (not allowed in childcare; officers excluded in disability services unless they work as staff)")
        if wa.get("to_managers_share") is not None and wa["to_managers_share"] > MANAGER_SKEW:
            why.append(f"{wa['to_managers_share']:.0%} of the add-on to managers (markedly skewed allocation is not allowed)")
    if wa.get("recipients_without_recorded_hours"):
        why.append(f"{wa['recipients_without_recorded_hours']} add-on recipient(s) with no recorded working hours (eligibility rests on actual work, not on holding a qualification)")
    if lb.get("unpaid_homework_hours_week"):
        why.append(f"about {lb['unpaid_homework_hours_week']} h/week of unrecorded take-home work (unpaid overtime; a turnover signal)")
    op, sw = lb.get("officer_pay"), lb.get("avg_staff_wage")
    if op and sw and op / sw > OFFICER_TO_STAFF:
        why.append(f"officer pay {op / sw:.1f}x the average staff wage")
    mg = f.get("margin") or {}
    if mg.get("plan") is not None and mg.get("sector_average"):
        if mg["plan"] > MARGIN_MULTIPLE * mg["sector_average"] and not mg.get("explained_by"):
            why.append(f"planned margin {mg['plan']:.0%} against a sector average of {mg['sector_average']:.0%}: where does it come from?")
    return bool(why), "; ".join(why) or "staffing, add-on use and margin consistent with the sector"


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
    return {"B63": funding(f), "B64": governance(f), "B65": owner_pay(f), "B66": (loc[0], loc[1]), "B67": labour(f)}


def location_md(case: dict) -> str:
    rows = location(case.get("facts") or {})[2]
    if not rows:
        return ""
    out = ["## Trade area (Huff model)", "", "| Zone | Demand | Our share | Captured |", "|---|---|---|---|"]
    out += [f"| {r['zone']} | {r['demand']:,.0f} | {r['share']:.0%} | {r['captured']:,.0f} |" for r in rows]
    out.append(f"\nTotal captured about {sum(r['captured'] for r in rows):,.0f}. Distance decay λ = "
               f"{(case['facts']['location'].get('lambda', HUFF_LAMBDA))}; calibrate with the operator's own customer addresses.")
    return "\n".join(out) + "\n"
