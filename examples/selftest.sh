#!/usr/bin/env bash
# Self-test: margin check, persona review of all example cases, and roster coverage of every issue in every scene.
set -euo pipefail
cd "$(dirname "$0")"
OUT=${OUT:-/tmp/pbz-selftest}; mkdir -p "$OUT"; export OUT
python3 ../scripts/margin.py case.oem_rfq.example.json -o "$OUT/MARGIN.md"
python3 ../scripts/ai_tco.py case.system.example.json -o "$OUT/TCO.md"
for c in oem_rfq startup ma system turnaround small_business relocation program it_strategy; do
  python3 ../scripts/score_case.py "case.$c.example.json" -o "$OUT/REVIEW.$c.md" --json "$OUT/review.$c.json"
done
python3 - <<'EOF'
import json, sys
sys.path.insert(0, "../scripts")
from score_case import APPLIES, SCENES
roster = json.load(open("roster.json"))["personas"]
from score_case import AI_CODES
def owned(s, c, ai):
    return any(c in p["likely_issues"] and (s in p["scenes"] or (ai and p.get("ai_only"))) for p in roster)
gaps = {s: [c for c, sc in APPLIES.items() if s in sc and not owned(s, c, False)] for s in SCENES}
for s in SCENES:  # AI issues must have an owner in every scene once a case has an ai block
    gaps[s] += [c for c in AI_CODES if not owned(s, c, True)]
bad = {s: g for s, g in gaps.items() if g}
if bad:
    sys.exit(f"roster gap: {bad}")
m = json.load(open("/tmp/pbz-selftest/review.oem_rfq.json"))["margin"]
assert abs(m["requirements"][0]["cpk"] - 0.333) < 1e-3, "Cpk of Q1"
assert 1.5 < m["sweet_cpk"] < 1.67, "sweet spot between 1.5 and 1.67"
# the four endings of the cost-spec squeeze (references/oem.md) must each fire their issue
sys.path.insert(0, "../scripts")
from score_case import score, to_md
import copy
base = json.load(open("case.oem_rfq.example.json"))
def codes(c): return {i["code"] for i in score(c, {"personas": roster})["issues"]}
red = copy.deepcopy(base); red["oem"]["quote"]["our_price"] = 12.4          # quote above target
assert "B12" in codes(red), "red flag"
miss = copy.deepcopy(base); miss["oem"]["requirements"][0]["mean"] = 44.8   # mean below the limit
assert "B11" in codes(miss), "performance not met"
assert "B13" in codes(base), "award without clearance"
fix = copy.deepcopy(base); fix["oem"]["quote"]["change_contingency"] = 0.15
assert "B14" not in codes(fix), "contingency priced"
# AI: model fees are a minority of monthly cost; maintenance hours can flip build vs buy
sys.path.insert(0, "../scripts")
from ai_tco import analyse as tco
t = tco(json.load(open("case.system.example.json")))
assert all(r["month"]["model"] / r["month"]["total"] < 0.5 for r in t["rows"] if r["month"]["total"]), "model fees minority"
flip = {g["cheapest"] for g in t["grid"] if g["usage_x"] == 1.0}
assert {"inhouse_api", "vendor_wrapper"} <= flip, "maintenance hours flip the decision"
# AI inside an OEM case brings the customer's information security audit (R059)
ai_oem = copy.deepcopy(base); ai_oem["ai"] = {"data_flow": {"leaves_company": True}, "governance": {}}
r = score(ai_oem, {"personas": roster})
assert any(v["id"] == "R059" for v in r["verdicts"]) and "B27" in {i["code"] for i in r["issues"]}, "AI in OEM case"
print("ai checks ok: model fees minority, maintenance hours flip build/buy, AI in OEM brings R059 and B27")
# outside-in: absent facts become questions, never issues; verdicts become "ask first"
oi = json.load(open("case.startup.example.json")); oi["perspective"] = "outside_in"
for k in ("unit_economics", "front_end", "experiments", "regulations"):
    oi["facts"].pop(k, None)
r = score(oi, {"personas": roster})
uc = {u["code"] for u in r["unknown"]}
assert {"B3", "B7", "B23", "B22"} <= uc and not (uc & {i["code"] for i in r["issues"]}), "outside-in unknowns"
assert any(v["verdict"] == "ask first" for v in r["verdicts"]), "ask first"
hy = copy.deepcopy(oi); hy["also_scenes"] = ["oem"]
r = score(hy, {"personas": roster})
assert any(v["id"] == "R014" for v in r["verdicts"]) and "B13" in {u["code"] for u in r["unknown"]}, "startup + oem"
print("outside-in ok: questions not issues, ask first, startup+oem brings customer quality (R014)")
# B35 valley of death, B36 retention, signals attached to questions
v = copy.deepcopy(json.load(open("case.startup.example.json")))
v["facts"]["funding"] = {"cash": 300, "monthly_burn": 20, "months_to_revenue": 18, "capex_to_scale": 200}
v["facts"]["retention"] = {"churn_monthly": 0.08, "clv": 120, "cac": 60}
codes = {i["code"] for i in score(v, {"personas": roster})["issues"]}
assert "B35" in codes and "B36" in codes, "gap 300 < 20*18+200 and CLV/CAC 2 < 3"
v["facts"]["funding"]["cash"] = 900; v["facts"]["retention"]["clv"] = 400
codes = {i["code"] for i in score(v, {"personas": roster})["issues"]}
assert "B35" not in codes and "B36" not in codes, "funded and retained"
oi2 = copy.deepcopy(oi); oi2["facts"]["signals"] = [{"kind": "hiring", "observation": "mass-production lead", "reading": "scale-up not staffed", "implies": ["B35"], "source": "X"}]
md = to_md(score(oi2, {"personas": roster}), oi2, "en")
assert "scale-up not staffed" in md and "## Signals" in md, "signals in report"
# evaluation: proxies cannot clear a question; direct evidence can
from score_case import infer
prox = [{"kind": "hiring", "lean": "ok", "strength": 3, "implies": ["B35"], "source": "a"}]
assert infer("B35", prox)["status"] == "open", "proxy cannot clear B35"
direct = prox + [{"kind": "funding", "lean": "ok", "strength": 1, "implies": ["B35"], "source": "b"}]
assert infer("B35", direct)["status"] == "likely fine", "funding evidence clears B35"
risky = [{"kind": "hiring", "lean": "risk", "strength": 2, "implies": ["B10"], "source": "a"}]
assert infer("B10", risky)["status"] == "likely issue", "proxies may raise concern"
assert score(oi2, {"personas": roster})["evaluation"]["dimensions"], "evaluation present"
print("B35/B36 and signals ok; evaluation: proxies raise concern, only direct evidence clears")
# technology: overshoot, independent benchmark, landscape, burden of proof, B8 needs complementary assets
t = copy.deepcopy(json.load(open("case.startup.example.json")))
alts = [{"name": "LPBF copper", "kind": "other_process", "maturity": "production", "region": "CN"},
        {"name": "skived fins", "kind": "same_function", "maturity": "production", "region": "US"},
        {"name": "immersion", "kind": "substitute", "maturity": "production", "region": "EU"}]
t["facts"]["technology"] = {"key_parameter": {"name": "feature", "ours": 10, "need": 100, "unit": "um", "smaller_is_better": True},
                            "alternatives": alts, "regions_checked": ["US", "EU", "CN", "JP"], "position_vs_substitutes": "works inside immersion tanks too",
                            "benchmarks": [{"against": "LPBF copper", "independent": False, "result": "better"}]}
codes = {i["code"] for i in score(t, {"personas": roster})["issues"]}
assert {"B37", "B38"} <= codes and "B39" not in codes, "10 um vs need 100 is overshoot; own benchmark does not count"
t["facts"]["technology"]["key_parameter"]["customer_pays_for_it"] = True
t["facts"]["technology"]["benchmarks"][0]["independent"] = True
codes = {i["code"] for i in score(t, {"personas": roster})["issues"]}
assert not {"B37", "B38"} & codes, "independent win and a paying customer clear B37/B38"
t["facts"]["technology"]["regions_checked"] = ["US", "JP"]
assert "B39" in {i["code"] for i in score(t, {"personas": roster})["issues"]}, "landscape without CN/EU is incomplete"
t["facts"]["value_capture"] = ["licence"]; t["facts"]["ip"] = {"families": 1}; t["facts"].pop("complementary_assets", None)
assert "B8" in {i["code"] for i in score(t, {"personas": roster})["issues"]}, "licence + thin patents without complementary assets"
b = copy.deepcopy(oi); b["facts"]["venture_type"] = "deep_tech"
b["facts"]["technology"] = {"alternatives": alts, "regions_checked": ["US", "EU", "CN", "JP"]}
dims = {d["dimension"]: d for d in score(b, {"personas": roster})["evaluation"]["dimensions"]}
td = dims["Technology and differentiation"]
assert td["rating"] in ("weak", "critical") and td["codes"]["B37"] == "open (burden)", f"deep tech cannot hide behind unknown: {td}"
print("technology ok: overshoot, independent benchmark, landscape incl. CN, burden of proof, B8 needs complementary assets")
# feasibility, cost, supply, alternatives
fz = copy.deepcopy(json.load(open("case.startup.example.json")))
fz["facts"]["technology"] = {"key_parameter": {"name": "feature", "ours": 10, "need": 100, "unit": "um", "smaller_is_better": True}}
fz["facts"]["reliability"] = {"materials": ["copper"], "loop_materials": ["aluminium", "stainless"], "mates_with": ["silicon"], "wetted": True,
                              "additive": True, "wall_um": 50, "corrosion_um_per_year": 10, "life_years": 5,
                              "mechanisms": [{"name": "erosion_corrosion", "result": "pass"}]}
from score_case import required_mechanisms
req = required_mechanisms(fz["facts"]["reliability"], fz["facts"]["technology"]["key_parameter"])
assert {"galvanic", "thermal_fatigue", "clogging_fouling", "porosity_residue"} <= set(req), req
fz["facts"]["manufacturing"] = {"cost_per_unit": 400, "throughput_per_month": 500, "yield": 0.7, "alternative_costs": {"skived": 120}}
fz["facts"]["supply"] = {"sites": [{"location": "X", "status": "operating"}], "critical_inputs": [{"name": "gel", "sources": 1, "countries": ["JP"]}]}
fz["facts"]["options"] = [{"market": "A", "need": 200}, {"market": "B", "need": 20, "competition": "low"}]
r = score(fz, {"personas": roster})
iss = {i["code"]: i["evidence"] for i in r["issues"]}
assert "B40" in iss and "corrosion life ≈ 5.0 y" in iss["B40"], iss.get("B40")
assert "B41" in iss and "B42" in iss and "B43" not in iss, "cost above alternative, one site, two options assessed"
assert [o["fit"] for o in r["options"]] == ["needed", "overshoot"], "the market that needs 20 um comes first"
assert any(v["id"] == "R076" and v["verdict"] == "propose alternatives" for v in r["verdicts"]), "proposer speaks up"
fz["facts"]["options"] = []
assert "B43" in {i["code"] for i in score(fz, {"personas": roster})["issues"]}, "no alternatives assessed"
print("feasibility ok: mechanisms from materials, corrosion life, cost vs alternative, one site, options ranked, proposer")
# technical panel: concerns derived from materials, processes, domains
from tech_panel import derive
hw = {"facts": {"technology": {"tags": ["copper", "sinter_debind", "vat_photopolymerization", "liquid_cooling"]}}}
d = derive(hw); ids = {c["id"] for c in d["concerns"]}; disc = {p["discipline"] for p in d["panel"]}
assert {"CU-H2", "CU-GALV", "CU-SOFT", "SI-SHRINK", "VP-FIELD", "LC-FILTER"} <= ids, ids
assert "CU-ECM" not in ids and "AL-HOT" not in ids, "no bias, no 7xxx: not raised"
assert {"metallurgy", "corrosion", "optics", "thermal_fluid", "process", "system_integration"} <= disc, disc
sw = derive({"facts": {"technology": {"tags": ["saas"]}}}); sd = {p["discipline"] for p in sw["panel"]}
assert {"frontend", "backend", "fullstack", "sre_ops", "security", "dba", "qa", "maintainer", "finops"} <= sd, sd
tc = copy.deepcopy(json.load(open("case.startup.example.json"))); tc["facts"]["technology"] = {"tags": ["copper", "power_electronics"]}
r = score(tc, {"personas": roster}); iss = {i["code"]: i["evidence"] for i in r["issues"]}
assert "B44" in iss and "CU-ECM" in iss["B44"], "power electronics implies bias: migration raised"
assert any(v["id"].startswith("T") for v in r["verdicts"]), "panel joins the review"
tc["facts"]["technology"]["addressed"] = [c["id"] for c in derive(tc)["concerns"]]
assert "B44" not in {i["code"] for i in score(tc, {"personas": roster})["issues"]}, "addressed concerns clear B44"
print("technical panel ok: Cu + sintering raises hydrogen embrittlement, SaaS convenes front/back/full-stack/SRE/security/DBA/QA/maintainer/FinOps")
# events are facts; free bundles and substitutes; relevant regions
ev = [{"kind": "funding", "lean": "risk", "strength": 1, "implies": ["B35"], "source": "n", "confirmed": True},
      {"kind": "funding", "lean": "ok", "strength": 3, "implies": ["B35"], "source": "m"}]
assert infer("B35", ev)["status"] == "issue (event)", "a restructuring that happened is an issue"
bz = copy.deepcopy(json.load(open("case.startup.example.json")))
bz["facts"]["technology"] = {"alternatives": [{"name": "IdP bundle", "kind": "substitute", "maturity": "production", "bundled_free": True},
                                              {"name": "x", "kind": "other_process"}, {"name": "y", "kind": "same_process"}],
                             "regions_checked": ["JP"], "regions_relevant": ["JP"]}
iss = {i["code"]: i["evidence"] for i in score(bz, {"personas": roster})["issues"]}
assert "B45" in iss and "B39" not in iss, iss.get("B39")
bz["facts"]["technology"]["position_vs_substitutes"] = "integrates as a policy engine behind the IdP"
assert "B45" not in {i["code"] for i in score(bz, {"personas": roster})["issues"]}, "position stated"
print("events, bundles and regions ok: confirmed event is an issue, free bundle needs a position, regions_relevant narrows B39")
# going concern is a knock-out, never averaged away
gc = copy.deepcopy(json.load(open("case.startup.example.json")))
gc["facts"]["status"] = {"checked": True, "sources": ["credit report"], "net_assets": -28100, "revenue": 177, "net_loss": 43831,
                         "default": "loan due 2025-12-28 not repaid", "restructuring": "out-of-court", "business_transferred_to": "NewCo"}
r = score(gc, {"personas": roster})
assert r["evaluation"]["overall"]["verdict"] == "failed (going concern)", r["evaluation"]["overall"]
gc2 = copy.deepcopy(gc); gc2["facts"]["status"].update({"transfer_price": 50, "capital_raised": 1000})
assert "owners did not capture" in {i["code"]: i["evidence"] for i in score(gc2, {"personas": roster})["issues"]}["B8"], "sale at 5 % of capital"
assert "NewCo" in r["evaluation"]["overall"]["text"] and any(v["verdict"] == "kill" for v in r["verdicts"]), "deciders kill; successor named"
gc["facts"]["status"] = {"checked": True, "sources": ["filed accounts"], "net_assets": 500, "revenue": 1000, "net_loss": 200}
assert "B46" not in {i["code"] for i in score(gc, {"personas": roster})["issues"]}, "healthy enough"
gc["facts"].pop("status")
assert "B46" in {i["code"] for i in score(gc, {"personas": roster})["issues"]}, "not checked counts"
print("going concern ok: failed company is a knock-out, successor named, unchecked status counts as a hit")
# catalogue rules: sources, disciplines, check dates; regulation by market; untagged warnings
from tech_panel import load
cat = load(); disc = {p["discipline"] for p in cat["panel"]}; ids = [c["id"] for c in cat["concerns"]]
assert len(ids) == len(set(ids)), "duplicate concern ids"
for c in cat["concerns"]:
    assert c["source"] and c["severity"] in ("high", "medium", "low") and c["discipline"] in disc and c["check"], c["id"]
    assert not c.get("volatile") or c.get("as_of"), f"{c['id']}: rules change, give as_of"
au = derive({"facts": {"markets": ["EU", "US", "JP"], "technology": {"tags": ["automotive", "coating", "fluorochemistry"]}}})
rid = {c["id"] for c in au["concerns"]}
assert {"REG-ELV", "REG-IMDS", "REG-REACH", "REG-TSCA-PFAS", "REG-JP", "COAT-CR6", "REG-POPS-PFAS-EU"} <= rid, rid
assert "REG-CN" not in rid and any(p["discipline"] == "chem_regulatory" for p in au["panel"]), "no CN market, no CN rules"
mt = derive({"name": "NdFeB magnet rotor for EV, exported to Europe", "facts": {"technology": {"tags": ["automotive"]}}})["missing_tags"]
assert {"magnet_ndfeb", "market_eu"} <= set(mt), mt
assert "metals_3tg" not in derive({"name": "testing a continuous process", "facts": {}})["missing_tags"], "tin is not testing"
print(f"catalogue ok: {len(ids)} concerns with sources; markets raise their regulations with check dates; untagged terms are flagged")
# turnaround: one-offs, cost pace and deferral, liquidity cover, volume and line-up, paused development
tc = json.load(open("case.turnaround.example.json"))
r = score(tc, {"personas": roster}); iss = {i["code"]: i["evidence"] for i in r["issues"]}
assert "underlying -300" in iss["B47"], iss["B47"]
assert "60% of savings at 75%" in iss["B48"] and "40% of savings from deferring" in iss["B48"], iss["B48"]
assert "B49" not in iss, "40,000 covers 14,000 2.9x"
assert "guidance cut 4.8%" in iss["B50"] and "no restart plan" in iss["B51"]
assert "speculative-grade rating BB" in iss["B46"], iss["B46"]
assert r["evaluation"]["overall"]["verdict"] != "failed (going concern)", "in doubt, not failed"
bbb = copy.deepcopy(tc); bbb["facts"]["status"]["rating"] = "BBB-"
assert "speculative" not in {i["code"]: i["evidence"] for i in score(bbb, {"personas": roster})["issues"]}.get("B46", ""), "BBB- is investment grade"
pf = copy.deepcopy(tc); pf["perspective"] = "inside"; pf["facts"]["turnaround"]["portfolio"].update({"powertrains_per_model_up": True})
ev52 = {i["code"]: i["evidence"] for i in score(pf, {"personas": roster})["issues"]}["B52"]
assert "11 models cut" in ev52 and "variant cost not shown" in ev52, ev52
assert any(u["code"] == "B52" for u in score(tc, {"personas": roster})["unknown"]), "outside-in: transfer estimate is a question"
print("turnaround ok: one-offs, cost pace and deferral, liquidity cover, volume cut, paused development, rating grade")
# small business and sole proprietors
sb = json.load(open("case.small_business.example.json"))
r = score(sb, {"personas": roster}); iss = {i["code"]: i["evidence"] for i in r["issues"]}
assert {"B53", "B56", "B58", "B59", "B60"} <= set(iss) and not {"B54", "B55", "B57"} & set(iss), sorted(iss)
assert "owner earns 931 per hour" in iss["B59"] and "89 days" not in iss["B60"] and "cash conversion cycle 89" not in iss["B60"]
assert "longer than the 60 days" in iss["B60"], iss["B60"]
ids = {c["id"] for c in r["tech_panel"]["concerns"]}
assert {"JP-INVOICE", "JP-EC-LAW"} <= ids, ids
sme = copy.deepcopy(sb); sme["facts"]["small"]["succession"] = {"owner_age": 68, "successor": None, "personal_guarantee": True}
sme["facts"]["customers"] = {"top1_share": 0.45, "top3_share": 0.7}
iss = {i["code"]: i["evidence"] for i in score(sme, {"personas": roster})["issues"]}
assert "owner age 68" in iss["B55"] and "personal guarantee" in iss["B55"] and "largest customer 45%" in iss["B54"]
nn = copy.deepcopy(sb); nn["facts"]["customers"] = {"top1_share": None, "top3_share": None, "note": "1,500 customers"}
assert "customer shares not given (1,500 customers)" in {i["code"]: i["evidence"] for i in score(nn, {"personas": roster})["issues"]}["B54"], "null shares do not crash"
assert not {"B20", "B57"} & {i["code"] for i in score(sb, {"personas": roster})["issues"]}, "no team checks for a sole proprietor"
print("small business ok: key person, concentration, succession and guarantees, pass-through, platform, owner's hourly pay, cash cycle; JP invoice and EC rules")
# demand from its drivers: births -> enrolment (regulated price), shrinking member base, local consolidation
import demand_model
kg = json.load(open("case.demand_kodomoen.example.json"))
a = demand_model.analyse(kg); j = demand_model.judge(kg)
assert a["driver"]["fit"]["r"] > 0.95 and abs(a["driver"]["fit"]["ratio"] - 2.83) < 0.05, a["driver"]["fit"]
assert j["B61"][0] and "+37%" in j["B61"][1] and "regulated" in j["B61"][1], j["B61"]
assert j["B62"][0] and "3 exit or merge" in j["B62"][1] and "2 × ~140 and 3 × ~35" in j["B62"][1], j["B62"]
kg2 = copy.deepcopy(kg); kg2["facts"]["demand"]["plan_reason"] = "absorbs a closing neighbour's catchment"
assert "B61" not in {i["code"] for i in score(kg2, {"personas": roster})["issues"]}, "a stated reason clears the plan gap"
tp = json.load(open("case.demand_temple.example.json")); jt = demand_model.judge(tp)
assert jt["B61"][0] and "below fixed cost" in jt["B61"][1] and "falls 34%" in jt["B61"][1] and "near-closure tier" in jt["B61"][1], jt["B61"]
nd = copy.deepcopy(kg); nd["perspective"] = "outside_in"; nd["facts"].pop("demand")
assert any(u["code"] == "B61" for u in score(nd, {"personas": roster})["unknown"]), "no model outside-in: a question, not a penalty"
print("demand ok: births drive enrolment (r>0.95), plan gap, regulated price, 3 exits and 2 large + 3 small, member base below fixed cost")
# public funding, governance, owner and family pay, location (Huff) and access
import local_business
dsc = json.load(open("case.local_dayservice.example.json"))
j = local_business.judge(dsc)
assert j["B63"][0] and "90% of revenue" in j["B63"][1] and "FY2027" in j["B63"][1], j["B63"]
assert j["B64"][0] and "turnover 32%" in j["B64"][1] and "fall during bathing" in j["B64"][1], j["B64"]
e = j["B65"][1]
assert j["B65"][0] and "2.3x the market wage" in e and "takes 88%" in e and "spouse" in e and "son" not in e and "rent" in e, e
rows = local_business.location(dsc["facts"])[2]
assert abs(sum(r["captured"] for r in rows) - 27.3) < 1.5 and j["B66"][0] and "parking 3 where 6" in j["B66"][1] and "oncoming traffic" in j["B66"][1], (sum(r["captured"] for r in rows), j["B66"])
r = score(dsc, {"personas": roster}); a = demand_model.analyse(dsc)
assert a.get("price_regulated") and any(d["dimension"] == "Governance and reputation" for d in r["evaluation"]["dimensions"])
bz2 = copy.deepcopy(kg); bz2["facts"]["demand"]["plan_basis"] = ["TV feature expected"]
assert "buzz" in demand_model.judge(bz2)["B61"][1], "media is marketing, not demand"
e67 = local_business.judge(dsc)["B67"][1]
assert "72% of staff part-time" in e67 and "only 3,100,000 spent" in e67 and "officer pay (not allowed" in e67 and "55% of the add-on to managers" in e67 and "4.8x" in e67 and "15%" in e67 and "no recorded working hours" in e67 and "take-home work" in e67, e67
print("local business ok: 90% public fees without a revision scenario, incidents and turnover, owner pay 2.3x and family without a role, Huff capture below break-even, parking and entry faults")
# cast: chosen for the case, covering every applicable check
import glob
for fn in sorted(glob.glob("case.*.example.json")):
    rr = score(json.load(open(fn)), {"personas": roster})
    sel = rr["selection"]; groups = {p["group"] for p in sel["cast"]}
    assert not sel["uncovered"], (fn, sel["uncovered"])
    assert len(sel["cast"]) <= 26, (fn, len(sel["cast"]))
    if "temple" in fn or "dayservice" in fn or "kodomoen" in fn:
        assert not {"C", "D", "L", "G", "N"} & groups and {"P", "Q"} <= groups, (fn, sorted(groups))
    if "oem_rfq" in fn:
        assert {"C", "D"} <= groups and not {"O", "P", "N"} & groups, (fn, sorted(groups))
md = to_md(score(json.load(open("case.local_dayservice.example.json")), {"personas": roster}), json.load(open("case.local_dayservice.example.json")), "ja")
assert md.index("## 要点") < md.index("## 審査する人物像") < md.index("## 評価") < md.index("# 付録"), "summary first, details last"
print("cast ok: chosen per case (no OEM or tech personas at a temple; no small-business personas in an RFQ), every applicable check covered; summary first")
print("squeeze endings ok: B12 red flag, B11 spec miss, B13 no clearance, B14 priced")
print("coverage ok in", ", ".join(SCENES), "; margin checks ok")
EOF
# thresholds by preset and case; gated checks the text hints at; repository consistency
python3 - <<'PY'
import json, sys, copy
sys.path.insert(0, "../scripts")
import local_business, score_case
case = json.load(open("case.local_dayservice.example.json"))
base = local_business.judge(case)["B67"]
c2 = copy.deepcopy(case); c2["facts"]["thresholds"] = {"part_time": 0.99}
th, origin = local_business.thresholds(c2)
assert th["part_time"] == 0.99 and origin["part_time"] == "case", origin
assert "part-time" in base[1] and "part-time" not in local_business.judge(c2)["B67"][1], (base, local_business.judge(c2)["B67"])
c3 = copy.deepcopy(case); c3["facts"].pop("demand", None); c3["facts"].pop("funding_mix", None); c3["facts"].pop("labour", None)
c3["facts"].pop("location", None); c3["facts"].pop("governance", None); c3["facts"].pop("owner_comp", None)
c3["name"] = "Day service; revenue from 介護報酬 and wage add-ons (処遇改善)"
roster = json.load(open("roster.json"))
hints = {h["code"] for h in score_case.score(c3, roster).get("gate_hints", [])}
assert {"B63", "B67"} <= hints, hints
print("thresholds ok: case overrides preset overrides default; gate hints ok")
PY
# outside-in on a large welfare operator: unknown governance is a question, not an issue; officer pay of a large group is not judged against one operator's staff
python3 - <<'PY'
import json, sys
sys.path.insert(0, "../scripts")
import score_case
case = {"name": "large nursery group (test)", "scene": "ma", "perspective": "outside_in", "markets": ["JP"],
        "facts": {"venture_type": "service", "status": {"checked": True, "equity_ratio": 0.6}, "demand": {"preset": "nursery"},
                  "funding_mix": {"public_share": 0.85}, "governance": {"accounts_published": True},
                  "labour": {"part_time_share": 0.4, "avg_staff_wage": 4400000, "officer_pay": 32000000}, "margin": {"plan": 0.15}}}
res = score_case.score(case, json.load(open("roster.json")))
issues = {i["code"] for i in res["issues"]}; unknown = {u["code"]: u for u in res["unknown"]}
assert "B64" not in issues and "B64" in unknown, (issues, list(unknown))
assert "B67" in unknown and "sector average" in unknown["B67"]["evidence"] and "listed peers" in unknown["B67"]["evidence"], unknown.get("B67")
assert "B44" not in issues and "B44" not in unknown, "markets alone should not open the technical panel for a nursery"
assert not res["evaluation"]["overall"]["verdict"].startswith("critical"), res["evaluation"]["overall"]
print("welfare outside-in ok: governance and sector margin are questions; large-group officer pay noted, not judged")
PY
# primary industry: good-year yield, peak-year price, inputs, lease, seasonal labour; gates closed elsewhere
python3 ../scripts/score_case.py case.primary_rice.example.json -o "$OUT/REVIEW.primary_rice.md" --json "$OUT/review.primary_rice.json"
python3 - <<'PY'
import json, os
r = json.load(open(os.environ.get("OUT", "/tmp/pbz-selftest") + "/review.primary_rice.json"))
hit = {i["code"] for i in r["issues"]}
assert {"B68", "B69", "B70", "B72", "B73"} <= hit, hit
assert "B71" in {p["code"] for p in r["passed"]}, "a rice farm has no animal stock"
assert any(p["group"] == "R" for p in r["selection"]["cast"]), "primary-industry personas seated"
assert "B66" not in hit | {u["code"] for u in r["unknown"]}, "no local trade area for a commodity farm"
for f in ("oem_rfq", "system", "local_dayservice"):
    rv = json.load(open(os.environ.get("OUT", "/tmp/pbz-selftest") + f"/review.{f}.json")) if os.path.exists(os.environ.get("OUT", "/tmp/pbz-selftest") + f"/review.{f}.json") else None
    if rv:
        assert not any(c in {i["code"] for i in rv["issues"]} for c in ("B68", "B69", "B70", "B71", "B72", "B73")), f
print("primary ok: B68-B73 on a rice farm, closed elsewhere; group R seated")
PY
# self-review: a declining firm gets shrink / sell / close first and a plain statement; a worker gets personal options; a healthy one does not lead with a sale
python3 - <<'PY'
import json, sys, copy
sys.path.insert(0, "../scripts")
import score_case, remedies
roster = json.load(open("roster.json"))
case = json.load(open("case.self_printing.example.json"))
res = score_case.score(case, roster)
o = res["remedies"]
assert o["state"] in ("declining", "distressed"), o["state"]
top = [x["option"] for x in o["strategic"]][:4]
assert top[:2] == ["Shrink to what pays", "Sell the business or a division while it has value"] and "Close in good order" in top, top
assert "Fix or strengthen the core" not in top, "a distressed firm is not led to 'fix the core'"
assert any("not one of the options" in b for b in o["blunt"]) and any("personally" in b for b in o["blunt"])
assert "offset printing of flyers and catalogues" in o["strategic"][0].get("targets", [])
assert "B76" in {i["code"] for i in res["issues"]} and "B74" in {p["code"] for p in res["passed"]} | {i["code"] for i in res["issues"]}
md = score_case.to_md(res, case, "en")
assert md.index("## What can be done") < md.index("## Cast"), "options come before the cast for a self-review"
w = copy.deepcopy(case); w["facts"]["self"] = {"role": "worker"}
assert remedies.options(score_case.score(w, roster), w)["worker"], "worker options"
h = copy.deepcopy(case)
h["facts"]["history"] = {str(y): {"revenue": 1000 * 1.06 ** i, "operating_profit": 80 * 1.08 ** i, "cash": 300 + 20 * i} for i, y in enumerate(range(2021, 2026))}
oh = remedies.options(score_case.score(h, roster), h)
assert oh["state"] == "healthy" and oh["strategic"][0]["option"] == "Fix or strengthen the core" and not oh["blunt"][:1] or "not one of the options" not in " ".join(oh["blunt"]), oh
big = copy.deepcopy(case); big["facts"]["venture_type"] = "hardware"; big["scene"] = "turnaround"; big["facts"].pop("self")
assert "Close in good order" not in [x["option"] for x in remedies.options(score_case.score(big, roster), big)["strategic"]], "a large group closes units, not itself"
rec = copy.deepcopy(case); rec["facts"]["history"]["2025"].update(operating_profit=60000)
orc = remedies.options(score_case.score(rec, roster), rec)
assert orc["state"] == "recovering" and any("Fragile" in b for b in orc["blunt"]), orc["state"]
wk = copy.deepcopy(case); wk["facts"]["self"] = {"role": "worker"}; wk["facts"].pop("customers")
assert "B54" in {u["code"] for u in score_case.score(wk, roster)["unknown"]}, "a worker's missing internal facts are questions"
uni = json.load(open("case.self_university.example.json")); ru = score_case.score(uni, roster)
assert ru["remedies"]["worker"] and "Merge with a peer or join a group" in [x["option"] for x in ru["remedies"]["strategic"]]
assert not any("Guidelines for Personal Guarantees" in x["why"] for x in ru["remedies"]["strategic"]), "guarantee advice is for owners"
assert (ru["evaluation"].get("strongest") or {}).get("dimension") != "Finance", "three loss years are not a strong finance"
print("remedies ok: declining self-review leads with shrink, sell, close and says so plainly; worker options; healthy case not pushed to sell")
PY
# a unit inside a company: its own checks and exits; a startup's cash runway does not apply; outside-in, unknown unit facts are questions
python3 - <<'PY'
import json, sys, copy
sys.path.insert(0, "../scripts")
import score_case
roster = json.load(open("roster.json"))
case = json.load(open("case.corporate_unit.example.json"))
res = score_case.score(case, roster)
hit = {i["code"] for i in res["issues"]}
assert {"B78", "B79", "B80"} <= hit, hit
assert "B35" not in hit | {p["code"] for p in res["passed"]}, "a parent-funded unit has no startup runway check"
assert res["remedies"]["strategic"][0]["option"] == "Stop at the next gate", res["remedies"]["strategic"][0]
assert any(p["group"] == "V" for p in res["selection"]["cast"])
o = copy.deepcopy(case); o["perspective"] = "outside_in"; o["facts"]["unit"] = {"uses_parent_assets": True}
ro = score_case.score(o, roster)
assert "B78" in {u["code"] for u in ro["unknown"]} and "B78" not in {i["code"] for i in ro["issues"]}, "kill criteria are not public: a question"
print("unit ok: kill criteria, cannibalisation and organisation checked; exits of a unit; outside-in questions")
PY
# scene 1: a new business that may not fit the company; scene 2: a product losing sales in a market that is still there
python3 - <<'PY'
import json, sys, copy
sys.path.insert(0, "../scripts")
import score_case, product_strategy
roster = json.load(open("roster.json"))
nb = json.load(open("case.new_business_fit.example.json"))
r = score_case.score(nb, roster)
hit = {i["code"] for i in r["issues"]}
assert {"B81", "B82", "B83"} <= hit, hit
src = {x["capability"]: x["suggest"] for x in r["remedies"]["sourcing"]}
assert any("license in" in v for v in src.values()) and any(v.startswith("buy") for v in src.values()), src
assert any(v.startswith("partner") for v in src.values()) and "build" in src.values(), src
opts = [o["option"] for o in r["remedies"]["strategic"]]
assert opts[0].startswith("License the technology") and "Do not enter: it is not our business" in opts, opts
assert any("launch, not a business" in b for b in r["remedies"]["blunt"])
assert any(p["group"] == "W" for p in r["selection"]["cast"])
ok = copy.deepcopy(nb); ok["facts"]["fit"] = {"channel_to_target": True, "customer_overlap": 0.6, "capabilities": {"missing": []}}
ok["facts"]["product_cycle"] = {"own_cycle_months": 12, "market_cycle_months": 12, "pipeline_count": 3, "platform_reuse": True}
j = product_strategy.judge(ok)
assert j["B81"][0] is False and j["B82"][0] is False and j["B83"][0] is False, j
mk = json.load(open("case.marketing_revival.example.json"))
r = score_case.score(mk, roster)
hit = {i["code"] for i in r["issues"]}
assert {"B84", "B85"} <= hit, hit
assert "B46" not in hit and "provisional" not in r["evaluation"]["overall"]["verdict"], "a product line inside a going company"
opts = [o["option"] for o in r["remedies"]["strategic"]]
assert opts[0] == "Close the product gap first" and "Change the model: license the brand or patents" in opts[:3], opts
assert "Harvest honestly, then sell or close the line" in opts and "Reach new buyers where they look" in opts
assert any("slow decline, not a market" in b for b in r["remedies"]["blunt"])
assert not any(p["id"] in ("R001", "R002") for p in r["selection"]["cast"]), "no venture investors on a product-line review"
assert any(p["group"] == "W" for p in r["selection"]["cast"])
y = copy.deepcopy(mk); y["facts"]["rivals"] = [{"cycle_months": 30, "spec_index": 1.0, "price_index": 1.0}]
oy = [o["option"] for o in score_case.score(y, roster)["remedies"]["strategic"]]
assert oy[0] == "Reach new buyers where they look", oy
# thresholds by product category: B2B buyers are accounts (no age checks); the category gives the market cycle
b2b = {"product_category": "b2b_components", "customer_base": {"new_customer_share": 0.08, "buyer_median_age": 58, "market_median_age": 40}}
assert product_strategy.customer_renewal(b2b)[0] is False, product_strategy.customer_renewal(b2b)
assert product_strategy.customer_renewal(dict(b2b, product_category="consumer_electronics"))[0] is True
car = {"product_category": "automotive_vehicle", "product_cycle": {"own_cycle_months": 84, "pipeline_count": 2}}
h = product_strategy.product_cycle(car)
assert h[0] and "usual for automotive_vehicle" in h[1], h
assert product_strategy.product_cycle(dict(car, renewal_thresholds={"cycle_ratio": 2.0}))[0] is False
# outside-in: sourcing paths are not public, so B82 is a question; low overlap with a channel plan is not a misfit
oi = {"fit": {"channel_to_target": False, "channel_plan": "own mail order", "customer_overlap": 0.05, "capabilities": {"missing": [{"name": "marketing team", "kind": "team"}]}}}
assert product_strategy.sourcing(oi, outside_in=True)[0] is None and product_strategy.company_fit(oi)[0] is False
# a failed company gets no marketing plan, only what is left
fl = copy.deepcopy(mk); fl["facts"]["status"] = {"checked": True, "default": True}
assert "Close the product gap first" not in [o["option"] for o in score_case.score(fl, roster)["remedies"]["strategic"]]
# hard cases: missing funding figures are a question, not distress; a venture before revenue gets gate options; a chosen path is judged, not replaced
dt = {"name": "deep-tech venture before revenue", "scene": "startup", "perspective": "outside_in",
      "facts": {"venture_type": "deep_tech", "funding": {"cash": None}, "funding_mix": {"public_share": None},
                "fit": {"window_months": 24, "capabilities": {"missing": [{"name": "process", "kind": "technology", "path": "license_in", "months": 36}]}}}}
rd = score_case.score(dt, roster)
assert "B35" not in {i["code"] for i in rd["issues"]} and "B63" not in {i["code"] for i in rd["issues"]}, rd["issues"]
assert rd["remedies"]["state"] != "distressed" and rd["remedies"]["strategic"][0]["option"] == "Pass the next gate only on evidence", rd["remedies"]["strategic"][:1]
assert product_strategy.recommend_paths(dt["facts"])[0]["suggest"].startswith("license_in (chosen) — slower"), product_strategy.recommend_paths(dt["facts"])
# public backing: losses without a dated exit and a sunk-cost reason hit B86; the options start with the exit date
import public_backing, program, it_portfolio
pbc = copy.deepcopy(mk); pbc["scene"] = "turnaround"
pbc["facts"]["public_backing"] = {"owner": "state fund", "owner_share": 0.4, "rescue_rounds": 2, "loss_years": 6, "kill_criteria": None, "exit_date": None,
                                  "decision_lead_months": 18, "justification": "national strategic industry"}
jb = public_backing.judge(pbc)["B86"]
assert jb[0] and "soft budget" in jb[1] and "18 months" in jb[1] and "policy" in jb[1], jb
rp = score_case.score(pbc, roster)
assert rp["remedies"]["strategic"][0]["option"] == "Agree the exit with the public owner now", rp["remedies"]["strategic"][:1]
assert any(p["id"] in ("R134", "R135") for p in rp["selection"]["cast"])
assert "B63" not in {i["code"] for i in rp["issues"] + rp["unknown"]}, "a state owner is not public fee revenue"
ok = copy.deepcopy(pbc); ok["facts"]["public_backing"].update(exit_date="2027-03", decision_lead_months=6, justification="return on the next round")
assert public_backing.judge(ok)["B86"][0] is False
to = copy.deepcopy(pbc); to["facts"]["talent_outflow"] = [{"to": "carmaker A", "field": "in-car displays"}, {"to": "chemical maker B", "field": "printed solar cells"}]
rt = score_case.score(to, roster)
assert "carmaker A" in public_backing.judge(to)["B86"][1] and any("leaves for nothing" in b for b in rt["remedies"]["blunt"])
assert rt["remedies"]["strategic"][0]["option"].startswith("Sell or license the technology"), rt["remedies"]["strategic"][:1]
print("scenes ok: fit (channel, overlap, brand), sourcing (license in, buy, partner, build), one-hit product; marketing: product gap first, IP licensing, ageing base said plainly")
# relocation: who moves, time to decide, terms, attrition in the savings, customers, know-how, legal process
rl = json.load(open("case.relocation.example.json"))
r = score_case.score(rl, roster); iss = {i["code"]: i["evidence"] for i in r["issues"]}
assert {"B87", "B88", "B89", "B90", "B91", "B92", "B93"} <= set(iss), sorted(iss)
assert "54% of the saving comes from people leaving" in iss["B90"] and "production 5 months" in iss["B88"], (iss["B90"], iss["B88"])
assert "≈240 expected leavers" in iss["B93"], iss["B93"]
assert any(p["id"] == "R141" for p in r["selection"]["cast"]) and any(v["id"] == "R144" and v["verdict"] == "exploits" for v in r["verdicts"])
assert r["remedies"]["strategic"][0]["option"] == "Re-decide with the attrition priced in" and any("another name" in b for b in r["remedies"]["blunt"])
assert not r["tech_panel"]["panel"], "a site move raises no materials questions"
assert r["evaluation"]["overall"]["verdict"] != "no knock-out found", r["evaluation"]["overall"]
ok = copy.deepcopy(rl); x = ok["facts"]["relocation"]
x["people"].update(expected_acceptance=0.75); x["employment"].update(written_commitment="no dismissals, in writing", refusal_handling="remote or local role",
    individual_consultation="HR desk, from 2027-01", individual_timing="by person")
x["economics"].update(saving_breakdown={"site": 700, "overlap": 400, "attrition": 100}, attrition_loss=300)
x["continuity"].update(customer_approval_plan="PPAP per part", parallel_run_months=4, active_programs_plan="owners on both sites")
x["knowhow"] = {"key_people_identified": True, "documented": True, "transfer_before_move": True, "retention_incentive": True}
x["process"].update(contract_scope_checked=True, local_stakeholders="city told 2026-11", reemployment_plan="filed with the employment office")
assert not {"B87", "B88", "B89", "B90", "B91", "B92", "B93"} & {i["code"] for i in score_case.score(ok, roster)["issues"]}, "a well-prepared move passes"
# worker view: hidden economics are questions; an all-null block is as absent as a missing one; no false distress
wk = copy.deepcopy(rl); wk["perspective"] = "self"; wk["facts"]["self"] = {"role": "worker"}
wk["facts"]["relocation"]["economics"] = {"annual_saving": None}
wk["facts"]["relocation"]["knowhow"] = {"key_people_identified": None, "documented": None}
r = score_case.score(wk, roster); uc = {u["code"] for u in r["unknown"]}
assert {"B90", "B92"} <= uc and not ({"B90", "B92"} & {i["code"] for i in r["issues"]}), (uc, [i["code"] for i in r["issues"]])
assert r["remedies"]["worker"][0][0] == "Read your own contract first"
tw = json.load(open("case.turnaround.example.json")); tw["perspective"] = "self"; tw["facts"]["self"] = {"role": "worker"}
tw["facts"]["turnaround"]["liquidity"] = {"cash": None, "undrawn_lines": None}
r = score_case.score(tw, roster)
assert "B49" in {u["code"] for u in r["unknown"]} and "B49" not in {i["code"] for i in r["issues"]}, "missing cash is a question, not distress"
sg = json.load(open("case.startup.example.json")); sg["perspective"] = "outside_in"
sg["facts"]["signals"] = [{"kind": "hiring", "observation": "x", "reading": "y", "implies": ["B35"], "source": "X", "lean": "risk", "strength": "medium"}]
score_case.score(sg, roster)  # words for strength do not crash
print("relocation ok: attrition-based saving named, short notice, re-employment plan at 30+, customer approval, guard planner; worker view asks; strength words accepted")
# program: a programme that keeps producing ventures — one carrier, fair stops, outcomes, landing, cost to participants, renewal, hand-over
pg = json.load(open("case.program.example.json"))
PC = {"B94", "B95", "B96", "B97", "B98", "B99", "B100", "B101", "B102", "B103"}
r = score_case.score(pg, roster); iss = {i["code"]: i["evidence"] for i in r["issues"]}
assert PC <= set(iss), sorted(PC - set(iss))
assert "-42%" in iss["B102"] and "80%" in iss["B103"] and "office lead" in iss["B94"], (iss["B102"], iss["B103"], iss["B94"])
assert "B3" not in iss and not r["tech_panel"]["panel"], "a programme has no product unit economics or materials questions"
assert any(p["id"] == "R146" for p in r["selection"]["cast"]) and not any(p["id"] == "R154" for p in r["selection"]["cast"])
assert r["remedies"]["strategic"][0]["option"] == "Spread the load before the next cycle" and any("social dilemma" in b for b in r["remedies"]["blunt"])
assert r["evaluation"]["overall"]["verdict"] == "critical gap", r["evaluation"]["overall"]
ok = copy.deepcopy(pg); x = ok["facts"]["program"]
x["people"] = {"key_roles": [{"role": "sponsor", "backup": True, "documented": True}, {"role": "office lead", "backup": True, "documented": True}], "external_share": 0.4}
x["decisions"] = {k: True for k in ("criteria_written", "criteria_shared", "decision_log", "judge_calibration", "kill_reasons_given", "feedback_to_rejected")}
x["metrics"]["tracked"] = ["applicants", "gate_pass", "launched", "reapply_rate"]
x["funnel"].update(applicants=[80, 85, 82], reapply_rate=0.35, first_time_share=0.6, launched=2)
x["receiving"] = {"budget_after_gate": True, "owner_after_gate": True, "landing_options": ["business unit", "spin-out"]}
x["participants"] = {"time_allocation": 0.2, "career_safe": True, "manager_veto": False}
x["funding"]["committed_years"] = 3; x["ip"]["inventor_reward"] = True
x["transfer"] = {"client_team_trained": True, "runbook": True, "exit_plan": "client runs year 5 alone"}
assert not PC & {i["code"] for i in score_case.score(ok, roster)["issues"]}, "a well-run programme passes"
oi = copy.deepcopy(pg); oi["facts"]["program"]["open_innovation"] = True; oi["facts"]["program"]["ip"]["inventor_reward"] = True
assert "startup_terms" in program.judge(oi)["B101"][1]
nb = json.load(open("case.new_business_fit.example.json"))
assert not PC & {i["code"] for i in score_case.score(nb, roster)["issues"] + score_case.score(nb, roster)["unknown"]}, "programme checks stay out of a single venture"
print("program ok: one carrier, unexplained stops, activity metrics, no landing, own-time participation, falling pipeline, outside dependency; well-run passes; startup terms only for open innovation")
# it_strategy: ranking by business need, measured benefits, run plan for in-house builds, customer terms at vendors, staff-built tools, IT separation
it = json.load(open("case.it_strategy.example.json"))
IC = {"B104", "B105", "B106", "B107", "B108", "B109"}
r = score_case.score(it, roster); iss = {i["code"]: i["evidence"] for i in r["issues"]}
assert IC <= set(iss), sorted(IC - set(iss))
assert "one set of approval" in iss["B104"] and "maintainers 1" in iss["B106"] and "subprocessors" in iss["B107"] and "30 months" in iss["B109"], (iss["B104"], iss["B106"], iss["B107"], iss["B109"])
assert {"B25", "B27"} <= set(iss), "the ai block brings the AI checks"
assert "B3" not in iss and not r["tech_panel"]["panel"], "an IT plan has no product unit economics or materials questions"
assert any(p["group"] == "Z" for p in r["selection"]["cast"]) and any(p["group"] == "J" for p in r["selection"]["cast"])
assert r["remedies"]["strategic"][0]["option"].startswith("Stop customer data reaching vendors") and any("build-or-buy" in b for b in r["remedies"]["blunt"])
assert r["evaluation"]["overall"]["verdict"] == "critical gap", r["evaluation"]["overall"]
ok = copy.deepcopy(it); x = ok["facts"]["it"]; ok.pop("ai")
x["rules_by_unit"] = True
for i in x["initiatives"]:
    i.update(unit=i["unit"] or "consumer", business_priority=i["business_priority"] or 2, benefit_kpi=i["benefit_kpi"] or "plan cycle days", baseline=i["baseline"] if i["baseline"] is not None else 10, review_after_months=12)
x["initiatives"][0].update(maintainers=2, hosting="company cloud tenant", patching_owner="IT operations")
x["initiatives"][1]["vendor_contract"] = {k: True for k in it_portfolio.CONTRACT}
x["citizen_tools"].update(registry=True, review_path=True, owner_on_leave=True)
x["divestiture"].update(tsa_months=12, data_split_plan="by customer and product", licence_transfer="checked", access_cutoff_date="2027-10")
assert not IC & {i["code"] for i in score_case.score(ok, roster)["issues"]}, "a covered IT plan passes"
sy = json.load(open("case.system.example.json"))
assert not IC & {i["code"] for i in score_case.score(sy, roster)["issues"] + score_case.score(sy, roster)["unknown"]}, "portfolio checks stay out of a single-tool case without facts.it"
ma = json.load(open("case.ma.example.json")); ma["facts"]["it"] = {"divestiture": {"unit": "x", "tsa_months": None}}
assert "B109" in {i["code"] for i in score_case.score(ma, roster)["issues"]}, "B109 joins an acquisition with a divestiture"
print("it_strategy ok: one rule for fast and slow units, unmeasured benefits, in-house without a run plan, customer data at vendors, staff-built tools, IT separation; covered plan passes; B109 in ma")
PY
OUT="$OUT" python3 - <<'PY'
import copy, glob, json, os, re, sys
sys.path.insert(0, "../scripts")
import build_skill, score_case
base = json.load(open("case.small_business.example.json"))
def errs(change):
    c = copy.deepcopy(base); change(c); return " ".join(score_case.case_errors(c))
assert not errs(lambda c: None)
assert "customers" in errs(lambda c: c["facts"].update(costumers=c["facts"].pop("customers")))
assert "perspective" in errs(lambda c: c.update(perspective="outside"))
for f in glob.glob("case.*.example.json"):
    c = json.load(open(f)); w = score_case.case_warnings(c)
    assert not score_case.case_errors(c) and not [x for x in w if "unknown field" in x], (f, w)
assert score_case.plain("missing ['audit_right', 'x y']; ok: True; n [1, 2]; none []") == "missing audit right, x y; ok: yes; n 1, 2; none none"
for f in glob.glob(os.environ["OUT"] + "/REVIEW*.md"):
    assert not re.search(r"\['|\[\]|: True|: False|\bNone\b", open(f).read()), f"{f}: internal notation in the report"
assert build_skill.check()[1] == []
try:
    build_skill.front_matter("---\nname: x\ndescription: misuse it: y\n---\n"); raise AssertionError("broken YAML accepted")
except SystemExit:
    pass
print("input checks ok: misspelt fields and unknown perspective stop the run; plain wording; SKILL.md is valid YAML")
PY
OUT="$OUT" python3 - <<'PY'
import ast, glob, json, os, re, sys
sys.path.insert(0, "../scripts")
import business_model, i18n, remedies, score_case
cat = i18n.catalogue()
need = {*score_case.TITLES.values(), *score_case.DIMENSIONS, *remedies.FIX.values()}
for node in ast.walk(ast.parse(open("../scripts/remedies.py").read())):  # options, why, when: every fixed text of an option
    if isinstance(node, ast.Dict):
        need |= {v.value for k, v in zip(node.keys, node.values) if isinstance(k, ast.Constant) and k.value in ("option", "why", "when")
                 and isinstance(v, ast.Constant) and isinstance(v.value, str)}
roster = json.load(open("roster.json"))
need |= {p["criteria"] for p in roster["personas"]} | set(roster["groups"].values())
for f in glob.glob("tech_concerns/[!_]*.json"):
    need |= {c[k] for c in json.load(open(f))["concerns"] for k in ("text", "check")}
for v in json.load(open("industries.json"))["industries"].values():
    need |= {v["label"], v["notes"], *(k["label"] for k in v["kpis"].values())}
for v in json.load(open("demand_presets.json"))["types"].values():
    need |= {v["driver"], v["notes"]}
missing = sorted(t for t in need if t not in cat)
assert not missing, f"no Japanese for: {missing[:5]}"
known = [k for k in cat if len(k) > 15 and " " in k]
n = 0
for f in sorted(glob.glob("case.*.example.json")):
    case = json.load(open(f)); own = json.dumps(case, ensure_ascii=False)
    with i18n.using("ja"):
        res = score_case.score(case, roster)
    ja = score_case.to_md(res, case, "ja"); n += 1
    left = [k for k in known if k in ja and k not in own]
    assert not left, f"{f}: English left in the Japanese report: {left[:3]}"
    res_en = score_case.score(json.load(open(f)), roster)
    en = score_case.to_md(res_en, case, "en")
    found = lambda r: ([[(i["code"], i["score"]) for i in r[k]] for k in ("issues", "unknown", "passed")], [(v["id"], v["verdict"]) for v in r["verdicts"]],
                       r["evaluation"]["dimensions"], r["evaluation"]["overall"]["verdict"], [o["option"] for o in r["remedies"]["strategic"]])
    assert found(res) == found(res_en), f"{f}: the language changed a result"
    if not re.search("[ぁ-ん]", own):
        assert not re.search("[ぁ-ん]", en), f"{f}: Japanese in the English report"
for f, checked, want in (("case.oem_rfq.example.json", None, "unknown"), ("case.oem_rfq.example.json", {"checked": True, "net_assets": -5, "sources": ["S1"]}, "distressed"),
                         ("case.oem_rfq.example.json", {"checked": True, "net_assets": 5, "sources": ["S1"]}, "unknown")):
    case = json.load(open(f)); case["facts"]["status"] = checked  # not checked is not distress; a checked finding is
    assert score_case.score(case, roster)["remedies"]["state"] == want, (f, checked, want)
assert not i18n.japanese()
with i18n.using("ja"):
    assert (i18n.V(True), i18n.V(None), i18n.V(["audit_right", "x y"]), i18n.V([])) == ("あり", "不明", "監査の権利、x y", "なし")
print(f"language ok: {len(need)} fixed texts in Japanese, {n} reports with the same results in both languages")
PY
python3 ../scripts/check_repo.py
echo "reports in $OUT"
