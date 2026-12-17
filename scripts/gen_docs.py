#!/usr/bin/env python3
"""Regenerate references/issues.md and references/roster.md from score_case.py and roster.json.

Usage: python3 scripts/gen_docs.py   (run from the repository root)
Keeps the documentation in step with the rules and the roster. Standard library only.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from score_case import AI_CODES, APPLIES, TITLES  # noqa: E402

RULE = {
    "B1": "`facts.customer_evidence` empty", "B2": "`facts.pricing.method` missing or `cost_plus`",
    "B3": "price, unit cost or volume missing, or without `*_source`", "B4": "`costing.allocation` = `volume_based` with more than one variant",
    "B5": "half or more of `sources` are of type `assumption`", "B6": "`team.evidence` empty",
    "B7": "any of market study, screening, preliminary market assessment not done", "B8": "`value_capture` empty, or patent position thin (B34) without `complementary_assets`; or the company failed and the business sold for a fraction of the capital raised (`status.transfer_price`, `capital_raised`)",
    "B9": "functional product with responsive chain, innovative with efficient chain, or either missing",
    "B10": "`ramp.priority` = `capacity` or no `ramp.yield_plan`", "B11": "a design mean is beyond its limit (`margin.py`)",
    "B12": "quoted price above target price", "B13": "any requirement below the required Cpk",
    "B14": "no `oem.quote.change_contingency`", "B15": "single source without mitigation", "B16": "promotion share ≥ 30 % (assumption)",
    "B17": "no synergies, or a synergy without source", "B18": "integration plan lacks key people, identity or customers",
    "B19": "a decision changes the spec and states no customer impact (euphemisms are listed)", "B20": "`review.dissent_recorded` false",
    "B21": "active projects above capacity", "B22": "a regulation without plan", "B23": "no experiment, or one without a pass line",
    "B24": "more than one variant and fixed cost per variant not covered",
    "B25": "vendor delivers a third-party model API and states no added value", "B26": "no `ai.tco`, or prices without source and date",
    "B27": "data leaves the company and region, retention, training use or subprocessors unanswered (\"unknown\" counts)",
    "B28": "no least privilege, no human approval for actions, or untrusted input without injection test",
    "B29": "owner, policy, logs, incident plan or approved tool list missing", "B30": "no exit plan or no data export",
    "B31": "no own-task evaluation, or fewer than 30 own cases (assumption)", "B32": "no plan for model version and price changes",
    "B33": "no statement of who keeps the know-how in house",
    "B34": "one patent family or fewer; international market without PCT or foreign filings; licence not exclusive or unknown; no freedom-to-operate check",
    "B35": "cash, burn, months to revenue or capex to scale missing, or cash below burn × months + capex",
    "B36": "no churn or repeat-order data, or CLV/CAC below 3 (assumption)",
    "B37": "no `technology.benchmarks` entry that is independent, `better`, and against a production alternative",
    "B38": "`key_parameter.need` missing; ours beyond need by more than 3x (assumption) with no customer paying; parameter cost not addressed",
    "B39": "fewer than 3 alternatives (assumption); a region in `regions_relevant` (default US, EU, CN, JP) not checked; no `other_process` or no `substitute` alternative",
    "B40": "a mechanism required by materials, loop and geometry (`reliability.md`) not tested or not passed; corrosion life (wall / rate) below 2x required life (assumption)",
    "B41": "cost per unit, throughput or yield missing; no alternative cost; cost above the cheapest alternative without `premium_justified`; MRL below 6 (assumption)",
    "B42": "no operating site; one site without second-site plan; a critical input from one source or one country without mitigation; inputs not listed",
    "B43": "fewer than 2 alternative markets or paths assessed (assumption)",
    "B45": "a `substitute` alternative in production, or one marked `bundled_free` (an incumbent gives it away), and no `position_vs_substitutes`",
    "B46": "`status` not checked; or payment default, restructuring, liquidation, business transferred, negative net assets, net loss above 10x revenue (assumption), capital reduction to cover a deficit. Failed (default, liquidation, sale, or restructuring with negative net assets) is a knock-out for the overall verdict",
    "B47": "reported operating profit missing; one-offs ≥ 50 % of it (assumption) or underlying profit ≤ 0",
    "B48": "savings trail the elapsed share of the plan by more than 10 points, or more than 30 % come from deferral (assumptions)",
    "B49": "cash plus committed lines below 1.5x (two years of burn + 24-month maturities) (assumption)",
    "B50": "volume guidance cut ≥ 3 %, average line-up age above 5 years, or a key market falling (assumptions)",
    "B51": "development paused or engineering cut without a restart plan",
    "B52": "models cut without a volume-transfer estimate (or below 50 %), no growth-segment coverage stated, or more powertrains per model without variant cost",
    "B53": "no deputy, or know-how not written down",
    "B54": "largest customer > 30 %, top three > 60 %, or investor revenue > 30 % (assumptions)",
    "B55": "no successor at owner age ≥ 60 (or age unknown); personal guarantee on loans",
    "B56": "less than 50 % of cost increases passed on (assumption)",
    "B57": "more than 30 % of staff aged 60+ without a transfer plan (assumption)",
    "B58": "one platform or channel above 50 % of sales (assumption)",
    "B59": "owner's profit per hour worked below target, or more than 60 hours a week (assumption)",
    "B60": "cash conversion cycle above 90 days or longer than the cash covers (assumption)",
    "B61": "no driver modelled; link on fewer than 3 years or r below 0.5; plan more than 10 % above projection without a reason; recurring revenue down more than 30 % or below fixed cost (assumptions)",
    "B62": "more providers than demand / minimum viable size",
    "B63": "public share > 50 % without a revision scenario, or a subsidy ending without replacement (assumption)",
    "B64": "incidents or sanctions; turnover > 25 %; no third-party evaluation, published accounts or complaints process (assumption)",
    "B65": "owner pay outside 0.5-2x market wage, > 80 % of pre-pay profit, family paid without a role, related party > 20 % above market (assumptions)",
    "B66": "Huff capture below break-even; parking, entry across traffic, no frontage and low visibility, far from transit",
    "B68": "planned yield above the 75th percentile of the history; worst year > 20 % below the mean without revenue or yield insurance; history missing (assumptions)",
    "B69": "planned price ≥ 95 % of the historic peak or above the 75th percentile; price variation > 15 % with < 30 % at agreed prices and no revenue insurance (assumptions)",
    "B70": "purchased inputs > 40 % of cost, not passed on or hedged; indoor: energy per unit above the field-grown price (assumptions)",
    "B71": "animal stock on one site, without biosecurity plan, or without mutual aid, insurance or a check of public compensation; outbreaks nearby",
    "B72": "lease ends before payback; company not eligible to own farmland; no water rights; fishing right or quota not stated; forest boundaries not fixed",
    "B73": "owner ≥ 65 without successor; > 30 % on foreign-worker schemes without a plan for the 2027 scheme change; > 50 % seasonal without a secured source (assumptions)",
    "B74": "price or variable cost per unit missing; margin per unit ≤ 0; volume below break-even (fixed cost / margin per unit)",
    "B75": "pattern not named or prerequisites unmet: monthly churn > 3 %, lifetime margin < 3x acquisition cost, payback > 18 months; device at a loss with < 80 % subscribing; take rate > 20 % on mostly repeat pairs; conversion < 2 %; compatible consumables; franchisee payback > 5 years; commitments > 2x customer contract length; > 20 % projects overrun; cost quartile 3-4 (assumptions)",
    "B76": "three or more years of history (two years count only for an operating loss on falling revenue): operating loss in 2 of the last 3 years, or revenue falling with a falling margin (declining); losses in all 3 or cash for under 1.5 years (distressed); and the plan does not say what changes the trend",
    "B78": "no kill criteria; funding not committed to a date; one sponsor without deputy; progress reported in vanity metrics (registrations, page views)",
    "B79": "cannibalisation share not estimated; > 30 % of the unit's revenue from the core without an agreement; the core's channel can veto (assumption)",
    "B80": "parent overhead > 15 % of the unit's cost; judged on the core's targets; > 3 approval layers; > 50 % staff on loan; no parent asset used (assumptions)",
    "B86": "public owner >= 20 %, a rescue or a guarantee; and >= 3 loss years or >= 2 rescues without a dated exit; decisions > 12 months; continuation justified by money spent or policy",
    "B81": "no channel to the target buyer and no plan; customer overlap < 30 %; brand does not fit; decision maker unreachable; missing capabilities",
    "B82": "a missing capability with no path (build, buy, partner, license in), or a path slower than the market window",
    "B83": "own model cycle > 1.5 x the market's; one product and no pipeline; no shared platform",
    "B84": "first-time buyers < 20 % of sales; buyers > 10 years older than the market; young-cohort awareness < 50 % of the brand's average",
    "B85": "rivals' median cycle faster, or rivals give more specification at the same or lower price",
    "B77": "an industry indicator outside its usual range in `examples/industries.json` (25 industries); regulatory minima (bank capital and liquidity, insurer solvency) are critical and knock out the overall verdict; missing indicators are questions",
    "B67": "part-time > 60 %; staffing below ratio; add-on not fully spent on staff; add-on to officers; > 50 % to managers; officer pay > 4x staff average; margin > 2x sector average unexplained (assumptions)",
    "B44": "a high-severity concern derived from `technology.tags` (catalogue `examples/tech_concerns/`) not in `technology.addressed`; or a deep-tech, hardware or software case with no tags",
    "B87": "`relocation.people.expected_acceptance` missing, or below 60 % (assumption) without `backfill_plan`",
    "B88": "a move starts fewer than 12 months (assumption) after `announced` and no `employment.individual_timing`",
    "B89": "any of `written_commitment`, `refusal_handling`, `support_package`, `individual_consultation` missing",
    "B90": "`annual_saving` given but `one_off_cost` or `attrition_loss` missing; attrition ≥ 50 % of the saving; payback > 5 years (assumptions)",
    "B91": "production moves without `customer_approval_plan` or `bridge_stock`; parallel run < 3 months; no `active_programs_plan`",
    "B92": "any of `key_people_identified`, `documented`, `transfer_before_move`, `retention_incentive` missing",
    "B93": "contract scope not checked, union not consulted, local stakeholders not told; JP: ≥ 30 expected leavers without `reemployment_plan`",
    "B94": "a key role in `program.people.key_roles` without `backup` or `documented`",
    "B95": "`kill_reasons_given` or `feedback_to_rejected` false",
    "B96": "`program.metrics.tracked` has no outcome (gate passes, launches, revenue, re-application rate, first-time share)",
    "B97": "`receiving.budget_after_gate` or `owner_after_gate` false",
    "B98": "no `time_allocation`, `career_safe` false, or `manager_veto` true",
    "B99": "any of `criteria_written`, `decision_log`, `judge_calibration` false",
    "B100": "`funding.committed_years` below 3 (assumption)",
    "B101": "`ownership_rule` or `inventor_reward` missing; `startup_terms` missing when `open_innovation`",
    "B102": "applicants down 30 % or more over the years given (assumption), or neither `reapply_rate` nor `first_time_share` measured",
    "B103": "`people.external_share` ≥ 70 % (assumption) without `transfer.client_team_trained` and `runbook`",
    "B104": "an initiative without `business_priority` or `unit`; units with different `clockspeed` and `rules_by_unit` false",
    "B105": "an initiative without `benefit_kpi`, `baseline` or `review_after_months`",
    "B106": "an `in_house` or `host` initiative without `run_owner`, `hosting` or `patching_owner`, or fewer than 2 `maintainers` (assumption)",
    "B107": "a `vendor` initiative with `customer_data` missing any of `customer_terms`, `subprocessors`, `breach_liability`, `audit_right`, `deletion_on_exit`",
    "B108": "`citizen_tools.count` > 0 without `registry`, `review_path` or `owner_on_leave`",
    "B109": "`divestiture` without `tsa_months`, `data_split_plan`, `licence_transfer` or `access_cutoff_date`; transitional services > 24 months (assumption)",
}
SRC = {
    "B1": "Kim & Mauborgne 2000; Lilien et al. 2002", "B2": "Kim & Mauborgne 2000", "B3": "Cooper & Kleinschmidt 1986",
    "B4": "Cooper & Kaplan 1988; Kaplan & Anderson 2004", "B5": "Marshall et al. 2015 (by analogy)", "B6": "MacMillan et al. 1985",
    "B7": "Cooper & Kleinschmidt 1986; Koen et al. 2001", "B8": "Teece 1986 †; Teece 2010; Gans & Stern 2003", "B9": "Fisher 1997",
    "B10": "Bohn & Terwiesch 1999", "B11": "Taguchi & Clausing 1990", "B12": "Cooper & Slagmulder 1997; Brandenburger & Stuart 1996",
    "B13": "AIAG/VDA practice (outside the list); Bohn & Terwiesch 1999", "B14": "Cooper 2017", "B15": "Riordan & Williamson 1985",
    "B16": "Yoo et al. 2000; Mela et al. 1997", "B17": "Brandenburger & Stuart 1996",
    "B18": "Milgrom & Roberts 1995; Balliet et al. 2014; Chattopadhyay et al. 2004", "B19": "Tenbrunsel & Messick 2004",
    "B20": "Jetten & Hornsey 2014; Turner et al. 1992", "B21": "Cooper & Edgett; Wheelwright & Clark 1992",
    "B22": "Ronnen 1991; Bocken et al. 2016", "B23": "Ries 2011; Blank 2013; Davenport & Ronanki 2018", "B24": "Spence 1976",
    "B25": "Brandenburger & Stuart 1996; Gans & Stern 2003", "B26": "Kaplan & Anderson 2004", "B27": "Source-code leak into a public chatbot, 2023 (news) †; MIC/METI AI Guidelines †",
    "B28": "OWASP Top 10 for LLM Applications †", "B29": "MIC/METI AI Guidelines †; NIST AI RMF †", "B30": "Teece 2010 (complementary assets)",
    "B31": "Dell'Acqua et al. 2023", "B32": "assumption (provider terms change)", "B33": "Pisano & Shih 2009; Prahalad & Hamel 1990",
    "B34": "Teece 1986 †; Gans & Stern 2003; Haeussler, Harhoff & Mueller 2014 †", "B35": "Auerswald & Branscomb 2003 †; Bohn & Terwiesch 1999",
    "B36": "Reichheld & Sasser 1990 † (disputed size); Kumar & Reinartz 2016; Grönroos 1994",
    "B37": "Bower & Christensen 1995 †; Kim & Mauborgne 2000", "B38": "Bower & Christensen 1995 †; Kandlikar 2005 †",
    "B39": "Porter 1979 †; Teece 1986 †",
    "B40": "ASHRAE TC 9.9 and OCP wetted-material guidance †; Lando et al. 1979 †; IPC-TM-650 2.6.25 †",
    "B41": "Bohn & Terwiesch 1999; Cooper & Kaplan 1988; DoD MRL Deskbook †", "B42": "Chopra & Sodhi 2004 †; Riordan & Williamson 1985",
    "B43": "Gruber, MacMillan & Thompson 2008 †; Ansoff 1957 †",
    "B45": "Porter 1979 † (substitutes); Bower & Christensen 1995 †",
    "B46": "Beaver 1966 †; Altman 1968 †; TSR / Teikoku Databank reports and official gazette notices (practice)",
    "B47": "Kotter 1995 †; Hambrick & D'Aveni 1988 †", "B48": "Slatter & Lovett 1999 †", "B49": "Altman 1968 †; rating-agency practice",
    "B50": "Slatter & Lovett 1999 †; Clark & Fujimoto 1991 †", "B51": "Hambrick & D'Aveni 1988 †; Clark & Fujimoto 1991 †",
    "B52": "Cooper & Kaplan 1988 (complexity cost); Fisher 1997",
    "B53": "assumption (small-business practice)", "B54": "assumption (credit practice)", "B55": "Teikoku Databank 2025 successor survey; SME Agency 2025",
    "B56": "Act on Fair Subcontracting (2026); JFTC labour-cost guideline", "B57": "assumption", "B58": "assumption (platform practice)",
    "B59": "assumption", "B60": "assumption (working-capital practice)",
    "B61": "MHLW vital statistics; IPSS regional projections; MHLW public-health administration report (grave relocations)", "B62": "MEXT School Basic Survey; Agency for Cultural Affairs (inactive religious corporations)",
    "B63": "MHLW care fee revisions (2024, 2026 interim, FY2027); TSR care-business bankruptcies 2025", "B64": "assumption (inspection and referral practice)",
    "B65": "Corporation Tax Act art. 34 and Order art. 70 (duties, profit, staff pay, comparable firms)", "B66": "Huff 1964 †; Applebaum 1966 †",
    "B67": "MHLW wage add-on rules (2024 unification; flexible allocation, no markedly skewed allocation); childcare add-on: no officer pay; municipal audit guidance",
    "B68": "MAFF crop statistics (yield by prefecture); revenue insurance (since 2019) and agricultural mutual aid", "B69": "MAFF price statistics; wholesale market data",
    "B70": "MAFF agricultural price index (inputs); feed price stabilisation scheme", "B71": "Act on Domestic Animal Infectious Diseases Control (culling, compensation); MAFF outbreak records",
    "B72": "Agricultural Land Act (eligible farmland-owning corporations); Fishery Act (2018 reform: quotas); Forest Act", "B73": "MAFF agricultural structure statistics (farmer age); Act of 2024 on the employment-for-skill-development system (in force April 2027)",
    "B74": "Johnson, Christensen & Kagermann 2008 (profit formula); Osterwalder & Pigneur 2010", "B75": "Gassmann, Frankenberger & Csik 2014 (patterns); practitioner SaaS benchmarks (assumption)",
    "B76": "Slatter 1984; Robbins & Pearce 1992 (retrenchment); Altman 1968 (distress)",
    "B78": "Cooper 1990 (stage-gate); McGrath & MacMillan 1995 (discovery-driven planning)", "B79": "Christensen 1997; O'Reilly & Tushman 2004",
    "B80": "Govindarajan & Trimble 2010 (The Other Side of Innovation); Burgelman 1983",
    "B86": "Kornai 1986 (soft budget constraint); Staw 1976 and Arkes & Blumer 1985 (escalation, sunk cost); Shleifer & Vishny 1994",
    "B81": "Teece 1986 (complementary assets); Capron & Mitchell 2012 (Build, Borrow, or Buy)",
    "B82": "Capron & Mitchell 2012; Chesbrough 2006 (Open Business Models)",
    "B83": "Fine 1998 (Clockspeed); Wheelwright & Clark 1992 (product platforms)",
    "B84": "Sharp 2010 (How Brands Grow); Romaniuk & Sharp 2016; Keller 1993",
    "B85": "Christensen 1997 (The Innovator's Dilemma); Fine 1998",
    "B77": "per indicator in `industries.json` (Basel III, Solvency II, Japanese supervisory lines, practitioner rules)",
    "B44": "catalogue sources per concern (`tech_panel.md`); engineering practice, partly assumption",
    "B87": "Brett, Stroh & Reilly 1993 (willingness to relocate); thresholds are assumptions",
    "B88": "assumption; Supreme Court of Japan 1986 (transfer orders weigh the hardship to the employee)",
    "B89": "Japan: Labour Standards Act ordinance art. 5 (place-of-work scope, since April 2024); Supreme Court of Japan 1986",
    "B90": "Tenbrunsel & Messick 2004 (ethical fading); Argote & Ingram 2000",
    "B91": "AIAG PPAP 4th ed.; VDA Volume 2 (PPF); IATF 16949 change control",
    "B92": "Nonaka & Takeuchi 1995; Argote & Ingram 2000; Bohn & Terwiesch 1999",
    "B93": "Japan: Act on Comprehensive Promotion of Labour Policies art. 24 (re-employment assistance plan); US: WARN Act †; EU: Directive 98/59/EC †",
    "B94": "Kerr & Bruun 1983 (free riding, sucker effect); Hansen & Birkinshaw 2007",
    "B95": "Kim & Mauborgne 1997 (fair process); Brockner et al. 1994 (procedural justice and negative outcomes)",
    "B96": "Kerr 1975 (rewarding A while hoping for B); Cooper 1990",
    "B97": "Hansen & Birkinshaw 2007 (innovation value chain: conversion); Govindarajan & Trimble 2010",
    "B98": "Burgelman 1983; Edmondson 1999 (psychological safety); Kerr 1975",
    "B99": "Cooper 1990 (stage-gate criteria); Kim & Mauborgne 1997",
    "B100": "McGrath & MacMillan 1995; Cooper 1990; threshold is an assumption",
    "B101": "Japan Patent Act art. 35 (employee inventions) †; Kohler 2016; Weiblen & Chesbrough 2015",
    "B102": "Kim & Mauborgne 1997; Brockner et al. 1994; threshold is an assumption",
    "B103": "Kohler 2016; Nonaka & Takeuchi 1995; threshold is an assumption",
    "B104": "Weill & Ross 2004 (IT governance); Fine 1998 (clockspeed)",
    "B105": "Weill & Ross 2004; Kaplan & Anderson 2004",
    "B106": "Pisano & Shih 2009; threshold is an assumption",
    "B107": "Japan Act on the Protection of Personal Information art. 25 (supervision of contractors) †; TISAX †; OWASP LLM Top 10 †",
    "B108": "MIC/METI AI Guidelines for Business †; Weill & Ross 2004",
    "B109": "Ross, Weill & Robertson 2006; threshold is an assumption",
}


def industry_md() -> str:
    """references/industry.md from examples/industries.json, so the table never drifts from the catalogue."""
    cat = json.loads((ROOT / "examples" / "industries.json").read_text(encoding="utf-8"))["industries"]
    L = ["# Industry fundamentals (B77)", "",
         "Every industry lives by a handful of numbers. A bank by capital, liquidity and how much of its deposits can leave in a day; a contractor by overruns, receivables and fixed-price exposure; an airline by load factor and cost per seat; a hospital by occupancy and the rent left after sale-leasebacks; a drug maker by the patent cliff. Set `facts.industry.type` and the values in `facts.industry.kpis` (fractions: 0.08 = 8 %). `scripts/industry.py` compares them with the usual range in `examples/industries.json`; missing ones become questions. Ranges marked assumption are practitioner rules of thumb: check them against the industry's own statistics. **Critical** indicators are regulatory minima: a breach knocks out the overall verdict, because the supervisor can restrict or close the business whatever else looks fine.", "",
         "Naming the industry also seats group U (sector analyst, supervisor, credit analyst) and suggests the business model pattern to check (`business_model.md`). This file is generated by `scripts/gen_docs.py`.", "",
         "| Industry (`type`) | Pattern | Indicators (usual range) | Typical traps | Why |", "|---|---|---|---|---|"]
    for k, v in cat.items():
        ks = []
        for n, d in v["kpis"].items():
            rng = (f"≥ {d['min']}" if "min" in d else "") + (" " if "min" in d and "max" in d else "") + (f"≤ {d['max']}" if "max" in d else "")
            ks.append(f"{d['label']} `{n}` {rng}" + (" **critical**" if d.get("critical") else ""))
        L.append(f"| {v['label']} (`{k}`) | {v['pattern']} | " + "; ".join(ks) + f" | {', '.join(v['traps'])} | {v['notes']} |")
    return "\n".join(L) + "\n"


def main() -> None:
    (ROOT / "references" / "industry.md").write_text(industry_md(), encoding="utf-8")
    roster = json.loads((ROOT / "examples" / "roster.json").read_text(encoding="utf-8"))
    owners = {c: [p["id"] for p in roster["personas"] if c in p["likely_issues"]] for c in TITLES}
    L = ["# Issue codes", "",
         "`scripts/score_case.py` checks each rule against the case facts. **Missing information counts as a hit** for gate questions: a case that cannot answer them is not ready. Score = sum of the weights of the archetypes in the scene whose `likely_issues` include the code; guard personas count as risk. AI issues (B25–B33) apply in scene `system` and in any case with an `ai` block. † outside the reading list. Generated by `scripts/gen_docs.py`.", "",
         "| Code | Issue | Scenes | Rule (hit when) | Source | Owners in the roster |", "|---|---|---|---|---|---|"]
    for c, t in TITLES.items():
        sc = ", ".join(APPLIES[c]) + (" + any case with `ai`" if c in AI_CODES else "")
        L.append(f"| {c} | {t} | {sc} | {RULE[c]} | {SRC[c]} | {', '.join(owners[c])} |")
    L += ["", "Every applicable issue has at least one owner in every scene; `examples/selftest.sh` checks this. If a report shows **Roster gap**, add an archetype before trusting the ranking.", "",
          "Always report what passed, so the next round can show what improved."]
    (ROOT / "references" / "issues.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    n = len(roster["personas"])
    L = [f"# Roster: {n} business archetypes", "",
         "Starting point, not an answer: replace criteria and weights with your own sources. Weight: 3 decides or is the main user, 2 checks or influences, 1 peripheral. Stance: `decider`, `target` (the case is for them), `reviewer`, `persuade` (resists or criticises and must be answered), `guard` (misuses the process; counts as risk), `proposer` (proposes alternatives when the case is weak; verdict: propose alternatives). Group H comes from social-dilemma research and group J's guard personas describe misuse; never map them to real people. Group J joins only in scene `system` or when a case has an `ai` block. Machine-readable: `examples/roster.json`. Generated by `scripts/gen_docs.py`.", ""]
    for g, name in roster["groups"].items():
        L += [f"## {g} {name}", "", "| ID | 日本語 | English | Deutsch | W | Scenes | Stance | Checks | Issues |", "|---|---|---|---|---|---|---|---|---|"]
        for p in roster["personas"]:
            if p["group"] == g:
                t = p["title"]
                L.append(f"| {p['id']} | {t['ja']} | {t['en']} | {t['de']} | {p['weight']} | {', '.join(p['scenes'])} | {p['stance']} | {p['criteria']} | {', '.join(p['likely_issues'])} |")
        L.append("")
    (ROOT / "references" / "roster.md").write_text("\n".join(L), encoding="utf-8")
    print(f"issues.md: {len(TITLES)} codes; roster.md: {n} archetypes")


if __name__ == "__main__":
    main()
