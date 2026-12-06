# Business model: profit formula, patterns, trajectory (B74–B76)

## How a business model is put together

A business model is how a firm creates value for a customer and keeps part of it. Four parts have to fit (Johnson, Christensen & Kagermann 2008):

1. **Customer value proposition**: which job, for whom, better than the alternatives they already use.
2. **Profit formula**: revenue model (price × volume, and how it is charged), cost structure, margin per unit, and resource velocity (how fast assets and stock turn).
3. **Key resources**: people, technology, brand, licences, sites, partners.
4. **Key processes**: how the value is delivered repeatedly at that cost.

The Business Model Canvas (Osterwalder & Pigneur 2010) spreads the same thing over nine boxes (segments, value proposition, channels, relationships, revenue streams, key resources, activities, partners, cost structure); use it to write the model down, then test it with the numbers below. Most models recombine a few dozen known patterns (Gassmann, Frankenberger & Csik 2014). Each pattern has its own failure mode, so naming the pattern tells you what to check first. A model is a hypothesis to test early with small, cheap experiments (McGrath 2010) and it only creates lasting value when competitors cannot copy it easily (Teece 2010).

## B74: does the profit formula close?

`facts.model.unit.{price, variable_cost, volume}`, `facts.model.fixed_cost`. Margin per unit must be positive; the stated volume must exceed break-even volume = fixed cost / margin per unit. If price and variable cost per unit are not known, that is the finding: growth on an unknown formula multiplies an unknown sign.

## B75: does the pattern have its prerequisite?

`facts.model.pattern` and the metrics in `facts.model.unit`. Limits are practitioner rules of thumb (assumptions, `business_model.py`).

| Pattern | What has to be true | Flags |
|---|---|---|
| subscription, saas | customers stay long enough to repay their acquisition | monthly churn > 3 %; lifetime gross margin < 3x CAC; payback > 18 months |
| hardware_plus_subscription | a device sold at a loss is repaid by subscriptions | hardware margin < 0 with < 80 % subscribing; churn as above |
| marketplace | both sides meet often enough; the take rate does not push them to deal around you | take rate > 20 % with > 50 % of transactions between the same pair |
| platform_ads | users × revenue per user covers content and serving | (users, ARPU, cost per user given) |
| freemium | enough free users convert | conversion < 2 % |
| razor_blade | the consumable is bought from you | compatible consumables available |
| franchise | the franchisee earns back the investment | franchisee payback > 5 years |
| asset_heavy_lease | your commitments are no longer than your customers' | commitment > 2x customer contract length (the WeWork mismatch) |
| project_contract | projects priced with their risks | > 20 % overrun |
| direct_sales_product | margin per unit covers selling cost | see B74 |
| commodity | low cost position | cost quartile 3–4 |
| licensing | licensees pay on volume they reach with you | (royalty rate, licensees) |
| public_price_service | the public price covers the staffing the rules require | see B63, B67 |

## B76: trajectory

`facts.history.{year: {revenue, operating_profit, cash}}`, three years or more. **Declining** (a slow squeeze): operating loss in two of the last three years, or revenue falling with a falling margin. **Distressed**: losses in all three, or cash for less than 1.5 years at last year's burn. **Stagnating**: revenue flat (±2 % a year) with a flat or falling margin. With only two years, an operating loss on falling revenue counts as declining, marked "two years only"; anything else stays unknown. B76 fails when the state is declining or distressed and `facts.plan.what_changes` is empty: a plan that extends the past is not a plan.

The state drives the options in `remedies.md`.

Sources: Johnson, Christensen & Kagermann (2008) Reinventing your business model, HBR; Osterwalder & Pigneur (2010) Business Model Generation; Gassmann, Frankenberger & Csik (2014) The Business Model Navigator; Teece (2010) Business models, business strategy and innovation, Long Range Planning; McGrath (2010) Business models: a discovery driven approach, Long Range Planning; Zott & Amit (2010) Business model design: an activity system perspective, Long Range Planning.
