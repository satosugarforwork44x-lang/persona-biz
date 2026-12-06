# Demand from its drivers (B61, B62)

Many businesses do not choose their demand: a kindergarten follows births in its catchment, a member-household temple follows households, deaths and grave relocations, a funeral home follows deaths, a driving school follows 18-year-olds. When the driver is a public statistic with an official projection, the review can estimate demand before reading the plan, and check whether the market can keep the providers it has.

`scripts/demand_model.py` does three things (standard library only):

| Model | Facts | What it gives |
|---|---|---|
| Driver | `demand.driver`: driver history and forecast, outcome history, lag in years | Ratio and, with 3+ paired years, least squares and Pearson r; projected outcome |
| Stock | `demand.stock`: base (households, members, graves), entry rate, exit rate and its yearly growth, revenue per unit, one-off fee per exit, fixed cost | Base, exits and revenue by year; the year revenue falls below fixed cost |
| Consolidation | `demand.market`: demand (or a share of the projection in a target year), providers, minimum viable size, large and small sizes | How many providers can reach viable size, expected exits, likely structure |

B61 fails when no driver is modelled, the link is shown on fewer than 3 years or is weak (r below 0.5), the plan sits more than 10 % above the projection without a stated reason (assumption), recurring revenue falls more than 30 %, or revenue drops below fixed cost. A regulated or subsidy-based price is noted: with no price lever, the volume decline is the revenue decline. B62 fails when more providers share the demand than can reach their minimum viable size. Outside-in, a missing model is a question for the reviewer, not a penalty for the business.

Set `demand.preset` to a business type (`examples/demand_presets.json`, `local_business.md`): it supplies the driver, price type, reputation sensitivity and whether buzz matters. A plan that counts on media attention or buzz fails B61 unless the type is tourism. For member temples the preset adds size tiers (practitioner estimate): a base ending under about 100 households is near closure, under about 300 supports a part-time priest only.

## Statistics to start from (Japan)

| Business | Driver | Source |
|---|---|---|
| Kindergartens, certified centres, nurseries | Births in the catchment, lag about 3–5 years; public price (no price lever) | MHLW vital statistics (births 671,270 in 2025, tenth consecutive record low); MEXT School Basic Survey (kindergartens falling for decades, certified centres rising); municipal childcare plans |
| Member-household temples | Member households; deaths (memorial services); grave relocations (exits, with a one-off leaving fee) | MHLW Report on Public Health Administration (relocations 72,040 in FY2002, 176,105 in FY2024); Agency for Cultural Affairs (inactive religious corporations 5,286 at end-2025, +267) |
| Prayer and pilgrimage temples, shrines | Visitors: regional population, tourism, faith; trends and attention matter | Tourism statistics; visitor counts (different driver from member households: belongs with tourism) |
| After-school clubs | Children aged 6–11 × dual-income rate; still rising nationally | Children and Families Agency (1,602,037 registered, May 2026 preliminary; peak expected around 2030) |
| Day service, home care, rehabilitation, nursing homes | Population 75+ or 85+ × care-need certification; care fees set by revision | MHLW care statistics and fee revisions; IPSS projections |
| Play facilities for children | Children 0–12 within drive time; discretionary | Census, municipal statistics |
| Funeral and memorial services | Deaths, household size | MHLW vital statistics |
| Driving schools, cram schools | Cohort aged 18 or school-age population | MEXT, IPSS projections |

Use the regional projection of the National Institute of Population and Social Security Research for forecasts, and say when actual births run below it (they have recently run well below the medium projection).

## Worked examples (fictional places, national rates)

- **Certified centre in a Kanto city.** City births scaled from the national series (about 1,000 in 2016, 687 in 2025), forecast −2.5 %/yr (assumption). Enrolment of 3–5 year olds follows births four years earlier with ratio 2.83 (r 0.99). A plan of 2,600 in 2030 sits 37 % above the 1,895 the births support. In one school district (22 % of the city), 2031 demand of about 406 children keeps 6 providers at 60 each; with 9 today, about 3 exit or merge, leaving roughly 2 large centres of about 140 and 3 small ones of about 35.
- **Member-household temple in a rural town.** 300 households, exits 1.5 %/yr growing 4.1 %/yr (the national growth of grave relocations, FY2002–FY2024). Recurring revenue falls 34 % in 20 years; with fixed cost of 12 million yen, revenue falls below cost from 2039, even counting leaving fees.

Both examples are fictional; the national rates are real. Replace them with the place's own series.
