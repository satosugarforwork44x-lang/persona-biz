# Local, publicly funded and family-run businesses (B63–B66)

Childcare, after-school clubs, play facilities, day services, home care, rehabilitation, nursing homes, temples and shrines: demand follows local statistics (`demand.md`), and four more things decide whether the operator survives.

| Code | Question | Fails when (assumptions in brackets) |
|---|---|---|
| B63 | Who sets the price? | More than 50 % of revenue from public prices, insurance fees or subsidies without a scenario for the next revision; a subsidy that ends with no replacement |
| B64 | Is the operator trusted? | Incidents or administrative sanctions; staff turnover above 25 %; no third-party evaluation; accounts not published; no complaints process |
| B65 | Is owner and family pay reasonable? | Owner pay outside 0.5–2x the market wage for the role; above 80 % of profit before owner pay; family members paid without a role; related-party rent or deals 20 % above market; pay drawn from offerings or cash without records |
| B67 | Where does the margin come from? | More than 60 % of staff part-time; staffing below the required ratio; wage add-on not fully spent on staff wages; any of it to officer pay; more than half to managers; officer pay above 4x the average staff wage; planned margin above twice the sector average without an explanation |
| B66 | Does the site deliver the volume? | Huff trade-area capture below break-even; too little parking where people drive; entry only across oncoming traffic; no frontage and low visibility; far from transit where people do not drive |

## Public prices (B63)

Care fees are revised about every three years, and the revision sets the business: the 2024 revision was +1.59 %, an unusual interim revision in FY2026 added +2.03 %, and the regular FY2027 revision is under discussion. Raising fees raises users' co-payments and premiums, so increases are contested. Childcare and kindergartens run on a public price; after-school clubs on subsidy plus a capped fee. With no price lever, cost increases (wages, energy) can only be met by volume, staffing ratios or the next revision. Care-business bankruptcies reached a record 176 in 2025, 91 of them in home care (Tokyo Shoko Research).

## Welfare does not make money; check where margin comes from (B67)

Childcare, after-school clubs, day services and home care run on public prices, and their average margins are thin (the care-fee management surveys publish them by service; a privately run after-school club earns very little). When an operator shows more, ask where it comes from:

- **Staffing mix.** Mostly part-time staff lowers cost and continuity; staffing must still meet the required ratio.
- **Wage add-ons meant for workers.** The care, disability and childcare add-ons must be spent on staff wages in an amount above the add-on; allocation among staff is flexible, but markedly skewed allocation is not allowed. Officer pay is not an eligible use in childcare, and in disability services representatives and managers are excluded unless they also work as staff. Skewing toward managers who also work as staff is the grey zone; paying officers from the add-on, or paying it to someone who holds a qualification but has no recorded working hours, is a breach with refunds. Ask for the time records of every recipient. Municipal audits check wage ledgers against the add-on, and cases of subsidies not spent on wages are published.
- **Unrecorded work.** Take-home work (planning, documentation) is unpaid overtime; it lowers the wage bill and raises turnover.
- **Scale and bundling.** Concentrating visits in one building lifts home-care margins, and the fee schedule cuts fees for it.

## Governance and reputation, not buzz (B64)

For welfare, care, childcare and education, demand moves by referral (care managers, other parents), inspections and incidents, not by media attention. A fall, an abuse case or a manager's temper travels through a town faster than any advertisement. Ask for: third-party evaluation results, inspection findings, incident reports, staff turnover, a complaints process, and published accounts (social welfare corporations publish theirs; many other operators do not). Buzz and television belong to marketing; a plan that counts on them fails B61 (except tourism-type temples and shrines, where attention is part of the business and fades).

## Owner and family pay (B65)

A family business can set pay freely; the review needs a yardstick. Japanese tax practice judges whether officer pay is "unreasonably high" against the officer's duties, the company's profit, pay to employees, and pay at similar companies in the same trade and size; use the same four. Watch for family members paid without a role and rent paid to the family above market. Religious corporations are a special case: pay is drawn from offerings and is rarely transparent; large temples tend to formalise it under tax scrutiny. The review asks for the books and states what it could not see; it does not accuse.

## Location and access (B66)

The Huff model (Huff 1964) splits each zone's demand among outlets by attractiveness and travel time:

$$P_{ij} = \frac{A_j / T_{ij}^{\lambda}}{\sum_k A_k / T_{ik}^{\lambda}}$$

with $A$ attractiveness (size, service), $T$ travel time and $\lambda$ the distance decay (2 is a starting assumption; calibrate with customer addresses). Captured demand is the sum over zones of demand × $P$. Then check the faults that close roadside shops: not enough parking in car-dependent areas, entry only across oncoming traffic (a right turn in left-hand traffic), no frontage or visibility, long walks from transit.

## Business types (`examples/demand_presets.json`)

Set `facts.demand.preset` to one of: `kindergarten_or_kodomoen`, `nursery`, `after_school_club`, `kids_play_facility`, `day_service_elderly`, `home_care`, `rehabilitation_outpatient`, `nursing_home`, `member_temple`, `prayer_temple_or_tourist_shrine`, `local_shrine`, `funeral_service`, `driving_school`, `cram_school`, `dental_clinic`. Each gives the driver, price type, reputation sensitivity and whether buzz matters.

Temples and shrines differ from welfare. Member-household temples live on faith × local population; large temples and tourist shrines belong with tourism, where trends and attention matter. Practitioner estimate for member-household temples (unverified, check locally): under about 100 households is near closure; 100–300 supports a part-time priest (most work elsewhere too, and the role is hereditary); about 1,000 or more supports a family of about two generations.

## Thresholds by business type

The limits above are defaults (`local_business.DEFAULTS`: `public_share`, `turnover`, `pay_band`, `pay_of_profit`, `part_time`, `manager_skew`, `officer_to_staff`, `margin_multiple`). A business type can override them in `examples/demand_presets.json` (`thresholds`), and a case can override both (`facts.thresholds`). The report lists every limit that differs from the default and where it came from. For the sector margin in B67, a preset names the official survey to take it from (`sector_margin_source`); once a value is entered as `sector_margin`, cases of that type that give a planned margin but no sector average are compared against it. No figures are filled in yet: take them from the latest survey for the service, with the year.

## Outside-in on a real operator

Tested on two listed operators (a nursery group and a home-care group) from their filings:

- A governance item that is simply not stated is **not known**, not "no": outside-in it becomes a question; only an explicit `false`, an incident, a sanction or high turnover is an issue.
- A margin with no sector average is a question that names the survey to compare with (`sector_margin_source`); with public prices, a margin well above the sector needs an explanation (scale, rent, staffing mix, add-on use).
- Officer pay against the average staff wage is judged for small operators only; for a large group it is noted for comparison with listed peers.
- Mostly public revenue with an equity ratio below 20 % (`equity_buffer`, assumption) is flagged in B63: little room for a fee cut.
