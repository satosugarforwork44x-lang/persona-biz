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
import i18n
from i18n import L, T, V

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
        return {c: (None, L("programme not described (facts.program)", "制度が書かれていない（facts.program）")) for c in CODES}
    r: dict[str, tuple[bool | None, str]] = {}
    pe, de, me = pg.get("people") or {}, pg.get("decisions") or {}, pg.get("metrics") or {}
    fn, rc, pa = pg.get("funnel") or {}, pg.get("receiving") or {}, pg.get("participants") or {}
    fu, ip, tr = pg.get("funding") or {}, pg.get("ip") or {}, pg.get("transfer") or {}

    # B94 one person carries it
    roles = pe.get("key_roles") or []
    if not roles:
        r["B94"] = (None, L("key roles (sponsor, office lead, lead mentor) and their deputies not named", "主な役割（責任者・事務局・主任メンター）と代わりの人が書かれていない"))
    else:
        weak = [x.get("role", "?") for x in roles if not x.get("backup") or not x.get("documented")]
        r["B94"] = (bool(weak), L(f"no deputy or nothing written down: {', '.join(weak)}", f"代わりがいない、または文書がない：{V(', '.join(weak))}") if weak else L("every key role has a deputy and a written runbook", "主な役割すべてに代わりの人と運営手順書がある"))

    # B95 how a project is stopped
    if de.get("kill_reasons_given") is None and de.get("feedback_to_rejected") is None:
        r["B95"] = (None, L("whether stopped or rejected proposers hear the reasons is not stated", "中止・不採用の理由を本人に伝えるかが書かれていない"))
    else:
        miss = [k for k in ("kill_reasons_given", "feedback_to_rejected") if not de.get(k)]
        r["B95"] = (bool(miss), L("stopped or rejected without reasons: proposers who are not told why rarely try again", "中止・不採用の理由を伝えていない：理由を聞けなかった人は、ほとんど再挑戦しない")
                    if miss else L("reasons given at every stop and to every rejected proposer", "中止のたび、また不採用の人全員に理由を伝えている"))

    # B96 activity counted as success
    tracked = set(me.get("tracked") or [])
    if not tracked:
        r["B96"] = (None, L("what the programme reports as success is not stated", "何を成果として報告するかが書かれていない"))
    else:
        out = tracked & OUTCOME
        r["B96"] = (not out, L(f"only activity is reported ({', '.join(sorted(tracked))}): no gate passes, launches or re-applications", f"活動量だけを報告（{V(', '.join(sorted(tracked)))}）：審査の通過、事業化、再応募がない")
                    if not out else L(f"outcomes tracked: {', '.join(sorted(out))}", f"成果を測定：{V(', '.join(sorted(out)))}"))

    # B97 somewhere to land
    if _blank({k: rc.get(k) for k in ("budget_after_gate", "owner_after_gate")}):
        r["B97"] = (None, L("who funds and owns a project after the last gate is not stated", "最後の審査の後、誰が予算を出し、誰が担当するかが書かれていない"))
    else:
        miss = [k for k in ("budget_after_gate", "owner_after_gate") if not rc.get(k)]
        r["B97"] = (bool(miss), L(f"missing after the last gate: {miss} — winners with nowhere to land", f"最後の審査の後に足りないもの：{V(miss)} — 通過しても行き先がない") if miss
                    else L(f"budget and owner fixed after the last gate; landing: {', '.join(rc.get('landing_options') or ['-'])}", f"最後の審査の後の予算と担当が決まっている。行き先：{V(', '.join(rc.get('landing_options') or ['-']))}"))

    # B98 who pays for taking part
    if _blank(pa):
        r["B98"] = (None, L("working time for participants and the career effect of taking part not stated", "参加者の勤務時間の扱いと、人事への影響が書かれていない"))
    else:
        why = []
        if not pa.get("time_allocation"):
            why.append(L("taking part only on own time", "参加は勤務時間外だけ"))
        if pa.get("career_safe") is False:
            why.append(L("a stopped project counts against the proposer", "中止になると提案者の評価が下がる"))
        if pa.get("manager_veto"):
            why.append(L("the line manager can block taking part", "直属の上司が参加を止められる"))
        r["B98"] = (bool(why), "; ".join(why) + L(" — participants carry the cost, the company the gain", " — 負担は参加者、利益は会社") if why
                    else L(f"{pa['time_allocation']:.0%} of work time, no career penalty", f"勤務時間の {pa['time_allocation']:.0%}、人事で不利にならない") if isinstance(pa.get("time_allocation"), (int, float))
                    else L("work time and no career penalty", "勤務時間内で、人事で不利にならない"))

    # B99 consistent judgement
    keys = ("criteria_written", "decision_log", "judge_calibration")
    if all(de.get(k) is None for k in keys):
        r["B99"] = (None, L("written criteria, a decision log and judge calibration not stated", "基準の文書、判断の記録、審査員の目線合わせが書かれていない"))
    else:
        miss = [k for k in keys if not de.get(k)]
        r["B99"] = (bool(miss), L(f"missing: {miss} — decisions cannot be explained or repeated", f"不足：{V(miss)} — 判断を説明も再現もできない") if miss
                    else L("criteria written, decisions logged with reasons, judges calibrated", "基準は文書化、判断は理由つきで記録、審査員の目線も合わせている"))

    # B100 funding horizon
    yrs = fu.get("committed_years")
    if yrs is None:
        r["B100"] = (None, L("how many years of funding are committed is not stated", "何年分の予算を約束しているかが書かれていない"))
    else:
        r["B100"] = (yrs < HORIZON, L(f"{yrs} year(s) committed for a programme whose projects take several gates (< {HORIZON}, assumption)", f"約束は {V(yrs)} 年分で、案件は複数の審査を通る（{V(HORIZON)} 年未満、仮定）")
                     if yrs < HORIZON else L(f"{yrs} years committed", f"{V(yrs)} 年分を約束"))

    # B101 who owns the idea
    keys = ["ownership_rule", "inventor_reward"] + (["startup_terms"] if pg.get("open_innovation") else [])
    if all(ip.get(k) is None for k in keys):
        r["B101"] = (None, L("ownership of ideas and IP, inventor reward", "アイデアと知財の帰属、発明者への報奨") + (L(" and startup terms", "、新興企業との条件") if pg.get("open_innovation") else "") + L(" not stated", "が書かれていない"))
    else:
        miss = [k for k in keys if not ip.get(k)]
        r["B101"] = (bool(miss), L(f"missing: {miss}", f"不足：{V(miss)}") if miss else L("ownership, reward", "帰属、報奨") + (L(" and startup terms", "、新興企業との条件") if pg.get("open_innovation") else "") + L(" settled", "が決まっている"))

    # B102 does the pipeline renew
    f = funnel(fn)
    measured = fn.get("reapply_rate") is not None or fn.get("first_time_share") is not None
    why = []
    if "trend" in f and f["trend"] <= -DECLINE:
        why.append(L(f"applicants {f['applicants'][0]} → {f['applicants'][-1]} ({f['trend']:.0%})", f"応募者 {V(f['applicants'][0])} → {V(f['applicants'][-1])}（{f['trend']:.0%}）"))
    if not measured:
        why.append(L("re-application rate and first-time share not measured", "再応募の割合と初参加の割合を測っていない"))
    if not f["applicants"] and not measured:
        r["B102"] = (None, L("applicants per year, re-application rate and first-time share not given", "年ごとの応募者、再応募と初参加の割合が書かれていない"))
    else:
        r["B102"] = (bool(why), "; ".join(why) if why else L("pipeline renews: re-applications and first-time proposers measured, applicants stable", "応募が続いている：再応募と初参加を測り、応募者数も安定"))

    # B103 runs only with outside help
    ext = pe.get("external_share")
    if ext is None and _blank(tr):
        r["B103"] = (None, L("how much of the operation the outside partner runs, and the hand-over plan, not stated", "外部の委託先が運営のどこまでを担い、いつ引き継ぐかが書かれていない"))
    else:
        handed = tr.get("client_team_trained") and tr.get("runbook")
        heavy = ext is not None and ext >= EXTERNAL
        r["B103"] = (bool(heavy and not handed), (L(f"outside partner runs {ext:.0%}", f"外部の委託先が運営の {ext:.0%} を担当") if ext is not None else L("share run outside unknown", "外部が担う割合が不明"))
                     + (L("; client team not trained or no runbook — stops when the contract ends", "。社内チームの研修か手順書がない — 契約が終わると止まる") if not handed else L("; client team trained, runbook written", "。社内チームは研修済み、手順書もある")))
    return r


def to_md(case: dict) -> str:
    pg = (case.get("facts") or {}).get("program") or {}
    f = funnel(pg.get("funnel") or {})
    out = [L("# Programme review (B94–B103)", "# 新規事業創出の制度の審査（B94〜B103）"), ""]
    if f["applicants"]:
        out.append(L(f"Applicants per year: {' → '.join(map(str, f['applicants']))}", f"年ごとの応募者：{V(' → '.join(map(str, f['applicants'])))}") + (f" ({f['trend']:+.0%})" if "trend" in f else ""))
    if f["gates"]:
        out += ["", L("| Gate | Passed | Rate |", "| 審査 | 通過 | 割合 |"), "|---|---|---|"]
        for s in f["gates"]:
            rate = "-" if s["rate"] is None else f"{s['rate']:.0%}"
            out.append(f"| {s['gate']} | {s['passed']} | {rate} |")
    if "launch_rate" in f:
        out.append(L(f"\nLaunched per applicant (last year): {f['launch_rate']:.1%}", f"\n応募1件当たりの事業化（直近の年）：{f['launch_rate']:.1%}") + (L(f"; cost per launch {f['cost_per_launch']:,.0f}", f"。事業化1件の費用 {f['cost_per_launch']:,.0f}") if "cost_per_launch" in f else ""))
    out += ["", L("| Code | Hit | Evidence |", "| コード | 該当 | 根拠 |"), "|---|---|---|"]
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
