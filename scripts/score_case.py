#!/usr/bin/env python3
"""Review a business case with the personas who decide, use, check, resist or misuse it.

Usage:
    python3 score_case.py case.json [--roster examples/roster.json] [-o REVIEW.md] [--json review.json]

Steps: pick the roster archetypes for the case's scene, check the case facts against the
issue rules B1-B39 (references/issues.md), assign each issue to the archetypes that care
about it, and rank by persona weight. Scores are split into use (deciders, targets,
reviewers, people to persuade) and risk (guard personas). The report starts with the
assumptions, lists what passed, and ends with a worksheet for the review meeting, where
each persona writes its verdict before seeing the others (references/review.md).
Standard library only.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from margin import analyse as margin_analyse  # noqa: E402
import tech_panel  # noqa: E402
import demand_model  # noqa: E402
import local_business  # noqa: E402
import primary  # noqa: E402
import business_model  # noqa: E402
import remedies  # noqa: E402
import industry  # noqa: E402
import corporate_unit  # noqa: E402
import product_strategy  # noqa: E402
import public_backing  # noqa: E402
import relocation  # noqa: E402
import program  # noqa: E402
import it_portfolio  # noqa: E402
import cast as cast_mod  # noqa: E402

SCENES = ("new_business", "startup", "ma", "oem", "system", "turnaround", "small_business", "marketing", "relocation", "program", "it_strategy")
NOT_RELOCATION = tuple(s for s in SCENES if s not in ("relocation", "program", "it_strategy"))  # unit economics of a product describe neither a site move, a programme that produces ventures, nor an IT portfolio
TITLES = {
    "B1": "No evidence that customers have the problem", "B2": "Price built from cost, not from customer value",
    "B3": "Unit economics missing or unsourced", "B4": "Cost allocation distorts low-volume variants",
    "B5": "Most numbers rest on assumptions", "B6": "Team evidence missing",
    "B7": "Front-end homework skipped", "B8": "Value capture unclear (copyable, no complementary assets)",
    "B9": "Supply chain type does not fit the product", "B10": "Ramp-up plans capacity before yield",
    "B11": "Cost-first spec: design mean misses a requirement", "B12": "Quote above the customer's target (red flag)",
    "B13": "Capability below requirement: award without technical clearance", "B14": "Change requests after award not priced",
    "B15": "Single source or asset-specific dependency unmitigated", "B16": "Relies on price promotions",
    "B17": "Synergies without sources", "B18": "Integration risks for people and identity not planned",
    "B19": "Spec cut described as optimisation, customer impact unstated", "B20": "Dissent not recorded",
    "B21": "Portfolio overloaded", "B22": "Regulatory or circularity requirement without a plan",
    "B23": "Experiments without pass lines", "B24": "Variants added without covering their fixed cost",
    "B25": "Vendor charges for a wrapper around a public model without added value",
    "B26": "Running cost (model fees, servers, maintenance) not estimated or prices undated",
    "B27": "Data leaves the company without a data-flow map", "B28": "AI can reach more than its task; injection untested",
    "B29": "AI governance missing (owner, policy, logs, incidents, approved tools)", "B30": "Lock-in: no exit plan or data export",
    "B31": "Not evaluated on own tasks (jagged frontier)", "B32": "Model or price changes unplanned",
    "B33": "Know-how leaves with the vendor",
    "B34": "Patent position thin or unclear (families, countries, licence, freedom to operate)",
    "B35": "Funding gap to mass production (valley of death)",
    "B36": "Customer retention unproven (churn, repeat orders, lifetime value)",
    "B37": "No independent head-to-head benchmark against the strongest alternative",
    "B38": "Key parameter not tied to the application's need (overshoot) or substitutes ignored",
    "B39": "Competitive landscape incomplete (other processes, regions incl. China, substitutes)",
    "B40": "Reliability over life not shown (corrosion, migration, thermal fatigue, clogging; finer is riskier)",
    "B41": "Cost, productivity and manufacturing readiness not shown against the alternatives",
    "B42": "Supply not stable (production sites, critical inputs, country concentration)",
    "B43": "No alternative market or path assessed (where the technology is actually needed)",
    "B44": "Expected technical concerns not addressed (derived from materials, processes and domains)",
    "B45": "Substitutes or incumbent platforms can replace or bundle the offer; no stated position",
    "B46": "Going concern failed or in doubt (default, insolvency, restructuring, liquidation, business sold)",
    "B47": "Profit recovery rests on one-off items (underlying profit not shown or negative)",
    "B48": "Cost cuts behind plan, or bought by deferring investment and specification",
    "B49": "Liquidity does not cover cash burn and maturities with margin",
    "B50": "Revenue engine weak (volume guidance cut, ageing line-up, market exposure)",
    "B51": "Future capability traded for the plan (paused development, engineering cuts without a restart plan)",
    "B52": "Portfolio pruning unchecked (where the cut models' customers go, growth segments covered, variant complexity)",
    "B53": "The business depends on one person (no deputy, know-how not written down)",
    "B54": "Revenue concentrated in few customers (or in investors who are also customers)",
    "B55": "Succession not planned (owner's age, successor, personal guarantees)",
    "B56": "Cost increases not passed on to customers",
    "B57": "Skills and workforce ageing without transfer or hiring",
    "B58": "Dependence on one sales platform or channel",
    "B59": "Owner's own pay below a fair hourly rate, or hours unsustainable",
    "B60": "Working capital ties up more cash than the business holds",
    "B61": "Revenue plan not tied to its demand drivers (population, births, deaths, households) or above what they support",
    "B62": "More local providers than the shrinking demand can keep (consolidation ahead)",
    "B63": "Revenue set by public prices, insurance fees or subsidies without a revision scenario",
    "B64": "Governance and reputation unproven (incidents, sanctions, turnover, evaluation, published accounts)",
    "B65": "Owner and family pay not benchmarked against the role, the profit and comparable firms",
    "B66": "Location and access do not support the volume (trade area, parking, entry, visibility)",
    "B67": "Margin in publicly funded welfare comes from part-time staffing, thin staffing or worker-targeted funds",
    "B68": "Plan takes a good year's yield; weather and pest downside not covered",
    "B69": "Plan takes a peak-year price; market price exposure not covered",
    "B70": "Purchased inputs (feed, fertiliser, fuel, energy) not passed on or hedged",
    "B71": "One outbreak can stop production (disease, culling, single site, no cover)",
    "B72": "Right to produce shorter than the payback (land lease, farmland eligibility, water, quota)",
    "B73": "Who does the work: owner without successor, foreign-worker schemes, seasonal labour",
    "B74": "Profit formula does not close (margin per unit, break-even volume)",
    "B75": "Business model pattern lacks its prerequisite (retention, lock-in, take rate, contract length)",
    "B76": "Slow squeeze or worse, and the plan does not say what changes the trend",
    "B81": "Poor fit with the company (no channel to the buyers, few customers in common, brand does not carry, capabilities missing)",
    "B82": "Missing capabilities have no sourcing path (build, buy, partner, license in) within the market window",
    "B83": "One-hit product: no follow-on products, slower cycle than the market, no shared platform",
    "B84": "Buyer base not renewing (few first-time buyers, ageing base, low awareness among the young)",
    "B86": "Public money keeps a losing business going (no dated exit, slow decisions, sunk-cost reasons)",
    "B85": "Product dating against rivals (slower model changes, weaker specification at the same price)",
    "B78": "Unit has no kill criteria, no funding to a date, or hangs on one sponsor",
    "B79": "Cannibalisation of the core business not estimated or not settled",
    "B80": "Unit run like the core (targets, approvals, overhead, borrowed staff) though it must work differently",
    "B77": "Industry fundamentals outside their usual range (capital, overruns, load factor, rent, patent cliff, ...)",
    "B87": "Who moves not estimated, or too few move without a backfill plan",
    "B88": "Too little time to decide on a move of home, and no individual timing",
    "B89": "Employment terms not stated (written commitment, handling of refusal, support, individual consultation)",
    "B90": "Business case omits one-off cost or the loss from people who do not move, or rests on attrition",
    "B91": "Customer re-approval, bridge stock and running programmes not planned for the move",
    "B92": "Know-how transfer and key-people retention not planned before the move",
    "B93": "Legal process and stakeholders not addressed (contract scope, union, re-employment plan, local community)",
    "B94": "Programme carried by one person (sponsor, office lead or lead mentor without deputy or runbook)",
    "B95": "Projects stopped or proposers rejected without reasons",
    "B96": "Programme success reported as activity (applicants, events) instead of outcomes",
    "B97": "Projects that pass the last gate have no budget or owner to land with",
    "B98": "Participants carry the cost (own time, career penalty, manager veto)",
    "B99": "Judgement not consistent or explainable (criteria, decision log, judge calibration)",
    "B100": "Funding committed for fewer years than projects take through the gates",
    "B101": "Ownership of ideas and IP, inventor reward or startup terms not settled",
    "B102": "Pipeline not renewing (applicants falling, re-applications and first-time proposers not measured)",
    "B103": "Programme runs only with outside help (no trained client team or runbook)",
    "B104": "IT portfolio not ranked by business priorities, or one rule set for units that run at different speeds",
    "B105": "IT investment without a benefit KPI, a baseline and a review date",
    "B106": "In-house or self-hosted system without someone to run it (owner, hosting, patching, two maintainers)",
    "B107": "Customer data goes to a vendor without the customer's terms in the contract (subprocessors, liability, audit, deletion)",
    "B108": "Tools staff build themselves are not registered, reviewed or handed over",
    "B109": "Selling a business without an IT separation plan (transitional services, data split, licences, access cut-off)",
}
DIMENSIONS = {  # issue codes rolled up into an evaluation (references/evaluation.md)
    "Market and customer": ["B1", "B2", "B9", "B16", "B36", "B43", "B54", "B58"],
    "Technology and differentiation": ["B37", "B38", "B39", "B45"],
    "Feasibility, cost and supply": ["B40", "B41", "B42", "B44"],
    "Value capture and IP": ["B8", "B34"],
    "Scale-up and quality": ["B10", "B11", "B13", "B14", "B15", "B24"],
    "Finance": ["B46", "B3", "B4", "B12", "B35", "B63", "B76"],
    "Team and organisation": ["B6", "B19", "B20", "B21", "B23"],
    "AI and systems": ["B25", "B26", "B27", "B28", "B29", "B30", "B31", "B32", "B33"],
    "M&A": ["B17", "B18"],
    "Turnaround": ["B47", "B48", "B49", "B50", "B51", "B52"],
    "Small business": ["B53", "B55", "B56", "B57", "B59", "B60"],
    "Demand and local market": ["B61", "B62", "B66"],
    "Governance and reputation": ["B64", "B65", "B67", "B86"],
    "Primary production": ["B68", "B69", "B70", "B71", "B72", "B73"],
    "Business model and trajectory": ["B74", "B75", "B76"],
    "Industry fundamentals": ["B77"],
    "Unit inside the company": ["B78", "B79", "B80"],
    "Fit, sourcing and product cycle": ["B81", "B82", "B83"],
    "Buyers and rivals": ["B84", "B85"],
    "Relocation and site consolidation": ["B87", "B88", "B89", "B90", "B91", "B92", "B93"],
    "New-business creation programme": ["B94", "B95", "B96", "B97", "B98", "B99", "B100", "B101", "B102", "B103"],
    "IT strategy and portfolio": ["B104", "B105", "B106", "B107", "B108", "B109"],
}
TYPE_TRAPS = {  # typical traps by venture type (references/scenes.md); a reading aid, not a score
    "deep_tech": ["B46", "B38", "B37", "B39", "B40", "B41", "B43", "B35", "B10", "B13", "B34"], "hardware": ["B46", "B39", "B40", "B41", "B42", "B10", "B15", "B35", "B13"],
    "sme": ["B55", "B53", "B54", "B56", "B60"], "sole_proprietor": ["B59", "B58", "B60", "B53"],
    "software": ["B46", "B36", "B45", "B30", "B8", "B16"], "service": ["B46", "B36", "B3", "B20"],
    "primary": ["B46", "B69", "B68", "B70", "B71", "B72", "B73"],
}
AI_CODES = ("B25", "B26", "B27", "B28", "B29", "B30", "B31", "B32", "B33")
APPLIES = {  # issue -> scenes where it is checked
    "B1": ("new_business", "startup", "marketing"), "B2": ("new_business", "startup", "oem"), "B3": NOT_RELOCATION, "B4": ("new_business", "startup", "ma", "oem", "turnaround"),
    "B5": SCENES, "B6": ("startup", "new_business"), "B7": ("new_business", "startup", "oem"),
    "B8": ("new_business", "startup", "ma", "marketing"), "B9": ("new_business", "startup", "oem"), "B10": ("oem", "new_business", "startup"),
    "B11": ("oem",), "B12": ("oem",), "B13": ("oem",), "B14": ("oem",), "B15": ("oem", "new_business", "startup"),
    "B16": ("new_business", "startup", "marketing"), "B17": ("ma",), "B18": ("ma",), "B19": SCENES, "B20": SCENES,
    "B21": ("new_business", "ma", "system", "startup", "marketing"), "B22": ("new_business", "startup", "oem"), "B23": ("startup", "new_business"),
    "B24": ("new_business", "oem", "startup"),
    **{c: ("system",) for c in ("B25", "B26", "B27", "B28", "B29", "B30", "B31", "B32", "B33")},
    "B34": ("startup", "new_business", "ma", "oem", "marketing"), "B35": ("startup", "new_business"),
    "B36": ("startup", "new_business", "system", "marketing"),
    **{c: ("startup", "new_business", "ma", "oem") for c in ("B37", "B38", "B39", "B40", "B41", "B42")},
    "B39": ("startup", "new_business", "ma", "oem", "marketing"),
    "B43": ("startup", "new_business", "ma", "marketing"),
    "B44": NOT_RELOCATION,
    "B45": ("startup", "new_business", "ma", "oem", "marketing"),
    "B46": ("startup", "ma", "oem", "system", "turnaround", "small_business", "marketing", "relocation"),  # the company, the target, the supplier, the vendor must still exist
    **{c: ("turnaround",) for c in ("B47", "B48", "B49", "B50", "B51", "B52")},
    **{c: ("small_business",) for c in ("B53", "B55", "B56", "B57", "B59", "B60")},
    "B54": ("small_business", "startup", "new_business", "oem"), "B58": ("small_business", "startup", "new_business"),
    "B61": ("small_business", "new_business", "startup", "ma", "turnaround"), "B62": ("small_business", "new_business", "ma", "turnaround"),
    "B63": ("small_business", "new_business", "startup", "ma", "turnaround"), "B64": ("small_business", "new_business", "ma", "turnaround"),
    "B65": ("small_business", "ma"), "B66": ("small_business", "new_business", "startup"),
    "B67": ("small_business", "new_business", "ma", "turnaround"),
    "B74": ("new_business", "startup", "ma", "small_business", "turnaround", "marketing"), "B75": ("new_business", "startup", "ma", "small_business", "turnaround", "marketing"),
    "B76": ("ma", "small_business", "turnaround", "new_business", "marketing"),
    "B77": NOT_RELOCATION,
    **{c: ("new_business", "ma", "turnaround") for c in ("B78", "B79", "B80")},
    "B81": ("new_business", "ma"), "B82": ("new_business", "startup", "ma"), "B83": ("new_business", "startup", "marketing", "ma"),
    "B84": ("marketing", "turnaround", "ma", "small_business"), "B86": ("turnaround", "new_business", "startup", "ma", "marketing", "small_business"), "B85": ("marketing", "turnaround", "ma"),
    **{c: ("small_business", "new_business", "startup", "ma", "turnaround") for c in ("B68", "B69", "B70", "B71", "B72", "B73")},
    **{c: ("relocation", "ma", "turnaround") for c in ("B87", "B88", "B89", "B90", "B91", "B92", "B93")},
    **{c: ("program", "new_business") for c in ("B94", "B95", "B96", "B97", "B98", "B99", "B100", "B101", "B102", "B103")},
    **{c: ("it_strategy", "system") for c in ("B104", "B105", "B106", "B107", "B108")},
    "B109": ("it_strategy", "ma"),
}
# Facts a rule needs. In an outside-in review (perspective "outside_in"), a rule whose facts are all
# absent is reported as "unknown": not public, so a question to ask, not an issue of the case.
NEEDS = {
    "B1": ["facts.customer_evidence"], "B2": ["facts.pricing.method"], "B3": ["facts.unit_economics"],
    "B4": ["facts.costing.allocation"], "B6": ["facts.team.evidence"], "B7": ["facts.front_end"],
    "B8": ["facts.value_capture"], "B9": ["facts.product_type", "facts.supply_chain"], "B10": ["facts.ramp"],
    "B11": ["oem.requirements"], "B12": ["oem.quote.target_price", "oem.quote.our_price"], "B13": ["oem.requirements"],
    "B14": ["oem.quote.change_contingency"], "B15": ["facts.single_source"], "B16": ["facts.pricing.promotion_share"],
    "B17": ["facts.ma.synergies"], "B18": ["facts.ma.integration"], "B19": ["facts.decisions"],
    "B20": ["facts.review"], "B21": ["facts.portfolio"], "B22": ["facts.regulations"], "B23": ["facts.experiments"],
    "B24": ["facts.costing.variants"],
    "B25": ["ai.vendor"], "B26": ["ai.tco", "ai.prices"], "B27": ["ai.data_flow"], "B28": ["ai.access"],
    "B29": ["ai.governance"], "B30": ["ai.vendor"], "B31": ["ai.evaluation"], "B32": ["ai.model_change_plan"],
    "B33": ["ai.skills_retained"],
    "B34": ["facts.ip"], "B35": ["facts.funding"], "B36": ["facts.retention"],
    # B39 has no NEEDS: the landscape is public, so the reviewer researches it instead of asking.
    "B37": ["facts.technology.benchmarks"], "B38": ["facts.technology.key_parameter.need"],
    "B40": ["facts.reliability"], "B41": ["facts.manufacturing"], "B42": ["facts.supply"],
    "B44": ["facts.technology.addressed"],
    "B46": ["facts.status"],
    "B47": ["facts.turnaround.profit"], "B48": ["facts.turnaround.cost"], "B49": ["facts.turnaround.liquidity"],
    "B50": ["facts.turnaround.volume"], "B51": ["facts.turnaround.pipeline"],
    "B52": ["facts.turnaround.portfolio.volume_transfer"],
    "B53": ["facts.small.key_person"], "B54": ["facts.customers.top1_share"], "B55": ["facts.small.succession"], "B56": ["facts.small.pass_through"],
    "B57": ["facts.small.workforce"], "B58": ["facts.channels"], "B59": ["facts.owner"], "B60": ["facts.working_capital"],
    "B61": ["facts.demand"], "B62": ["facts.demand"],
    "B63": ["facts.funding_mix"], "B64": ["facts.governance"], "B65": ["facts.owner_comp"], "B66": ["facts.location"], "B67": ["facts.labour"],  # the statistics are public: an absent model is the reviewer's question  # outside-in: the transfer estimate is internal, so ask  # outside-in: an unchecked going concern is the reviewer's gap, flagged in the overall verdict
    "B68": ["facts.primary.yield"], "B69": ["facts.primary.price"], "B70": ["facts.primary.inputs"], "B71": ["facts.primary.kind"],
    "B72": ["facts.primary.land"], "B73": ["facts.primary.workforce"],
    "B87": ["facts.relocation.people.expected_acceptance"], "B88": ["facts.relocation.moves"], "B89": ["facts.relocation.employment"],
    "B90": ["facts.relocation.economics.annual_saving"], "B91": ["facts.relocation.continuity"], "B92": ["facts.relocation.knowhow"],
    "B93": ["facts.relocation.process"],
    "B94": ["facts.program.people"], "B95": ["facts.program.decisions"], "B96": ["facts.program.metrics"],
    "B97": ["facts.program.receiving"], "B98": ["facts.program.participants"], "B99": ["facts.program.decisions"],
    "B100": ["facts.program.funding"], "B101": ["facts.program.ip"], "B102": ["facts.program.funnel"], "B103": ["facts.program.transfer"],
    "B104": ["facts.it.initiatives"], "B105": ["facts.it.initiatives"], "B106": ["facts.it.initiatives"],
    "B107": ["facts.it.initiatives"], "B108": ["facts.it.citizen_tools"], "B109": ["facts.it.divestiture"],
    # B43 has no NEEDS either: alternative markets are the proposer's own work, not a question to the company.
}
# Approximate linear expansion near room temperature, ppm/K (handbook values; references/reliability.md).
CTE = {"copper": 17.0, "aluminium": 23.0, "silicon": 2.6, "stainless": 17.0, "nickel": 13.0, "silver": 19.0,
       "titanium": 8.6, "fr4_xy": 15.0, "alumina": 7.0, "sic": 4.0, "invar": 1.5}
CTE_GAP = 5.0  # ppm/K mismatch that requires a thermal-cycling test (assumption)
FINE = 100.0  # um: features at or below this need clogging and migration checks (assumption)
LIFE_SAFETY = 2.0  # estimated life must reach twice the required life (assumption)
REGIONS = ("US", "EU", "CN", "JP")  # regions a landscape must cover; CN is the largest metal-AM base (references/technology.md)
ONE_OFF_SHARE = 0.5  # one-off items above half of reported profit: recovery not shown (assumption)
COST_LAG = 0.1  # cost savings may trail the elapsed share of the plan by 10 points (assumption)
DEFERRAL_SHARE = 0.3  # savings from deferring investment above 30 % weaken the plan (assumption)
LIQUIDITY_COVER = 1.5  # cash and committed lines over two years of burn plus 24-month maturities (assumption)
VOLUME_CUT = 0.03  # a volume guidance cut of 3 % or more is a signal (assumption)
LINEUP_AGE = 5.0  # average model age in years above which the line-up is ageing (assumption)
INVESTMENT = ("A", "BBB", "Baa")  # S&P/Fitch AAA-BBB-, Moody's Aaa-Baa3; anything else is speculative grade
TOP1, TOP3, INVESTOR_REV = 0.3, 0.6, 0.3  # customer concentration limits (assumptions)
OWNER_AGE = 60  # succession needs a plan from this age (assumption; successor-absence rates rise with owner age)
PASS_THROUGH = 0.5  # share of cost increases passed on (assumption)
OLD_WORKFORCE = 0.3  # share of staff aged 60+ (assumption)
TOP_CHANNEL = 0.5  # share of sales through one platform (assumption)
MAX_HOURS = 60  # owner's weekly hours (assumption)
CCC_LIMIT = 90  # cash conversion cycle in days (assumption)
# Checks that only make sense for some businesses: applied when the profile fits or the facts are given.
# Words that suggest a gated-out check may matter after all: the case text mentions it but the facts that open the gate are missing.
GATE_HINTS = {
    "B86": r"state fund|government[- ]backed|public fund|national champion|INCJ|JIC|官民ファンド|産業革新|国策|日の丸|政府系|公的資金",
    "B46": r"insolven|bankrupt|default|restructur|liquidat|倒産|破産|民事再生|会社更生|債務超過|経営危機",
    "B61": r"birth|population|catchment|enrol|出生|人口|学区|園児|檀家|利用者数",
    "B62": r"closures? of (?:local|nearby)|local providers|閉園|廃寺|統廃合|事業所数",
    "B66": r"\bstores?\b|shop front|footfall|walk-in|店舗|立地|駅前|商圏|幹線道路|駐車場",
    "B63": r"insurance fee|public price|fee schedule|reimburse|公定価格|介護報酬|障害福祉報酬|給付費|委託料|運営費補助|施設型給付",
    "B67": r"part-time|staffing|wage add-on|carer|nursery teacher|パート|非常勤|処遇改善|配置基準|保育士|介護職",
    "B64": r"incident|complaint|sanction|rumou?r|事故|苦情|行政処分|指導監査|評判|うわさ",
    "B65": r"family|heir|hereditary|owner pay|offering|同族|世襲|家族|役員報酬|お布施|賽銭",
    **{c: r"farm|harvest|crop|livestock|cattle|poultry|fishery|fishing|aquaculture|forestry|農業|農家|農園|牧場|畜産|養鶏|酪農|漁業|漁協|養殖|林業|収穫|作付" for c in ("B68", "B69", "B70", "B71", "B72", "B73")},
    **{c: r"division|business unit|joint venture|corporate venture|new business inside|事業部|新規事業|社内ベンチャー|合弁|子会社" for c in ("B78", "B79", "B80")},
    "B77": r"bank|insurer|insurance company|construction|contractor|airline|hospital|pharma|utility|telecom|retailer|restaurant|hotel|developer|logistics|trucking|shipping|staffing|publisher|university|銀行|保険会社|建設|ゼネコン|航空|病院|製薬|電力|ガス|通信|小売|外食|ホテル|不動産|物流|運送|海運|人材派遣|出版|新聞|大学|学校",
    "B83": r"one-hit|follow-on product|product cycle|一発屋|後継製品|製品サイクル|モデルチェンジ",
    "B84": r"ageing customers|older buyers|young (?:people|buyers)|first-time buyers|若年層|若い世代|固定客|高齢化|新規顧客|認知度",
    "B85": r"model change|rivals? (?:release|launch)|commoditi|obsolete|陳腐化|モデルチェンジ|中国(?:勢|メーカー)|中華系|新興メーカー",
    "B81": r"sales channel|commercial route|customer base|商流|販路|既存顧客|適社性",
    "B82": r"capabilit|in-licen|acqui|M&A|ライセンス|買収|提携|不足するリソース",
    "B35": r"runway|cash burn|burn rate|資金繰り|手元資金|資金調達",
    "B15": r"single source|sole supplier|one supplier|一社購買|単一調達|特注",
    **{c: r"relocat|site consolidation|plant closure|move (?:production|the plant)|拠点統合|拠点集約|移転|工場閉鎖|転勤|転居" for c in ("B87", "B88", "B89", "B90", "B91", "B92", "B93")},
    **{c: r"idea contest|business contest|intrapreneur|accelerator program|innovation program|stage[- ]gate|社内公募|ビジネスコンテスト|ビジコン|社内起業|アクセラレーター|新規事業制度|ステージゲート" for c in ("B94", "B95", "B96", "B97", "B98", "B99", "B100", "B101", "B102", "B103")},
    **{c: r"IT strategy|IT portfolio|IT investment|insourc|outsourc|vendor contract|SIer|citizen develop|shadow IT|IT戦略|IT投資|内製|外注|外製|委託先|情報システム|シャドーIT" for c in ("B104", "B105", "B106", "B107", "B108")},
    "B109": r"divest|carve[- ]out|transitional service|TSA|事業売却|事業譲渡|切り離し|カーブアウト",
}


SIGNAL_KEYS = {"kind", "observation", "date", "source", "reading", "lean", "strength", "implies", "confirmed"}


CASE_KEYS = set("name note scene also_scenes perspective stage sources exclude_roster facts oem ai markets cast cast_size".split())
FACT_KEYS = set("""channels complementary_assets costing customer_base customer_evidence customers decisions demand experiments fit
    front_end funding funding_mix governance history industry ip it labour location ma manufacturing margin markets model options own_product
    owner owner_comp plan portfolio pricing primary product_category product_cycle product_type program public_backing ramp regulations
    reliability relocation renewal_thresholds retention review rivals segments self signals single_source small status supply supply_chain
    talent_outflow team technology thresholds turnaround unit unit_economics value_capture venture_type working_capital""".split())
PERSPECTIVES = ("inside", "outside_in", "self")


def case_errors(case: dict) -> list[str]:
    """Input that would change the result without anyone noticing: a misspelt field or an unknown perspective.
    An unknown field that resembles no known one is only a warning (case_warnings)."""
    out = []
    if case.get("perspective") not in (None, *PERSPECTIVES):
        out.append(f"perspective {case['perspective']!r}: use one of {', '.join(PERSPECTIVES)}")
    if not isinstance(case.get("facts", {}), dict):
        return out + ["facts: must be an object"]
    for where, keys, known in (("", case, CASE_KEYS), ("facts.", case.get("facts", {}), FACT_KEYS)):
        for k in keys:
            near = [] if k in known or k.startswith("_") else difflib.get_close_matches(k, sorted(known), 1, 0.75)
            if near:
                out.append(f"{where}{k}: misspelt? did you mean {near[0]}")
    return out


def plain(text):
    """Evidence as a reader expects it: 'a, b' instead of ['a', 'b'], yes/no instead of True/False."""
    if not isinstance(text, str):
        return text
    item = r"""(?:'[^'\[\]]*'|"[^"\[\]]*"|-?\d+(?:\.\d+)?)"""

    def unlist(m):
        parts = re.findall(item, m.group(0))
        words = [p[1:-1] if p[0] in "'\"" else p for p in parts]
        return ", ".join(w.replace("_", " ") if re.fullmatch(r"[a-z0-9_]+", w) else w for w in words) or "none"
    text = re.sub(rf"\[(?:{item}(?:, {item})*)?\]", unlist, text)
    return re.sub(r"\b(True|False|None)\b", lambda m: {"True": "yes", "False": "no", "None": "not given"}[m.group(1)], text)


def case_warnings(case: dict) -> list[str]:
    """Malformed input the rules would silently ignore (references/case_schema.md)."""
    out = []
    for where, keys, known in (("", case, CASE_KEYS), ("facts.", case.get("facts") or {}, FACT_KEYS)):
        out += [f"{where}{k}: unknown field, not used" for k in keys if k not in known and not k.startswith("_")]
    for n, sg in enumerate(g(case, "facts.signals") or [], 1):
        if not sg.get("implies"):
            out.append(f"signal {n} has no `implies` (codes it bears on): it is ignored")
        if sg.get("lean") not in ("risk", "ok", "neutral"):
            out.append(f"signal {n}: `lean` must be risk, ok or neutral (got {sg.get('lean')!r}): it does not count")
        st = sg.get("strength", 1)
        if not isinstance(st, (int, float)) and str(st).strip().lower() not in STRENGTH_WORDS:
            out.append(f"signal {n}: `strength` must be a number or low, medium, high (got {st!r}): counted as 1")
        extra = set(sg) - SIGNAL_KEYS
        if extra:
            out.append(f"signal {n}: unknown keys {', '.join(sorted(extra))}")
    return out


def gate_hints(case: dict, gated: set) -> list[dict]:
    """Gated-out checks whose subject the case text mentions: the profile may be incomplete."""
    def strings(x):  # values only: key names and links are not evidence
        if isinstance(x, dict):
            for v in x.values():
                yield from strings(v)
        elif isinstance(x, list):
            for v in x:
                yield from strings(v)
        elif isinstance(x, str) and not x.startswith(("http://", "https://")):
            yield x
    text = "\n".join(strings({k: v for k, v in case.items() if k not in ("cast", "exclude_roster")}))
    out = []
    for code in sorted(gated):
        pat = GATE_HINTS.get(code)
        if pat:  # English words match whole words only ("heir" must not match "their")
            pat = "|".join(alt if not re.fullmatch(r"[A-Za-z ?\-]+", alt) else rf"\b{alt}" for alt in pat.split("|"))
        m = re.search(pat, text, re.I) if pat else None
        if m:
            out.append({"code": code, "title": TITLES[code], "word": m.group(0)})
    return out


GATES = {
    # a product line inside a going company: the company's survival is not the question unless its status is given
    "B46": lambda pr, c: not (pr["unit"] and set(pr["scenes"]) <= {"marketing", "new_business"}) or g(c, "facts.status") is not None,
    "B86": lambda pr, c: g(c, "facts.public_backing") is not None,
    **{k: (lambda pr, c: pr["relocation"]) for k in ("B87", "B88", "B89", "B90", "B91", "B92", "B93")},
    **{k: (lambda pr, c: pr["program"]) for k in ("B94", "B95", "B96", "B97", "B98", "B99", "B100", "B101", "B102", "B103")},
    **{k: (lambda pr, c: pr["it"]) for k in ("B104", "B105", "B106", "B107", "B108")},
    "B109": lambda pr, c: g(c, "facts.it.divestiture") is not None,
    "B84": lambda pr, c: "marketing" in pr["scenes"] or g(c, "facts.customer_base") is not None,
    "B85": lambda pr, c: "marketing" in pr["scenes"] or g(c, "facts.rivals") is not None,
    "B81": lambda pr, c: pr["unit"] or g(c, "facts.fit") is not None,
    "B83": lambda pr, c: bool({"new_business", "startup", "marketing"} & set(pr["scenes"])) or g(c, "facts.product_cycle") is not None,
    "B82": lambda pr, c: pr["unit"] or "startup" in pr["scenes"] or g(c, "facts.fit") is not None,
    # a unit funded by its parent has a funding horizon (B78), not a startup's cash runway
    "B35": lambda pr, c: not (pr["unit"] and "startup" not in pr["scenes"] and g(c, "facts.funding") is None),
    **{c: (lambda pr, c: pr["unit"]) for c in ("B78", "B79", "B80")},
    "B77": lambda pr, c: pr["industry"],
    **{c: (lambda pr, c: pr["primary"]) for c in ("B68", "B69", "B70", "B71", "B72", "B73")},
    # a farm or fishery sells into a national or world market: price (B69), not a local driver, is the demand risk,
    # unless the case models a driver or states a volume plan
    "B61": lambda pr, c: (g(c, "facts.demand.driver") is not None or g(c, "facts.demand.plan") is not None) if pr["primary"] else
                         (pr["local"] or g(c, "facts.demand") is not None or (pr["small"] and pr["venture_type"] != "sole_proprietor")),
    "B62": lambda pr, c: pr["local"] or g(c, "facts.demand.market") is not None,
    "B66": lambda pr, c: pr["local"] or g(c, "facts.location") is not None,
    "B63": lambda pr, c: pr["public_funding"] or g(c, "facts.funding_mix") is not None,
    "B67": lambda pr, c: pr["public_funding"] or g(c, "facts.labour") is not None,
    "B64": lambda pr, c: pr["welfare"] or pr["religious"] or pr["public_funding"] or g(c, "facts.governance") is not None,
    "B65": lambda pr, c: pr["family"] or pr["religious"] or g(c, "facts.owner_comp") is not None,
    **{k: (lambda pr, c: pr["tech"]) for k in ("B37", "B38", "B40", "B41", "B42")},
    **{k: (lambda pr, c: pr["tech"] or pr["digital"] or "marketing" in pr["scenes"]) for k in ("B39", "B43", "B45")},  # landscape, other markets, free substitutes matter for software too
    "B15": lambda pr, c: pr["hardware"] or pr["oem"] or g(c, "facts.supply") is not None or bool(g(c, "facts.single_source")),
    # markets alone raise product and chemical rules only for things that are made and shipped
    "B44": lambda pr, c: pr["tech"] or bool(g(c, "facts.technology.tags")) or ((pr["hardware"] or pr["oem"]) and bool(c.get("markets") or g(c, "facts.markets"))),
}
SOLO_SKIP = {"B6", "B19", "B20", "B23", "B57", "B65"}  # team, dissent and workforce checks do not apply to a one-person business
LOSS_TO_REVENUE = 10.0  # net loss above 10x revenue puts going concern in doubt (assumption)
OVERSHOOT = 3.0  # ours better than the need by more than this factor = overshoot (assumption, after Bower & Christensen 1995)
EUPHEMISM = re.compile(r"optimi[sz]|rationali[sz]|harmoni[sz]|spec adjustment|value engineering|最適化|仕様見直し|合理化|適正化", re.I)


def empty(x) -> bool:
    """None, or a block whose values are all empty: {"cash": null} says no more than a missing block."""
    if isinstance(x, dict):
        return all(empty(v) for v in x.values())
    if isinstance(x, list):
        return not x
    return x is None


def g(d: dict, path: str, default=None):
    for p in path.split("."):
        if not isinstance(d, dict) or p not in d:
            return default
        d = d[p]
    return d


def rules(case: dict, m: dict | None) -> dict[str, tuple[bool, str]]:
    """issue -> (hit, evidence). Missing information for a gate counts as a hit: the case lacks it."""
    f, src = case.get("facts", {}), case.get("sources", {})
    r: dict[str, tuple[bool, str]] = {}
    ev = f.get("customer_evidence") or []
    r["B1"] = (not ev, "no customer evidence listed" if not ev else f"{len(ev)} evidence items")
    meth = g(f, "pricing.method")
    r["B2"] = (meth in (None, "cost_plus"), f"pricing method: {meth or 'missing'}")
    ue = f.get("unit_economics") or {}
    miss = [k for k in ("price", "unit_cost", "volume") if ue.get(k) is None]
    unsourced = [k for k in ("price", "unit_cost", "volume") if ue.get(k) is not None and not ue.get(f"{k}_source")]
    r["B3"] = (bool(miss or unsourced), f"missing {miss}, unsourced {unsourced}" if miss or unsourced else "price, cost, volume sourced")
    alloc, variants = g(f, "costing.allocation"), g(f, "costing.variants", 1)
    r["B4"] = (alloc == "volume_based" and variants > 1, f"allocation {alloc or 'unknown'}, {variants} variants")
    types = [s.get("type") for s in src.values() if isinstance(s, dict)]
    share = (types.count("assumption") / len(types)) if types else 1.0
    r["B5"] = (share >= 0.5, f"{share:.0%} of {len(types)} sources are assumptions")
    team = g(f, "team.evidence") or []
    r["B6"] = (not team, f"{len(team)} team evidence items")
    fe = f.get("front_end") or {}
    skipped = [k for k in ("market_study", "screening", "preliminary_market_assessment") if not fe.get(k)]
    r["B7"] = (bool(skipped), f"skipped: {skipped}" if skipped else "front-end steps done")
    pt, sc = f.get("product_type"), f.get("supply_chain")
    mismatch = (pt == "functional" and sc == "responsive") or (pt == "innovative" and sc == "efficient")
    r["B9"] = (mismatch or pt is None or sc is None, f"product {pt}, chain {sc}")
    ramp = f.get("ramp") or {}
    r["B10"] = (ramp.get("priority") == "capacity" or not ramp.get("yield_plan"), f"ramp priority {ramp.get('priority')}, yield plan {bool(ramp.get('yield_plan'))}")
    if m:
        r["B11"] = (bool(m["mean_fails"]), f"design mean misses limit: {m['mean_fails']}" if m["mean_fails"] else "every design mean meets its limit")
        over = m["headroom"] is not None and m["headroom"] < 0
        r["B12"] = (over, f"quote {m['our_price']} vs target {m['target_price']} {m['currency']}")
        r["B13"] = (bool(m["below_required"]), f"Cpk below {m['cpk_required']}: {m['below_required']} (min {m['min_cpk']}); sweet spot within target ≈ {m['sweet_cpk']}")
    else:
        for code in ("B11", "B12", "B13"):
            r[code] = (True, "no requirements with mean and spread, or no target price (oem block missing)")
    cont = g(case, "oem.quote.change_contingency")
    r["B14"] = (not cont, f"change contingency: {cont or 'none'}")
    ss = f.get("single_source") or []
    r["B15"] = (any(not s.get("mitigation") for s in ss), f"{sum(1 for s in ss if not s.get('mitigation'))} unmitigated of {len(ss)}")
    promo = g(f, "pricing.promotion_share", 0) or 0
    r["B16"] = (promo >= 0.3, f"promotion share {promo:.0%} (threshold 30%, assumption)")
    syn = g(f, "ma.synergies") or []
    r["B17"] = (not syn or any(not s.get("source") for s in syn), f"{sum(1 for s in syn if not s.get('source'))} of {len(syn)} synergies unsourced")
    integ = g(f, "ma.integration") or {}
    gaps = [k for k in ("key_people", "identity", "customers") if not integ.get(k)]
    r["B18"] = (bool(gaps), f"integration plan missing: {gaps}" if gaps else "people, identity, customers planned")
    dec = f.get("decisions") or []
    hidden = [d.get("text", "")[:40] for d in dec if d.get("changes_spec") and not d.get("customer_impact")]
    worded = [d.get("text", "")[:40] for d in dec if d.get("changes_spec") and EUPHEMISM.search(d.get("text", "")) and not d.get("customer_impact")]
    r["B19"] = (bool(hidden), f"spec changes without customer impact: {hidden}; euphemistic: {worded}" if hidden else "spec changes state customer impact")
    dis = g(f, "review.dissent_recorded")
    r["B20"] = (not dis, f"dissent recorded: {bool(dis)}")
    port = f.get("portfolio") or {}
    r["B21"] = (port.get("active", 0) > port.get("capacity", 1e9), f"{port.get('active')} active vs capacity {port.get('capacity')}")
    regs = f.get("regulations") or []
    r["B22"] = (any(not x.get("plan") for x in regs), f"{sum(1 for x in regs if not x.get('plan'))} of {len(regs)} without plan")
    exps = f.get("experiments") or []
    r["B23"] = (not exps or any(not x.get("pass_line") for x in exps), f"{len(exps)} experiments, {sum(1 for x in exps if not x.get('pass_line'))} without pass line")
    ip = f.get("ip") or {}
    why = []
    if (ip.get("families") or 0) <= 1:
        why.append(f"{ip.get('families', 0)} patent family")
    if ip.get("international_market") and not ip.get("pct") and len(ip.get("countries") or []) < 2:
        why.append("international market but no PCT or foreign filings")
    lic = ip.get("licence")
    if lic is not None and not lic.get("exclusive"):
        why.append(f"licence exclusive: {lic.get('exclusive')}, field: {lic.get('field')}")
    if not ip.get("fto"):
        why.append("no freedom-to-operate check")
    r["B34"] = (bool(why), "; ".join(why) if why else "families, countries, licence and freedom to operate covered")
    vc, ca = f.get("value_capture") or [], f.get("complementary_assets") or []
    # A filed patent or a licence is not value capture by itself: with a thin patent position it needs
    # complementary assets (manufacturing, channel, qualification, data) the imitator lacks (Teece 1986).
    r["B8"] = (not vc or (bool(why) and not ca),
               f"value capture: {vc or 'none stated'}; complementary assets: {ca or 'none stated'}" + ("; patent position thin or not public (B34)" if why else ""))
    tech = f.get("technology") or {}
    alts = tech.get("alternatives") or []
    best = [a for a in alts if a.get("maturity") == "production"] or alts
    bms = tech.get("benchmarks") or []
    good = [b for b in bms if b.get("independent") and b.get("result") == "better" and b.get("against") in {a.get("name") for a in best}]
    r["B37"] = (not good, f"{len(bms)} benchmarks, {len(good)} independent wins against a production alternative "
                f"({', '.join(a.get('name', '?') for a in best[:4]) or 'no alternative named'})")
    kp = tech.get("key_parameter") or {}
    ours, need = kp.get("ours"), kp.get("need")
    subs = [a for a in alts if a.get("kind") == "substitute"]
    why38 = []
    if need is None:
        why38.append(f"application need for {kp.get('name', 'the key parameter')} not stated")
    elif ours is not None:
        ratio = (need / ours) if kp.get("smaller_is_better") else (ours / need)
        if ratio > OVERSHOOT and not kp.get("customer_pays_for_it"):
            why38.append(f"{kp.get('name')} {ours} vs need {need} {kp.get('unit', '')}: {ratio:.0f}x beyond need, no customer paying for it (overshoot)")
    if kp.get("cost_of_parameter") and not kp.get("cost_addressed"):
        why38.append(f"cost of the parameter not addressed: {kp['cost_of_parameter']}")
    r["B38"] = (bool(why38), "; ".join(why38) if why38 else f"{kp.get('name')} tied to need")
    # B45 needs no fact from the company: substitutes and bundling incumbents are the reviewer's research.
    strong = [a for a in subs if a.get("maturity") == "production"] + [a for a in alts if a.get("bundled_free")]
    names = list(dict.fromkeys(a.get("name", "?") for a in strong))
    r["B45"] = (bool(strong) and not tech.get("position_vs_substitutes"),
                f"{len(names)} production substitutes or free bundles ({', '.join(names[:4])}); position: {tech.get('position_vs_substitutes') or 'none stated'}"
                if strong else "no production substitute or free bundle found")
    if not subs and not alts:  # nothing researched is not the same as no substitute
        r["B45"] = (None, "substitutes and free bundles not researched (technology.alternatives)")
    regions = set(tech.get("regions_checked") or [])
    needed_regions = tech.get("regions_relevant") or REGIONS  # a domestic service may narrow this, with a reason
    kinds = {a.get("kind") for a in alts}
    why39 = []
    if len(alts) < 3:
        why39.append(f"{len(alts)} alternatives named (3 is an assumption)")
    if missing := [x for x in needed_regions if x not in regions]:
        why39.append(f"regions not checked: {missing}")
    if not {"other_process", "substitute"} <= kinds:
        why39.append(f"kinds missing: {sorted({'other_process', 'substitute'} - kinds)}")
    funded = [a.get("name") for a in alts if a.get("maturity") == "production" or a.get("funded")]
    r["B39"] = (bool(why39), "; ".join(why39) if why39 else f"{len(alts)} alternatives over {sorted(regions)}; funded or in production: {funded}")
    r.update(feasibility(f, kp, alts))
    r["B46"] = going_concern(f.get("status"))
    r.update(turnaround(f.get("turnaround") or {}))
    r.update(small_business(f))
    r.update(demand_model.judge(case))
    r.update(local_business.judge(case))
    r.update(primary.judge(case))
    r.update(business_model.judge(case))
    r.update(industry.judge(case))
    r.update(corporate_unit.judge(case))
    r.update(product_strategy.judge(case))
    r.update(public_backing.judge(case))
    r.update(relocation.judge(case))
    r.update(program.judge(case))
    r.update(it_portfolio.judge(case))
    st = f.get("status") or {}
    if st.get("_failed") and st.get("transfer_price") and st.get("capital_raised"):
        share = st["transfer_price"] / st["capital_raised"]
        # Value capture is measured by what the owners kept: a sale for a fraction of the capital is a failure of B8.
        r["B8"] = (True, f"business sold for {st['transfer_price']:,} against {st['capital_raised']:,} raised ({share:.0%}): owners did not capture the value; "
                   + r["B8"][1])
    tp = tech_panel.derive(case)
    high = [c["id"] for c in tp["concerns"] if c["severity"] == "high" and not c["addressed"]]
    untagged = not tp["concerns"] and f.get("venture_type") in ("deep_tech", "hardware", "software")
    r["B44"] = (bool(high) or untagged, f"{len(high)} high concerns open of {len(tp['concerns'])} derived from {tp['tags']}: {high}" if tp["concerns"]
                else "no materials, processes or domains tagged (facts.technology.tags): nothing to derive")
    fu = f.get("funding") or {}
    keys = ("cash", "monthly_burn", "months_to_revenue", "capex_to_scale")
    if any(fu.get(k) is None for k in keys):  # not known: a question outside-in, a finding inside (never a sign of distress by itself)
        r["B35"] = (None, f"missing: {[k for k in keys if fu.get(k) is None]}")
    else:
        need = fu["monthly_burn"] * fu["months_to_revenue"] + fu["capex_to_scale"]
        runway = fu["cash"] / fu["monthly_burn"] if fu["monthly_burn"] else float("inf")
        r["B35"] = (fu["cash"] < need, f"cash {fu['cash']:,} vs needed {need:,} to revenue at scale; runway {runway:.0f} months vs {fu['months_to_revenue']} to revenue")
    rt = f.get("retention") or {}
    ratio = (rt["clv"] / rt["cac"]) if rt.get("clv") and rt.get("cac") else None
    no_data = rt.get("churn_monthly") is None and rt.get("repeat_rate") is None
    r["B36"] = (no_data or (ratio is not None and ratio < 3), f"churn/month {rt.get('churn_monthly')}, repeat rate {rt.get('repeat_rate')}, CLV/CAC {ratio if ratio is None else round(ratio, 1)} (3 is an assumption)")
    ai = case.get("ai")
    if ai is not None:
        v, df, ac, gv, ev = ai.get("vendor") or {}, ai.get("data_flow") or {}, ai.get("access") or {}, ai.get("governance") or {}, ai.get("evaluation") or {}
        wrapper = v.get("model_origin") == "third_party_api" and v.get("role") == "vendor"
        r["B25"] = (wrapper and not v.get("added_value"), f"vendor model: {v.get('model_origin')}, added value: {v.get('added_value') or 'none stated'}" if v else "no vendor")
        pr = ai.get("prices") or {}
        r["B26"] = (not ai.get("tco") or not pr.get("date") or not pr.get("source"), f"TCO: {bool(ai.get('tco'))}, prices dated {pr.get('date')}, source {pr.get('source')}")
        need = [k for k in ("processing_region", "retention_days", "training_opt_out", "subprocessors_listed") if df.get(k) in (None, False, "", "unknown")]
        r["B27"] = (df.get("leaves_company", True) and bool(need), f"data leaves company: {df.get('leaves_company', 'unknown')}; unanswered: {need}")
        acc = [k for k in ("least_privilege", "human_approval_for_actions") if not ac.get(k)]
        if ac.get("untrusted_input", True) and not ac.get("injection_tested"):
            acc.append("injection_tested")
        r["B28"] = (bool(acc), f"missing: {acc}" if acc else "least privilege, approval and injection test in place")
        gmiss = [k for k in ("owner", "policy", "logs", "incident_plan", "approved_tools") if not gv.get(k)]
        r["B29"] = (bool(gmiss), f"governance missing: {gmiss}" if gmiss else "owner, policy, logs, incident plan, approved tools")
        r["B30"] = (not (v.get("exit_plan") and v.get("data_export")), f"exit plan {bool(v.get('exit_plan'))}, data export {bool(v.get('data_export'))}")
        r["B31"] = (not ev.get("own_task_eval") or (ev.get("n_cases") or 0) < 30, f"own-task evaluation {bool(ev.get('own_task_eval'))}, cases {ev.get('n_cases')} (30 is an assumption)")
        r["B32"] = (not ai.get("model_change_plan"), f"model/price change plan: {ai.get('model_change_plan') or 'none'}")
        r["B33"] = (not ai.get("skills_retained"), f"know-how kept in house: {ai.get('skills_retained') or 'not stated'}")
    r["B24"] = (variants > 1 and not g(f, "costing.variant_fixed_cost_covered"), f"{variants} variants, fixed cost covered: {bool(g(f, 'costing.variant_fixed_cost_covered'))}")
    return r


def required_mechanisms(rel: dict, kp: dict) -> list[str]:
    """Failure mechanisms a reliability plan must cover, derived from materials, loop and geometry (references/reliability.md)."""
    mats = set(rel.get("materials") or []) | set(rel.get("loop_materials") or [])
    need = []
    metals = [m for m in mats if m in ("copper", "aluminium", "stainless", "nickel", "silver", "titanium") or m.startswith("metal:")]
    if rel.get("wetted") and len(set(metals)) >= 2:
        need.append("galvanic")
    if rel.get("wetted"):
        need += ["erosion_corrosion", "leak_hermeticity"]
    pairs = [(a, b) for a in rel.get("materials") or [] for b in rel.get("mates_with") or [] if a in CTE and b in CTE]
    if any(abs(CTE[a] - CTE[b]) >= CTE_GAP for a, b in pairs) or rel.get("thermal_cycling"):
        need.append("thermal_fatigue")
    feat = rel.get("feature_um", kp.get("ours") if kp.get("smaller_is_better") else None)
    if feat is not None and feat <= FINE:
        need += ["clogging_fouling"] if rel.get("wetted") else []
        need += ["electrochemical_migration"] if rel.get("bias_voltage") else []
    if rel.get("additive"):
        need.append("porosity_residue")
    return list(dict.fromkeys(need))


def feasibility(f: dict, kp: dict, alts: list) -> dict[str, tuple[bool, str]]:
    """B40 reliability, B41 cost and productivity, B42 supply, B43 alternative markets."""
    r: dict[str, tuple[bool, str]] = {}
    rel = f.get("reliability") or {}
    req = required_mechanisms(rel, kp)
    done = {m.get("name"): m for m in rel.get("mechanisms") or []}
    open_m = [m for m in req if m not in done or done[m].get("result") != "pass"]
    why = [f"not shown: {open_m}"] if open_m else []
    if not rel:
        why = ["no reliability data"]
    w, rate, life = rel.get("wall_um"), rel.get("corrosion_um_per_year"), rel.get("life_years")
    if w and rate and life:
        est = w / rate
        if est < life * LIFE_SAFETY:
            why.append(f"corrosion life ≈ {est:.1f} y ({w} um / {rate} um/y) < {LIFE_SAFETY:g} × {life} y required")
    r["B40"] = (bool(why), "; ".join(why) if why else f"mechanisms covered: {req}")
    mf = f.get("manufacturing") or {}
    miss = [k for k in ("cost_per_unit", "throughput_per_month", "yield") if mf.get(k) is None]
    why = [f"missing: {miss}"] if miss else []
    alt_cost = {k: v for k, v in (mf.get("alternative_costs") or {}).items() if v is not None}
    if mf.get("cost_per_unit") is not None and alt_cost:
        cheapest = min(alt_cost, key=alt_cost.get)
        if mf["cost_per_unit"] > alt_cost[cheapest] and not mf.get("premium_justified"):
            why.append(f"cost {mf['cost_per_unit']} above {cheapest} {alt_cost[cheapest]} without a justified premium")
    elif not alt_cost:
        why.append("no cost of any alternative")
    if mf.get("mrl") is not None and mf["mrl"] < 6:
        why.append(f"manufacturing readiness level {mf['mrl']} < 6 (assumption)")
    r["B41"] = (bool(why), "; ".join(why) if why else f"cost {mf.get('cost_per_unit')}, {mf.get('throughput_per_month')}/month, yield {mf.get('yield')}")
    su = f.get("supply") or {}
    sites = [x for x in su.get("sites") or [] if x.get("status") == "operating"]
    why = []
    if not sites:
        why.append("no operating production site")
    elif len(sites) == 1 and not su.get("second_site_plan"):
        why.append(f"one site ({sites[0].get('location')}) without a second-site plan")
    for ci in su.get("critical_inputs") or []:
        if (ci.get("sources", 1) <= 1 or len(ci.get("countries") or []) <= 1) and not ci.get("mitigation"):
            why.append(f"{ci.get('name')}: {ci.get('sources', 1)} source(s) in {ci.get('countries')} without mitigation")
    if not su.get("critical_inputs"):
        why.append("critical inputs not listed")
    r["B42"] = (bool(why), "; ".join(why) if why else f"{len(sites)} sites; critical inputs mitigated")
    opts = f.get("options") or []
    r["B43"] = (len(opts) < 2, f"{len(opts)} alternative markets assessed (2 is an assumption)")
    return r


def turnaround(t: dict) -> dict[str, tuple[bool, str]]:
    """B47-B51: is the recovery real, on time, funded, sold, and does it leave a future (references/turnaround.md)."""
    r: dict[str, tuple[bool, str]] = {}
    pr = t.get("profit") or {}
    rep_op, offs = pr.get("reported_op"), pr.get("one_offs") or []
    one = sum(o.get("amount", 0) for o in offs)
    if rep_op is None:
        r["B47"] = (True, "reported profit not given")
    else:
        under = rep_op - one
        share = one / rep_op if rep_op > 0 else float("inf") if one > 0 else 0.0
        unq = pr.get("one_offs_unquantified") or []
        r["B47"] = (under <= 0 or share >= ONE_OFF_SHARE or bool(unq),
                    f"reported {rep_op:,}, one-offs {one:,} ({', '.join(o.get('name', '?') for o in offs) or 'none listed'}), underlying {under:,}"
                    + (f"; one-offs named but not quantified: {', '.join(unq)} (underlying profit cannot be shown)" if unq else ""))
    co = t.get("cost") or {}
    tgt, ach, el = co.get("target"), co.get("achieved"), (t.get("plan") or {}).get("elapsed_share")
    why = []
    if not tgt or ach is None:
        why.append("target or achieved savings missing")
    else:
        if el is not None and ach / tgt < el - COST_LAG:
            why.append(f"{ach / tgt:.0%} of savings at {el:.0%} of the plan")
        if co.get("from_deferral") and co["from_deferral"] / max(ach, 1e-9) > DEFERRAL_SHARE:
            why.append(f"{co['from_deferral'] / ach:.0%} of savings from deferring investment or specification")
    r["B48"] = (bool(why), "; ".join(why) or f"{ach:,} of {tgt:,} saved" + (f" at {el:.0%} of the plan" if el is not None else ""))
    lq = t.get("liquidity") or {}
    if lq.get("cash") is None:
        r["B49"] = (True, "cash not given")
    else:
        need = 2 * max(0, -(lq.get("fcf_annual") or 0)) + (lq.get("maturities_24m") or 0)
        have = lq["cash"] + (lq.get("undrawn_lines") or 0)
        cover = have / need if need else float("inf")
        r["B49"] = (cover < LIQUIDITY_COVER, f"cash and lines {have:,} cover two years of burn plus 24-month maturities {need:,} {cover:.1f}x"
                    + ("" if "maturities_24m" in lq else "; maturities not given"))
    vo = t.get("volume") or {}
    why = []
    ini, cur = vo.get("initial_guidance"), vo.get("current_guidance")
    if ini and cur and (ini - cur) / ini >= VOLUME_CUT:
        why.append(f"volume guidance cut {(ini - cur) / ini:.1%} ({ini:,} to {cur:,})")
    if vo.get("revisions_down"):
        why.append(f"volume guidance revised down {vo['revisions_down']} time(s){': ' + vo['revision_note'] if vo.get('revision_note') else ''}")
    pl = t.get("pipeline") or {}
    if pl.get("lineup_age_years") and pl["lineup_age_years"] > LINEUP_AGE:
        why.append(f"average line-up age {pl['lineup_age_years']} years")
    for m, sh in (vo.get("market_exposure") or {}).items():
        if sh.get("trend") == "down":
            why.append(f"{m} sales falling ({sh.get('note', '')})")
    if not vo:
        why.append("volume guidance not given")
    r["B50"] = (bool(why), "; ".join(why) or "volume guidance held; line-up current")
    why = []
    if pl.get("paused_programs") and not pl.get("restart_plan"):
        why.append(f"paused: {pl['paused_programs']}; no restart plan")
    if pl.get("engineering_cut_share") and not pl.get("restart_plan"):
        why.append(f"engineering headcount cut {pl['engineering_cut_share']:.0%}")
    r["B51"] = (bool(why), "; ".join(why) or "development continues or restart planned")
    po = t.get("portfolio") or {}
    why = []
    if po.get("models_after") is not None and po.get("models_before") and po["models_after"] < po["models_before"]:
        if po.get("volume_transfer") is None:
            why.append(f"{po['models_before'] - po['models_after']} models cut; share of their volume expected to move to remaining models not stated")
        elif po["volume_transfer"] < 0.5:
            why.append(f"only {po['volume_transfer']:.0%} of the cut models' volume expected to transfer")
    if po and not po.get("growth_coverage"):
        why.append("coverage of growing segments (by market and powertrain) not stated")
    if po.get("powertrains_per_model_up") and not po.get("variant_cost"):
        why.append("more powertrains per model move complexity from models into variants; variant cost not shown (see B4)")
    r["B52"] = (bool(why), "; ".join(why) or "transfer, coverage and variant cost stated")
    return r


def small_business(f: dict) -> dict[str, tuple[bool, str]]:
    """B53-B60: what sinks small firms and sole proprietors (references/small_business.md)."""
    r: dict[str, tuple[bool, str]] = {}
    sm = f.get("small") or {}
    kp = sm.get("key_person") or {}
    why = [x for x, bad in (("no deputy", not kp.get("deputy")), ("know-how not written down", not kp.get("documented"))) if bad]
    r["B53"] = (bool(why), f"{kp.get('who', 'owner')}: " + ("; ".join(why) or "deputy and documentation in place"))
    cu = f.get("customers") or {}
    why = []
    for k, lim, label in (("top1_share", TOP1, "largest customer"), ("top3_share", TOP3, "top three customers"), ("investor_revenue_share", INVESTOR_REV, "revenue from investors")):
        if cu.get(k) is not None and cu[k] > lim:
            why.append(f"{label} {cu[k]:.0%} (limit {lim:.0%}, assumption)")
    if not any(cu.get(k) is not None for k in ("top1_share", "top3_share", "investor_revenue_share")):
        why.append("customer shares not given" + (f" ({cu['note']})" if cu.get("note") else ""))
    fmt = lambda v: f"{v:.0%}" if v is not None else "?"
    r["B54"] = (bool(why), "; ".join(why) or f"largest {fmt(cu.get('top1_share'))}, top three {fmt(cu.get('top3_share'))}")
    su = sm.get("succession") or {}
    why = []
    if not su.get("successor") and (su.get("owner_age") is None or su["owner_age"] >= OWNER_AGE):
        why.append("no successor" + (f" at owner age {su['owner_age']}" if su.get("owner_age") else ", owner age not given"))
    if su.get("personal_guarantee"):
        why.append("owner's personal guarantee on loans (a common block to handing over)")
    r["B55"] = (bool(why), "; ".join(why) or f"successor: {su.get('successor')}")
    pt = sm.get("pass_through") or {}
    sh = pt.get("passed_share")
    r["B56"] = (sh is None or sh < PASS_THROUGH, f"passed on {sh:.0%} of cost increases" if sh is not None else "pass-through not known")
    wf = sm.get("workforce") or {}
    old, plan = wf.get("age_60_plus_share"), wf.get("transfer_plan")
    r["B57"] = (old is not None and old > OLD_WORKFORCE and not plan, f"staff aged 60+ {old:.0%}; transfer plan: {plan or 'none'}" if old is not None else "age structure not given")
    ch = f.get("channels") or {}
    top = ch.get("top_channel_share")
    r["B58"] = (top is not None and top > TOP_CHANNEL, f"{ch.get('top_channel', 'top channel')} {top:.0%} of sales" + ("; terms can change unilaterally" if ch.get("unilateral_terms") else "") if top is not None else "channel shares not given")
    ow = f.get("owner") or {}
    why = []
    if ow.get("profit_annual") is not None and ow.get("hours_per_week"):
        hourly = ow["profit_annual"] / (ow["hours_per_week"] * 52)
        if ow.get("target_hourly") and hourly < ow["target_hourly"]:
            why.append(f"owner earns {hourly:,.0f} per hour against {ow['target_hourly']:,} (before social insurance and tax, after all hours worked)")
        if ow["hours_per_week"] > MAX_HOURS:
            why.append(f"{ow['hours_per_week']} hours a week")
    elif ow:
        why.append("owner's profit or hours not given")
    r["B59"] = (bool(why), "; ".join(why) or "owner's hourly pay and hours within limits")
    wc = f.get("working_capital") or {}
    if wc:
        ccc = (wc.get("inventory_days") or 0) + (wc.get("receivable_days") or 0) - (wc.get("payable_days") or 0)
        why = []
        if ccc > CCC_LIMIT:
            why.append(f"cash conversion cycle {ccc} days")
        if wc.get("cash_days") is not None and ccc > wc["cash_days"]:
            why.append(f"longer than the {wc['cash_days']} days of costs the cash covers")
        r["B60"] = (bool(why), "; ".join(why) or f"cash conversion cycle {ccc} days")
    else:
        r["B60"] = (True, "working capital not given")
    return r


def going_concern(st: dict | None) -> tuple[bool, str]:
    """B46. Failed: default, liquidation, business sold, or restructuring with negative net assets. In doubt: other
    distress. Not checked counts as a hit: credit reports, gazette notices and filed accounts are public (signals.md)."""
    if not st or not st.get("checked"):
        return True, "not checked: search credit research (TSR, Teikoku Databank), gazette notices (capital reduction, merger, dissolution) and filed accounts"
    why = []
    for k, label in (("default", "payment default"), ("restructuring", "restructuring"), ("liquidation", "liquidation"),
                     ("business_transferred_to", "business transferred to")):
        if st.get(k):
            why.append(f"{label}: {st[k]}" if not isinstance(st[k], bool) else label)
    na, rev, loss = st.get("net_assets"), st.get("revenue"), st.get("net_loss")
    if na is not None and na < 0:
        why.append(f"net assets {na:,} (insolvent on the balance sheet)")
    if rev is not None and loss and loss > LOSS_TO_REVENUE * max(rev, 1e-9):
        why.append(f"net loss {loss:,} = {loss / max(rev, 1e-9):.0f}x revenue {rev:,}")
    if st.get("rating") and not st["rating"].strip().startswith(INVESTMENT):  # first agency listed
        why.append(f"speculative-grade rating {st['rating']}")
    if st.get("capital_reduction_to_cover_deficit"):
        why.append("capital reduction to cover a deficit")
    failed = bool(st.get("default") or st.get("liquidation") or st.get("business_transferred_to")
                  or (st.get("restructuring") and na is not None and na < 0))
    st["_failed"] = failed
    return bool(why), ("FAILED: " if failed else "in doubt: " if why else "") + ("; ".join(why) or f"no distress found ({', '.join(st.get('sources', []))})")


def rank_options(case: dict) -> list[dict]:
    """Where the key parameter is needed: options whose need lies between ours and OVERSHOOT x ours come first."""
    kp = g(case, "facts.technology.key_parameter") or {}
    ours, small = kp.get("ours"), kp.get("smaller_is_better")
    order = {"needed": 0, "unknown need": 1, "overshoot": 2, "insufficient": 3}
    comp = {"low": 0, "medium": 1, "high": 2}
    out = []
    for o in g(case, "facts.options") or []:
        need = o.get("need")
        if need is None or ours is None:
            fit = "unknown need"
        else:
            ratio = (need / ours) if small else (ours / need)
            fit = "insufficient" if ratio < 1 else ("needed" if ratio <= OVERSHOOT else "overshoot")
        out.append({**o, "fit": fit})
    return sorted(out, key=lambda o: (order[o["fit"]], comp.get(o.get("competition"), 1)))


def score(case: dict, roster: dict) -> dict:
    scene = case["scene"]
    scenes = [scene, *case.get("also_scenes", [])]
    if any(sc not in SCENES for sc in scenes):
        raise SystemExit(f"scene and also_scenes must be in {SCENES}")
    m = margin_analyse(case) if "oem" in scenes and g(case, "oem.requirements") else None
    exclude = set(case.get("exclude_roster", []))
    has_ai = case.get("ai") is not None
    solo = g(case, "facts.venture_type") == "sole_proprietor"
    prof = cast_mod.profile(case)
    gated = {c for c, gate in GATES.items() if not gate(prof, case)}
    applicable = {c for c in TITLES if (any(sc in APPLIES[c] for sc in scenes) or (c in AI_CODES and has_ai))
                  and not (solo and c in SOLO_SKIP) and c not in gated}
    selection = cast_mod.choose(case, [p for p in roster["personas"] if p["id"] not in exclude], applicable)
    cast = list(selection["cast"])
    panel = tech_panel.derive(case)
    if (prof["relocation"] or prof["program"] or prof["it"]) and not (prof["tech"] or prof["hardware"] or g(case, "facts.technology.tags")):
        panel = {**panel, "panel": [], "concerns": []}  # moving a site or running a programme raises no materials questions unless the case tags them
    cast += [p for p in panel["panel"] if p["id"] not in exclude]  # technical panel joins every scene its concerns touch
    res = rules(case, m)
    issues, passed = [], []
    for code, (hit, evid) in res.items():
        if (g(case, "facts.venture_type") == "sole_proprietor" and code in SOLO_SKIP) or code in gated:
            continue
        if not any(sc in APPLIES[code] for sc in scenes) and not (code in AI_CODES and case.get("ai") is not None):
            continue
        who = [p for p in cast if code in p["likely_issues"]]
        use = sum(p["weight"] for p in who if p["stance"] != "guard")
        risk = sum(p["weight"] for p in who if p["stance"] == "guard")
        row = {"code": code, "title": TITLES[code], "evidence": plain(evid), "personas": [p["id"] for p in who], "use": use, "risk": risk, "score": use + risk}
        if (code in ("B39", "B43") and (case.get("perspective") == "outside_in" or g(case, "facts.self.role") == "worker")
                and not (g(case, "facts.technology.alternatives") if code == "B39" else g(case, "facts.options"))):
            hit, evid = None, ("reviewer's homework: research the competitors, other processes and substitutes in all regions" if code == "B39"
                               else "proposer's homework: list markets or paths where the offer is actually needed")
        if hit is None:  # the rule could only say "not known": a question outside-in, a finding inside
            row["not_known"] = True
        (issues if hit or hit is None else passed).append(row)
    # a worker reviewing their own employer sees no more internal figures than an outsider: missing facts are questions
    asking = case.get("perspective") == "outside_in" or (case.get("perspective") == "self" and g(case, "facts.self.role") == "worker")
    if asking:
        absent = lambda code: any(empty(g(case, path)) for path in NEEDS.get(code, []))  # noqa: E731
        unknown = [i for i in issues + passed if (NEEDS.get(i["code"]) and absent(i["code"])) or i.get("not_known")]
        issues = [i for i in issues if i not in unknown]
        passed = [i for i in passed if i not in unknown]
    else:
        unknown = []
    gfit = {p["id"]: (cast_mod.group_fit(p["group"], prof)[0], p["group"] in cast_mod.BUSINESS_GROUPS) for p in cast if p.get("group")}
    for u in unknown:  # how central the people who ask it are to this business (cast.md)
        u["fit"] = max((gfit.get(pid, (1.0, False))[0] for pid in u["personas"]), default=0.0)
        u["business"] = any(gfit.get(pid, (0, False))[1] and gfit[pid][0] >= 1.5 for pid in u["personas"])
    unknown.sort(key=lambda x: -x["score"])
    issues.sort(key=lambda x: -x["score"])
    orphans = [i["code"] for i in issues if not i["personas"]]
    verdicts = []
    failed = bool((g(case, "facts.status") or {}).get("_failed"))
    hit_codes = {i["code"] for i in issues}  # unknowns are questions, not concerns
    unknown_codes = {u["code"] for u in unknown}
    for p in cast:
        mine = [c for c in p["likely_issues"] if c in hit_codes]
        if p["stance"] == "guard":
            v = "exploits" if mine else "no opening"
        elif p["stance"] == "proposer":
            v = "propose alternatives" if mine else "no change"
        else:
            v = "kill" if (any(c in ("B11", "B12", "B13") for c in mine) or (failed and "B46" in mine)) and p["stance"] == "decider" else ("hold" if mine else "go")
        asks = [c for c in p["likely_issues"] if c in unknown_codes]
        leaning = [c for c in asks if infer(c, g(case, "facts.signals") or [])["status"] in ("likely issue", "issue (event)")]
        if v == "go" and leaning:
            v = "hold (inferred)"
        elif v in ("go", "no change") and asks:
            v = "ask first"
        elif v == "no opening" and asks:
            v = "unknown"
        verdicts.append({"id": p["id"], "title": p["title"], "stance": p["stance"], "weight": p["weight"], "verdict": v,
                         "concerns": mine + [f"?{c}" for c in asks], "criteria": p["criteria"]})
    out = {"scene": "+".join(scenes), "stage": case.get("stage"), "name": case.get("name"), "cast": len(cast), "issues": issues, "passed": passed, "verdicts": verdicts, "margin": m, "orphans": orphans,
            "unknown": unknown, "perspective": case.get("perspective", "inside"),
            "signals": g(case, "facts.signals") or [], "venture_type": g(case, "facts.venture_type"),
            "options": rank_options(case), "tech_panel": panel, "going_concern_failed": failed, "selection": selection, "industry_critical": industry.critical(case) if "B77" not in gated else [], "case_warnings": case_warnings(case), "local_thresholds": local_business.thresholds(case), "gate_hints": gate_hints(case, gated & {c for c in TITLES if any(sc in APPLIES[c] for sc in scenes)}),
            "groups": roster.get("groups", {}), "mechanisms": required_mechanisms(g(case, "facts.reliability") or {}, g(case, "facts.technology.key_parameter") or {})}
    out["evaluation"] = evaluate(out)
    out["_b86"] = any(i["code"] == "B86" and not i.get("not_known") for i in issues)
    out["remedies"] = remedies.options(out, case)  # what can be done; ranked by the state, not by preference
    st = g(case, "facts.status") or {}
    out["evaluation"]["overall"] = overall(out["evaluation"], failed, st.get("business_transferred_to"),
                                           next((i["evidence"] for i in issues if i["code"] == "B46"), None))
    crit = industry.critical(case) if "B77" not in gated else []
    if crit and not failed:  # a regulatory minimum breached can end the business whatever else looks fine
        out["evaluation"]["overall"] = {"verdict": "knock-out (regulatory minimum breached)", "reason": ", ".join(crit),
                                        "text": "Below a regulatory minimum the supervisor can restrict or close the business; nothing else in the review offsets that."}
    if any(sc in APPLIES["B46"] for sc in scenes) and "B46" not in gated and not st.get("checked"):
        out["evaluation"]["overall"]["verdict"] += " (provisional: going concern not checked)"
        out["evaluation"]["overall"]["text"] = ("Check credit research, gazette notices and filed accounts before using this verdict (B46). "
                                                + out["evaluation"]["overall"]["text"])
    return out


# Clearing a question needs direct evidence; proxies may only raise concern (references/evaluation.md).
DIRECT = {"B47": {"filing"}, "B49": {"credit", "filing"}, "B46": {"credit", "filing"}, "B35": {"funding", "credit", "filing"}, "B3": {"funding", "customer"}, "B34": {"patent"}, "B13": {"customer", "quality"},
          "B1": {"customer"}, "B36": {"customer"}, "B10": {"quality", "facility"}, "B12": {"customer"},
          "B37": {"benchmark"}, "B38": {"customer", "benchmark"},
          "B40": {"reliability", "quality"}, "B41": {"cost", "quality"}, "B42": {"facility", "supply"}}
# Burden of proof: for these venture types the claimed technical edge is the company's to prove, so an
# open question in the technology dimension counts against it, not as neutral (references/evaluation.md).
BURDEN = {"deep_tech": {"B37", "B38", "B39", "B40", "B41", "B44"}, "hardware": {"B37", "B39", "B40", "B41", "B42", "B44"}}


STRENGTH_WORDS = {"low": 1, "weak": 1, "medium": 2, "moderate": 2, "high": 3, "strong": 3}


def strength(sg: dict) -> int:
    """A signal's weight: a number, or low / medium / high."""
    v = sg.get("strength", 1)
    if isinstance(v, str):
        return STRENGTH_WORDS.get(v.strip().lower(), 1)
    return v if isinstance(v, (int, float)) else 1


def infer(code: str, signals: list) -> dict:
    """Lean of the signals on one open question: likely issue, likely fine, or open; confidence by independent sources."""
    mine = [sg for sg in signals if code in sg.get("implies", [])]
    risk = sum(strength(sg) for sg in mine if sg.get("lean") == "risk")
    ok = sum(strength(sg) for sg in mine if sg.get("lean") == "ok")
    srcs = {sg.get("source") for sg in mine if sg.get("lean") in ("risk", "ok")}
    net = risk - ok
    status = "likely issue" if net >= 2 else ("likely fine" if net <= -2 else "open")
    if any(sg.get("confirmed") and sg.get("lean") == "risk" and sg.get("kind") in DIRECT.get(code, {sg.get("kind")}) for sg in mine):
        status = "issue (event)"  # it already happened (default, write-off, recall, restructuring): a fact, not a lean
    if status == "likely fine" and code in DIRECT and not any(
            sg.get("kind") in DIRECT[code] and sg.get("lean") == "ok" for sg in mine):
        status = "open"  # only proxies point the right way
    conf = "medium" if len(srcs) >= 2 and status != "open" else ("low" if mine else "none")
    return {"status": status, "confidence": conf, "risk": risk, "ok": ok, "sources": sorted(x for x in srcs if x)}


def evaluate(res: dict) -> dict:
    """Roll issues, passes, and inferred open questions into dimensions (references/evaluation.md)."""
    weight = {i["code"]: max(i["score"], 1) for i in res["issues"] + res["passed"] + res["unknown"]}
    state = {i["code"]: ("issue", "high") for i in res["issues"]}
    state.update({p["code"]: ("pass", "high") for p in res["passed"]})
    for u in res["unknown"]:
        inf = infer(u["code"], res["signals"])
        st = {"likely issue": "likely issue", "likely fine": "likely fine", "issue (event)": "issue"}.get(inf["status"], "open")
        state[u["code"]] = (st, "high" if st == "issue" else inf["confidence"])
    value = {"issue": -1.0, "likely issue": -0.5, "open": 0.0, "likely fine": 0.5, "pass": 1.0}
    if state.get("B46", ("",))[0] == "issue" and not res.get("going_concern_failed"):
        state["B46"] = ("likely issue", state["B46"][1])  # in doubt (e.g. speculative rating) weighs half of a failure
    res["events"] = sorted(c for c, (st, _) in state.items() if st == "issue" and c not in {i["code"] for i in res["issues"]})
    if state.get("B77", ("",))[0] == "issue" and not res.get("industry_critical"):
        state["B77"] = ("likely issue", state["B77"][1])  # an indicator off its usual range weighs half; a regulatory minimum is a knock-out (overall)
    burden = BURDEN.get(res.get("venture_type"), set())
    for c in burden:
        if state.get(c, ("",))[0] == "open":
            state[c] = ("open (burden)", state[c][1])
    value["open (burden)"] = -0.5
    dims = []
    for name, codes in DIMENSIONS.items():
        cs = [c for c in codes if c in state]
        if not cs:
            continue
        w = sum(weight[c] for c in cs)
        score = sum(value[state[c][0]] * weight[c] for c in cs) / w
        known = sum(weight[c] for c in cs if not state[c][0].startswith("open")) / w
        label = "unknown" if known < 0.34 else ("strong" if score >= 0.5 else "adequate" if score >= 0.1 else "weak" if score >= -0.5 else "critical")
        burdened = any(state[c][0] == "open (burden)" for c in cs)
        if burdened and known < 0.34:
            label = "weak" if score > -0.5 else "critical"  # unproven claims do not hide behind "unknown"
        conf = "high" if known >= 0.75 and all(state[c][1] in ("high", "medium") for c in cs if not state[c][0].startswith("open")) else ("medium" if known >= 0.5 else "low")
        dims.append({"dimension": name, "rating": label, "score": round(score, 2), "evidence": round(known, 2), "confidence": conf,
                     "codes": {c: state[c][0] for c in cs}})
    rated = [d for d in dims if d["rating"] != "unknown"]
    weakest = min(rated, key=lambda d: d["score"]) if rated else None
    good = [d for d in rated if d["rating"] in ("strong", "adequate")]
    strongest = max(good, key=lambda d: d["score"]) if good else None  # a weak dimension is never called the strongest
    swing = sorted((u for u in res["unknown"] if state[u["code"]][0].startswith(("open", "likely"))),
                   key=lambda u: -u["score"])[:3]
    return {"dimensions": dims, "weakest": weakest, "strongest": strongest, "swing": [u["code"] for u in swing], "events": res.get("events", [])}


def summary(res: dict) -> list[str]:
    """Three things that decide it, three questions to ask first, the strongest point: read before the tables."""
    ev = res.get("evaluation") or {}
    # a question whose answer a confirmed event already gives (a filing, a court record) decides it like an issue
    state = {c: st for d in ev.get("dimensions", []) for c, st in d["codes"].items()}
    events = [dict(u, evidence="confirmed event: " + "; ".join(sg.get("observation") or sg.get("reading", "") for sg in res.get("signals", [])
                                                             if sg.get("confirmed") and u["code"] in (sg.get("implies") or [])))
              for u in res["unknown"] if u["code"] in ev.get("events", [])]
    top = sorted(res["issues"] + events, key=lambda i: (i["code"] != "B46", -i["score"]))[:3]
    unknown = {u["code"]: u for u in res["unknown"]}
    # questions raised by the groups central to this business first, then by how much they would move the evaluation
    swing = {c: n for n, c in enumerate(ev.get("swing", []))}
    asks = sorted([u for u in res["unknown"] if u["code"] not in ev.get("events", [])], key=lambda u: (not u.get("business"), -u.get("fit", 1.0), swing.get(u["code"], 99), -u["score"]))[:3]
    out = ["## In short", ""]
    if res.get("case_warnings"):
        out += ["**Case warnings**: " + "; ".join(res["case_warnings"]) + ".", ""]
    if top:
        out.append("**What decides it**")
        out += [f"{n}. {i['title']} ({i['code']}): {i['evidence'][:180]}{'…' if len(i['evidence']) > 180 else ''}" for n, i in enumerate(top, 1)]
    else:
        out.append("**What decides it**: no issue confirmed from the information given; the questions below decide it.")
    if asks:
        out += ["", "**Ask first**"] + [f"{n}. {u['title']} ({u['code']})" + (f": {u['evidence'][:200]}{'…' if len(u['evidence']) > 200 else ''}" if u.get("not_known") else "")
                                        for n, u in enumerate(asks, 1)]
    if res.get("gate_hints"):
        out += ["", "**Left out, but the text mentions it**: " + "; ".join(f"{h['title']} ({h['code']}, \"{h['word']}\")" for h in res["gate_hints"])
                + ". These checks were not applied because the facts that open them are missing; add them (references/cast.md) or confirm they do not matter."]
    if ev.get("strongest"):
        out += ["", f"**Strongest**: {ev['strongest']['dimension']} ({ev['strongest']['rating']})."]
    out += ["", f"{len(res['issues'])} issues, {len(res['unknown'])} questions and {len(res['passed'])} passes in total; details in the appendix.", ""]
    return out


CORE = ("Market and customer", "Technology and differentiation", "Feasibility, cost and supply", "Value capture and IP", "Finance", "Turnaround", "Small business", "Demand and local market", "Governance and reputation", "Primary production", "Business model and trajectory", "Industry fundamentals", "Unit inside the company", "Fit, sourcing and product cycle", "Buyers and rivals", "Relocation and site consolidation", "New-business creation programme", "IT strategy and portfolio")


def overall(ev: dict, failed: bool, successor: str | None, b46: str | None) -> dict:
    """Knock-out first, then the weakest core dimensions. Never an average: one fatal flaw is not offset by strengths."""
    if failed:
        text = "The company has failed as a going concern; the dimension ratings below describe the business, not an investable entity."
        if successor:
            text += f" The business now sits with {successor}: review that entity as a separate case (new owner, capital, plan)."
        return {"verdict": "failed (going concern)", "reason": b46, "text": text}
    # A dimension that is critical mostly because claims are unproven (burden of proof) counts as unproven, not as failed.
    crit = [d["dimension"] for d in ev["dimensions"] if d["dimension"] in CORE and d["rating"] == "critical" and d["evidence"] >= 0.5]
    weak = [d["dimension"] for d in ev["dimensions"] if d["dimension"] in CORE and d["rating"] in ("weak", "critical") and d["dimension"] not in crit]
    core = [d for d in ev["dimensions"] if d["dimension"] in CORE]
    unknown = [d for d in core if d["rating"] == "unknown"]
    if core and len(unknown) / len(core) >= 0.75:  # three quarters of the core unknown (assumption)
        return {"verdict": "not enough evidence", "reason": f"{len(unknown)} of {len(core)} core dimensions unknown",
                "text": "Public information does not support a verdict; ask the swing questions first. No knock-out found is not the same as no problem."}
    if len(crit) >= 2:
        v = "not viable as is"
    elif crit:
        v = "critical gap"
    elif weak:
        v = "unproven"
    else:
        v = "no knock-out found"
    if v == "no knock-out found":
        return {"verdict": v, "reason": f"no core dimension rated weak or critical; {len(unknown)} of {len(core)} unknown",
                "text": "Not the same as no problem: the open questions below can still decide it."}
    return {"verdict": v, "reason": ", ".join(crit + weak), "text": "Weakest core dimensions decide; strengths elsewhere do not offset them."}


def to_md(res: dict, case: dict, lang: str) -> str:
    out = [f"# Persona review: {res['name']} (scene `{res['scene']}`, stage `{res['stage']}`, perspective `{res['perspective']}`)", "",
           "Estimate, not a decision. Personas are archetypes from the roster; they do not replace the real reviewers.", "",
           *([f"Venture type `{res['venture_type']}`: typical traps to look at first: {', '.join(TYPE_TRAPS.get(res['venture_type'], []))} (references/scenes.md).", ""] if res.get("venture_type") else []),
           *(["## Overall", "", f"**{res['evaluation']['overall']['verdict']}** — {res['evaluation']['overall']['text']} Reason: {res['evaluation']['overall']['reason']}", ""]
             if res.get("evaluation", {}).get("overall") else []),
           *summary(res),
           *([remedies.to_md(res["remedies"], case)] if res.get("remedies") and (res["perspective"] == "self" or res["remedies"]["state"] in ("declining", "distressed", "recovering") or res["scene"] in ("marketing",) or bool(res["remedies"].get("sourcing"))) else []),
           *([cast_mod.to_md(res["selection"], res.get("groups", {}), lang)] if res.get("selection") else [])]
    assumptions = ["## Assumptions", "", "| Assumption | Value | Status |", "|---|---|---|",
           "| weights | decider/target 3, reviewer 2, peripheral 1 (roster) | assumption (persona-weighted priority, after Pruitt & Grudin 2003) |",
           "| use / risk | guard personas count as risk | assumption |",
           "| missing information | counts as a hit for gate issues | rule (references/issues.md) |",
           "| B16 threshold | promotion share ≥ 30 % | assumption |"]
    if res["margin"]:
        assumptions.append(f"| capability required | Cpk ≥ {res['margin']['cpk_required']} | from the case (customer requirement) or assumption |")
    if res.get("local_thresholds"):
        th, origin = res["local_thresholds"]
        for k, v in th.items():
            if k in origin:
                assumptions.append(f"| {k} (local business) | {v} | set by {origin[k]} (default {local_business.DEFAULTS[k]}) |")
    for sid, s in case.get("sources", {}).items():
        if isinstance(s, dict) and s.get("type") == "assumption":
            assumptions.append(f"| {sid} | {s.get('text', '')} | assumption |")
    ev = res.get("evaluation") or {}
    if ev.get("dimensions"):
        out += ["", "## Evaluation", "",
                "Ratings combine confirmed issues and passes with inferred leans from signals (references/evaluation.md). An evaluation, not a decision; confidence says how much of it rests on evidence.", "",
                "| Dimension | Rating | Score (-1..1) | Evidence share | Confidence | Codes |", "|---|---|---|---|---|---|"]
        for d in ev["dimensions"]:
            out.append(f"| {d['dimension']} | **{d['rating']}** | {d['score']} | {d['evidence']:.0%} | {d['confidence']} | " + ", ".join(f"{c} {v}" for c, v in d["codes"].items()) + " |")
        if ev.get("strongest") and ev.get("weakest"):
            out += ["", f"Strongest: {ev['strongest']['dimension']} ({ev['strongest']['rating']}). Weakest: {ev['weakest']['dimension']} ({ev['weakest']['rating']}). "
                    f"Questions that would move the evaluation most: {', '.join(ev['swing']) or '-'}."]
    out += ["", f"## Issues ({len(res['issues'])})", "", "| Code | Issue | Score | Use | Risk | Personas | Evidence |", "|---|---|---|---|---|---|---|"]
    for i in res["issues"]:
        out.append(f"| {i['code']} | {i['title']} | {i['score']} | {i['use']} | {i['risk']} | {len(i['personas'])} | {i['evidence']} |")
    by_code: dict[str, list] = {}
    for sg in res["signals"]:
        for c in sg.get("implies", []):
            by_code.setdefault(c, []).append(sg)
    if res["unknown"]:
        out += ["", f"## Not public: questions to ask ({len(res['unknown'])})", "",
                "Outside-in review: these facts are not public. They are not issues of the case; ask them, in this order (persona weight). Signals are inferences from indirect evidence, not answers.", "",
                "| Code | Question behind it | Score | Personas | Signals (inferred) |", "|---|---|---|---|---|"]
        out += [f"| {u['code']} | {u['title']}" + (f" — {u['evidence']}" if u.get("not_known") else "") + f" | {u['score']} | {len(u['personas'])} | "
                + ("; ".join(f"{sg.get('reading', '')} ({sg.get('source', '')})" for sg in by_code.get(u["code"], [])) or "-") + " |"
                for u in res["unknown"]]
    out += ["", "---", "", "# Appendix: details behind the summary", ""] + assumptions
    if res.get("remedies") and not (res["perspective"] == "self" or res["remedies"]["state"] in ("declining", "distressed", "recovering") or res["scene"] in ("marketing",) or bool(res["remedies"].get("sourcing"))):
        out += ["", remedies.to_md(res["remedies"], case)]
    if res["signals"]:
        out += ["", f"## Signals ({len(res['signals'])}; inferences, not facts)", "",
                "| Kind | Observation | Date | Source | Reading | Lean | Strength | Codes |", "|---|---|---|---|---|---|---|---|"]
        out += [f"| {sg.get('kind')} | {sg.get('observation')} | {sg.get('date', '')} | {sg.get('source', '')} | {sg.get('reading', '')} | {sg.get('lean', 'neutral')} | {sg.get('strength', 1)} | {', '.join(sg.get('implies', []))} |" for sg in res["signals"]]
    weak_tech = any(d["dimension"] in ("Technology and differentiation", "Feasibility, cost and supply") and d["rating"] in ("weak", "critical")
                    for d in (res.get("evaluation") or {}).get("dimensions", []))
    if res["options"] or weak_tech:
        out += ["", "## Alternatives (proposer)", "",
                "Where is the key parameter actually needed? `needed`: the need lies between ours and 3x ours (assumption), so alternatives fall short there. "
                "`overshoot`: cheaper routes suffice. Choose the first market among several (Gruber, MacMillan & Thompson 2008; references/alternatives.md).", ""]
        if res["options"]:
            out += ["| Market or path | Need | Fit | Competition | Why ours wins | Source |", "|---|---|---|---|---|---|"]
            out += [f"| {o.get('market')} | {o.get('need', '-')} {o.get('unit', '')} | {o['fit']} | {o.get('competition', '-')} | {o.get('why_ours', '-')} | {o.get('source', '-')} |" for o in res["options"]]
        else:
            out.append("No alternatives assessed although the technology is rated weak: list at least two markets where the key parameter is needed, and paths that reuse the know-how without the weak claim (license, component, process service).")
    if g(case, "facts.demand"):
        out += ["", demand_model.to_md(demand_model.analyse(case)).rstrip()]
    if g(case, "facts.location.zones"):
        out += ["", local_business.location_md(case).rstrip()]
    if res["tech_panel"]["concerns"]:
        out += ["", tech_panel.to_md(res["tech_panel"], lang).rstrip()]
    if res["mechanisms"]:
        out += ["", "Reliability mechanisms the plan must cover (from materials, loop and geometry; references/reliability.md): " + ", ".join(res["mechanisms"]) + "."]
    if res["orphans"]:
        out += ["", f"**Roster gap**: no persona in this scene owns {res['orphans']}; add an archetype or the issue is never argued for."]
    out += ["", "## Passed (checked, not found)", "", "| Code | Checked for | Evidence |", "|---|---|---|"]
    out += [f"| {p['code']} | {p['title']} | {p['evidence']} |" for p in res["passed"]] or ["| - | none | - |"]
    out.append("")
    if res["margin"]:
        from margin import to_md as mmd
        out += ["## OEM: spec margin versus price", "", mmd(res["margin"]).split("\n", 2)[2]]
    out += ["## Review meeting worksheet (each persona writes before seeing the others)", "",
            "| Persona | Stance | W | Draft verdict | Concerns | Checks |", "|---|---|---|---|---|---|"]
    for v in sorted(res["verdicts"], key=lambda x: (-x["weight"], x["id"])):
        out.append(f"| {v['id']} {v['title'].get(lang) or v['title']['en']} | {v['stance']} | {v['weight']} | {v['verdict']} | {', '.join(v['concerns']) or '-'} | {v['criteria']} |")
    out += ["", "Keep disagreements in the minutes; do not average them away (references/review.md)."]
    return "\n".join(out) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("case", type=Path)
    ap.add_argument("--roster", type=Path, default=Path(__file__).resolve().parent.parent / "examples" / "roster.json")
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--lang", default="ja", choices=["ja", "en", "de"])
    a = ap.parse_args()
    case = json.loads(a.case.read_text(encoding="utf-8"))
    wrong = case_errors(case)
    if wrong:
        raise SystemExit(f"{a.case}: {len(wrong)} input error(s); fix them and run again\n" + "\n".join(f"- {w}" for w in wrong))
    res = score(case, json.loads(a.roster.read_text(encoding="utf-8")))
    if a.json:
        a.json.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    md = to_md(res, case, a.lang)
    if a.out:
        a.out.write_text(md, encoding="utf-8")
        print(f"{res['scene']}: {len(res['issues'])} issues, {len(res['passed'])} passed, {res['cast']} personas -> {a.out}")
    else:
        print(md)


if __name__ == "__main__":
    main()
