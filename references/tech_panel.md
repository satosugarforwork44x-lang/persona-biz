# Technical panel: concerns an experienced reviewer would raise (B44)

A business review that knows only "technology" as one word misses what a metallurgist sees in "copper" or an SRE sees in "SaaS". The panel turns the case's materials, processes and domains into the concerns each discipline would raise, and convenes one archetype per discipline to own them.

## How it works

1. Tag the case: `facts.technology.tags` (for example `copper`, `sinter_debind`, `vat_photopolymerization`, `liquid_cooling`; or `saas`, `ml_ai`). Materials in `facts.reliability` are added automatically.
2. Implications add tags: sintering and brazing imply a reducing atmosphere and a heat treatment; liquid cooling implies wetted parts; power electronics and printed boards imply bias voltage; SaaS implies a web app.
3. A concern applies when all its required tags are present. Copper alone raises expansion mismatch, purity, oxidation, weight and price; copper with a reducing atmosphere adds hydrogen embrittlement; copper with bias adds electrochemical migration.
4. Each discipline with concerns joins the review as a panel member (T01…; weight 3 if it has open high-severity concerns). They own B44 and the issues of their field.
5. `facts.technology.addressed` lists the concern ids the case has answered (with evidence). B44 fails while a high-severity concern is open. Outside-in, an absent `addressed` makes B44 a question; for deep tech and hardware the burden of proof makes it count against the case.

`python3 scripts/tech_panel.py case.json -o TECH_PANEL.md` prints the panel alone; `score_case.py` includes it in the report.

## Disciplines

Hardware: metallurgy, corrosion and electrochemistry, thermal and fluids, structural and fatigue, process and production, quality and metrology, electrical and insulation, process chemistry, optics and exposure, raw materials and commodities, compliance and export control, system integration and qualification.

Software and IT: front-end, back-end, full-stack, operations and SRE (maintenance, servers), security, database and data platform, test automation and QA, the developer who inherits the system, cloud and model cost (FinOps), ML engineering, mobile, embedded and IoT.

## Link to persona-tech

Each discipline names the matching archetypes in persona-tech's roster (`from_tech`, for example P112 solid-state physicist and P054 materials engineer for metallurgy, P133 DevOps/SRE and P137 server administrator for operations). Use them when the product itself (a tool, a site, a dashboard) needs a usability review: persona-biz asks whether the business stands, persona-tech whether the people who use it can get a correct result.

## Examples of what the catalogue raises

| Tags | Concern | Why |
|---|---|---|
| copper + sintering (reducing atmosphere) | CU-H2 hydrogen embrittlement | Oxygen-bearing copper forms steam voids at oxide particles in hydrogen; even oxygen-free copper can lose ductility in reducing atmospheres |
| copper | CU-CTE | ~17 ppm/K against silicon ~2.6: joints and thin walls fatigue under cycling |
| copper + wetted | CU-GALV | Copper ions attack aluminium in a shared loop even without contact |
| vat photopolymerization | VP-FIELD | Field ≈ pixel count × pitch: a 4K projector at 10 µm covers about 38 × 22 mm; larger parts need stitching or coarser pixels |
| aluminium 7xxx + melting | AL-HOT | High-strength aluminium hot-cracks in laser melting; printable grades need modified alloys |
| liquid cooling | LC-FILTER | The customer's filter rating decides the smallest safe channel |
| SaaS | WEB-OPS, WEB-MAINT, SAAS-COST | Restores tested? Who is on call? Bus factor? Cost per tenant? |

## Limits

The catalogue holds engineering practice; many severities are assumptions and several values are handbook figures. It lists what to ask, not what is true for the case. Extend it for your domain (add concerns with `requires`, `discipline`, `severity`, `check`, `source`), and keep every concern a question until evidence answers it.
