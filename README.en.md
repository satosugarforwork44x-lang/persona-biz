# persona-biz

[日本語](README.md) · **English** · [Deutsch](README.de.md)

Review a business case with the personas who decide, buy, check, resist or misuse it: a new business inside a company (including company fit and how to source what is missing), a marketing department whose product is losing sales, a startup idea, an acquisition, an OEM supplier quote from RFQ to award and launch, a new system or AI tool (build, buy or host), a large company's recovery plan (turnaround), a small firm or sole proprietor (small business), a site consolidation or relocation, a programme meant to keep producing new businesses (idea contest, accelerator, stage-gate), an IT plan and investment portfolio, a local or publicly funded operator (welfare, temples), or primary production. Investors can use it, and so can owners and employees reviewing their own company. The case facts are checked against 109 issue rules (B1–B109) drawn from innovation, cost, production, marketing, business-model, industry and social-dilemma research and ranked by persona weight. For OEM quotes the skill calculates spec margin, process capability and the cost of closing the gap, and finds the sweet spot between a red flag from purchasing and an award without technical clearance.

## How the four skills split the work

| Skill | Reviews | With |
|---|---|---|
| persona-builder | who the product is for | design personas from research |
| persona-validation | consumer products | sampled user populations |
| persona-tech | technical tools | engineering task personas |
| **persona-biz** (this) | business cases | 164 business archetypes in 25 groups |

## What it does

| Step | Content |
|---|---|
| Scene | new business, marketing, startup, M&A, OEM (RFQ → quote → award → development → PPAP/PPF → SOP) |
| Case as facts | sources with type and n, customer evidence, pricing method, unit economics, cost allocation, gate homework, value capture, supply and ramp-up, single sources, spec decisions, recorded dissent |
| OEM margin | per requirement: distance of the mean to the limit, $C_{pk}$, share out of limit, cost to the required capability, the capability reachable within the target price (sweet spot) |
| AI total cost | build, buy or host, split into model fees, servers, maintenance people, vendor fees and exit; usage and maintenance-hour scenarios, model price changes; prices need source and date |
| Indirect signals | job postings, how patents are filed (families, PCT, early publication, licences), funding (rounds, grants, capital, loans), facilities, customers; recorded as dated inferences that sharpen questions, never answer them |
| Score | B1–B109; missing information counts as a hit; use and risk weighted separately |
| Review meeting | each persona writes alone first, then the group integrates, then each votes alone; dissent is minuted |
| Choose the reviewers | personas chosen from the business profile; checks that do not fit are left out; the report opens with the verdict and a summary (three issues that decide it, three questions to ask first) |
| Review from outside | public information only (outside_in); facts that are not public become questions, not faults; first check that the company still exists |
| Business model and trajectory | does the profit formula close, the pattern's prerequisite (subscription, marketplace, long leases, bank), slow squeeze from three or more years (B74–B76) |
| Industry fundamentals | key indicators of 25 industries against their usual range; a regulatory minimum breached (bank capital, liquidity) knocks out the verdict (B77) |
| Local, public, family-run, primary | demand from statistics, trade area, public prices, governance, family pay, where welfare margins come from; farm yield, price, disease, land, successors (B61–B73) |
| Review your own company | owners and employees (self); when it looks bad, shrinking, selling, merging and closing in good order are ranked by the state, not by preference; options for employees too |

## What happens in OEM quotes (example)

Trim the BOM for cost and the mean may still meet the requirement while the spread puts part of series production outside it. In the fictional example (`examples/case.oem_rfq.example.json`) an airflow mean of 45.6 m³/h against a lower limit of 45.0 with σ = 0.6 gives $C_{pk}=0.33$: about 16 % of parts fall below the limit. Reaching the customer's $C_{pk}\ge1.67$ costs 0.04 EUR above the target price; within the target, $C_{pk}\approx1.58$ is reachable. That gap is what to negotiate. See `references/oem.md`.

## What AI adoption looks like (example)

Most vendors combine public model APIs. In the fictional example (`examples/case.system.example.json`) model fees are about a tenth of the monthly cost for every option; the rest is maintenance people, or the vendor's licence and maintenance contract. At the assumed maintenance hours, building is cheaper; if they double, buying is. Apart from cost, the review scores data leaving the company, what the AI can reach (prompt injection), governance, exit and kept know-how (B25–B33). See `references/ai.md`.

## Use

Add this folder as a Claude skill (`SKILL.md` is the entry point), or run the scripts (standard library only):

```bash
python3 scripts/margin.py examples/case.oem_rfq.example.json -o MARGIN.md --lang en
python3 scripts/ai_tco.py examples/case.system.example.json -o TCO.md --lang en
python3 scripts/score_case.py examples/case.oem_rfq.example.json -o REVIEW.md --lang en
cd examples && ./selftest.sh
```

## Layout

| Path | Content |
|---|---|
| `SKILL.md` | Procedure and rules |
| `references/scenes.md` | Scenes, stages, sources per scene |
| `references/case_schema.md` | Case file fields |
| `references/issues.md` | Issues B1–B109 with rules, sources and owners |
| `references/ai.md` | AI build, buy or host: cost formula, evidence, risks, questions for vendors |
| `references/evaluation.md` | From questions to an evaluation (dimensions, confidence, proxies vs direct evidence) |
| `references/technology.md` | Technology review: alternatives incl. China, what the application needs, independent benchmarks, burden of proof |
| `references/reliability.md` | Reliability over life: galvanic corrosion, migration, thermal fatigue, clogging; finer means less margin |
| `references/alternatives.md` | Alternatives when the target market is weak: where the key parameter is needed, other paths |
| `references/tech_panel.md` | Technical panel (catalogue in `examples/tech_concerns/`; chemical regulation for JP, US, EU, CN, KR and IMDS/JAPIA; untagged-term warnings): concerns each discipline raises from materials, processes and domains (copper, sintering, liquid cooling, SaaS), mapped to persona-tech archetypes |
| `references/corporate_unit.md` | A new business inside a company (unit, division, joint venture): kill criteria and funding horizon, sponsor dependence, cannibalisation, run like the core (B78–B80); exits: stop at the gate, spin off or sell, fold in, continue |
| `references/public_backing.md` | A losing business kept alive by public money (state fund, policy bank, guarantees): no dated exit, slow decisions, sunk-cost or policy reasons (B86; soft budget constraint, escalation); options: agree the exit with the public owner, separate the policy goal from the company, sell or license the technology |
| `references/product_strategy.md` | Company fit of a new business (channel, customer overlap, brand, decision maker, missing capabilities), sourcing them (build, buy, partner, license in), one-hit products (B81–B83); marketing: new and young buyers or an ageing base, product dating against rivals on specification, price and cycle (B84, B85); options: close the product gap, license the brand or patents, supply rivals, services on the installed base, harvest honestly and exit |
| `references/industry.md` | The few indicators each industry lives by (25 industries: bank capital and liquidity, contractor overruns, airline load factor, hospital rent, drug patent cliff, ...); a regulatory minimum breached knocks out the verdict (B77) |
| `references/business_model.md` | How a business model is built (value proposition, profit formula, resources, processes; pattern prerequisites) and the trajectory (slow squeeze) (B74–B76) |
| `references/remedies.md` | Options when the result is bad: turn around, shrink, sell, merge, change the model, buy time, close in good order; and for employees. Ranked by the state, not by preference |
| `references/primary.md` | Primary industry (farming, livestock, indoor farming, fishing, aquaculture, forestry): good-year yield and peak-year price, input pass-through, disease, land, water and quota, who does the work (B68–B73) |
| `references/cast.md` | Choosing the personas for the case first (groups that fit the profile, every applicable check covered); report opens with a summary |
| `references/local_business.md` | Local, publicly funded and family-run businesses: public prices and revisions, governance and reputation, owner and family pay, trade area (Huff) and access |
| `references/demand.md` | Demand from the statistics that drive it (births, households, deaths, grave relocations), plan gap, how many local providers can survive (`scripts/demand_model.py`) |
| `references/small_business.md` | SMEs and sole proprietors: key person, customer concentration, succession and guarantees, pass-through, skills, platform dependence, owner's pay, working capital |
| `references/relocation.md` | Reviewing a site consolidation or relocation: who moves, time to decide, written employment terms, savings that rest on attrition (a headcount reduction by another name), customer re-approval and bridge stock, know-how, legal process and the local community (B87–B93); works for employees reviewing their employer's plan |
| `references/program.md` | Reviewing a programme meant to keep producing new businesses (idea contest, accelerator, stage-gate): one carrier, explained stops, outcomes over activity, a landing for winners, cost to participants, consistent judgement, funding years, ownership of ideas, pipeline renewal, hand-over from the outside partner (B94–B103, `scripts/program.py`) |
| `references/it_strategy.md` | Reviewing the IT plan and investment portfolio of a business: ranking by business need, rules for fast and slow units, measured benefits, a run plan when moving in-house, customer terms in vendor contracts, staff-built tools, IT separation when a unit is sold (B104–B109, `scripts/it_portfolio.py`) |
| `references/language.md` | Report language: Japanese by default, English with `--lang en`; the case's own text is printed as written; where translations live |
| `references/turnaround.md` | Reviewing a recovery plan: one-offs, cost pace and deferral, liquidity, revenue engine, future capability |
| `references/signals.md` | Catalogue of indirect signals with other explanations |
| `references/oem.md` | The cost–spec squeeze, $C_{pk}$ and sweet spot, levers besides moving the mean |
| `references/review.md` | Review meeting (individual → group → individual) |
| `references/roster.md` | 164 archetypes (ja / en / de) |
| `references/bibliography.md` | Bibliography (PDFs not included; † outside the reading list) |
| `scripts/` | Review and margin calculation |
| `examples/` | Roster, industry and demand catalogues, 18 fictional cases (IT investment plan, internal idea contest, site consolidation, OEM quote, startup, acquisition, AI adoption, turnaround, small business, kodomo-en, temple, day service, rice farm, two self-reviews, a unit inside a company, a new business that may not fit, a marketing revival), self-test |

## Install as a Claude skill

```bash
python3 scripts/build_skill.py          # checks SKILL.md and writes dist/persona-biz.skill
python3 scripts/build_skill.py --check  # check only
```

- **Claude (app)**: add `dist/persona-biz.skill` as a skill, where your organisation allows uploads. A skill with the same name is replaced as a whole.
- **Claude Code**: unzip it and put the `persona-biz/` folder in `~/.claude/skills/` (personal) or a project's `.claude/skills/`.
- Checked: `name` in lowercase letters, digits and hyphens, at most 64 characters; `description` at most 1,024 characters, no angle brackets. `.git`, `dist` and caches are left out.

## Limits

- Personas do not replace the real reviewers.
- Capability targets, thresholds and the cost of moving a mean are assumptions unless the customer or your own data give them.
- "Design determines 70–80 % of cost" has a disputed origin; argue from the case's own numbers.
- Team and organisation personas (group H) describe situations; never map them to real people.
- Industry ranges and pattern limits (churn 3 %, ...) are mostly rules of thumb; check them against the industry's, country's and size class's statistics.
- Most tests on real companies were run in hindsight; whether the review would have caught a failure beforehand needs separate checks on pre-failure information.
- The options (shrink, sell, close) show what the figures support; they are not advice. Acting on them needs lawyers, tax advisers and lenders.
- AI cost comparisons depend strongly on prices and maintenance hours; check prices with source and date each time.

## Licence

MIT (see `LICENSE`). The works in `references/bibliography.md` are not included.
