# Turnaround: reviewing a recovery plan (B47–B51)

Scene `turnaround` reviews a large company's recovery or restructuring plan: cost cuts, plant closures, portfolio pruning, partnerships. The question is not "is the idea good" but "is the recovery real, on time, funded, sold, and does it leave a future".

| Code | Question | Fails when (assumptions in brackets) |
|---|---|---|
| B47 | Is the profit recovery underlying? | One-off items (provision releases, regulatory reversals, estimate changes, asset sales) make up half or more of reported operating profit, or profit without them is zero or negative |
| B48 | Are cost cuts on pace, and structural? | Savings trail the elapsed share of the plan by more than 10 points; or more than 30 % of savings come from deferring investment, development or specification |
| B49 | Is the plan funded? | Cash plus committed lines cover less than 1.5x two years of cash burn plus 24-month maturities |
| B50 | Does the revenue engine work? | Volume guidance cut by 3 % or more; average line-up age above 5 years; a key market falling |
| B51 | Does the plan leave a future? | Advanced or post-plan development paused, or engineering cut, without a restart plan |
| B52 | Is the portfolio pruning checked? | Models cut without an estimate of how much of their volume moves to the remaining models (below 50 %, assumption); growing segments by market and powertrain not covered; more powertrains per model without variant cost (complexity moves from models into variants, B4) |

B46 (going concern) applies too: a speculative-grade rating puts it "in doubt", not "failed", and weighs half of a failure in the evaluation. Existing checks that matter here: B4 (cost allocation hides the cost of low-volume variants), B19 (specification cut called optimisation: variable-cost cuts often are), B20 (dissent recorded), B3 and B5 (numbers sourced, not assumed), B44 (technical concerns of the remaining line-up).

## Writing `facts.turnaround`

```json
"turnaround": {
  "plan": {"name": "...", "start": "FY1", "end": "FY2", "elapsed_share": 0.75},
  "cost": {"target": 5000, "achieved": 3650, "from_deferral": null},
  "profit": {"reported_op": 580, "one_offs": [{"name": "regulatory provision release", "amount": 1030}]},
  "liquidity": {"cash": 21721, "undrawn_lines": 23116, "fcf_annual": -4808, "maturities_24m": null},
  "volume": {"initial_guidance": 3150, "current_guidance": 2985, "market_exposure": {"China": {"trend": "down", "note": "..."}}},
  "pipeline": {"paused_programs": "...", "restart_plan": null, "lineup_age_years": null, "new_models_in_plan": null},
  "portfolio": {"models_before": 56, "models_after": 45, "families": 3, "families_share": 0.8,
                "volume_transfer": null, "growth_coverage": null, "powertrains_per_model_up": true, "variant_cost": null}
}
```

Same unit for every amount (for example 100 million yen). Take one-offs from the company's own profit bridge: the items it labels one-time, regulatory or estimate changes.

## Why these checks

- **Downward spirals.** Large failures decline slowly and then fast; deficits in slack and in strategic investment compound (Hambrick & D'Aveni 1988). A plan that buys this year's profit with next decade's products repeats the spiral.
- **Retrenchment, then recovery.** Turnarounds cut costs and assets first, but recovery needs a renewed revenue engine (Slatter & Lovett 1999). B48 checks the first, B50 and B51 the second.
- **Development lead time.** A paused product programme shows up years later as an ageing line-up (Clark & Fujimoto 1991).
- **Declaring victory too soon.** Transformations fail when early numbers are taken as the end (Kotter 1995): one-off profits are the commonest early number.

## Portfolio pruning

Fewer models and families concentrate development and lower complexity cost, which is often right. The risks to ask about: which customers the removed models served and where they go, whether the remaining families cover the markets that are growing, and what suppliers lose (stranded tooling, volume). The supplier archetype (R079) and the dealer network (R082) carry these questions.
