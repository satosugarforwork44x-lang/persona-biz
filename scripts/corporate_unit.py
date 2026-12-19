#!/usr/bin/env python3
"""A new business inside a company (a unit, a division, a joint venture): B78-B80.

A unit inside a company fails for reasons a stand-alone startup does not have: nobody set the point at which
it stops and the money runs out when the parent's earnings dip; it eats the core business's sales and the
core fights it; and it is run with the core's targets, approvals and overhead although it has to work
differently (Christensen 1997; O'Reilly & Tushman 2004; Govindarajan & Trimble 2010; Cooper 1990 stage-gate;
McGrath & MacMillan 1995 discovery-driven planning). Standard library only. See references/corporate_unit.md.
"""
from __future__ import annotations

from i18n import L, T, V

CANNIBAL = 0.3  # more than 30 % of the unit's revenue taken from the core (assumption)
OVERHEAD = 0.15  # parent overhead above 15 % of the unit's cost (assumption)


def kill_and_funding(u: dict) -> tuple[bool | None, str]:
    """B78: gates with go/kill criteria, money committed to a date, a sponsor and a deputy."""
    if not u:
        return None, L("unit facts not given (facts.unit): gates, kill criteria, funding horizon, sponsor", "新規部門の事実が書かれていない（facts.unit）：審査の段階、中止の基準、資金の期限、後ろ盾")
    why, unknown = [], []
    # a key that is absent is not known (outside-in it becomes a question); a key set to null or false means "none"
    for k, msg, label in (("kill_criteria", L("no kill criteria: nobody has said which number at which gate stops it", "中止の基準がない：どの段階の、どの数字で止めるかを誰も言っていない"), L("kill criteria", "中止の基準")),
                          ("funding_committed_until", L("funding not committed to a date: the budget is reopened every year, and cut first when the parent's earnings dip", "資金の約束に期限がない：毎年予算が見直され、親会社の業績が落ちると最初に削られる"), L("funding horizon", "資金の期限"))):
        if k not in u:
            unknown.append(label)
        elif not u[k]:
            why.append(msg)
    if u.get("sponsor") and "sponsor_backup" in u and not u["sponsor_backup"]:
        why.append(L("one executive sponsor and no deputy: the unit ends when the sponsor moves", "後ろ盾の役員が1人で代わりがいない：異動すると部門が終わる"))
    if u.get("vanity_metrics"):
        why.append(L(f"progress reported as {u['vanity_metrics']} rather than paying customers or margin", f"お金を払う顧客や利益ではなく、{V(u['vanity_metrics'])} を進み具合として報告している"))
    if not why and unknown:
        return None, L("not known: ", "不明：") + ", ".join(unknown) + L(" (ask the sponsor or the parent's finance)", "（後ろ盾の役員か親会社の財務に聞く）")
    return bool(why), "; ".join(why + ([L("not known: ", "不明：") + ", ".join(unknown)] if unknown else [])) or L("gates with kill criteria, funding to a date, sponsor and deputy in place", "中止の基準つきの審査、期限のある資金、後ろ盾と代わりの人がある")


def cannibalisation(u: dict) -> tuple[bool | None, str]:
    """B79: what the unit takes from the core, and how the conflict is settled."""
    if not u:
        return None, L("unit facts not given", "新規部門の事実が書かれていない")
    cs = u.get("cannibalisation_share")
    if cs is None:
        return None, L("share of the unit's revenue that comes out of the core business not estimated", "新規部門の売上のうち、本業から奪う分を見積もっていない")
    why = []
    if cs > CANNIBAL and not u.get("core_conflict_plan"):
        why.append(L(f"{cs:.0%} of the unit's revenue comes out of the core, with no agreement on who keeps the customer and the credit", f"新規部門の売上の {cs:.0%} が本業から移ったもので、顧客と実績をどちらが持つかの合意がない"))
    if u.get("core_channel_veto"):
        why.append(L("the core's sales channel can block the unit's offer", "本業の営業が、新規部門の商品を止められる"))
    return bool(why), "; ".join(why) or L(f"cannibalisation {cs:.0%}, settled", f"本業との食い合いは {cs:.0%} で、合意済み")


def organisation(u: dict) -> tuple[bool | None, str]:
    """B80: run like the core though it must work differently (targets, approvals, overhead, people)."""
    if not u:
        return None, L("unit facts not given", "新規部門の事実が書かれていない")
    why = []
    oh = u.get("overhead_allocation_share")
    if oh is not None and oh > OVERHEAD:
        why.append(L(f"parent overhead {oh:.0%} of the unit's cost: the unit pays for services it does not use", f"親会社の共通費が費用の {oh:.0%}：使わないサービスの分まで払っている"))
    if u.get("core_kpis"):
        why.append(L("judged on the core's targets (margin, utilisation) at a stage where it should be judged on learning and early customers", "学びと最初の顧客で見るべき段階なのに、本業の目標（利益率・稼働率）で評価されている"))
    if u.get("approval_layers") and u["approval_layers"] > 3:
        why.append(L(f"{u['approval_layers']} approval layers for decisions a startup takes in a day", f"承認が {V(u['approval_layers'])} 段階：新興企業なら1日で決めること"))
    if u.get("staff_on_loan_share") and u["staff_on_loan_share"] > 0.5:
        why.append(L(f"{u['staff_on_loan_share']:.0%} of the team on loan from the core, recalled when the core is busy", f"チームの {u['staff_on_loan_share']:.0%} が本業からの借り物で、本業が忙しくなると戻される"))
    if u.get("uses_parent_assets") is False:
        why.append(L("uses none of the parent's assets (brand, channel, customers, plants): then why inside the parent?", "親会社の資産（ブランド・販路・顧客・工場）を使っていない：なぜ社内でやるのか"))
    if not why and oh is None and u.get("core_kpis") is None:
        return None, L("how the unit is targeted, approved and charged is not described", "新規部門の目標・承認・費用負担が書かれていない")
    return bool(why), "; ".join(why) or L("own targets, short approvals, fair charges, parent assets used", "独自の目標、短い承認、公平な費用負担で、親会社の資産も使っている")


def judge(case: dict) -> dict[str, tuple[bool | None, str]]:
    u = (case.get("facts") or {}).get("unit") or {}
    return {"B78": kill_and_funding(u), "B79": cannibalisation(u), "B80": organisation(u)}
