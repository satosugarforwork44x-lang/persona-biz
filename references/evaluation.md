# From questions to an evaluation

An outside-in review that stops at questions is not an evaluation. `score_case.py` rolls the checks into dimensions:

| State of a check | Value | Comes from |
|---|---|---|
| issue | −1 | a fact in the case breaks the rule |
| likely issue | −0.5 | signals lean to risk (net strength ≥ 2) |
| open | 0 | no evidence, or signals balance out |
| likely fine | +0.5 | signals lean the right way (net ≥ 2) **and at least one is direct evidence** |
| pass | +1 | a fact in the case satisfies the rule |

Dimension score = persona-weighted mean of its checks. Rating: strong ≥ 0.5, adequate ≥ 0.1, weak > −0.5, critical ≤ −0.5; **unknown** when less than a third of the weight rests on evidence. Confidence: high when three quarters rest on facts or two independent sources, medium from half, otherwise low. Thresholds are assumptions; change them only with a reason.

| Dimension | Checks |
|---|---|
| Market and customer | B1, B2, B9, B16, B36, B43, B54, B58 |
| Technology and differentiation | B37, B38, B39 |
| Feasibility, cost and supply | B40, B41, B42, B44 |
| Turnaround | B47, B48, B49, B50, B51, B52 |
| Small business | B53, B55, B56, B57, B59, B60 |
| Demand and local market | B61, B62, B66 |
| Governance and reputation | B64, B65, B67 |
| Value capture and IP | B8, B34 |
| Scale-up and quality | B10, B11, B13, B14, B15, B24 |
| Finance | B3, B4, B12, B35, B46, B63 |
| Team and organisation | B6, B19, B20, B21, B23 |
| AI and systems | B25–B33 |
| M&A | B17, B18 |

## Asymmetry: proxies raise concern, only direct evidence clears

Job postings, salaries, incubator residence and awards are proxies. They may make a question look worse, but they cannot make it look fine. Clearing needs a direct signal: funding events for B35, customer evidence for B1, B3, B12, B13, B36, patent data for B34, quality or facility data for B10 and B13. This keeps a review from talking itself into a company because it hires well and wins prizes.

## What the report says

- A table of dimensions with rating, evidence share and confidence
- Strongest and weakest dimension
- The questions that would move the evaluation most (highest weight among open or inferred checks)
- Draft verdicts per persona: `hold (inferred)` where signals lean to risk on their checks, `ask first` where their checks are open

Write the narrative from these, and keep three things apart: what the facts show, what the signals suggest, and what is unknown. Never turn the evaluation into investment advice.

## Overall verdict: knock-outs first, never an average

The report opens with an overall verdict. A failed going concern (B46: default, liquidation, business sold, or restructuring with negative net assets) is a knock-out: the verdict is "failed (going concern)" whatever the other dimensions say, and deciders vote kill. If the business moved to a new owner, review that entity as a separate case. Otherwise the weakest core dimensions decide: two critical ones mean "not viable as is", one means "critical gap", weak ones "unproven". A dimension counts as critical only when at least half of it rests on evidence; critical mostly by burden of proof counts as unproven. An unchecked going concern marks the verdict provisional. When three quarters of the core dimensions are unknown (assumption), the verdict is "not enough evidence", never "no knock-out found". Strengths elsewhere never offset a fatal flaw; brand partners and good fermenters did not repay a loan.

## Events are facts, not leans

A signal marked `"confirmed": true` records something that already happened (a default, a write-off, a restructuring, a recall). When its kind is direct evidence for the code, the code is rated `issue` with high confidence, whatever the other signals say. A restructured company that later raised new money still had a funding gap: record the new money as a separate signal and judge the next gap from it.

## Burden of proof for technology claims

For `deep_tech` (B37–B41) and `hardware` (B37, B39–B42), an open technology or feasibility question counts as −0.5 instead of 0, and the dimension is rated `weak` or `critical` instead of `unknown`. The company claims the edge; until an independent benchmark against the strongest production alternative exists and the application's need for the key parameter is shown, the edge is unproven. Benchmarks the company ran itself are proxies: `benchmark` signals clear B37 or B38 only when independent (`technology.md`).

## Report order

The report opens with the overall verdict and **In short** (the three issues that decide it, a failed going concern first; the three questions to ask first; the strongest dimension), then the cast (`cast.md`), the evaluation, issues and questions. Everything else (assumptions, signals, alternatives, demand and trade-area tables, technical panel, passes, OEM margin, worksheet) goes to the appendix.
