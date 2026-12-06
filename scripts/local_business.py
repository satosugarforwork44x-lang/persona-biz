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

import demand_model

PUBLIC_SHARE = 0.5  # more than half of revenue from public prices, insurance or subsidy (assumption)
TURNOVER = 0.25  # annual staff turnover above 25 % (assumption)
PAY_BAND = (0.5, 2.0)  # owner pay against the market wage for the role (assumption)
PAY_OF_PROFIT = 0.8  # owner pay above 80 % of profit before owner pay leaves nothing to reinvest (assumption)
PART_TIME = 0.6  # more than 60 % of staff part-time (assumption)
MANAGER_SKEW = 0.5  # more than half of a wage add-on to managers (assumption; rules forbid markedly skewed allocation)
OFFICER_TO_STAFF = 4.0  # officer pay above 4x the average staff wage (assumption)
MARGIN_MULTIPLE = 2.0  # planned margin above twice the sector average needs an explanation (assumption)
EQUITY_BUFFER = 0.2  # equity ratio below 20 % with mostly public revenue: little room for a fee cut (assumption)
HUFF_LAMBDA = 2.0  # distance-decay exponent; calibrate locally (Huff 1964)
DEFAULTS = {"public_share": PUBLIC_SHARE, "turnover": TURNOVER, "pay_band": PAY_BAND, "pay_of_profit": PAY_OF_PROFIT,
            "part_time": PART_TIME, "manager_skew": MANAGER_SKEW, "officer_to_staff": OFFICER_TO_STAFF,
            "margin_multiple": MARGIN_MULTIPLE, "equity_buffer": EQUITY_BUFFER}


def thresholds(case: dict) -> tuple[dict, dict]:
    """Defaults, overridden by the business-type preset, overridden by the case (facts.thresholds).
    Returns the thresholds and, for each one that differs from the default, where it came from."""
    th, origin = dict(DEFAULTS), {}
    f = case.get("facts") or {}
    pr = demand_model.preset((f.get("demand") or {}))
    for src, block in ((f"preset {(f.get('demand') or {}).get('preset')}", pr.get("thresholds") or {}), ("case", f.get("thresholds") or {})):
        for k, v in block.items():
            if k in th:
                th[k] = tuple(v) if isinstance(v, list) else v
                origin[k] = src
    return th, origin


def funding(f: dict, th: dict | None = None) -> tuple[bool, str]:
    th = th or DEFAULTS
    fm = f.get("funding_mix") or {}
    share = fm.get("public_share")
    why = []
    if share is not None and share > th["public_share"]:
        why.append(f"{share:.0%} of revenue from public prices, insurance or subsidy: no price lever")
        if not fm.get("sensitivity_tested"):
            why.append("no scenario for the next fee revision or subsidy change")
    for s in fm.get("sources") or []:
        if s.get("ends") and not s.get("replacement"):
            why.append(f"{s.get('name')} ends {s['ends']} with no replacement")
        if s.get("next_revision"):
            why.append(f"{s.get('name')}: next revision {s['next_revision']}")
    eq = (f.get("status") or {}).get("equity_ratio")
    if share is not None and share > th["public_share"] and eq is not None and eq < th["equity_buffer"]:
        why.append(f"equity ratio {eq:.0%}: thin buffer against a fee cut or a subsidy change")
    if share is None:
        why.append("funding mix not given")
    if share is None and not why[:-1]:  # not given is not known: a question outside-in, a finding inside
        return None, "funding mix not given (share of revenue from public prices, insurance fees or subsidies)"
    hit = (share is None) or (share > th["public_share"] and not fm.get("sensitivity_tested")) or (share is not None and share > th["public_share"] and eq is not None and eq < th["equity_buffer"]) or any(s.get("ends") and not s.get("replacement") for s in fm.get("sources") or [])
    return hit, "; ".join(why) or f"public share {share:.0%}"


def governance(f: dict, th: dict | None = None) -> tuple[bool | None, str]:
    th = th or DEFAULTS
    gv = f.get("governance") or {}
    why = []
    for k, label in (("incidents", "incidents"), ("sanctions", "administrative sanctions"), ("owner_conduct_concerns", "concerns about the owner's conduct")):
        if gv.get(k):
            why.append(f"{label}: {'; '.join(gv[k]) if isinstance(gv[k], list) else gv[k]}")
    if gv.get("staff_turnover") is not None and gv["staff_turnover"] > th["turnover"]:
        why.append(f"staff turnover {gv['staff_turnover']:.0%}")
    unknown = []
    for k, label in (("third_party_evaluation", "third-party evaluation"), ("accounts_published", "published accounts"), ("complaints_process", "complaints process")):
        if gv.get(k) is False:
            why.append(f"no {label}")
        elif gv and k not in gv:
            unknown.append(label)
    if not gv:
        why.append("governance not described")
    if not why and unknown:
        return None, "not known: " + ", ".join(unknown) + "; incidents and sanctions: search the municipality's inspection results and press"
    if unknown:
        why.append("not known: " + ", ".join(unknown))
    return bool(why), "; ".join(why) or "evaluation, published accounts and complaints process in place; no incidents"


def owner_pay(f: dict, th: dict | None = None) -> tuple[bool, str]:
    th = th or DEFAULTS
    oc = f.get("owner_comp") or {}
    why = []
    amt, mkt, pre = oc.get("amount"), oc.get("market_wage_for_role"), oc.get("profit_before_comp")
    if amt is None:
        return True, "owner pay not given"
    if mkt:
        ratio = amt / mkt
        if not th["pay_band"][0] <= ratio <= th["pay_band"][1]:
            why.append(f"owner pay {ratio:.1f}x the market wage for the role ({amt:,} against {mkt:,})")
    else:
        why.append("no market wage for the role to compare (duties, profit, staff pay, comparable firms)")
    if pre and amt / pre > th["pay_of_profit"]:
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


def labour(f: dict, th: dict | None = None, small: bool = True) -> tuple[bool | None, str]:
    th = th or DEFAULTS
    """B67: in publicly funded welfare, margin comes from somewhere: part-time staffing, staffing ratios,
    or wage add-ons meant for workers. Totals and officer pay have firm rules; allocation among staff is flexible."""
    lb = f.get("labour") or {}
    if not lb:
        return True, "staffing and wage add-ons not described"
    why = []
    pt = lb.get("part_time_share")
    if pt is not None and pt > th["part_time"]:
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
        if wa.get("to_managers_share") is not None and wa["to_managers_share"] > th["manager_skew"]:
            why.append(f"{wa['to_managers_share']:.0%} of the add-on to managers (markedly skewed allocation is not allowed)")
    if wa.get("recipients_without_recorded_hours"):
        why.append(f"{wa['recipients_without_recorded_hours']} add-on recipient(s) with no recorded working hours (eligibility rests on actual work, not on holding a qualification)")
    if lb.get("unpaid_homework_hours_week"):
        why.append(f"about {lb['unpaid_homework_hours_week']} h/week of unrecorded take-home work (unpaid overtime; a turnover signal)")
    op, sw = lb.get("officer_pay"), lb.get("avg_staff_wage")
    note = []
    if op and sw and op / sw > th["officer_to_staff"]:
        if small:
            why.append(f"officer pay {op / sw:.1f}x the average staff wage")
        else:  # a large group pays its directors like other listed companies; compare with peers, not with one operator's staff
            note.append(f"officer pay {op / sw:.1f}x the average staff wage (large operator: compare with listed peers)")
    mg = f.get("margin") or {}
    unknown = []
    if mg.get("plan") is not None and mg.get("sector_average"):
        if mg["plan"] > th["margin_multiple"] * mg["sector_average"] and not mg.get("explained_by"):
            why.append(f"margin {mg['plan']:.0%} against a sector average of {mg['sector_average']:.0%}: where does it come from?")
    elif mg.get("plan") is not None:
        unknown.append(f"margin {mg['plan']:.0%} with no sector average to compare ({mg.get('sector_source') or 'take it from the official survey for the service'}); "
                       "with public prices, a margin well above the sector needs an explanation (scale, rent, staffing mix, add-on use)")
    if not why and unknown:
        return None, "; ".join(unknown + note)
    return bool(why), "; ".join(why + unknown + note) or "staffing, add-on use and margin consistent with the sector"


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
    th, _ = thresholds(case)
    small = f.get("venture_type") in ("sme", "sole_proprietor") or case.get("scene") == "small_business"
    pr = demand_model.preset((f.get("demand") or {}))
    mg = f.get("margin") or {}
    if pr.get("sector_margin") is not None and mg.get("plan") is not None and not mg.get("sector_average"):
        f = {**f, "margin": {**mg, "sector_average": pr["sector_margin"]}}  # sector average from the preset
    if pr.get("sector_margin_source") and mg.get("plan") is not None and not mg.get("sector_source"):
        f = {**f, "margin": {**(f.get("margin") or {}), "sector_source": pr["sector_margin_source"]}}
    loc = location(f)
    return {"B63": funding(f, th), "B64": governance(f, th), "B65": owner_pay(f, th), "B66": (loc[0], loc[1]), "B67": labour(f, th, small)}


def location_md(case: dict) -> str:
    rows = location(case.get("facts") or {})[2]
    if not rows:
        return ""
    out = ["## Trade area (Huff model)", "", "| Zone | Demand | Our share | Captured |", "|---|---|---|---|"]
    out += [f"| {r['zone']} | {r['demand']:,.0f} | {r['share']:.0%} | {r['captured']:,.0f} |" for r in rows]
    out.append(f"\nTotal captured about {sum(r['captured'] for r in rows):,.0f}. Distance decay λ = "
               f"{(case['facts']['location'].get('lambda', HUFF_LAMBDA))}; calibrate with the operator's own customer addresses.")
    return "\n".join(out) + "\n"
