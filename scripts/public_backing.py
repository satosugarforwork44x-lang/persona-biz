#!/usr/bin/env python3
"""A company that public money keeps alive: soft budget constraint and escalation of commitment (B86).

A state fund, a policy bank or a ministry as owner, lender or guarantor can keep a losing business going long after
a private owner would have sold or closed it: the losses do not stop the money (Kornai 1986, soft budget
constraint), each new round is justified by the money already spent (Staw 1976; Arkes & Blumer 1985), and
decisions wait for the public owner (Shleifer & Vishny 1994). The check asks whether the backing has an exit:
a dated kill criterion agreed with the public owner, and decisions that do not wait a year.

facts.public_backing: {owner, owner_share, rescue_rounds, guarantee, loss_years, kill_criteria, exit_date,
decision_lead_months, justification}. Standard library only. See references/public_backing.md.
"""
from __future__ import annotations

from i18n import L, T, V

OWNER_SHARE = 0.2  # a public owner with 20 % or more is a controlling voice in practice (assumption)
LOSS_YEARS = 3  # three or more loss years in a row (assumption)
RESCUES = 2  # two or more rescue rounds from public money (assumption)
LEAD = 12  # a major decision (closure, sale, capital) taking more than 12 months (assumption)
SUNK = ("already invested", "already spent", "sunk", "national", "policy", "strategic industry", "これまでの投資", "国策", "日の丸", "撤退できない")


def talent_outflow(f: dict) -> str:
    """Where the engineers went (facts.talent_outflow: [{to, field, count, source}]), as one phrase; '' if not given."""
    rows = [r for r in (f.get("talent_outflow") or []) if isinstance(r, dict) and r.get("to")]
    return ", ".join(f"{r['to']}" + (f" ({r['field']})" if r.get("field") else "") + (f" ×{r['count']}" if r.get("count") else "") for r in rows)


def judge(case: dict) -> dict[str, tuple[bool | None, str]]:
    pb = (case.get("facts") or {}).get("public_backing")
    if pb is None:
        return {"B86": (None, L("public backing not described (owner, share, rescue rounds, guarantees, exit)", "公的な支援が書かれていない（所有者・出資割合・救済の回数・保証・出口）"))}
    backed = (pb.get("owner_share") or 0) >= OWNER_SHARE or (pb.get("rescue_rounds") or 0) >= 1 or bool(pb.get("guarantee"))
    if not backed:
        return {"B86": (False, L("no controlling public owner, rescue or guarantee", "支配的な公的所有者、救済、保証はない"))}
    why = []
    losing = (pb.get("loss_years") or 0) >= LOSS_YEARS or (pb.get("rescue_rounds") or 0) >= RESCUES
    no_exit = not pb.get("kill_criteria") and not pb.get("exit_date")
    if losing and no_exit:
        why.append(L(f"{pb.get('loss_years') or '?'} loss years and {pb.get('rescue_rounds') or 0} public rescue rounds, but no dated exit agreed "
                   f"with {pb.get('owner') or 'the public owner'}: the losses do not stop the money (soft budget constraint)", f"赤字が {V(pb.get('loss_years') or '?')} 年、公的な救済が {V(pb.get('rescue_rounds') or 0)} 回あるのに、{pb.get('owner') or '公的な所有者'} と期限つきの出口を決めていない：赤字でも資金が止まらない"))
    lead = pb.get("decision_lead_months")
    if lead and lead > LEAD:
        why.append(L(f"major decisions take {lead} months: the market moves faster than the owner decides", f"重要な決定に {V(lead)} か月：市場のほうが速い"))
    j = " ".join(pb.get("justification") or []) if isinstance(pb.get("justification"), list) else (pb.get("justification") or "")
    if any(w in j.lower() for w in SUNK):
        why.append(L(f"continuation justified by money already spent or by policy ('{j[:80]}'), not by the next investment's return", f"続ける理由が、次の投資の見返りではなく、使ったお金や政策（「{V(j[:80])}」）になっている"))
    out = talent_outflow((case.get("facts") or {}))
    if why and out:  # paid for with public money, captured elsewhere: a spillover for the country, a loss for the company
        why.append(L(f"know-how trained with public money is leaving with the engineers ({out}): it may live on in the country, "
                   "but the company that was funded to hold it no longer does", f"公的資金で育てた知識が、技術者とともに流出している（{V(out)}）：国内には残っても、残すために支援された会社には残らない"))
    if why:
        return {"B86": (True, "; ".join(why))}
    if losing and no_exit is False:
        return {"B86": (False, L("public backing with a dated exit or kill criterion", "公的な支援に、期限つきの出口か中止の基準がある"))}
    if pb.get("loss_years") is None and pb.get("kill_criteria") is None and pb.get("exit_date") is None:
        return {"B86": (None, L("public backing given; loss years and exit terms not known", "公的な支援あり。赤字の年数と出口の条件は不明"))}
    return {"B86": (False, L("public backing, losses short and decisions timely", "公的な支援あり。赤字は短く、決定も遅くない"))}
