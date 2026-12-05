# Issue codes

`scripts/score_case.py` checks each rule against the case facts. **Missing information counts as a hit** for gate questions: a case that cannot answer them is not ready. Score = sum of the weights of the archetypes in the scene whose `likely_issues` include the code; guard personas count as risk.

| Code | Issue | Scenes | Rule (hit when) | Source | Owners in the roster |
|---|---|---|---|---|---|
| B1 | No evidence that customers have the problem | new_business, startup | `facts.customer_evidence` empty | Kim & Mauborgne 2000; Lilien et al. 2002 | R002, R004, R008, R009 |
| B2 | Price built from cost, not from customer value | new_business, startup, oem | `facts.pricing.method` missing or `cost_plus` | Kim & Mauborgne 2000 | R007, R012, R024, R028 |
| B3 | Unit economics missing or unsourced | new_business, startup, ma, oem | price, unit cost or volume missing, or without `*_source` | Cooper & Kleinschmidt 1986 | R001, R002, R003, R005, R024, R027 |
| B4 | Cost allocation distorts low-volume variants | new_business, startup, ma, oem | `costing.allocation` = `volume_based` with more than one variant | Cooper & Kaplan 1988 | R005, R012, R017, R033 |
| B5 | Most numbers rest on assumptions | new_business, startup, ma, oem | half or more of `sources` are of type `assumption` | Marshall et al. 2015 (by analogy) | R004, R005, R006, R033, R044 |
| B6 | Team evidence missing | startup, new_business | `team.evidence` empty | MacMillan et al. 1985 | R001, R002, R003 |
| B7 | Front-end homework skipped | new_business, startup, oem | any of market study, screening, preliminary market assessment not done | Cooper & Kleinschmidt 1986; Koen et al. 2001 | R001, R002, R004 |
| B8 | Value capture unclear (copyable, no complementary assets) | new_business, startup, ma | `value_capture` empty | Teece 2010; Gans & Stern 2003 | R003, R031, R032, R037, R044 |
| B9 | Supply chain type does not fit the product | new_business, startup, oem | functional product with responsive chain, innovative with efficient chain, or either missing | Fisher 1997 | R007, R008, R011, R025 |
| B10 | Ramp-up plans capacity before yield | oem, new_business | `ramp.priority` = `capacity` or no `ramp.yield_plan` | Bohn & Terwiesch 1999 | R014, R015, R020 |
| B11 | Cost-first spec: design mean misses a requirement | oem | a design mean is beyond its limit (`margin.py`) | Taguchi & Clausing 1990 | R013, R018 |
| B12 | Quote above the customer's target (red flag) | oem | quoted price above target price | Cooper & Slagmulder 1997; Brandenburger & Stuart 1996 | R012, R016, R024 |
| B13 | Capability below requirement: award without technical clearance | oem | any requirement below the required Cpk | AIAG/VDA practice (outside the list); Bohn & Terwiesch 1999 | R013, R014, R018, R019, R021, R024 |
| B14 | Change requests after award not priced | oem | no `oem.quote.change_contingency` | Cooper 2017 | R012, R015, R017, R022, R023 |
| B15 | Single source or asset-specific dependency unmitigated | oem, new_business | single source without mitigation | Riordan & Williamson 1985 | R022, R026 |
| B16 | Relies on price promotions | new_business, startup | promotion share ≥ 30 % (assumption) | Yoo et al. 2000; Mela et al. 1997 | R010, R028, R029, R030 |
| B17 | Synergies without sources | ma | no synergies, or a synergy without source | Brandenburger & Stuart 1996 | R032, R033, R034 |
| B18 | Integration risks for people and identity not planned | ma | integration plan lacks key people, identity or customers | Milgrom & Roberts 1995; Balliet et al. 2014; Chattopadhyay et al. 2004 | R034, R035, R036, R037, R043 |
| B19 | Spec cut described as optimisation, customer impact unstated | new_business, startup, ma, oem | a decision changes the spec and states no customer impact (euphemisms are listed) | Tenbrunsel & Messick 2004 | R016, R040, R041, R042 |
| B20 | Dissent not recorded | new_business, startup, ma, oem | `review.dissent_recorded` false | Jetten & Hornsey 2014; Turner et al. 1992 | R006, R038, R039, R040, R041, R043 |
| B21 | Portfolio overloaded | new_business, ma | active projects above capacity | Cooper & Edgett; Wheelwright & Clark 1992 | R003, R023 |
| B22 | Regulatory or circularity requirement without a plan | new_business, startup, oem | a regulation without plan | Ronnen 1991; Bocken et al. 2016 | R045, R046 |
| B23 | Experiments without pass lines | startup, new_business | no experiment, or one without a pass line | Ries 2011; Blank 2013 | R001, R006 |
| B24 | Variants added without covering their fixed cost | new_business, oem, startup | more than one variant and fixed cost per variant not covered | Spence 1976 | R011, R017 |

Every applicable issue has at least one owner in every scene; `examples/selftest.sh` checks this. If a report shows **Roster gap**, add an archetype before trusting the ranking.

Always report what passed, so the next round can show what improved.
