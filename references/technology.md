# Technology and differentiation (B37–B39)

A technology review asks three questions, in this order. Answer them from the reviewer's own research: the competitive landscape is public, so B39 is never an "ask the company" question.

| Code | Question | Pass needs | Typical failure |
|---|---|---|---|
| B39 | Who else solves the same problem, by any route? | ≥ 3 alternatives (assumption); US, EU, CN, JP checked; at least one other process and one substitute architecture | Comparing only with the processes the company itself names; ignoring China, which hosts several of the largest metal-AM makers |
| B38 | Does the application need the claimed parameter? | The need is stated with a source; ours beyond need by no more than 3x (assumption) or a customer pays for the excess; the cost of the parameter (pressure drop, clogging, yield, price) is addressed; a position against substitutes | "10 µm resolution" sold into an application that runs at ~100 µm; the extra precision costs pumping power and filtration |
| B45 | Can a substitute or an incumbent platform replace or bundle it? | A stated position against each production substitute and each free bundle (`position_vs_substitutes`) | An identity platform ships the feature free to its existing customers; a different cooling architecture removes the part |
| B37 | Is it better, measured independently, against the strongest alternative? | One benchmark that is independent, `better`, and against an alternative already in production | Own lab data against an old baseline; comparing against straight-channel parts instead of the best production design |

## Writing `facts.technology`

```json
"technology": {
  "key_parameter": {"name": "minimum feature", "ours": 10, "need": 100, "unit": "um", "smaller_is_better": true,
                    "need_source": "W12", "customer_pays_for_it": false,
                    "cost_of_parameter": "pressure drop rises roughly with 1/D_h^2; fine channels clog", "cost_addressed": false},
  "alternatives": [{"name": "green-laser LPBF copper", "kind": "other_process", "maturity": "production", "region": "CN", "source": "W10"},
                   {"name": "immersion cooling", "kind": "substitute", "maturity": "production", "region": "US", "source": "W14"}],
  "regions_checked": ["US", "EU", "CN", "JP"],
  "regions_relevant": null,
  "position_vs_substitutes": null,
  "benchmarks": [{"against": "green-laser LPBF copper", "metric": "thermal resistance at equal pumping power", "independent": false, "result": "better"}]
}
```

Mark an alternative `"bundled_free": true` when an incumbent includes it at no extra price for its existing customers (the strongest form of substitution for software). `regions_relevant` narrows the regions B39 requires (default US, EU, CN, JP), for example a service sold only in Japan; give the reason in the case.

`kind`: `same_process` (a direct copy), `other_process` (same part, different manufacturing route), `same_function` (conventional part: skived, brazed, machined), `substitute` (a different architecture that removes the need for the part).

## Why these rules

- **Overshoot.** Performance can exceed what the mainstream customer can use; the excess then stops earning a price premium and the basis of competition moves to cost, reliability and convenience (Bower & Christensen 1995; Christensen 1997). A parameter far beyond the need is not an advantage until a customer pays for it.
- **Every parameter has a cost.** In single-phase channels the pressure drop at fixed flow rises steeply as the hydraulic diameter shrinks (roughly with $1/D_h^2$ in laminar flow, and more at fixed velocity per unit length), and fine channels need filtration (Kandlikar 2005). A cold plate is judged by thermal resistance *at a given pumping power*, not by feature size.
- **Five forces, not one rival.** Substitutes and new entrants limit price as much as direct rivals do (Porter 1979). A landscape without substitute architectures is incomplete.
- **Imitators win without complementary assets.** When patents are thin, the owner of manufacturing, channel and qualification captures the value (Teece 1986), which is why B8 now fails a filed patent plus a licence without complementary assets.
- **Utility, not technology.** A winning idea removes the customer's biggest block to utility at a price the mass of buyers can pay (Kim & Mauborgne 2000).

## Burden of proof

For `deep_tech` (B37–B41) and `hardware` (B37, B39–B42), an open question counts as −0.5 and the dimension cannot be rated `unknown`: the claimed edge is the company's to prove. A review that cannot find an independent benchmark rates the technology `weak`, not "unknown".

## Searches that should precede every technology review

1. The same function by other processes, in each region (for metal AM: China, US, EU, Japan).
2. The best production design of the part today, and its key parameter (the state of the art, not the oldest baseline).
3. Substitute architectures that remove the part (for chip cooling: immersion single- and two-phase, two-phase cold plates, rear-door heat exchangers).
4. Funded start-ups with the same target application (funding signals: `signals.md`).
5. Independent tests (universities, national labs, customers) that compare at equal boundary conditions.
