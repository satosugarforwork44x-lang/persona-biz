#!/usr/bin/env python3
"""A programme that keeps producing new businesses: internal idea contests, accelerators, stage-gate processes (B94–B103).

A single venture is judged by its market and its numbers. A programme is judged by whether it keeps working when the
people change: whether ideas still come in the fourth year, whether rejected proposers try again, whether a project
that passes the last gate has somewhere to land, and whether the client could run it without the outside help.
Programmes that run on one enthusiastic sponsor or one tireless office lead are a social dilemma: everyone else
lets them carry it, they burn out, and the programme stops with them.

Usage:
    python3 program.py case.json [-o PROGRAM.md]

facts.program:
  kind (internal_contest | accelerator | stage_gate | mixed), years_running, open_innovation (bool),
  people{key_roles[{role, backup, documented}], external_share},
  decisions{criteria_written, criteria_shared, decision_log, judge_calibration, kill_reasons_given, feedback_to_rejected},
  metrics{tracked[...]},
  funnel{applicants[per year, oldest first], gates[{name, passed}], launched, reapply_rate, first_time_share, budget},
  receiving{budget_after_gate, owner_after_gate, landing_options[...]},
  participants{time_allocation (share of work time, 0 = own time only), career_safe, manager_veto},
  funding{committed_years},
  ip{ownership_rule, inventor_reward, startup_terms},
  transfer{client_team_trained, runbook, exit_plan}

Standard library only. See references/program.md.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

CODES = ("B94", "B95", "B96", "B97", "B98", "B99", "B100", "B101", "B102", "B103")
VANITY = {"applicants", "ideas", "events", "participants", "page_views", "workshops", "media"}  # counts of activity
OUTCOME = {"gate_pass", "launched", "revenue", "reapply_rate", "first_time_share", "time_to_gate",
           "landed", "cost_per_launch", "survival"}  # what the programme produced and whether it keeps producing
DECLINE = 0.3  # applicants down 30 % or more over the years given: the pipeline is drying up (assumption)
EXTERNAL = 0.7  # outside help runs 70 % or more of the operation (assumption)
HORIZON = 3  # years of committed funding a multi-gate programme needs (assumption: idea to launch rarely fits one budget year)


def _blank(d) -> bool:
    return not d or all(v is None for v in d.values())


def funnel(fn: dict) -> dict:
    """Conversion through the gates and the applicant trend."""
    apps = [a for a in fn.get("applicants") or [] if a is not None]
    out: dict = {"applicants": apps}
    if len(apps) >= 2 and apps[0]:
        out["trend"] = apps[-1] / apps[0] - 1
    steps, prev = [], (apps[-1] if apps else None)
    for gt in fn.get("gates") or []:
        p = gt.get("passed")
        steps.append({"gate": gt.get("name", "?"), "passed": p, "rate": (p / prev) if (p is not None and prev) else None})
        prev = p if p is not None else prev
    out["gates"] = steps
    if fn.get("launched") is not None and apps and apps[-1]:
        out["launch_rate"] = fn["launched"] / apps[-1]
        if fn.get("budget") and fn["launched"]:
            out["cost_per_launch"] = fn["budget"] / fn["launched"]
    return out


def judge(case: dict) -> dict[str, tuple[bool | None, str]]:
    pg = (case.get("facts") or {}).get("program")
    if pg is None:
        return {c: (None, "programme not described (facts.program)") for c in CODES}
    r: dict[str, tuple[bool | None, str]] = {}
    pe, de, me = pg.get("people") or {}, pg.get("decisions") or {}, pg.get("metrics") or {}
    fn, rc, pa = pg.get("funnel") or {}, pg.get("receiving") or {}, pg.get("participants") or {}
    fu, ip, tr = pg.get("funding") or {}, pg.get("ip") or {}, pg.get("transfer") or {}

    # B94 one person carries it
    roles = pe.get("key_roles") or []
    if not roles:
        r["B94"] = (None, "key roles (sponsor, office lead, lead mentor) and their deputies not named")
    else:
        weak = [x.get("role", "?") for x in roles if not x.get("backup") or not x.get("documented")]
        r["B94"] = (bool(weak), f"no deputy or nothing written down: {', '.join(weak)}" if weak else "every key role has a deputy and a written runbook")

    # B95 how a project is stopped
    if de.get("kill_reasons_given") is None and de.get("feedback_to_rejected") is None:
        r["B95"] = (None, "whether stopped or rejected proposers hear the reasons is not stated")
    else:
        miss = [k for k in ("kill_reasons_given", "feedback_to_rejected") if not de.get(k)]
        r["B95"] = (bool(miss), "stopped or rejected without reasons: proposers who are not told why rarely try again"
                    if miss else "reasons given at every stop and to every rejected proposer")

    # B96 activity counted as success
    tracked = set(me.get("tracked") or [])
    if not tracked:
        r["B96"] = (None, "what the programme reports as success is not stated")
    else:
        out = tracked & OUTCOME
        r["B96"] = (not out, f"only activity is reported ({', '.join(sorted(tracked))}): no gate passes, launches or re-applications"
                    if not out else f"outcomes tracked: {', '.join(sorted(out))}")

    # B97 somewhere to land
    if _blank({k: rc.get(k) for k in ("budget_after_gate", "owner_after_gate")}):
        r["B97"] = (None, "who funds and owns a project after the last gate is not stated")
    else:
        miss = [k for k in ("budget_after_gate", "owner_after_gate") if not rc.get(k)]
        r["B97"] = (bool(miss), f"missing after the last gate: {miss} — winners with nowhere to land" if miss
                    else f"budget and owner fixed after the last gate; landing: {', '.join(rc.get('landing_options') or ['-'])}")

    # B98 who pays for taking part
    if _blank(pa):
        r["B98"] = (None, "working time for participants and the career effect of taking part not stated")
    else:
        why = []
        if not pa.get("time_allocation"):
            why.append("taking part only on own time")
        if pa.get("career_safe") is False:
            why.append("a stopped project counts against the proposer")
        if pa.get("manager_veto"):
            why.append("the line manager can block taking part")
        r["B98"] = (bool(why), "; ".join(why) + " — participants carry the cost, the company the gain" if why
                    else f"{pa['time_allocation']:.0%} of work time, no career penalty" if isinstance(pa.get("time_allocation"), (int, float))
                    else "work time and no career penalty")

    # B99 consistent judgement
    keys = ("criteria_written", "decision_log", "judge_calibration")
    if all(de.get(k) is None for k in keys):
        r["B99"] = (None, "written criteria, a decision log and judge calibration not stated")
    else:
        miss = [k for k in keys if not de.get(k)]
        r["B99"] = (bool(miss), f"missing: {miss} — decisions cannot be explained or repeated" if miss
                    else "criteria written, decisions logged with reasons, judges calibrated")

    # B100 funding horizon
    yrs = fu.get("committed_years")
    if yrs is None:
        r["B100"] = (None, "how many years of funding are committed is not stated")
    else:
        r["B100"] = (yrs < HORIZON, f"{yrs} year(s) committed for a programme whose projects take several gates (< {HORIZON}, assumption)"
                     if yrs < HORIZON else f"{yrs} years committed")

    # B101 who owns the idea
    keys = ["ownership_rule", "inventor_reward"] + (["startup_terms"] if pg.get("open_innovation") else [])
    if all(ip.get(k) is None for k in keys):
        r["B101"] = (None, "ownership of ideas and IP, inventor reward" + (" and startup terms" if pg.get("open_innovation") else "") + " not stated")
    else:
        miss = [k for k in keys if not ip.get(k)]
        r["B101"] = (bool(miss), f"missing: {miss}" if miss else "ownership, reward" + (" and startup terms" if pg.get("open_innovation") else "") + " settled")

    # B102 does the pipeline renew
    f = funnel(fn)
    measured = fn.get("reapply_rate") is not None or fn.get("first_time_share") is not None
    why = []
    if "trend" in f and f["trend"] <= -DECLINE:
        why.append(f"applicants {f['applicants'][0]} → {f['applicants'][-1]} ({f['trend']:.0%})")
    if not measured:
        why.append("re-application rate and first-time share not measured")
    if not f["applicants"] and not measured:
        r["B102"] = (None, "applicants per year, re-application rate and first-time share not given")
    else:
        r["B102"] = (bool(why), "; ".join(why) if why else "pipeline renews: re-applications and first-time proposers measured, applicants stable")

    # B103 runs only with outside help
    ext = pe.get("external_share")
    if ext is None and _blank(tr):
        r["B103"] = (None, "how much of the operation the outside partner runs, and the hand-over plan, not stated")
    else:
        handed = tr.get("client_team_trained") and tr.get("runbook")
        heavy = ext is not None and ext >= EXTERNAL
        r["B103"] = (bool(heavy and not handed), (f"outside partner runs {ext:.0%}" if ext is not None else "share run outside unknown")
                     + ("; client team not trained or no runbook — stops when the contract ends" if not handed else "; client team trained, runbook written"))
    return r


def to_md(case: dict) -> str:
    pg = (case.get("facts") or {}).get("program") or {}
    f = funnel(pg.get("funnel") or {})
    L = ["# Programme review (B94–B103)", ""]
    if f["applicants"]:
        L.append(f"Applicants per year: {' → '.join(map(str, f['applicants']))}" + (f" ({f['trend']:+.0%})" if "trend" in f else ""))
    if f["gates"]:
        L += ["", "| Gate | Passed | Rate |", "|---|---|---|"]
        for s in f["gates"]:
            rate = "-" if s["rate"] is None else f"{s['rate']:.0%}"
            L.append(f"| {s['gate']} | {s['passed']} | {rate} |")
    if "launch_rate" in f:
        L.append(f"\nLaunched per applicant (last year): {f['launch_rate']:.1%}" + (f"; cost per launch {f['cost_per_launch']:,.0f}" if "cost_per_launch" in f else ""))
    L += ["", "| Code | Hit | Evidence |", "|---|---|---|"]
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
