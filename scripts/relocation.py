#!/usr/bin/env python3
"""Site consolidation and relocation: moving production, engineering or offices to another site (B87–B93).

A consolidation is often decided in a company that makes money: fewer sites, less overhead, teams side by side.
Whether it pays depends on what the business case rarely shows: how many people move, how much know-how leaves
with those who do not, what the customers must re-approve, and whether people had time and terms to decide.
When most of the saving comes from people who will not move, the plan is a headcount reduction by another name,
and its cost (lost skills, ramp-up, customer approvals) belongs in the case.

facts.relocation:
  announced (YYYY-MM), moves[{function, start (YYYY-MM), people}],
  people{affected, expected_acceptance, local_hire_share, backfill_plan},
  employment{written_commitment, refusal_handling, support_package, support_date, individual_consultation,
             individual_timing, remote_or_local_roles},
  economics{annual_saving, saving_breakdown{site, overlap, attrition}, one_off_cost, attrition_loss, payback_years},
  continuity{production_moves, customer_approval_plan, bridge_stock, parallel_run_months, active_programs_plan},
  knowhow{key_people_identified, documented, transfer_before_move, retention_incentive},
  process{contract_scope_checked, reemployment_plan, union_consulted, local_stakeholders, disclosure_plan}

Standard library only. See references/relocation.md.
"""
from __future__ import annotations

ACCEPT = 0.6  # below 60 % of affected staff moving, the plan needs a backfill plan (assumption)
LOCAL_HIRE = 0.7  # a workforce hired mostly from the region moves less readily (assumption)
LEAD_MIN = 12  # months from announcement to a move that requires a change of home (assumption)
ATTRITION_SHARE = 0.5  # half or more of the saving from people leaving: a headcount reduction by another name (assumption)
PAYBACK_MAX = 5.0  # years (assumption)
PARALLEL_MIN = 3  # months of parallel production or bridge stock around a production move (assumption)
MASS_LEAVERS_JP = 30  # Japan: 30 or more leaving one site within a month for economic reasons needs a re-employment assistance plan


def _months(a: str | None, b: str | None) -> int | None:
    try:
        ya, ma = (int(x) for x in str(a)[:7].split("-"))
        yb, mb = (int(x) for x in str(b)[:7].split("-"))
    except (ValueError, TypeError):
        return None
    return (yb - ya) * 12 + (mb - ma)


def _blank(d) -> bool:
    return not d or all(v is None for v in d.values())


def judge(case: dict) -> dict[str, tuple[bool | None, str]]:
    rl = (case.get("facts") or {}).get("relocation")
    if rl is None:
        return {c: (None, "relocation not described (facts.relocation)") for c in ("B87", "B88", "B89", "B90", "B91", "B92", "B93")}
    r: dict[str, tuple[bool | None, str]] = {}
    pp, em, ec = rl.get("people") or {}, rl.get("employment") or {}, rl.get("economics") or {}
    co, kh, pr = rl.get("continuity") or {}, rl.get("knowhow") or {}, rl.get("process") or {}

    # B87 who moves
    acc, local = pp.get("expected_acceptance"), pp.get("local_hire_share")
    note = f"; {local:.0%} hired locally" if local is not None else ""
    if acc is None:
        hint = " — a mostly local workforce moves less readily" if (local or 0) >= LOCAL_HIRE else ""
        r["B87"] = (None, f"share of affected staff expected to move not estimated{note}{hint}")
    else:
        low = acc < ACCEPT and not pp.get("backfill_plan")
        r["B87"] = (low, f"{acc:.0%} expected to move{note}; backfill plan: {pp.get('backfill_plan') or 'none'} ({ACCEPT:.0%} is an assumption)")

    # B88 time to decide
    moves = [m for m in rl.get("moves") or [] if m.get("start")]
    leads = [(m.get("function", "?"), _months(rl.get("announced"), m["start"])) for m in moves]
    leads = [(fn, n) for fn, n in leads if n is not None]
    if not leads:
        r["B88"] = (None, "announcement or move dates not given")
    else:
        short = [f"{fn} {n} months" for fn, n in leads if n < LEAD_MIN]
        adj = em.get("individual_timing")
        r["B88"] = (bool(short) and not adj, (f"short notice: {', '.join(short)} (< {LEAD_MIN} months, assumption)" if short else "every move ≥ "
                    f"{LEAD_MIN} months after announcement") + f"; individual timing: {adj or 'not offered'}")

    # B89 employment terms
    keys = ("written_commitment", "refusal_handling", "support_package", "individual_consultation")
    if all(em.get(k) is None for k in keys):
        r["B89"] = (None, "employment commitment, handling of refusal, support and consultation not stated")
    else:
        miss = [k for k in keys if not em.get(k)]
        r["B89"] = (bool(miss), f"missing: {miss}" if miss else "commitment, refusal handling, support package and consultation stated"
                    + (f"; support shown {em['support_date']}" if em.get("support_date") else ""))

    # B90 the business case
    sav = ec.get("annual_saving")
    if sav is None:
        r["B90"] = (None, "annual saving and its breakdown not disclosed")
    else:
        why = []
        att = (ec.get("saving_breakdown") or {}).get("attrition")
        if att is not None and sav and att / sav >= ATTRITION_SHARE:
            why.append(f"{att / sav:.0%} of the saving comes from people leaving: a headcount reduction by another name")
        if ec.get("one_off_cost") is None:
            why.append("one-off cost (moving equipment, ramp-up, support, hiring, training) not estimated")
        if ec.get("attrition_loss") is None:
            why.append("loss from people who do not move (skills, quality, delays, customers) not estimated")
        pb = ec.get("payback_years")
        if pb is None and ec.get("one_off_cost") is not None and sav:
            pb = ec["one_off_cost"] / sav
        if pb is not None and pb > PAYBACK_MAX:
            why.append(f"payback {pb:.1f} years (> {PAYBACK_MAX:g}, assumption)")
        r["B90"] = (bool(why), "; ".join(why) or f"saving {sav:,}, one-off and attrition loss priced, payback {pb if pb is None else round(pb, 1)} years")

    # B91 customers and running programmes
    if _blank(co):
        r["B91"] = (None, "customer approvals, bridge stock and running programmes not planned")
    else:
        why = []
        if co.get("production_moves"):
            if not co.get("customer_approval_plan"):
                why.append("production moves without a customer re-approval plan (change of production site)")
            if not co.get("bridge_stock"):
                why.append("no bridge stock for the transfer")
            par = co.get("parallel_run_months")
            if par is not None and par < PARALLEL_MIN:
                why.append(f"parallel run {par} months (< {PARALLEL_MIN}, assumption)")
        if not co.get("active_programs_plan"):
            why.append("running development programmes have no transfer plan")
        r["B91"] = (bool(why), "; ".join(why) or "approvals, bridge stock and programme transfer planned")

    # B92 know-how
    if _blank(kh):
        r["B92"] = (None, "key people and know-how transfer not planned")
    else:
        miss = [k for k in ("key_people_identified", "documented", "transfer_before_move", "retention_incentive") if not kh.get(k)]
        r["B92"] = (bool(miss), f"missing: {miss}" if miss else "key people named, know-how written down and transferred before the move, retention agreed")

    # B93 legal process and stakeholders
    if _blank(pr):
        r["B93"] = (None, "contract scope, union consultation, re-employment plan and local stakeholders not addressed")
    else:
        miss = [k for k in ("contract_scope_checked", "union_consulted", "local_stakeholders") if not pr.get(k)]
        aff = pp.get("affected")
        leavers = round(aff * (1 - acc)) if aff is not None and acc is not None else None
        if leavers is not None and leavers >= MASS_LEAVERS_JP and "JP" in (case.get("markets") or []) and not pr.get("reemployment_plan"):
            miss.append(f"reemployment_plan (≈{leavers} expected leavers; Japan requires one at {MASS_LEAVERS_JP}+ in a month at one site)")
        r["B93"] = (bool(miss), f"missing: {miss}" if miss else "contract scope checked, union consulted, local stakeholders informed")
    return r
