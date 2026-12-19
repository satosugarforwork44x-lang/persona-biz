#!/usr/bin/env python3
"""IT strategy and investment portfolio of a business: what to fund, who runs it, where the data goes (B104–B109).

A single AI tool is judged by its own cost and risk (scene `system`, B25–B33). An IT strategy is judged across the
portfolio: whether each initiative is ranked by what the business needs (and businesses with different clock speeds
need different things), whether its benefit is measured against a baseline, whether a switch from a vendor to an
in-house build has someone to run it, whether customer obligations travel into the vendor contract, what happens to
the tools staff build themselves, and how systems and data are separated when a business is sold.

Usage:
    python3 it_portfolio.py case.json [-o PORTFOLIO.md]

facts.it:
  units[{name, clockspeed (fast | slow)}], rules_by_unit (bool: approval and release rules differ by unit),
  initiatives[{name, unit, business_priority (1 high .. 3 low), cost_once, cost_run_year, sourcing (in_house | vendor | host),
               benefit_kpi, baseline, review_after_months, customer_data (bool),
               run_owner, maintainers, hosting, patching_owner,                  # in-house and host
               vendor_contract{customer_terms, subprocessors, breach_liability, audit_right, deletion_on_exit}}],  # vendor
  citizen_tools{count, registry, review_path, owner_on_leave},
  divestiture{unit, tsa_months, data_split_plan, licence_transfer, access_cutoff_date}

Standard library only. See references/it_strategy.md.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import i18n
from i18n import L, T, V

CODES = ("B104", "B105", "B106", "B107", "B108", "B109")
CONTRACT = ("customer_terms", "subprocessors", "breach_liability", "audit_right", "deletion_on_exit")
MAINTAINERS = 2  # fewer than two people who can run an in-house system: it stops when one leaves (assumption)
TSA_MAX = 24  # months of transitional services after a sale; longer usually means the separation was not planned (assumption)


def summary(it: dict) -> dict:
    ini = it.get("initiatives") or []
    once = sum(i.get("cost_once") or 0 for i in ini)
    run = sum(i.get("cost_run_year") or 0 for i in ini)
    by_src: dict[str, float] = {}
    for i in ini:
        by_src[i.get("sourcing") or "?"] = by_src.get(i.get("sourcing") or "?", 0) + (i.get("cost_run_year") or 0)
    by_unit: dict[str, float] = {}
    for i in ini:
        by_unit[i.get("unit") or "?"] = by_unit.get(i.get("unit") or "?", 0) + (i.get("cost_once") or 0) + (i.get("cost_run_year") or 0)
    return {"n": len(ini), "once": once, "run_year": run, "run_by_sourcing": by_src, "by_unit": by_unit}


def judge(case: dict) -> dict[str, tuple[bool | None, str]]:
    it = (case.get("facts") or {}).get("it")
    if it is None:
        return {c: (None, L("IT portfolio not described (facts.it)", "IT の案件一覧が書かれていない（facts.it）")) for c in CODES}
    r: dict[str, tuple[bool | None, str]] = {}
    ini = it.get("initiatives") or []

    # B104 portfolio tied to business priorities
    if not ini:
        r["B104"] = (None, L("no initiatives listed", "案件が書かれていない"))
    else:
        unranked = [i.get("name", "?") for i in ini if i.get("business_priority") is None or not i.get("unit")]
        speeds = {u.get("clockspeed") for u in it.get("units") or [] if u.get("clockspeed")}
        why = []
        if unranked:
            why.append(L(f"not ranked against a business unit's priority: {', '.join(unranked)}", f"事業部門の優先度に照らして順位が付いていない：{V(', '.join(unranked))}"))
        if len(speeds) > 1 and not it.get("rules_by_unit"):
            why.append(L("units run at different speeds (fast and slow) but share one set of approval and release rules", "速さの違う部門（速い・遅い）に、同じ承認と公開のルールを使っている"))
        r["B104"] = (bool(why), "; ".join(why) or L("every initiative ranked by a unit's priority; rules differ where the units' speeds differ", "すべての案件に部門の優先度で順位があり、速さに合わせてルールも分けている"))

    # B105 benefit measured against a baseline
    if not ini:
        r["B105"] = (None, L("no initiatives listed", "案件が書かれていない"))
    else:
        miss = [i.get("name", "?") for i in ini if not i.get("benefit_kpi") or i.get("baseline") is None or not i.get("review_after_months")]
        r["B105"] = (bool(miss), L(f"no KPI, baseline or review date: {', '.join(miss)}", f"KPI・現状値・見直し日がない：{V(', '.join(miss))}") if miss else L("each initiative has a KPI, a baseline and a review date", "各案件に KPI・現状値・見直し日がある"))

    # B106 in-house or hosted systems have someone to run them
    own = [i for i in ini if i.get("sourcing") in ("in_house", "host")]
    if not own:
        r["B106"] = (None, L("no in-house or self-hosted initiative", "内製・自前運用の案件はない"))
    else:
        why = []
        for i in own:
            gaps = [k for k in ("run_owner", "hosting", "patching_owner") if not i.get(k)]
            m = i.get("maintainers")
            if m is None or m < MAINTAINERS:
                gaps.append(L(f"maintainers {m if m is not None else '?'} (< {MAINTAINERS}, assumption)", f"保守できる人 {V(m if m is not None else '?')} 人（{V(MAINTAINERS)} 人未満、仮定）"))
            if gaps:
                why.append(f"{i.get('name', '?')}: {V(', '.join(gaps))}")
        r["B106"] = (bool(why), "; ".join(why) or L("run owner, hosting, patching and two or more maintainers named for every in-house system", "内製のシステムすべてに、運用責任者・置き場所・更新・2人以上の保守担当がいる"))

    # B107 customer obligations carried into vendor contracts
    vend = [i for i in ini if i.get("sourcing") == "vendor" and i.get("customer_data")]
    if not vend:
        r["B107"] = (None, L("no vendor initiative handling customer data, or not stated", "客先のデータを扱う委託案件がない、または書かれていない"))
    else:
        why = []
        for i in vend:
            vc = i.get("vendor_contract") or {}
            miss = [k for k in CONTRACT if not vc.get(k)]
            if miss:
                why.append(L(f"{i.get('name', '?')} — missing {', '.join(miss)}", f"{V(i.get('name', '?'))}（不足：{V(', '.join(miss))}）"))
        r["B107"] = (bool(why), (L("customer data goes to a vendor without the customer's terms in the contract: ", "契約に客先の条件を入れずに、客先のデータを業者に渡している：") + "; ".join(why)) if why
                     else L("customer terms, subprocessors, breach liability, audit right and deletion on exit in every contract", "すべての契約に、客先の条件、再委託先、漏えいの責任、監査、終了時の削除がある"))

    # B108 tools staff build themselves
    ct = it.get("citizen_tools")
    if not ct:
        r["B108"] = (None, L("tools built by staff (macros, scripts, AI-built apps) not counted", "社員が作ったツール（マクロ、スクリプト、AIで作ったアプリ）を数えていない"))
    else:
        miss = [k for k in ("registry", "review_path", "owner_on_leave") if not ct.get(k)]
        n = ct.get("count")
        r["B108"] = (bool(miss) and (n or 0) > 0, (L(f"{n} staff-built tools; missing: {miss} — they stop or leak when the builder leaves", f"社員が作ったツール {V(n)} 件。不足：{V(miss)} — 作った人がいなくなると、止まるか漏れる") if miss
                     else L(f"{n} staff-built tools registered, reviewed, with an owner after the builder leaves", f"社員が作ったツール {V(n)} 件は登録・確認済みで、作った人がいなくなった後の担当も決まっている")))

    # B109 IT separation when a business is sold
    dv = it.get("divestiture")
    if not dv:
        r["B109"] = (None, L("no divestiture", "事業の売却はない"))
    else:
        miss = [k for k in ("tsa_months", "data_split_plan", "licence_transfer", "access_cutoff_date") if not dv.get(k)]
        t = dv.get("tsa_months")
        if t and t > TSA_MAX:
            miss.append(L(f"transitional services {t} months (> {TSA_MAX}, assumption)", f"移行支援 {V(t)} か月（{V(TSA_MAX)} か月超、仮定）"))
        r["B109"] = (bool(miss), L(f"{dv.get('unit', 'sold unit')}: missing {miss}", f"{V(dv.get('unit', 'sold unit'))}：不足 {V(miss)}") if miss else
                     L(f"{dv.get('unit', 'sold unit')}: transitional services, data split, licences and access cut-off planned", f"{V(dv.get('unit', 'sold unit'))}：移行支援、データの分割、ライセンス、接続を切る日が計画済み"))
    return r


def to_md(case: dict) -> str:
    it = (case.get("facts") or {}).get("it") or {}
    s = summary(it)
    out = [L("# IT portfolio review (B104–B109)", "# IT 案件の審査（B104〜B109）"), "",
         L(f"{s['n']} initiatives; one-off {s['once']:,.0f}; running cost per year {s['run_year']:,.0f}.", f"{V(s['n'])} 件。一時費用 {s['once']:,.0f}、年間の運用費 {s['run_year']:,.0f}。"), ""]
    if s["run_by_sourcing"]:
        out += [L("| Sourcing | Running cost per year |", "| 調達の方法 | 年間の運用費 |"), "|---|---|"] + [f"| {T(k)} | {v:,.0f} |" for k, v in s["run_by_sourcing"].items()] + [""]
    out += [L("| Code | Hit | Evidence |", "| コード | 該当 | 根拠 |"), "|---|---|---|"]
    for c, (hit, ev) in judge(case).items():
        out.append(f"| {c} | {T('unknown' if hit is None else ('yes' if hit else 'no'))} | {ev} |")
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("-o", "--out")
    ap.add_argument("--lang", default="ja", choices=["ja", "en"])
    a = ap.parse_args()
    with i18n.using(a.lang):
        md = to_md(json.loads(Path(a.case).read_text(encoding="utf-8")))
    if a.out:
        Path(a.out).write_text(md, encoding="utf-8")
    else:
        print(md)


if __name__ == "__main__":
    main()
