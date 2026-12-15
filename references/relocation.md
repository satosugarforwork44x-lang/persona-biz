# Relocation and site consolidation (B87–B93)

Scene `relocation` reviews a plan to move production, engineering or offices to another site, or to fold several sites into fewer. Such plans are often made in companies that make money, typically after an acquisition or a merger. The question is not whether the company survives, but whether the move pays once everything it costs is counted, and whether the people asked to move had the time and the terms to decide.

The check that matters most is B90: **when most of the saving comes from people who will not move, the plan is a headcount reduction by another name**, and the loss of what those people carry (skills, quality, delivery, customers) belongs in the case.

| Code | Question | Fails when (assumptions in brackets) |
|---|---|---|
| B87 | Who moves? | The share of affected staff expected to move is not estimated, or is below (60 %) with no backfill plan. A mostly local workforce (≥ 70 % hired in the region) is flagged |
| B88 | Time to decide | A move of home starts fewer than (12) months after the announcement, and dates are not adjusted person by person |
| B89 | Employment terms | Written employment commitment, handling of refusal, support package or individual consultation not stated |
| B90 | The business case | One-off cost or the loss from people who do not move not estimated; (half) or more of the saving from attrition; payback over (5) years |
| B91 | Customers and running programmes | Production moves without a customer re-approval plan or bridge stock; parallel run under (3) months; running development programmes without a transfer plan |
| B92 | Know-how | Key people not named, know-how not written down, not transferred before the move, no retention terms |
| B93 | Legal process and stakeholders | Contract scope of the place of work not checked, union not consulted, local community not told; in Japan, ≈30 or more expected leavers at one site within a month without a re-employment assistance plan |

## Writing `facts.relocation`

```json
"relocation": {
  "announced": "2026-12",
  "moves": [{"function": "production", "start": "2027-05", "people": 220}],
  "people": {"affected": 400, "expected_acceptance": 0.4, "local_hire_share": 0.8, "backfill_plan": null},
  "employment": {"written_commitment": null, "refusal_handling": null, "support_package": null, "support_date": null,
                 "individual_consultation": null, "individual_timing": null, "remote_or_local_roles": null},
  "economics": {"annual_saving": 1200, "saving_breakdown": {"site": 350, "overlap": 200, "attrition": 650},
                "one_off_cost": 2400, "attrition_loss": null, "payback_years": null},
  "continuity": {"production_moves": true, "customer_approval_plan": null, "bridge_stock": "4 weeks",
                 "parallel_run_months": 1, "active_programs_plan": null},
  "knowhow": {"key_people_identified": false, "documented": null, "transfer_before_move": null, "retention_incentive": null},
  "process": {"contract_scope_checked": null, "reemployment_plan": null, "union_consulted": true,
              "local_stakeholders": null, "disclosure_plan": null}
}
```

Same currency for every amount. An employee reviewing their own employer (`perspective: "self"`, `facts.self.role: "worker"`) usually sees none of the economics: leave them `null`, and the report turns them into questions instead of findings. A block whose values are all `null` counts as missing.

The scene can be combined: `"scene": "ma", "also_scenes": ["relocation"]` for a consolidation after an acquisition. The relocation checks also open in `ma` and `turnaround` when `facts.relocation` is given.

## Archetypes (group X)

The sponsor of the consolidation, the employee asked to move home, the employee who cannot move (childcare, care, health), the key expert holding tacit know-how, the head of the receiving site, the customer's quality and purchasing (who approve a change of production site), HR and labour relations, the local municipality, and a guard: the planner who books leavers as savings while saying no one is dismissed. The CFO, the board, the union and the euphemiser from other groups join too.

## What can be done

For management, the options follow the findings: re-decide with the attrition priced in (B90), phase the move and set dates person by person (B88), keep remote, satellite or local roles (B87), commit in writing (B89), protect customers and running programmes first (B91), transfer know-how before people move or leave (B92). "Go ahead as planned" comes last and only when B87–B93 pass.

For an employee: read your own contract's place-of-work scope first, put your circumstances in writing, ask how leaving would be classified for unemployment benefit, compare staying, moving and leaving on paper, and ask through the union in writing with a reply date. None of this is legal advice; individual cases need a lawyer or the labour bureau.

## Rules by country (verify current rules)

| Country | Rule | Bearing |
|---|---|---|
| Japan | Labour Standards Act ordinance art. 5 (from April 2024): the scope of changes to place of work and duties must be stated when a contract is made | B89, B93: what the contract allows |
| Japan | Supreme Court 1986 (transfer orders): an order can be an abuse of rights without business necessity, with an improper motive, or with hardship well beyond what an employee normally bears | B88, B89 |
| Japan | Act on Comprehensive Promotion of Labour Policies art. 24: 30 or more leaving one site within a month for economic reasons needs a re-employment assistance plan, filed a month before the first leaver, with the union's opinion | B93 |
| Japan | Unemployment benefit: leaving because the workplace moved out of commuting range can count as leaving for the employer's reasons; the public employment office decides | employee options |
| US | WARN Act: notice before plant closings and mass layoffs † | B93 |
| EU | Directive 98/59/EC on collective redundancies: information and consultation † | B93 |

† outside the reading list.

## Why these checks

- **Who moves.** Willingness to relocate falls with a working partner, children at school and ties to the region (Brett, Stroh & Reilly 1993).
- **Know-how.** Tacit knowledge moves with people and practice, not with documents (Nonaka & Takeuchi 1995); transfer between sites is slow and lossy (Argote & Ingram 2000); a new line learns its yield again (Bohn & Terwiesch 1999).
- **Customers.** A change of production site is a change the customer must be told about and usually approve again (AIAG PPAP; VDA Volume 2, PPF; IATF 16949 change control).
- **Words.** "Natural attrition" and "no dismissals" can hide a reduction that the case does not price (ethical fading, Tenbrunsel & Messick 2004).
