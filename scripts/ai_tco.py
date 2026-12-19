#!/usr/bin/env python3
"""Total cost of an AI system: build in house, buy from a vendor, or host an open model.

Usage:
    python3 ai_tco.py case.json [-o TCO.md]

Reads case["ai"]["tco"]. For each option:

    model fee / month = requests * (tokens_in * p_in + tokens_out * p_out) / 1e6 * (1 + markup)
    month             = model fee + hosting + maintenance_hours * hour_rate + licence + other monthly
    TCO(T)            = one-off + T * month + exit cost

Most vendors combine public models; their markup on tokens, licence and maintenance
contract are what you pay for. The report shows where the money goes (model fees,
servers, people, vendor fees), the cheapest option under usage and price scenarios, and
the month in which cumulative costs cross. Prices change: every price needs a source and
a date (references/ai.md). Standard library only.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import i18n
from i18n import L, T, V

USAGE_X = (0.5, 1.0, 2.0, 5.0)
PEOPLE_X = (0.5, 1.0, 2.0, 3.0)
PRICE_X = (0.5, 1.0, 2.0)


def monthly(opt: dict, use: dict, ux: float = 1.0, px: float = 1.0, hx: float = 1.0) -> dict:
    m, mo = opt.get("model", {}), opt.get("monthly", {})
    req = use["requests_per_month"] * ux
    fee = req * (use["tokens_in"] * m.get("price_in_per_mtok", 0) + use["tokens_out"] * m.get("price_out_per_mtok", 0)) / 1e6
    fee *= px * (1 + m.get("markup", 0.0))
    people = mo.get("maintenance_hours", 0) * hx * mo.get("hour_rate", 0)
    servers = mo.get("hosting", 0)
    vendor = mo.get("licence", 0) + mo.get("maintenance_contract", 0)
    other = sum(v for k, v in mo.items() if k not in ("maintenance_hours", "hour_rate", "hosting", "licence", "maintenance_contract"))
    return {"model": fee, "servers": servers, "people": people, "vendor": vendor, "other": other,
            "total": fee + servers + people + vendor + other}


def tco(opt: dict, use: dict, months: int, ux: float = 1.0, px: float = 1.0, hx: float = 1.0) -> float:
    return sum(opt.get("once", {}).values()) + months * monthly(opt, use, ux, px, hx)["total"] + opt.get("exit_cost", 0)


def crossing(a: dict, b: dict, use: dict, months: int) -> int | None:
    """First month in which a's cumulative cost (without exit) drops below b's."""
    ca, cb = sum(a.get("once", {}).values()), sum(b.get("once", {}).values())
    ma, mb = monthly(a, use)["total"], monthly(b, use)["total"]
    for t in range(1, months + 1):
        ca, cb = ca + ma, cb + mb
        if ca < cb:
            return t
    return None


def analyse(case: dict) -> dict:
    t = case["ai"]["tco"]
    use, months, opts = t["usage"], t.get("horizon_months", 36), t["options"]
    rows = []
    for o in opts:
        mo = monthly(o, use)
        rows.append({"id": o["id"], "name": o.get("name", o["id"]), "once": sum(o.get("once", {}).values()),
                     "month": mo, "exit": o.get("exit_cost", 0), "tco": tco(o, use, months)})
    grid = []
    for ux in USAGE_X:
        for hx in PEOPLE_X:
            costs = {o["id"]: tco(o, use, months, ux, 1.0, hx) for o in opts}
            grid.append({"usage_x": ux, "people_x": hx, "cheapest": min(costs, key=costs.get), "costs": costs})
    price = {o["id"]: {px: tco(o, use, months, 1.0, px) for px in PRICE_X} for o in opts}
    cross = []
    for a in opts:
        for b in opts:
            if a is not b and sum(a.get("once", {}).values()) > sum(b.get("once", {}).values()):
                cross.append({"a": a["id"], "b": b["id"], "month": crossing(a, b, use, months)})
    return {"currency": t.get("currency", ""), "months": months, "usage": use, "rows": rows, "grid": grid, "crossings": cross,
            "prices": case["ai"].get("prices", {}), "price": price}


def fmt(x: float) -> str:
    return f"{x:,.0f}"


def to_md(a: dict) -> str:
    c = a["currency"]
    out = [L("# AI system: total cost of ownership (estimate)", "# AIシステムの総費用（見積もり）"), "",
           L(f"Horizon {a['months']} months. Usage: {fmt(a['usage']['requests_per_month'])} requests/month, "
           f"{a['usage']['tokens_in']} tokens in, {a['usage']['tokens_out']} tokens out per request. "
           f"Prices from {a['prices'].get('source', 'NO SOURCE')} dated {a['prices'].get('date', 'NO DATE')}; check them again before deciding.", f"期間 {V(a['months'])} か月。利用は月 {V(fmt(a['usage']['requests_per_month']))} 回、1回当たり入力 {V(a['usage']['tokens_in'])}・出力 {V(a['usage']['tokens_out'])} トークン。価格の出典は {V(a['prices'].get('source', 'NO SOURCE'))}、日付は {V(a['prices'].get('date', 'NO DATE'))}。決める前に確かめ直す。"), "",
           L(f"| Option | One-off | Model fees /mo | Servers /mo | People /mo | Vendor fees /mo | Other /mo | Total /mo | Exit | TCO ({c}) |", f"| 選択肢 | 一時費用 | モデル料/月 | サーバー/月 | 人件費/月 | 業者/月 | その他/月 | 合計/月 | 終了費用 | 総費用（{V(c)}） |"),
           "|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(a["rows"], key=lambda r: r["tco"]):
        m = r["month"]
        out.append(f"| {r['name']} | {fmt(r['once'])} | {fmt(m['model'])} | {fmt(m['servers'])} | {fmt(m['people'])} | {fmt(m['vendor'])} | {fmt(m['other'])} | {fmt(m['total'])} | {fmt(r['exit'])} | **{fmt(r['tco'])}** |")
    out += ["", L("Share of the monthly cost that is model fees: ", "月の費用に占めるモデル料の割合：") + ", ".join(
        f"{r['id']} {r['month']['model'] / r['month']['total']:.0%}" for r in a["rows"] if r["month"]["total"]), "",
        L("## Cheapest option by scenario (usage × maintenance hours)", "## 条件ごとの最も安い選択肢（利用量 × 保守時間）"), "",
        L("| Usage × | ", "| 利用量 × | ") + " | ".join(L(f"Maintenance hours × {h}", f"保守時間 × {V(h)}") for h in PEOPLE_X) + " |", "|---|" + "---|" * len(PEOPLE_X)]
    for ux in USAGE_X:
        cells = [g["cheapest"] for g in a["grid"] if g["usage_x"] == ux]
        out.append(f"| {ux} | " + " | ".join(cells) + " |")
    out += ["", L("## Model price changes", "## モデルの価格が変わった場合"), "", L("| Option | ", "| 選択肢 | ") + " | ".join(L(f"Price × {p}", f"価格 × {V(p)}") for p in PRICE_X) + " |", "|---|" + "---|" * len(PRICE_X)]
    for oid, v in a["price"].items():
        out.append(f"| {oid} | " + " | ".join(fmt(v[p]) for p in PRICE_X) + " |")
    out += ["", L("## When the option with the larger one-off cost catches up", "## 一時費用の大きい選択肢が追いつく時期"), ""]
    for x in a["crossings"]:
        out.append(L(f"- {x['a']} becomes cheaper than {x['b']} in month {x['month']}", f"- {V(x['a'])} は {V(x['month'])} か月目に {V(x['b'])} より安くなる") if x["month"] else L(f"- {x['a']} never catches up with {x['b']} within the horizon", f"- {V(x['a'])} は期間内に {V(x['b'])} に追いつかない"))
    out += ["", L("Cost alone does not decide: data leaving the company, access of the AI, governance, exit and kept know-how are scored separately (B27–B33).", "費用だけでは決まらない。データの社外流出、AIの権限、管理体制、やめ方、社内に残る知識は別に判定する（B27〜B33）。")]
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("case", type=Path)
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("--lang", default="ja", choices=["ja", "en"])
    a = ap.parse_args()
    res = analyse(json.loads(a.case.read_text(encoding="utf-8")))
    with i18n.using(a.lang):
        md = to_md(res)
    if a.out:
        a.out.write_text(md, encoding="utf-8")
        best = min(res["rows"], key=lambda r: r["tco"])
        print(f"cheapest over {res['months']} months: {best['id']} -> {a.out}")
    else:
        print(md)


if __name__ == "__main__":
    main()
