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
        return {c: (None, "IT portfolio not described (facts.it)") for c in CODES}
    r: dict[str, tuple[bool | None, str]] = {}
    ini = it.get("initiatives") or []

    # B104 portfolio tied to business priorities
    if not ini:
        r["B104"] = (None, "no initiatives listed")
    else:
        unranked = [i.get("name", "?") for i in ini if i.get("business_priority") is None or not i.get("unit")]
        speeds = {u.get("clockspeed") for u in it.get("units") or [] if u.get("clockspeed")}
        why = []
        if unranked:
            why.append(f"not ranked against a business unit's priority: {', '.join(unranked)}")
        if len(speeds) > 1 and not it.get("rules_by_unit"):
            why.append("units run at different speeds (fast and slow) but share one set of approval and release rules")
        r["B104"] = (bool(why), "; ".join(why) or "every initiative ranked by a unit's priority; rules differ where the units' speeds differ")

    # B105 benefit measured against a baseline
    if not ini:
        r["B105"] = (None, "no initiatives listed")
    else:
        miss = [i.get("name", "?") for i in ini if not i.get("benefit_kpi") or i.get("baseline") is None or not i.get("review_after_months")]
        r["B105"] = (bool(miss), f"no KPI, baseline or review date: {', '.join(miss)}" if miss else "each initiative has a KPI, a baseline and a review date")

    # B106 in-house or hosted systems have someone to run them
    own = [i for i in ini if i.get("sourcing") in ("in_house", "host")]
    if not own:
        r["B106"] = (None, "no in-house or self-hosted initiative")
    else:
        why = []
        for i in own:
            gaps = [k for k in ("run_owner", "hosting", "patching_owner") if not i.get(k)]
            m = i.get("maintainers")
            if m is None or m < MAINTAINERS:
                gaps.append(f"maintainers {m if m is not None else '?'} (< {MAINTAINERS}, assumption)")
            if gaps:
                why.append(f"{i.get('name', '?')}: {', '.join(gaps)}")
        r["B106"] = (bool(why), "; ".join(why) or "run owner, hosting, patching and two or more maintainers named for every in-house system")

    # B107 customer obligations carried into vendor contracts
    vend = [i for i in ini if i.get("sourcing") == "vendor" and i.get("customer_data")]
    if not vend:
        r["B107"] = (None, "no vendor initiative handling customer data, or not stated")
    else:
        why = []
        for i in vend:
            vc = i.get("vendor_contract") or {}
            miss = [k for k in CONTRACT if not vc.get(k)]
            if miss:
                why.append(f"{i.get('name', '?')} — missing {', '.join(miss)}")
        r["B107"] = (bool(why), ("customer data goes to a vendor without the customer's terms in the contract: " + "; ".join(why)) if why
                     else "customer terms, subprocessors, breach liability, audit right and deletion on exit in every contract")

    # B108 tools staff build themselves
    ct = it.get("citizen_tools")
    if not ct:
        r["B108"] = (None, "tools built by staff (macros, scripts, AI-built apps) not counted")
    else:
        miss = [k for k in ("registry", "review_path", "owner_on_leave") if not ct.get(k)]
        n = ct.get("count")
        r["B108"] = (bool(miss) and (n or 0) > 0, (f"{n} staff-built tools; missing: {miss} — they stop or leak when the builder leaves" if miss
                     else f"{n} staff-built tools registered, reviewed, with an owner after the builder leaves"))

    # B109 IT separation when a business is sold
    dv = it.get("divestiture")
    if not dv:
        r["B109"] = (None, "no divestiture")
    else:
        miss = [k for k in ("tsa_months", "data_split_plan", "licence_transfer", "access_cutoff_date") if not dv.get(k)]
        t = dv.get("tsa_months")
        if t and t > TSA_MAX:
            miss.append(f"transitional services {t} months (> {TSA_MAX}, assumption)")
        r["B109"] = (bool(miss), f"{dv.get('unit', 'sold unit')}: missing {miss}" if miss else
                     f"{dv.get('unit', 'sold unit')}: transitional services, data split, licences and access cut-off planned")
    return r


def to_md(case: dict) -> str:
    it = (case.get("facts") or {}).get("it") or {}
    s = summary(it)
    L = ["# IT portfolio review (B104–B109)", "",
         f"{s['n']} initiatives; one-off {s['once']:,.0f}; running cost per year {s['run_year']:,.0f}.", ""]
    if s["run_by_sourcing"]:
        L += ["| Sourcing | Running cost per year |", "|---|---|"] + [f"| {k} | {v:,.0f} |" for k, v in s["run_by_sourcing"].items()] + [""]
    L += ["| Code | Hit | Evidence |", "|---|---|---|"]
    for c, (hit, ev) in judge(case).items():
        L.append(f"| {c} | {'unknown' if hit is None else ('yes' if hit else 'no')} | {ev} |")
    return "\n".join(L) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("case")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()
    md = to_md(json.loads(Path(a.case).read_text(encoding="utf-8")))
    if a.out:
        Path(a.out).write_text(md, encoding="utf-8")
    else:
        print(md)


if __name__ == "__main__":
    main()
