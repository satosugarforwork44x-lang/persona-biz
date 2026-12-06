# Primary industry: farming, livestock, indoor farming, fishing, aquaculture, forestry (B68–B73)

Nature sets the volume, the market sets the price, imports set the input cost, and land, water or quota decide whether the business may produce at all. The usual failure in a plan is to take a good year's yield at a peak year's price and to assume the inputs, the right to produce and the people stay as they are. `scripts/primary.py` checks each of these against the history the case gives; missing history is a question (outside-in) or a finding (inside), never a pass.

Set `facts.venture_type: "primary"` or a primary business type in `facts.demand.preset` (`rice_farm`, `vegetable_farm`, `fruit_orchard`, `dairy_farm`, `beef_cattle`, `pig_farm`, `poultry_eggs`, `plant_factory`, `coastal_fishery`, `aquaculture`, `forestry`). That seats group R (cooperative farm adviser, wholesale buyer, insurance officer, livestock hygiene vet, farmland committee, fishery cooperative, input supplier, young farmer, proposer of field-grown and other alternatives) and opens B68–B73. Demand for these products is national or global, so the local trade-area checks stay closed.

| Code | Question | Facts (`facts.primary.…`) | Flags (assumptions in `primary.py`) |
|---|---|---|---|
| B68 | Which year's yield does the plan take, and who pays for the bad year? | `kind`, `yield.{history, plan}`, `insurance.{revenue, yield}` | plan above the 75th percentile of the history; worst year > 20 % below the mean without revenue or yield insurance |
| B69 | Which year's price? | `price.{history, plan, contracted_share}` | plan ≥ 95 % of the peak or above the 75th percentile; price variation > 15 % with < 30 % sold at agreed prices and no revenue insurance |
| B70 | Can input costs be passed on? | `inputs.{share_of_cost, items[{name, imported}], pass_through, hedged}`, `energy.{cost_per_unit, field_price_per_unit}` | purchased inputs > 40 % of cost, not passed on or hedged; indoor: energy per unit above what field-grown produce sells for |
| B71 | What does one outbreak do? | `biosecurity.{sites, plan, insurance, outbreaks_nearby}` | animal stock on one site; no biosecurity plan; no mutual aid or insurance (public compensation pays for culled animals, not for lost sales) |
| B72 | Does the right to produce outlast the payback? | `land.{lease_years_left, payback_years, eligible_owner, water_rights, quota_or_right, boundaries_fixed}` | lease ends before payback; company not eligible to own farmland; no water rights; no fishing right or quota; forest boundaries not fixed |
| B73 | Who will do the work? | `workforce.{owner_age, successor, foreign_share, scheme_change_plan, seasonal_share, seasonal_source}` | owner ≥ 65 without successor; > 30 % of the work on foreign-worker schemes without a plan for the April 2027 scheme change (workers may then change employer); > 50 % seasonal without a secured source |

## What to look at first, by kind

- **Rice, vegetables, fruit**: yield and price history by prefecture (MAFF statistics). Rice prices have been set by the market since production adjustment ended in 2018; a plan written after a price surge must show the mean-price case.
- **Dairy, beef, pigs, poultry**: imported feed and the exchange rate (B70), disease and culling (B71). Classical swine fever has spread in Japan since 2018; avian influenza seasons force whole-farm culling.
- **Indoor farming**: electricity and capital per kg against the field-grown price (B70). Several large vertical farms filed for bankruptcy in 2023–2025 after raising large sums; ask the proposer (R112) to compare field-grown, contract farming and processing.
- **Fishing and aquaculture**: stocks, quotas and the cooperative's fishing rights (B72); water temperature, red tide and fishmeal prices (B68, B70).
- **Forestry**: decades-long cycles, timber prices against imports, subsidies for thinning, unclear boundaries (B72).
- **New entrants**: income from farming alone often does not cover living costs in the first years; ask for the plan's year-by-year income and what the household lives on until then.

Subsidies and direct payments are public funding: if they carry the margin, set `facts.funding_mix` and B63 applies as for welfare.
