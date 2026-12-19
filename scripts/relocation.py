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

from i18n import L, T, V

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
        return {c: (None, L("relocation not described (facts.relocation)", "移転が書かれていない（facts.relocation）")) for c in ("B87", "B88", "B89", "B90", "B91", "B92", "B93")}
    r: dict[str, tuple[bool | None, str]] = {}
    pp, em, ec = rl.get("people") or {}, rl.get("employment") or {}, rl.get("economics") or {}
    co, kh, pr = rl.get("continuity") or {}, rl.get("knowhow") or {}, rl.get("process") or {}

    # B87 who moves
    acc, local = pp.get("expected_acceptance"), pp.get("local_hire_share")
    note = L(f"; {local:.0%} hired locally", f"。{local:.0%} が地元採用") if local is not None else ""
    if acc is None:
        hint = L(" — a mostly local workforce moves less readily", " — 地元採用が多いと、転居する人は少なくなりやすい") if (local or 0) >= LOCAL_HIRE else ""
        r["B87"] = (None, L(f"share of affected staff expected to move not estimated{note}{hint}", f"対象者のうち移る人の割合を見積もっていない{V(note)}{V(hint)}"))
    else:
        low = acc < ACCEPT and not pp.get("backfill_plan")
        r["B87"] = (low, L(f"{acc:.0%} expected to move{note}; backfill plan: {pp.get('backfill_plan') or 'none'} ({ACCEPT:.0%} is an assumption)", f"移る見込みは {acc:.0%}{V(note)}。補充の計画：{V(pp.get('backfill_plan') or 'none')}（{ACCEPT:.0%} が目安、仮定）"))

    # B88 time to decide
    moves = [m for m in rl.get("moves") or [] if m.get("start")]
    leads = [(m.get("function", "?"), _months(rl.get("announced"), m["start"])) for m in moves]
    leads = [(fn, n) for fn, n in leads if n is not None]
    if not leads:
        r["B88"] = (None, L("announcement or move dates not given", "発表日か移転日が書かれていない"))
    else:
        short = [L(f"{fn} {n} months", f"{V(fn)} {V(n)} か月") for fn, n in leads if n < LEAD_MIN]
        adj = em.get("individual_timing")
        r["B88"] = (bool(short) and not adj, (L(f"short notice: {', '.join(short)} (< {LEAD_MIN} months, assumption)", f"予告が短い：{V(', '.join(short))}（{V(LEAD_MIN)} か月未満、仮定）") if short else L("every move ≥ "
                    f"{LEAD_MIN} months after announcement", f"どの移転も発表から {V(LEAD_MIN)} か月以上")) + L(f"; individual timing: {adj or 'not offered'}", f"。個別の時期調整：{V(adj or 'not offered')}"))

    # B89 employment terms
    keys = ("written_commitment", "refusal_handling", "support_package", "individual_consultation")
    if all(em.get(k) is None for k in keys):
        r["B89"] = (None, L("employment commitment, handling of refusal, support and consultation not stated", "雇用の約束、断った場合の扱い、支援、相談が書かれていない"))
    else:
        miss = [k for k in keys if not em.get(k)]
        r["B89"] = (bool(miss), L(f"missing: {miss}", f"不足：{V(miss)}") if miss else L("commitment, refusal handling, support package and consultation stated", "雇用の約束、断った場合の扱い、支援策、相談が書かれている")
                    + (L(f"; support shown {em['support_date']}", f"。支援策の提示日 {V(em['support_date'])}") if em.get("support_date") else ""))

    # B90 the business case
    sav = ec.get("annual_saving")
    if sav is None:
        r["B90"] = (None, L("annual saving and its breakdown not disclosed", "年間の削減額と内訳が公開されていない"))
    else:
        why = []
        att = (ec.get("saving_breakdown") or {}).get("attrition")
        if att is not None and sav and att / sav >= ATTRITION_SHARE:
            why.append(L(f"{att / sav:.0%} of the saving comes from people leaving: a headcount reduction by another name", f"削減の {att / sav:.0%} が退職によるもの：形を変えた人員削減"))
        if ec.get("one_off_cost") is None:
            why.append(L("one-off cost (moving equipment, ramp-up, support, hiring, training) not estimated", "一時費用（設備の移動、立上げ、支援、採用、教育）を見積もっていない"))
        if ec.get("attrition_loss") is None:
            why.append(L("loss from people who do not move (skills, quality, delays, customers) not estimated", "移らない人による損失（技能・品質・遅れ・顧客）を見積もっていない"))
        pb = ec.get("payback_years")
        if pb is None and ec.get("one_off_cost") is not None and sav:
            pb = ec["one_off_cost"] / sav
        if pb is not None and pb > PAYBACK_MAX:
            why.append(L(f"payback {pb:.1f} years (> {PAYBACK_MAX:g}, assumption)", f"回収に {pb:.1f} 年（{PAYBACK_MAX:g} 年超、仮定）"))
        r["B90"] = (bool(why), "; ".join(why) or L(f"saving {sav:,}, one-off and attrition loss priced, payback {pb if pb is None else round(pb, 1)} years", f"削減額 {sav:,}、一時費用と退職の損失も計算済み、回収 {V(pb if pb is None else round(pb, 1))} 年"))

    # B91 customers and running programmes
    if _blank(co):
        r["B91"] = (None, L("customer approvals, bridge stock and running programmes not planned", "客先の承認、つなぎの在庫、進行中の案件の計画がない"))
    else:
        why = []
        if co.get("production_moves"):
            if not co.get("customer_approval_plan"):
                why.append(L("production moves without a customer re-approval plan (change of production site)", "生産を移すのに、客先の再承認（生産地の変更）の計画がない"))
            if not co.get("bridge_stock"):
                why.append(L("no bridge stock for the transfer", "移転中のつなぎの在庫がない"))
            par = co.get("parallel_run_months")
            if par is not None and par < PARALLEL_MIN:
                why.append(L(f"parallel run {par} months (< {PARALLEL_MIN}, assumption)", f"並行生産は {V(par)} か月（{V(PARALLEL_MIN)} か月未満、仮定）"))
        if not co.get("active_programs_plan"):
            why.append(L("running development programmes have no transfer plan", "進行中の開発案件に移管の計画がない"))
        r["B91"] = (bool(why), "; ".join(why) or L("approvals, bridge stock and programme transfer planned", "承認、つなぎの在庫、案件の移管が計画済み"))

    # B92 know-how
    if _blank(kh):
        r["B92"] = (None, L("key people and know-how transfer not planned", "中心となる人と知識の移管の計画がない"))
    else:
        miss = [k for k in ("key_people_identified", "documented", "transfer_before_move", "retention_incentive") if not kh.get(k)]
        r["B92"] = (bool(miss), L(f"missing: {miss}", f"不足：{V(miss)}") if miss else L("key people named, know-how written down and transferred before the move, retention agreed", "中心となる人が決まり、知識を文書にして移転前に移し、引き留めも合意済み"))

    # B93 legal process and stakeholders
    if _blank(pr):
        r["B93"] = (None, L("contract scope, union consultation, re-employment plan and local stakeholders not addressed", "契約の勤務地の範囲、労働組合との協議、再就職の支援計画、地域への説明がない"))
    else:
        miss = [k for k in ("contract_scope_checked", "union_consulted", "local_stakeholders") if not pr.get(k)]
        aff = pp.get("affected")
        leavers = round(aff * (1 - acc)) if aff is not None and acc is not None else None
        if leavers is not None and leavers >= MASS_LEAVERS_JP and "JP" in (case.get("markets") or []) and not pr.get("reemployment_plan"):
            miss.append(L(f"reemployment_plan (≈{leavers} expected leavers; Japan requires one at {MASS_LEAVERS_JP}+ in a month at one site)", f"再就職援助計画（退職の見込み約 {V(leavers)} 人。日本では、1事業所で1か月に {V(MASS_LEAVERS_JP)} 人以上の離職で必要）"))
        r["B93"] = (bool(miss), L(f"missing: {miss}", f"不足：{V(miss)}") if miss else L("contract scope checked, union consulted, local stakeholders informed", "契約の範囲を確認し、労働組合と協議し、地域にも説明済み"))
    return r
