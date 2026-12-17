# Company fit, sourcing, product cycle and product renewal (B81–B85)

Two situations the other checks do not cover: a new-business team with an idea that may not be the company's to build (scene `new_business`), and a marketing department whose product is losing sales in a market that is still there (scene `marketing`). Code: `scripts/product_strategy.py`. Group W (R125–R133) reviews both: a young first-time buyer, a long-time loyal customer, a fast-cycle rival's product planner (guard), the brand manager, the social and e-commerce lead, an ODM/EMS partner, IP and brand out-licensing, business development for M&A and in-licensing (proposers), and the head of the existing channel (guard).

## Scene 1: a new business — does it fit, and where do the missing pieces come from?

| Code | Question | Facts | Flags |
|---|---|---|---|
| B81 | Is this our business? (company fit, 適社性) | `fit.channel_to_target`, `channel_plan`, `customer_overlap`, `brand_fit`, `decision_maker_reachable`, `capabilities.missing[]` | no channel (商流) to the target buyer and no plan; under 30 % of target customers already buy from us; the brand does not fit; the buyer's decision maker cannot be reached; capabilities missing (Teece 1986: who owns the complementary assets captures the value) |
| B82 | Where does each missing capability come from, and in time? | `fit.window_months`, `capabilities.missing[].{path, months}` | a missing capability with no path; a path slower than the market window (Capron & Mitchell 2012) |
| B83 | Is there a second and third product, at the market's pace? | `product_cycle.{own_cycle_months, market_cycle_months, pipeline_count, platform_reuse}` | own cycle over 1.5 × the market's; no follow-on product (a one-hit product); no shared platform (Fine 1998; Wheelwright & Clark 1992) |

**Sourcing table.** For each missing capability the report suggests a first path (`recommend_paths`):

| Capability | First suggestion | Why |
|---|---|---|
| a third party's patent blocks the product | license in (or design around) | a licence is faster than litigation or redesign |
| channel | partner, or buy a distributor | relationships and contracts are slow to build and quick to borrow |
| team or technology slower to build than the window | buy (M&A or acqui-hire) or license in | the window closes before the build is done |
| core to the business | build | keep it in house so it cannot be copied or withdrawn |
| anything else | partner | not core: borrow it and keep the option to buy later |

These are first suggestions, not decisions: price, control and integration risk decide the path (Capron & Mitchell 2012).

**Options when it does not fit.** License the technology or sell the idea (when B83 finds a one-hit product); enter with a partner or buy one (B81); do not enter — pass the idea on or spin it out. The report says plainly: one product with nothing behind it is a launch, not a business.

## Scene 2: marketing — a product losing sales in a market that is still there

| Code | Question | Facts | Flags |
|---|---|---|---|
| B84 | Are new buyers coming in, or is the loyal base only getting older? | `customer_base.{new_customer_share, buyer_median_age, market_median_age, awareness_by_age}` | first-time buyers under 20 % of sales; buyers' median age 10 years or more above the market's; awareness in the youngest cohort under half of the oldest (Sharp 2010; Romaniuk & Sharp 2016: brands grow through new and light buyers and mental and physical availability, not through loyalty) |
| B85 | Is the product dating against rivals? | `own_product.{cycle_months, spec_index, price_index}`, `rivals[]` | own model cycle over 1.5 × the rivals' median; rivals give more specification at the same or lower price (Christensen 1997; Fine 1998) |

**Options, ranked by what the figures show** (`remedies.py`):

| Option | When it fits |
|---|---|
| Close the product gap first (shared platform, ODM partner, specification or price) | B85: behind on specification or cycle |
| Reach new buyers where they look (entry model or sub-brand; social, marketplaces, creators; count first-time buyers) | B84 with a competitive product |
| Change the model: license the brand or patents (IP化) | the brand and patents are worth more than your ability to build at rivals' pace |
| Supply the rivals (modules, components, software, know-how) | your parts or software lead although the finished product lags |
| Earn from the installed base (repair, upgrades, consumables, service plans) | a large loyal base; plan for its decline |
| Harvest honestly, then sell or close the line | both a product gap and an ageing base, no partner or licensee |

When both B84 and B85 hit, the product gap comes first: marketing cannot sell a product that is behind on specification at the same price. A declining business with both moves harvesting ahead of new-buyer campaigns. The report also says: a loyal base that only gets older is a slow decline, not a market.

A product line inside a going company is not checked for the company's going concern (B46) unless `facts.status` is given.

## Thresholds by product category

Set `facts.product_category` (or `facts.industry.type`); the row in `examples/industries.json` → `renewal` replaces the defaults, and `facts.renewal_thresholds` overrides both for one case. `market_cycle_months` fills in when the case gives no market cycle (the report says so). `null` switches a check off where it does not apply.

| Category | Cycle ratio | New buyers below | Age gap | Youth awareness below | Usual market cycle |
|---|---|---|---|---|---|
| default | 1.5 | 20 % | 10 years | half | — |
| consumer_electronics | 1.5 | 20 % | 10 | half | 12 months |
| home_appliances | 1.5 | 15 % | 10 | half | 24 |
| cosmetics | 1.5 | 25 % | 8 | half | 12 |
| food_beverage | 1.5 | 20 % | 10 | half | 6 |
| software_app | 2.0 | 30 % | 8 | half | 3 |
| automotive_vehicle | 1.5 | 15 % | 10 | half | 48 |
| b2b_components | 1.5 | 5 % | off | off | 36 |

All are assumptions (review triggers), not industry norms.

## Outside-in

Reviewing another company from public information: sourcing paths are rarely public, so B82 becomes a question unless a path is given. A company with few buyers in common but a channel plan of its own (a film maker entering skincare by mail order) is not flagged on overlap; the plan is named for the reviewer to check. Missing capabilities are listed under B81 for context and judged under B82. A company that has already failed (B46) gets the options for what is left, not a marketing plan.

Real cases run in testing (public information, not committed): an action-camera maker behind rivals on specification at the price (B85, declining: product gap first, then licensing and supplying rivals); a robot-vacuum maker with a two-year cycle against rivals' yearly launches that went into a pre-packaged Chapter 11 (B46 knock-out, options for what is left); an appliance maker's car project without a dealer channel that was cancelled after no buyer was found (B81, B82); a film maker's skincare entry by mail order on its own collagen and nano technology (fit strong, no issue).

## Limits

- Thresholds are review triggers, not industry norms. Replace them with the category's own figures where known.
- Brand licensing needs quality control in the contract; without it the brand erodes (Keller 1993).
- Specification and price indices are your own teardown and price research; state the source.

## Sources

- Teece, D. J. (1986). Profiting from technological innovation. Research Policy 15(6); Teece (2010). Business models, business strategy and innovation. Long Range Planning 43(2–3).
- Capron, L. & Mitchell, W. (2012). Build, Borrow, or Buy. Harvard Business Review Press.
- Chesbrough, H. (2006). Open Business Models. Harvard Business School Press.
- Christensen, C. M. (1997). The Innovator's Dilemma. Harvard Business School Press.
- Fine, C. H. (1998). Clockspeed. Perseus Books.
- Wheelwright, S. C. & Clark, K. B. (1992). Revolutionizing Product Development. Free Press.
- Sharp, B. (2010). How Brands Grow. Oxford University Press; Romaniuk, J. & Sharp, B. (2016). How Brands Grow Part 2. Oxford University Press.
- Keller, K. L. (1993). Conceptualizing, measuring, and managing customer-based brand equity. Journal of Marketing 57(1).
