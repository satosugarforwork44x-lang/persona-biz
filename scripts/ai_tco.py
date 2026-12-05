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
    out = ["# AI system: total cost of ownership (estimate)", "",
           f"Horizon {a['months']} months. Usage: {fmt(a['usage']['requests_per_month'])} requests/month, "
           f"{a['usage']['tokens_in']} tokens in, {a['usage']['tokens_out']} tokens out per request. "
           f"Prices from {a['prices'].get('source', 'NO SOURCE')} dated {a['prices'].get('date', 'NO DATE')}; check them again before deciding.", "",
           f"| Option | One-off | Model fees /mo | Servers /mo | People /mo | Vendor fees /mo | Other /mo | Total /mo | Exit | TCO ({c}) |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(a["rows"], key=lambda r: r["tco"]):
        m = r["month"]
        out.append(f"| {r['name']} | {fmt(r['once'])} | {fmt(m['model'])} | {fmt(m['servers'])} | {fmt(m['people'])} | {fmt(m['vendor'])} | {fmt(m['other'])} | {fmt(m['total'])} | {fmt(r['exit'])} | **{fmt(r['tco'])}** |")
    out += ["", "Share of the monthly cost that is model fees: " + ", ".join(
        f"{r['id']} {r['month']['model'] / r['month']['total']:.0%}" for r in a["rows"] if r["month"]["total"]), "",
        "## Cheapest option by scenario (usage × maintenance hours)", "",
        "| Usage × | " + " | ".join(f"Maintenance hours × {h}" for h in PEOPLE_X) + " |", "|---|" + "---|" * len(PEOPLE_X)]
    for ux in USAGE_X:
        cells = [g["cheapest"] for g in a["grid"] if g["usage_x"] == ux]
        out.append(f"| {ux} | " + " | ".join(cells) + " |")
    out += ["", "## Model price changes", "", "| Option | " + " | ".join(f"Price × {p}" for p in PRICE_X) + " |", "|---|" + "---|" * len(PRICE_X)]
    for oid, v in a["price"].items():
        out.append(f"| {oid} | " + " | ".join(fmt(v[p]) for p in PRICE_X) + " |")
    out += ["", "## When the option with the larger one-off cost catches up", ""]
    for x in a["crossings"]:
        out.append(f"- {x['a']} becomes cheaper than {x['b']} in month {x['month']}" if x["month"] else f"- {x['a']} never catches up with {x['b']} within the horizon")
    out += ["", "Cost alone does not decide: data leaving the company, access of the AI, governance, exit and kept know-how are scored separately (B27–B33)."]
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("case", type=Path)
    ap.add_argument("-o", "--out", type=Path)
    a = ap.parse_args()
    res = analyse(json.loads(a.case.read_text(encoding="utf-8")))
    md = to_md(res)
    if a.out:
        a.out.write_text(md, encoding="utf-8")
        best = min(res["rows"], key=lambda r: r["tco"])
        print(f"cheapest over {res['months']} months: {best['id']} -> {a.out}")
    else:
        print(md)


if __name__ == "__main__":
    main()
