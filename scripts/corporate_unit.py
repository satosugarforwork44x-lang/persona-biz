#!/usr/bin/env python3
"""A new business inside a company (a unit, a division, a joint venture): B78-B80.

A unit inside a company fails for reasons a stand-alone startup does not have: nobody set the point at which
it stops and the money runs out when the parent's earnings dip; it eats the core business's sales and the
core fights it; and it is run with the core's targets, approvals and overhead although it has to work
differently (Christensen 1997; O'Reilly & Tushman 2004; Govindarajan & Trimble 2010; Cooper 1990 stage-gate;
McGrath & MacMillan 1995 discovery-driven planning). Standard library only. See references/corporate_unit.md.
"""
from __future__ import annotations

CANNIBAL = 0.3  # more than 30 % of the unit's revenue taken from the core (assumption)
OVERHEAD = 0.15  # parent overhead above 15 % of the unit's cost (assumption)


def kill_and_funding(u: dict) -> tuple[bool | None, str]:
    """B78: gates with go/kill criteria, money committed to a date, a sponsor and a deputy."""
    if not u:
        return None, "unit facts not given (facts.unit): gates, kill criteria, funding horizon, sponsor"
    why, unknown = [], []
    # a key that is absent is not known (outside-in it becomes a question); a key set to null or false means "none"
    for k, msg, label in (("kill_criteria", "no kill criteria: nobody has said which number at which gate stops it", "kill criteria"),
                          ("funding_committed_until", "funding not committed to a date: the budget is reopened every year, and cut first when the parent's earnings dip", "funding horizon")):
        if k not in u:
            unknown.append(label)
        elif not u[k]:
            why.append(msg)
    if u.get("sponsor") and "sponsor_backup" in u and not u["sponsor_backup"]:
        why.append("one executive sponsor and no deputy: the unit ends when the sponsor moves")
    if u.get("vanity_metrics"):
        why.append(f"progress reported as {u['vanity_metrics']} rather than paying customers or margin")
    if not why and unknown:
        return None, "not known: " + ", ".join(unknown) + " (ask the sponsor or the parent's finance)"
    return bool(why), "; ".join(why + (["not known: " + ", ".join(unknown)] if unknown else [])) or "gates with kill criteria, funding to a date, sponsor and deputy in place"


def cannibalisation(u: dict) -> tuple[bool | None, str]:
    """B79: what the unit takes from the core, and how the conflict is settled."""
    if not u:
        return None, "unit facts not given"
    cs = u.get("cannibalisation_share")
    if cs is None:
        return None, "share of the unit's revenue that comes out of the core business not estimated"
    why = []
    if cs > CANNIBAL and not u.get("core_conflict_plan"):
        why.append(f"{cs:.0%} of the unit's revenue comes out of the core, with no agreement on who keeps the customer and the credit")
    if u.get("core_channel_veto"):
        why.append("the core's sales channel can block the unit's offer")
    return bool(why), "; ".join(why) or f"cannibalisation {cs:.0%}, settled"


def organisation(u: dict) -> tuple[bool | None, str]:
    """B80: run like the core though it must work differently (targets, approvals, overhead, people)."""
    if not u:
        return None, "unit facts not given"
    why = []
    oh = u.get("overhead_allocation_share")
    if oh is not None and oh > OVERHEAD:
        why.append(f"parent overhead {oh:.0%} of the unit's cost: the unit pays for services it does not use")
    if u.get("core_kpis"):
        why.append("judged on the core's targets (margin, utilisation) at a stage where it should be judged on learning and early customers")
    if u.get("approval_layers") and u["approval_layers"] > 3:
        why.append(f"{u['approval_layers']} approval layers for decisions a startup takes in a day")
    if u.get("staff_on_loan_share") and u["staff_on_loan_share"] > 0.5:
        why.append(f"{u['staff_on_loan_share']:.0%} of the team on loan from the core, recalled when the core is busy")
    if u.get("uses_parent_assets") is False:
        why.append("uses none of the parent's assets (brand, channel, customers, plants): then why inside the parent?")
    if not why and oh is None and u.get("core_kpis") is None:
        return None, "how the unit is targeted, approved and charged is not described"
    return bool(why), "; ".join(why) or "own targets, short approvals, fair charges, parent assets used"


def judge(case: dict) -> dict[str, tuple[bool | None, str]]:
    u = (case.get("facts") or {}).get("unit") or {}
    return {"B78": kill_and_funding(u), "B79": cannibalisation(u), "B80": organisation(u)}
