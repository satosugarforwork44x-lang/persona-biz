---
name: persona-biz
description: Review a business case with the personas who decide, buy, check, resist or misuse it — new business inside a company, a startup idea, an acquisition (M&A), an OEM supplier quote from RFQ to award and launch, a new system or AI tool (build in house, buy from a vendor, or host a model), a large company's recovery plan (turnaround), or a small firm or sole proprietor (small business). Checks the case facts against 67 issue rules from innovation, cost, production, marketing and social-dilemma research, ranks issues by persona weight, and for OEM quotes calculates spec margin, process capability and the cost to close the gap, to find the sweet spot between a red flag from purchasing and an award without technical clearance. It also compares the total cost of AI options (model fees, servers, maintenance, vendor fees, exit) and scores data leaving the company, AI access, governance, lock-in and kept know-how. Use when asked to review a business plan, pitch, restructuring or recovery plan, acquisition, quotation, bid or AI/system adoption, to find what will sink it, to prepare for a gate or investor meeting, or to set a spec and price for an RFQ.
---

# Persona review of business cases

Write the case down as facts, then let a weighted set of business personas tell you which problems hurt whom and how much. Personas here are review fixtures, not portraits of real colleagues or customers.

Reply in the user's language. Keep every number traceable to a source, or label it **assumption**.

## How this skill relates to its siblings

| Skill | Reviews | With |
|---|---|---|
| persona-builder | who the product is for | design personas from research |
| persona-validation | a consumer product | sampled user populations |
| persona-tech | a technical tool | engineering task personas |
| **persona-biz** (this) | a business case | 124 business archetypes in 21 groups |

## When this works, and when it does not

- It works when the case can be written as facts: who has the problem, price and cost with sources, the plan for supply and ramp-up, and for OEM quotes the requirements with design mean and spread.
- It does **not** replace the real reviewers. Personas are archetypes, and practitioners use them mainly to communicate (Matthews et al. 2012). Say this in every report.
- Never report an issue from persona opinion alone. Every issue points to a fact in the case, or to a fact that is missing.

## Procedure

Track these as a task list.

0. **Pick the scene and stage** (`references/scenes.md`): `new_business`, `startup`, `ma`, `oem` (stages from RFQ to SOP), `system` (new system or AI tool: build, buy or host), `small_business` (SME or sole proprietor: key person, customers, succession, pass-through, platform, owner's pay, cash cycle; `references/small_business.md`), `turnaround` (a large company's recovery plan: one-offs, cost pace, liquidity, revenue engine, future capability; `references/turnaround.md`). Perspective: `inside` (default), `outside_in` (public information only: missing facts become questions) or `self` (an owner or employee reviewing their own company; `references/remedies.md`). The scene decides which archetypes and issue rules apply. If AI is part of any other case, add an `ai` block: AI issues B25–B33 and group J join.
1. **Write the case** (`references/case_schema.md`): sources with type and n, then facts. Missing facts are findings, not gaps to fill with guesses. Start from the closest example in `examples/`. Reviewing another company from public information only? Set `perspective: outside_in`: facts that are not public become questions to ask, ranked by persona weight, instead of issues. A startup that sells components to OEMs: add `also_scenes: ["oem"]`. **First check that the company still exists as a going concern** (B46): credit research, gazette notices (capital reductions, dissolutions), filed accounts; a failed company is a knock-out and the report says so at the top. Then read the indirect evidence (`references/signals.md`): job postings, how patents are filed (families, PCT, early publication, licences), funding (rounds, grants, capital, loans), facilities, customers. Record each as a dated signal with the codes it bears on; signals sharpen the questions, they never answer them. Set `facts.venture_type` (`deep_tech`, `hardware`, `software`, `service`) to see the typical traps first.
2. **OEM quotes: run the margin check** (`references/oem.md`): `python3 scripts/margin.py case.json -o MARGIN.md`. For each requirement: distance of the design mean to the limit, process capability $C_{pk}$, share outside the limit, and the cost to reach the capability the customer requires. The **sweet spot** is the highest common capability that fits in the price headroom.
2b. **AI options: run the cost comparison** (`references/ai.md`): `python3 scripts/ai_tco.py case.json -o TCO.md`. Breaks the monthly cost into model fees, servers, people and vendor fees, shows the cheapest option under usage and maintenance-hour scenarios and model price changes, and when the option with the larger one-off cost catches up. Prices need a source and a date.
3. **Score**: `python3 scripts/score_case.py case.json -o REVIEW.md --json review.json`. Issues B1–B80 (`references/issues.md`) are ranked by the weights of the archetypes that care about them, split into use and risk. The report opens with the overall verdict and a short summary (3a); assumptions, passes and the worksheet are in the appendix.
3a. **Choose the cast** (`references/cast.md`, `scripts/cast.py`): profile the business first and seat only the archetypes whose groups fit it, covering every applicable check; checks that do not fit the business (demand for an online shop, technology for a temple) are gated out. The report opens with the overall verdict, then "In short" (three issues that decide it, three questions to ask first), then the cast with the reason for each persona; details go to the appendix.
3b. **Evaluate** (`references/evaluation.md`): the report rolls facts, passes and signal leans into dimensions (market, technology and differentiation, feasibility, cost and supply, value capture and IP, scale-up and quality, finance, team) with rating, evidence share and confidence, names the strongest and weakest dimension and the questions that would move the evaluation most. Proxies may raise concern; only direct evidence clears a question. State facts, inferences and unknowns separately in the narrative.
3c. **Technology** (`references/technology.md`): before scoring a technology venture, research the landscape yourself (other processes, all regions incl. China, substitute architectures, funded rivals) and write `facts.technology`. Ask what the application needs of the key parameter and what the excess costs; only an independent benchmark against the strongest production alternative proves an edge. For deep tech and hardware the burden of proof is on the company: open technology questions count against it.
3d. **Technical panel** (`references/tech_panel.md`): tag the case's materials, processes and domains (`facts.technology.tags`). `scripts/tech_panel.py` derives what each discipline would raise (copper plus sintering: hydrogen embrittlement; SaaS: restores, on-call, bus factor, cost per tenant) and convenes one archetype per discipline, from metallurgist to SRE, mapped to persona-tech. Set `facts.markets` too: each market raises its chemical and product rules (IMDS/JAPIA, REACH, ELV, TSCA, state rules, China RoHS, Japanese law), dated and marked "verify current rules". Read the "Possibly untagged" line and add missing tags. Record answered concerns in `technology.addressed`; open high-severity concerns fail B44.
3e. **Feasibility and alternatives**: check reliability over life from materials, loop and geometry (`references/reliability.md`; finer features have less margin), cost and throughput against the cheapest alternative, and production sites and critical inputs (B40–B42). If the target market rates weak, the proposer (R076) lists markets where the key parameter is actually needed and other paths (`references/alternatives.md`, `facts.options`); the report ranks them.
3f. **Demand drivers** (`references/demand.md`, `scripts/demand_model.py`): when revenue follows a public statistic (births, households, deaths, grave relocations, a cohort), model it before reading the plan: fit the outcome to the driver with its lag, project from the official forecast, compare the plan, and check how many local providers the demand can keep (B61, B62). A regulated price means the volume decline is the revenue decline. Pick a business type (`demand.preset`: childcare, after-school clubs, play facilities, day service, home care, rehabilitation, nursing homes, member temples, tourist shrines, funeral, schools, clinics). For local, publicly funded and family-run operators also check public prices and the next revision (B63), governance and reputation, not buzz (B64), owner and family pay against duties, profit, staff pay and similar firms (B65), where the margin of publicly funded welfare comes from: part-time staffing, staffing ratios, wage add-ons meant for workers (B67), and the trade area by the Huff model with parking, entry and visibility (B66; `references/local_business.md`).
3g. **Primary industry** (`references/primary.md`, `scripts/primary.py`): for farms, livestock, indoor farms, fisheries, aquaculture and forestry, give the yield and price history, input costs, biosecurity, land, water and quota, and the workforce (`facts.primary`). The plan must survive the mean price and the bad year, not the peak (B68–B73).
3h. **Business model and trajectory** (`references/business_model.md`): name the pattern and write the profit formula (`facts.model`); give three or more years of revenue, operating profit and cash (`facts.history`). B74–B76 check that the formula closes, that the pattern's prerequisite holds, and whether the business is on a slow squeeze.
3i. **What can be done** (`references/remedies.md`): owners and workers reviewing their own company set `perspective: "self"` and `facts.self`. The report ranks options by the state of the business, not by preference: for a declining or distressed business it leads with shrinking, selling and closing in good order and says plainly that carrying on is not an option. Never soften this for the reader.
3j. **Industry fundamentals** (`references/industry.md`): set `facts.industry.type` (bank, insurer, construction, trucking_logistics, airline, hospital, pharma, utility, renewable_developer, telecom, retail, restaurant_chain, hotel, real_estate_developer, manufacturing, automotive_supplier, chemicals, food_manufacturing, it_services, staffing, media_publishing, education_private, game_studio, shipping, saas) and its key indicators. A regulatory minimum breached (bank capital or liquidity, insurer solvency) knocks out the verdict.
3k. **A unit inside a company** (`references/corporate_unit.md`): for a new business, division or joint venture set `facts.unit` (kill criteria, funding horizon, sponsor and deputy, cannibalisation, overhead, targets, approvals). Its options are its own: stop at the next gate, spin off or sell, fold into the core, continue.
4. **Hold the review meeting** (`references/review.md`): each persona writes its verdict and top concerns **before** seeing the others, then the group integrates and keeps the disagreements. This follows the brainstorming evidence (individual first, group to combine, individual final vote) and avoids the homogenising effect of generating all views with one model.
5. **Decide whose error it is**: the case's (fix the plan) or the rule's (fix the rule or its threshold, and say why). Never silently loosen a threshold.
6. **Report** with the ranked issues, the margin table for OEM quotes, what passed, the meeting minutes with dissent, and the next experiment or measurement for each top issue.

## Rules

- **Never map a persona to a real person** (a colleague, a customer's buyer, a founder). Archetypes describe situations. Team and organisation personas (group H) come from social-dilemma research; use them to design the process, never to label people.
- Never put real internal data, customer names, part numbers or prices in examples or reports that leave the user's company. Use fictional cases. Outside-in reviews of real companies use public sources with dates, stay out of the repository, and never present a question or an inferred signal as a finding. Read company-level signals only; never profile individual employees.
- Patent questions need an IP specialist (persona R060). Counting patents is not an IP review: families, countries, claims against the product, licence terms and freedom to operate decide.
- Capability targets, thresholds and the cost of moving a mean are assumptions unless the customer or the user's own data give them.
- "Design determines 70–80 % of cost" is folklore with a disputed origin; do not cite it as fact (Barton, Love & Taylor 2001; Ulrich & Pearson). Argue from the case's own numbers.
- A spec change described as "optimisation" must state its customer impact (B19; ethical fading, Tenbrunsel & Messick 2004).
- Do not assume building or buying AI wins. Compare on the same tasks and horizon; most vendors wrap public models, so ask what they add (B25). Never paste confidential or customer data into an AI tool to run this review.

## Files

- `scripts/score_case.py` — pick archetypes by scene, check issue rules, rank by weight, write the report and meeting worksheet (stdlib only).
- `scripts/margin.py` — OEM spec margin, $C_{pk}$, share out of limit, cost to required capability, sweet spot (stdlib only).
- `scripts/ai_tco.py` — total cost of AI options with scenarios (stdlib only).
- `scripts/demand_model.py` — demand from its drivers: ratio or least squares with lag, stock with accelerating exits, local consolidation (stdlib only).
- `scripts/gen_docs.py` — regenerates `references/issues.md` and `references/roster.md` from the rules and the roster.
- `scripts/check_repo.py` — checks that rules, roster, presets, catalogue and documentation agree; run before committing (selftest runs it).
- `scripts/primary.py` — primary industry: yield and price against their history, inputs, disease, rights to produce, workforce (B68–B73; stdlib only).
- `scripts/business_model.py` — profit formula, pattern prerequisites, trajectory from the history (B74–B76; stdlib only).
- `scripts/remedies.py` — options when the result is bad (turn around, shrink, sell, merge, change model, buy time, close in good order; for employees), ranked by the state (stdlib only).
- `scripts/industry.py` — industry fundamentals against their usual range (25 industries in `examples/industries.json`; B77; stdlib only).
- `scripts/corporate_unit.py` — a new business inside a company: kill criteria and funding, cannibalisation, organisation (B78–B80; stdlib only).
- `scripts/cast.py` — chooses the personas for the case: profile, group fit, gated checks, set cover (stdlib only).
- `scripts/local_business.py` — public funding, governance, owner and family pay, Huff trade area and access (stdlib only).
- `scripts/tech_panel.py` — derive technical concerns from materials, processes and domains and convene the technical panel (stdlib only); catalogue `examples/tech_concerns/`.
- `examples/roster.json` — 124 archetypes in 21 groups (titles ja / en / de, weight, scenes, stance, criteria, likely issues, source).
- `examples/case.*.example.json` — fictional cases: OEM quote, startup idea, acquisition, AI document assistant (build or buy).
- `examples/selftest.sh` — runs all examples and checks that every issue has an owner in every scene.
- `references/` — scenes and venture types, case schema, issues, OEM margin and the cost–spec squeeze, AI build/buy/host, indirect signals, review meeting, roster, bibliography.
