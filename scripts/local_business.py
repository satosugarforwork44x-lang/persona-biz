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
from i18n import L, T, V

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
    for src, block in ((L(f"preset {(f.get('demand') or {}).get('preset')}", f"事業タイプ {V((f.get('demand') or {}).get('preset'))}"), pr.get("thresholds") or {}), ("case", f.get("thresholds") or {})):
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
        why.append(L(f"{share:.0%} of revenue from public prices, insurance or subsidy: no price lever", f"売上の {share:.0%} が公定価格・保険・補助金：値上げの手段がない"))
        if not fm.get("sensitivity_tested"):
            why.append(L("no scenario for the next fee revision or subsidy change", "次の報酬改定や補助金の変更を見込んだ試算がない"))
    for s in fm.get("sources") or []:
        if s.get("ends") and not s.get("replacement"):
            why.append(L(f"{s.get('name')} ends {s['ends']} with no replacement", f"{V(s.get('name'))} が {V(s['ends'])} に終わり、代わりがない"))
        if s.get("next_revision"):
            why.append(L(f"{s.get('name')}: next revision {s['next_revision']}", f"{V(s.get('name'))}：次の改定は {V(s['next_revision'])}"))
    eq = (f.get("status") or {}).get("equity_ratio")
    if share is not None and share > th["public_share"] and eq is not None and eq < th["equity_buffer"]:
        why.append(L(f"equity ratio {eq:.0%}: thin buffer against a fee cut or a subsidy change", f"自己資本比率 {eq:.0%}：報酬の引き下げや補助金の変更に耐える余裕が小さい"))
    if share is None:
        why.append(L("funding mix not given", "収入の内訳が書かれていない"))
    if share is None and not why[:-1]:  # not given is not known: a question outside-in, a finding inside
        return None, L("funding mix not given (share of revenue from public prices, insurance fees or subsidies)", "収入の内訳が書かれていない（公定価格・保険・補助金の割合）")
    hit = (share is None) or (share > th["public_share"] and not fm.get("sensitivity_tested")) or (share is not None and share > th["public_share"] and eq is not None and eq < th["equity_buffer"]) or any(s.get("ends") and not s.get("replacement") for s in fm.get("sources") or [])
    return hit, "; ".join(why) or L(f"public share {share:.0%}", f"公的な収入の割合 {share:.0%}")


def governance(f: dict, th: dict | None = None) -> tuple[bool | None, str]:
    th = th or DEFAULTS
    gv = f.get("governance") or {}
    why = []
    for k, label in (("incidents", "incidents"), ("sanctions", L("administrative sanctions", "行政処分")), ("owner_conduct_concerns", L("concerns about the owner's conduct", "経営者の行動への懸念"))):
        if gv.get(k):
            why.append(f"{V(label)}: {'; '.join(gv[k]) if isinstance(gv[k], list) else gv[k]}")
    if gv.get("staff_turnover") is not None and gv["staff_turnover"] > th["turnover"]:
        why.append(L(f"staff turnover {gv['staff_turnover']:.0%}", f"職員の離職率 {gv['staff_turnover']:.0%}"))
    unknown = []
    for k, label in (("third_party_evaluation", L("third-party evaluation", "第三者評価")), ("accounts_published", L("published accounts", "決算の公開")), ("complaints_process", L("complaints process", "苦情対応の仕組み"))):
        if gv.get(k) is False:
            why.append(L(f"no {label}", f"{V(label)}がない"))
        elif gv and k not in gv:
            unknown.append(label)
    if not gv:
        why.append(L("governance not described", "運営体制が書かれていない"))
    if not why and unknown:
        return None, L("not known: ", "不明：") + ", ".join(unknown) + L("; incidents and sanctions: search the municipality's inspection results and press", "。事故や処分は、自治体の監査結果と報道で調べる")
    if unknown:
        why.append(L("not known: ", "不明：") + ", ".join(unknown))
    return bool(why), "; ".join(why) or L("evaluation, published accounts and complaints process in place; no incidents", "第三者評価・決算の公開・苦情対応があり、事故もない")


def owner_pay(f: dict, th: dict | None = None) -> tuple[bool, str]:
    th = th or DEFAULTS
    oc = f.get("owner_comp") or {}
    why = []
    amt, mkt, pre = oc.get("amount"), oc.get("market_wage_for_role"), oc.get("profit_before_comp")
    if amt is None:
        return True, L("owner pay not given", "経営者の報酬が書かれていない")
    if mkt:
        ratio = amt / mkt
        if not th["pay_band"][0] <= ratio <= th["pay_band"][1]:
            why.append(L(f"owner pay {ratio:.1f}x the market wage for the role ({amt:,} against {mkt:,})", f"経営者の報酬は、同じ職務の市場賃金の {ratio:.1f} 倍（{amt:,}、市場は {mkt:,}）"))
    else:
        why.append(L("no market wage for the role to compare (duties, profit, staff pay, comparable firms)", "比べる市場賃金がない（職務・利益・職員の給与・同業他社と比べる）"))
    if pre and amt / pre > th["pay_of_profit"]:
        why.append(L(f"owner pay takes {amt / pre:.0%} of profit before owner pay", f"経営者の報酬が、報酬を引く前の利益の {amt / pre:.0%} を占める"))
    for fm in oc.get("family_paid") or []:
        if not fm.get("works"):
            why.append(L(f"family member paid without a role ({fm.get('role', '?')}, {fm.get('amount', 0):,})", f"役割のない家族に支払い（{V(fm.get('role', '?'))}、{fm.get('amount', 0):,}）"))
    for rp in oc.get("related_party") or []:
        if rp.get("market_rate") and rp.get("amount", 0) > rp["market_rate"] * 1.2:
            why.append(L(f"related-party {rp.get('what')} {rp['amount']:,} above market {rp['market_rate']:,}", f"関係者への {V(rp.get('what'))} {rp['amount']:,} が市場の水準 {rp['market_rate']:,} を超える"))
    if oc.get("cash_from_donations_unrecorded"):
        why.append(L("pay drawn from offerings or cash without records", "お布施や現金から、記録なしで報酬を取っている"))
    return bool(why), "; ".join(why) or L("owner and family pay in line with roles and profit", "経営者と家族の報酬は、役割と利益に見合う")


def labour(f: dict, th: dict | None = None, small: bool = True) -> tuple[bool | None, str]:
    th = th or DEFAULTS
    """B67: in publicly funded welfare, margin comes from somewhere: part-time staffing, staffing ratios,
    or wage add-ons meant for workers. Totals and officer pay have firm rules; allocation among staff is flexible."""
    lb = f.get("labour") or {}
    if not lb:
        return True, L("staffing and wage add-ons not described", "職員配置と処遇改善加算が書かれていない")
    why = []
    pt = lb.get("part_time_share")
    if pt is not None and pt > th["part_time"]:
        why.append(L(f"{pt:.0%} of staff part-time (continuity, training, staffing ratio)", f"職員の {pt:.0%} が非常勤（継続性・研修・配置基準に注意）"))
    req, act = lb.get("staffing_ratio_required"), lb.get("staffing_ratio_actual")
    if req and act is not None and act < req:
        why.append(L(f"staffing {act} below the required {req}", f"職員 {V(act)} 人で、必要な {V(req)} 人に足りない"))
    wa = lb.get("wage_addon") or {}
    if wa.get("amount"):
        if wa.get("spent_on_staff") is not None and wa["spent_on_staff"] < wa["amount"]:
            why.append(L(f"wage add-on {wa['amount']:,} but only {wa['spent_on_staff']:,} spent on staff wages (must exceed the add-on: refund risk)", f"処遇改善加算 {wa['amount']:,} のうち職員の賃金に使ったのは {wa['spent_on_staff']:,} だけ（加算額を超える必要がある：返還の恐れ）"))
        if wa.get("to_officers"):
            why.append(L(f"{wa['to_officers']:,} of the add-on to officer pay (not allowed in childcare; officers excluded in disability services unless they work as staff)", f"加算のうち {wa['to_officers']:,} を役員報酬に充当（保育では不可。障害福祉でも職員として働く場合を除き対象外）"))
        if wa.get("to_managers_share") is not None and wa["to_managers_share"] > th["manager_skew"]:
            why.append(L(f"{wa['to_managers_share']:.0%} of the add-on to managers (markedly skewed allocation is not allowed)", f"加算の {wa['to_managers_share']:.0%} を管理職に配分（著しく偏った配分は認められない）"))
    if wa.get("recipients_without_recorded_hours"):
        why.append(L(f"{wa['recipients_without_recorded_hours']} add-on recipient(s) with no recorded working hours (eligibility rests on actual work, not on holding a qualification)", f"勤務時間の記録がない加算の対象者 {V(wa['recipients_without_recorded_hours'])} 人（対象は資格の有無ではなく実際の勤務で決まる）"))
    if lb.get("unpaid_homework_hours_week"):
        why.append(L(f"about {lb['unpaid_homework_hours_week']} h/week of unrecorded take-home work (unpaid overtime; a turnover signal)", f"記録のない持ち帰り仕事が週に約 {V(lb['unpaid_homework_hours_week'])} 時間（未払い残業。離職の兆し）"))
    op, sw = lb.get("officer_pay"), lb.get("avg_staff_wage")
    note = []
    if op and sw and op / sw > th["officer_to_staff"]:
        if small:
            why.append(L(f"officer pay {op / sw:.1f}x the average staff wage", f"役員報酬は職員の平均賃金の {op / sw:.1f} 倍"))
        else:  # a large group pays its directors like other listed companies; compare with peers, not with one operator's staff
            note.append(L(f"officer pay {op / sw:.1f}x the average staff wage (large operator: compare with listed peers)", f"役員報酬は職員の平均賃金の {op / sw:.1f} 倍（大手：上場している同業と比べる）"))
    mg = f.get("margin") or {}
    unknown = []
    if mg.get("plan") is not None and mg.get("sector_average"):
        if mg["plan"] > th["margin_multiple"] * mg["sector_average"] and not mg.get("explained_by"):
            why.append(L(f"margin {mg['plan']:.0%} against a sector average of {mg['sector_average']:.0%}: where does it come from?", f"利益率 {mg['plan']:.0%}、業界平均は {mg['sector_average']:.0%}：どこから利益が出ているのか"))
    elif mg.get("plan") is not None:
        unknown.append(L(f"margin {mg['plan']:.0%} with no sector average to compare ({mg.get('sector_source') or 'take it from the official survey for the service'}); "
                       "with public prices, a margin well above the sector needs an explanation (scale, rent, staffing mix, add-on use)", f"利益率 {mg['plan']:.0%}、比べる業界平均がない（{mg.get('sector_source') or 'そのサービスの公的な調査から取る'}）。公定価格の事業で業界を大きく上回る利益率には説明が要る（規模・家賃・職員構成・加算の使い方）"))
    if not why and unknown:
        return None, "; ".join(unknown + note)
    return bool(why), "; ".join(why + unknown + note) or L("staffing, add-on use and margin consistent with the sector", "職員配置・加算の使い方・利益率は業界並み")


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
        return True, L("location not described (catchment population, competitors, travel times, access)", "立地が書かれていない（商圏人口・競合・移動時間・入りやすさ）"), []
    why = []
    rows = huff(lo.get("zones") or [], lo.get("our_attractiveness", 1.0), lo.get("rival_attractiveness") or [], lo.get("lambda", HUFF_LAMBDA)) if lo.get("zones") else []
    captured = sum(r["captured"] for r in rows)
    be = lo.get("breakeven_volume")
    if rows and be and captured < be:
        why.append(L(f"trade area captures about {captured:,.0f} against break-even {be:,}", f"商圏から見込めるのは約 {captured:,.0f}、損益分岐点は {be:,}"))
    if not rows:
        why.append(L("no trade-area estimate", "商圏の見積もりがない"))
    ac = lo.get("access") or {}
    if ac.get("car_dependent") and (ac.get("parking_spaces") or 0) < (ac.get("parking_needed") or 0):
        why.append(L(f"parking {ac.get('parking_spaces', 0)} where {ac.get('parking_needed')} are needed", f"駐車場 {V(ac.get('parking_spaces', 0))} 台、必要なのは {V(ac.get('parking_needed'))} 台"))
    if ac.get("entry_across_oncoming_traffic_only"):
        why.append(L("entry only across oncoming traffic (hard right turn in left-hand traffic)", "対向車線を横切らないと入れない"))
    if ac.get("main_road_frontage") is False and ac.get("visibility") == "low":
        why.append(L("no main-road frontage and low visibility", "幹線道路に面しておらず、目立たない"))
    if ac.get("transit_minutes") and ac["transit_minutes"] > 15 and not ac.get("car_dependent"):
        why.append(L(f"{ac['transit_minutes']} minutes from transit", f"駅やバス停から {V(ac['transit_minutes'])} 分"))
    txt = "; ".join(why) or (L(f"trade area captures about {captured:,.0f}", f"商圏から見込めるのは約 {captured:,.0f}") + (L(f" against break-even {be:,}", f"、損益分岐点は {be:,}") if be else ""))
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
    out = [L("## Trade area (Huff model)", "## 商圏（ハフモデル）"), "", L("| Zone | Demand | Our share | Captured |", "| 地域 | 需要 | 自社の割合 | 獲得 |"), "|---|---|---|---|"]
    out += [f"| {r['zone']} | {r['demand']:,.0f} | {r['share']:.0%} | {r['captured']:,.0f} |" for r in rows]
    out.append(L(f"\nTotal captured about {sum(r['captured'] for r in rows):,.0f}. Distance decay λ = "
               f"{(case['facts']['location'].get('lambda', HUFF_LAMBDA))}; calibrate with the operator's own customer addresses.", f"\n獲得の合計は約 {sum((r['captured'] for r in rows)):,.0f}。距離の影響 λ = {V(case['facts']['location'].get('lambda', HUFF_LAMBDA))}。実際の顧客の住所で調整する。"))
    return "\n".join(out) + "\n"
