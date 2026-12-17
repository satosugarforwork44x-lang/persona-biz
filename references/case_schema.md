# Case schema

One JSON file per case. Examples: `examples/case.oem_rfq.example.json`, `case.startup.example.json`, `case.ma.example.json`.

`score_case.py` stops when a field name looks misspelt or `perspective` is unknown, and lists other unknown fields under "Case warnings".

## Top level

| Field | Meaning |
|---|---|
| `name`, `note` | Short name; what the case is |
| `scene` | `new_business`, `startup`, `ma`, `oem`, `system`, `marketing`, `turnaround`, `small_business`, `relocation`, `program`, `it_strategy` |
| `also_scenes` | Further scenes reviewed at the same time, e.g. a startup that sells components to OEMs: `["oem"]` brings the customer's purchasing, engineering and quality personas and B11–B14 |
| `perspective` | `inside` (default: you have the facts; missing facts count as hits) `outside_in` (public information only: rules whose facts are absent are listed as questions to ask, not as issues; verdicts become "ask first") or `self` (an owner or employee reviewing their own company) |
| `stage` | See `scenes.md` |
| `sources` | `{id: {type, text, n}}`; type `interview`, `survey`, `measurement`, `document`, `customer`, `estimate`, `statistic`, `paper`, `assumption` |
| `exclude_roster` | Roster ids that do not apply, with the reason in `note` |
| `facts` | See below |
| `oem` | OEM quotes only, see below |
| `ai` | Any case with AI, and scene `system`; see below |

## facts

| Field | Used by | Example |
|---|---|---|
| `customer_evidence` | B1 | `["I01: 7 of 9 replaced a repairable appliance"]` |
| `pricing.method` | B2 | `value_based`, `target_minus`, `cost_plus` |
| `pricing.promotion_share` | B16 | `0.4` |
| `unit_economics.{price, unit_cost, volume}` and `*_source` | B3 | `{"price": 9.0, "price_source": "I01"}` |
| `costing.{allocation, variants, variant_fixed_cost_covered}` | B4, B24 | `{"allocation": "activity_based", "variants": 2}` |
| `front_end.{market_study, screening, preliminary_market_assessment}` | B7 | booleans |
| `team.evidence` | B6 | track record items |
| `value_capture` | B8 | patents, complementary assets, approvals |
| `product_type`, `supply_chain` | B9 | `functional` / `innovative`; `efficient` / `responsive` |
| `ramp.{priority, yield_plan}` | B10 | `{"priority": "yield", "yield_plan": "DOE on lot 1–3"}` |
| `single_source[]` | B15 | `{"part": "Motor", "mitigation": null}` |
| `decisions[]` | B19 | `{"text": "…", "changes_spec": true, "customer_impact": null}` |
| `review.dissent_recorded` | B20 | boolean |
| `portfolio.{active, capacity}` | B21 | numbers |
| `regulations[]` | B22 | `{"name": "…", "plan": "…"}` |
| `experiments[]` | B23 | `{"hypothesis": "…", "pass_line": "…"}` |
| `ma.synergies[]`, `ma.integration.{key_people, identity, customers}` | B17, B18 | |
| `venture_type` | report header | `deep_tech`, `hardware`, `software`, `service` |
| `ip.{families, countries, pct, granted, international_market, licence: {exclusive, field}, fto, trade_secret_plan}` | B34 | `{"families": 1, "pct": false, "licence": {"exclusive": null}}` |
| `funding.{cash, monthly_burn, months_to_revenue, capex_to_scale}` | B35 | same currency; capex to the first mass-production line |
| `retention.{churn_monthly, repeat_rate, clv, cac}` | B36 | for parts makers, repeat orders count as retention |
| `value_capture[]`, `complementary_assets[]` | B8 | a filed patent or licence alone does not pass when B34 finds the patent position thin |
| `technology.{key_parameter, alternatives[], regions_checked, position_vs_substitutes, benchmarks[]}` | B37–B39 | see `technology.md`; the landscape is the reviewer's own research |
| `reliability.{materials, loop_materials, mates_with, wetted, bias_voltage, thermal_cycling, additive, feature_um, wall_um, corrosion_um_per_year, life_years, mechanisms[]}` | B40 | `mechanisms[]`: `{name, test, result}`; required names come from `reliability.md` |
| `manufacturing.{cost_per_unit, throughput_per_month, yield, mrl, alternative_costs{}, premium_justified}` | B41 | same currency and volume as the alternatives |
| `supply.{sites[{location, status}], second_site_plan, critical_inputs[{name, sources, countries, mitigation}]}` | B42 | status `operating` or `planned` |
| `relocation.{announced, moves, people, employment, economics, continuity, knowhow, process}` | B87–B93 (scene `relocation`; also `ma`, `turnaround` when given) | see `relocation.md`; a block whose values are all null counts as missing |
| `program.{kind, years_running, open_innovation, people, decisions, metrics, funnel, receiving, participants, funding, ip, transfer}` | B94–B103 (scene `program`; also `new_business` when given) | see `program.md`; a block whose values are all null counts as missing |
| `it.{units, rules_by_unit, initiatives, citizen_tools, divestiture}` | B104–B109 (scene `it_strategy`; also `system` when given; B109 also `ma`) | see `it_strategy.md`; add an `ai` block for AI initiatives |
| `turnaround.{plan, cost, profit, liquidity, volume, pipeline, portfolio}` | B47–B52 (scene `turnaround`) | see `turnaround.md`; `status.rating` adds a speculative-grade check to B46 |
| `small.{key_person, succession, pass_through, workforce}`, `customers`, `channels`, `owner`, `working_capital` | B53–B60 (scene `small_business`) | see `small_business.md`; `venture_type` `sme` or `sole_proprietor` |
| `turnaround.profit.one_offs_unquantified[]` | B47 | one-offs named but without amounts fail B47 |
| `primary.{kind, yield, price, insurance, inputs, energy, biosecurity, land, workforce}` | B68–B73 | see `primary.md`; histories as `{year: value}` |
| `thresholds` | B63–B67 limits | overrides `local_business.DEFAULTS` for this case (`local_business.md`) |
| `demand.{driver, stock, market, plan, plan_reason, price, local}` | B61, B62 | see `demand.md`; `market.demand_from_year` + `share` take local demand from the projection |
| `demand.preset`, `demand.plan_basis` | B61 | business type from `examples/demand_presets.json`; buzz or media in the plan basis fails B61 unless the type is tourism |
| `funding_mix`, `governance`, `owner_comp`, `location` | B63–B66 | see `local_business.md` |
| `markets[]` | technical panel (regulation) | `EU`, `US`, `CN`, `JP`, `KR`: raises each market's chemical and product rules |
| `technology.tags[]`, `technology.addressed` | B44, technical panel | tags for materials, processes, domains (`tech_concerns/`); `addressed`: concern ids or `{id: evidence}` |
| `talent_outflow[]` | B86 evidence, options, worker view | `{to, field, count, source}`: where engineers went; moves the technology sale or licence to the top of the options |
| `public_backing.{owner, owner_share, rescue_rounds, guarantee, loss_years, kill_criteria, exit_date, decision_lead_months, justification}` | B86 | a state fund, policy bank or ministry as owner, lender or guarantor; see `public_backing.md` |
| `status.{checked, sources[], net_assets, revenue, net_loss, default, restructuring, liquidation, business_transferred_to, capital_reduction_to_cover_deficit}` | B46, overall verdict | same currency and year; `checked` only after credit research, gazette notices and filed accounts were searched ; `restructuring` means a legal procedure (civil rehabilitation, corporate reorganisation, Chapter 11), not job cuts or plant closures |
| `fit.{channel_to_target, channel_plan, customer_overlap, brand_fit, decision_maker_reachable, window_months, capabilities.missing[]}` | B81, B82, sourcing table | `missing[]`: `{name, kind (channel, patent, team, technology), build_months, core, blocking_ip, path, months}`; see `product_strategy.md` |
| `product_cycle.{own_cycle_months, market_cycle_months, pipeline_count, platform_reuse}` | B83 | one product and no pipeline is a one-hit product |
| `product_category`, `renewal_thresholds` | B83–B85 thresholds | a key of `renewal` in `examples/industries.json` (e.g. `consumer_electronics`, `b2b_components`); overrides per case |
| `customer_base.{new_customer_share, buyer_median_age, market_median_age, awareness_by_age{}}` | B84 | `awareness_by_age`: `{"20-29": 0.22, "60+": 0.85}` |
| `own_product.{cycle_months, spec_index, price_index}`, `rivals[]` | B85 | `rivals[]`: `{name, cycle_months, spec_index, price_index}`; indices relative to your own product (1.0) |
| `history` | B76, trajectory | `{year: {revenue, operating_profit}}` or a list of `{year, revenue, operating_profit}` |
| `options[]` | B43, alternatives table | `{market, need, unit, competition (low/medium/high), why_ours, source}`; the proposer's own research |
| `signals[]` | report (outside-in) | `{kind, observation, date, source, reading, lean, strength (number or low / medium / high), implies: [codes], confirmed}`; `confirmed: true` for events that already happened; inferences, see `signals.md` |

## oem

| Field | Meaning |
|---|---|
| `cpk_required` | Capability the customer requires (default 1.33 is an assumption) |
| `requirements[]` | `{id, name, unit, direction: "min" or "max", limit, mean, sigma, cost_per_unit, sources}` |
| `quote` | `{currency, target_price, our_price, bom, change_contingency}` |

`mean` and `sigma` come from prototypes or simulation; say how many parts. `cost_per_unit` is the unit cost of moving the mean by one unit of the requirement, from the cost estimator, or an assumption.

Never put real customer names, part numbers, drawings or prices into a case that leaves the company.

## ai

| Field | Used by | Meaning |
|---|---|---|
| `prices.{source, date}` | B26 | where and when model prices were read |
| `vendor.{role, model_origin, added_value, exit_plan, data_export}` | B25, B30 | `role: vendor` when an outside company delivers; `model_origin`: `third_party_api`, `own_model`, `open_model_selfhosted` |
| `data_flow.{leaves_company, processing_region, retention_days, training_opt_out, subprocessors_listed}` | B27 | "unknown" counts as unanswered |
| `access.{least_privilege, human_approval_for_actions, untrusted_input, injection_tested}` | B28 | |
| `governance.{owner, policy, logs, incident_plan, approved_tools}` | B29 | |
| `evaluation.{own_task_eval, n_cases, baseline}` | B31 | fewer than 30 own cases counts as a hit (assumption) |
| `model_change_plan`, `skills_retained` | B32, B33 | text |
| `tco` | `ai_tco.py`, B26 | `{currency, horizon_months, usage: {requests_per_month, tokens_in, tokens_out}, options: [{id, name, once: {…}, monthly: {hosting, maintenance_hours, hour_rate, licence, maintenance_contract, …}, model: {price_in_per_mtok, price_out_per_mtok, markup}, exit_cost}]}` |
