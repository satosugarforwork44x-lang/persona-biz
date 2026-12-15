# Scenes and stages

The scene decides which archetypes take part (`scenes` in `examples/roster.json`) and which issue rules apply (`APPLIES` in `scripts/score_case.py`, listed in `issues.md`).

| Scene | Stages (`stage`) | Gate questions | Groups that take part |
|---|---|---|---|
| `new_business` (venture inside a company) | idea → screening → business case → development → launch | Do customers have the problem? Can we capture value? Can we build and supply it? Does it fit the portfolio? | A approvers, B customers, D own side, E supply, F market, H team, I critics |
| `startup` | idea → problem–solution fit → product–market fit → scale | Riskiest assumption and its pass line; team evidence; unit economics | A investors, B customers, E supply, F market, H team, I critics |
| `ma` (acquisition) | screening → due diligence → signing → integration (PMI) | Added value of the target, sourced synergies, fit of practices, key people and customers | A approvers, F competitor and brand, G M&A, H team, I critics |
| `system` (new system or AI tool) | idea → PoC → build or buy → pilot → production → operation | Cost over years (model fees, servers, maintenance, vendor fees, exit); data flow; AI access; governance; evaluation on own tasks; know-how kept | A approvers, H team, I critics, J AI and information systems |
| `marketing` (own product losing sales) | annual product plan → model change → line review | Is the product behind rivals on specification, price or cycle? Are new and young buyers coming in, or is the loyal base only getting older? What else can the brand and patents earn (licensing, supplying rivals, services)? | A approvers, B customers, F market and brand, K IP, L competition, M alternatives, S business model, W renewal and IP |
| `relocation` (site consolidation or move) | announced → consultation → move → ramp-up at the new site | Who moves, and was there time and written terms to decide? Does the saving still close once one-off cost and the loss from people who do not move are counted, or does it rest on attrition? Are customers' re-approvals, bridge stock and running programmes covered? Is the know-how transferred before people move or leave? | A approvers, H team, N board and union, X relocation |
| `program` (a programme that keeps producing new businesses) | design → call → screening → incubation → gates → landing → annual review | Does it run without one person? Are stops explained so people try again? Are outcomes measured, not activity? Do winners have a budget and an owner after the last gate? Who pays for taking part? Can the client run it without the outside partner? | A gate reviewers, H team (full weight), K IP, V parent, Y programme |
| `it_strategy` (IT plan and investment portfolio of a business) | annual plan → mid-term roadmap → approval → build or buy → run → review | Is each initiative ranked by a unit's priority, with rules that fit fast and slow units? Is its benefit measured against a baseline? Does an in-house system have someone to run it? Do customer obligations reach the vendor contract? Are staff-built tools registered? Is the IT separation of a sold unit planned? | A approvers, H team, J AI and systems, Z IT strategy |
| `oem` (supplier to a carmaker or other OEM) | RFQ → quote → award (nomination) → development (DV/PV) → PPAP/PPF → SOP | Spec margin and capability at the quoted price; change risk priced; yield-first ramp; single sources | A gatekeeper and CFO, C customer side, D own side, E supply, H team, I regulators |

## Sources by scene (reading list)

| Scene | Main sources |
|---|---|
| new_business | Teece 1986 and Capron & Mitchell 2012 (fit, complementary assets, build–borrow–buy; `product_strategy.md`); Cooper & Kleinschmidt 1986 (front-end weakest); Cooper 2017 (agile stage-gate); Koen et al. 2001 (front end); Kim & Mauborgne 2000 (buyer utility, strategic price, target cost); Teece 2010; Pisano 2015; Hansen & Birkinshaw 2007 |
| marketing | Sharp 2010 and Romaniuk & Sharp 2016 (growth from new and light buyers; mental and physical availability); Keller 1993 (brand equity); Christensen 1997; Fine 1998 (clockspeed); Teece 1986 and Chesbrough 2006 (licensing, open business models); see `product_strategy.md` |
| startup | MacMillan et al. 1985 (VC criteria: entrepreneur's experience and personality); Blank 2013; Ries 2011; Bhidé 2000; Gans & Stern 2003 (product market or market for ideas) |
| ma | Brandenburger & Stuart 1996 (added value); Teece 2010 (complementary assets); Milgrom & Roberts 1995 (complementarities and fit); Riordan & Williamson 1985 (asset specificity); Balliet et al. 2014 and Chattopadhyay et al. 2004 (ingroup, identity); Cabrera & Cabrera 2002 (knowledge sharing). The reading list has no study of acquisition outcomes; synergy sizes are assumptions unless sourced |
| system | Dell'Acqua et al. 2023; Pisano & Shih 2009; Prahalad & Hamel 1990; Iansiti & Lakhani 2020; Davenport & Ronanki 2018; Kaplan & Anderson 2004; Brandenburger & Stuart 1996; outside the reading list: OWASP LLM Top 10, MIC/METI AI Guidelines, NIST AI RMF; see `ai.md` |
| oem | Kim & Mauborgne 2000; Cooper & Kaplan 1988; Fisher 1997; Bohn & Terwiesch 1999; Riordan & Williamson 1985; Cachon & Lariviere 2005; Tenbrunsel & Messick 2004; see `oem.md` |

## Stage-specific emphasis in OEM

| Stage | Watch first |
|---|---|
| RFQ | requirements with limits, prototype plan with enough parts to estimate σ, BOM assumptions |
| quote | `margin.py`: sweet spot, B12 / B13; change contingency (B14) |
| award | technical clearance recorded; open requirements with owners |
| development | improvement requests priced; spec changes with customer impact (B19) |
| PPAP / SOP | yield plan before capacity (B10); capability by lot, not by the best samples |

## AI inside other scenes

Add an `ai` block to the case when AI is part of it: an AI feature in a new business or startup (is the product only a wrapper? B25, B30), an AI quoting or design assistant in an OEM case (may customer drawings go into it? B27, persona R059), or the target's AI in an acquisition (who owns models, data and know-how? B30, B33).

## Venture type: where each kind usually fails

Set `facts.venture_type`; the report names the typical traps to look at first. A reading aid, not a score.

| Type | Typical traps | Why | Sources |
|---|---|---|---|
| `deep_tech` (new materials, process, hardware from research) | B38 overshoot or no need, B37 no independent benchmark, B39 landscape (incl. China), B40 reliability, B41 cost and readiness, B43 alternatives, B35 funding gap to mass production, B10 ramp-up yield, B13 capability at qualification, B34 patent position | Lab success does not pay for a factory; private money avoids the gap between invention and innovation; yield decides the economics of a new process | Auerswald & Branscomb 2003; Bohn & Terwiesch 1999; Haeussler et al. 2014 |
| `hardware` | B39 landscape, B40 reliability, B41 cost, B42 supply, B10, B15 single sources, B35, B13 | Tooling, suppliers and qualification take time and cash | Riordan & Williamson 1985; Fisher 1997 |
| `software` (IT, SaaS, apps) | B36 retention, B30 lock-in (both directions), B8 copyable, B16 promotions | Winning the first customers is comparatively easy because there is no factory; keeping them is the business; copying is cheap | Reichheld & Sasser 1990 (effect size disputed); Kumar & Reinartz 2016; Grönroos 1994; Teece 2010 |
| `primary` (farming, livestock, indoor farming, fishing, aquaculture, forestry) | B69 peak-year price, B68 good-year yield, B70 inputs, B71 disease, B72 land, water, quota, B73 who does the work | Nature sets the volume, the market the price, imports the input cost; the right to produce can end before the payback | `primary.md` |
| `service` | B36, B3, B20 | Value is created in each delivery; people and processes carry the quality | Grönroos 2006; Berry 1995 |

## turnaround

A large company's recovery or restructuring plan (cost cuts, plant closures, portfolio pruning, partnerships). Checks B47–B51 (`turnaround.md`) plus B46 going concern (a speculative-grade rating puts it in doubt), B19 spec cuts, B20 dissent, B3/B5 sourced numbers, B44 technical concerns. Archetypes in group N: rating analyst, transformation office, Tier-1 supplier, union, product planner, dealers, plant towns, board.

## small_business

A small or medium firm (`venture_type: "sme"`) or a one-person business (`"sole_proprietor"`). Checks B53–B60 (`small_business.md`): key person, customer concentration, succession and personal guarantees, price pass-through, workforce age, platform dependence, owner's hourly pay, working capital. Team checks are skipped for sole proprietors. Archetypes in group O: owner, main bank, successor, main customer, senior craftsman, tax accountant, platform (guard), public SME support.

## it_strategy

The IT plan of a business: what to fund, who runs it, where the data goes. Checks B104–B109 (`it_strategy.md`) plus B5, B19, B20, and B25–B33 when an `ai` block is given. Archetypes in group Z: IT planner, business-unit head, approving executive, IT staff who will run in-house systems, legal for customer contracts, staff who build their own tools, IT separation lead, and guards (an advocate who builds everything in-house, a subcontractor the data reaches unseen). Group J joins. B109 also applies in `ma` when `facts.it.divestiture` is given.

## program

An internal idea contest, intrapreneurship scheme, corporate accelerator or stage-gate process, judged on whether it keeps producing businesses when the people change. Checks B94–B103 (`program.md`) plus B5 sourced numbers, B19 euphemisms, B20 dissent. Archetypes in group Y: office lead, sponsor, receiving unit head, engineer who proposes, line manager (guard), judges, outside partner, rejected proposer, HR, startup (open innovation only), and a guard who reports applicant counts as success. Use `facts.program` inside a `new_business` case when the venture came out of such a programme.

## relocation

Moving production, engineering or offices, or folding sites into fewer, often in a profitable company after an acquisition. Checks B87–B93 (`relocation.md`) plus B46 going concern, B5 sourced numbers, B19 euphemisms, B20 dissent. Archetypes in group X: sponsor, employee asked to move, employee who cannot move, key expert, receiving site, customer quality and purchasing, HR, municipality, and a guard who books leavers as savings. Combine with `ma` after an acquisition.
