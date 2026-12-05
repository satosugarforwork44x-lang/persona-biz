# Scenes and stages

The scene decides which archetypes take part (`scenes` in `examples/roster.json`) and which issue rules apply (`APPLIES` in `scripts/score_case.py`, listed in `issues.md`).

| Scene | Stages (`stage`) | Gate questions | Groups that take part |
|---|---|---|---|
| `new_business` (venture inside a company) | idea → screening → business case → development → launch | Do customers have the problem? Can we capture value? Can we build and supply it? Does it fit the portfolio? | A approvers, B customers, D own side, E supply, F market, H team, I critics |
| `startup` | idea → problem–solution fit → product–market fit → scale | Riskiest assumption and its pass line; team evidence; unit economics | A investors, B customers, E supply, F market, H team, I critics |
| `ma` (acquisition) | screening → due diligence → signing → integration (PMI) | Added value of the target, sourced synergies, fit of practices, key people and customers | A approvers, F competitor and brand, G M&A, H team, I critics |
| `oem` (supplier to a carmaker or other OEM) | RFQ → quote → award (nomination) → development (DV/PV) → PPAP/PPF → SOP | Spec margin and capability at the quoted price; change risk priced; yield-first ramp; single sources | A gatekeeper and CFO, C customer side, D own side, E supply, H team, I regulators |

## Sources by scene (reading list)

| Scene | Main sources |
|---|---|
| new_business | Cooper & Kleinschmidt 1986 (front-end weakest); Cooper 2017 (agile stage-gate); Koen et al. 2001 (front end); Kim & Mauborgne 2000 (buyer utility, strategic price, target cost); Teece 2010; Pisano 2015; Hansen & Birkinshaw 2007 |
| startup | MacMillan et al. 1985 (VC criteria: entrepreneur's experience and personality); Blank 2013; Ries 2011; Bhidé 2000; Gans & Stern 2003 (product market or market for ideas) |
| ma | Brandenburger & Stuart 1996 (added value); Teece 2010 (complementary assets); Milgrom & Roberts 1995 (complementarities and fit); Riordan & Williamson 1985 (asset specificity); Balliet et al. 2014 and Chattopadhyay et al. 2004 (ingroup, identity); Cabrera & Cabrera 2002 (knowledge sharing). The reading list has no study of acquisition outcomes; synergy sizes are assumptions unless sourced |
| oem | Kim & Mauborgne 2000; Cooper & Kaplan 1988; Fisher 1997; Bohn & Terwiesch 1999; Riordan & Williamson 1985; Cachon & Lariviere 2005; Tenbrunsel & Messick 2004; see `oem.md` |

## Stage-specific emphasis in OEM

| Stage | Watch first |
|---|---|
| RFQ | requirements with limits, prototype plan with enough parts to estimate σ, BOM assumptions |
| quote | `margin.py`: sweet spot, B12 / B13; change contingency (B14) |
| award | technical clearance recorded; open requirements with owners |
| development | improvement requests priced; spec changes with customer impact (B19) |
| PPAP / SOP | yield plan before capacity (B10); capability by lot, not by the best samples |
