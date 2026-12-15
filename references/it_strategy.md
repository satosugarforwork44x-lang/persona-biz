# IT strategy and investment portfolio (B104–B109)

Scene `it_strategy` reviews the IT plan of a business rather than one tool: what to fund, who runs it, where the data goes. Use it for an annual IT plan, a mid-term IT roadmap, a decision to move a vendor-run system in-house (or out), or the IT side of selling a unit. Add an `ai` block when an AI system is among the initiatives: B25–B33 (`ai.md`) and the AI cost comparison (`scripts/ai_tco.py`) then join. Group Z (IT planner, business-unit head, approving executive, the IT staff who will run what is built, legal for customer contracts, staff who build their own tools, IT separation lead, and two guards) sits with group J.

## Why a portfolio fails differently from a single system

- **One rule for different businesses.** A unit with fast product cycles and a unit with long supply obligations and customer change approval need different speeds and controls. Ranking everything on one list with one approval path either slows the fast unit or lets risk through in the slow one (Fine 1998; Weill & Ross 2004).
- **Benefits never measured.** An initiative approved without a baseline cannot show what it delivered; next year's ranking then rests on opinions (Weill & Ross 2004).
- **In-house is cheaper only when someone runs it.** With AI, building is quick; running is not. Hosting, patching, on-call and a second maintainer decide the cost and whether the system survives one person leaving (B106; the cost blocks are in `ai.md`).
- **Customer obligations stop at the vendor.** Customer contracts often limit who may see their drawings, specifications or quality data. If the vendor contract does not carry those terms (subprocessors, breach liability, audit, deletion on exit), the company breaches its customer contract without knowing (B107).
- **Staff build tools anyway.** Macros, scripts and AI-built apps appear wherever IT is slow. Banning them pushes them out of sight; a registry and a light review keep the good ones and find the risky ones (B108).
- **Selling a unit is also an IT project.** Data, systems, licences and access have to be split; transitional services without an end date keep both companies tied together (B109).

## Checks

| Code | Question | Facts (`facts.it.…`) | Flags |
|---|---|---|---|
| B104 | Is the portfolio ranked by what the businesses need? | `initiatives[].unit`, `business_priority`; `units[].clockspeed`; `rules_by_unit` | an initiative no unit ranks; fast and slow units under one rule set |
| B105 | Is each benefit measured? | `initiatives[].benefit_kpi`, `baseline`, `review_after_months` | any missing |
| B106 | Does every in-house or self-hosted system have someone to run it? | `run_owner`, `hosting`, `patching_owner`, `maintainers` | any missing, or fewer than 2 maintainers (assumption) |
| B107 | Do customer obligations travel into vendor contracts? | `customer_data`, `vendor_contract{customer_terms, subprocessors, breach_liability, audit_right, deletion_on_exit}` | any missing for a vendor that handles customer data |
| B108 | Are staff-built tools in the open? | `citizen_tools{count, registry, review_path, owner_on_leave}` | tools exist without registry, review or successor |
| B109 | Is the IT separation of a sold unit planned? | `divestiture{unit, tsa_months, data_split_plan, licence_transfer, access_cutoff_date}` | any missing; transitional services over 24 months (assumption) |

`scripts/it_portfolio.py case.json` prints the totals (one-off and running cost, running cost by sourcing) and the six checks.

## Options

Ranked by the checks that fired: stop customer data reaching vendors until the contract carries the customer's terms (B107), plan the IT separation before signing a sale (B109), insource only with a run plan (B106), re-rank the portfolio by business priority (B104), measure before funding (B105), bring staff-built tools into the open (B108); fund the portfolio as planned only when they pass.

## Limits

- The thresholds (2 maintainers, 24 months) are assumptions.
- The checks do not decide build or buy; `ai_tco.py` compares the options on the same horizon, and neither side is assumed to win.
- Examples are fictional; never put a real company's IT plan, customer names or contract terms into the repository.
