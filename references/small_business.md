# Small business and sole proprietors (B53–B60)

Scene `small_business` reviews a small or medium firm (`venture_type: "sme"`) or a one-person business (`"sole_proprietor"`). What sinks these businesses is rarely the idea: it is one person carrying everything, a few customers or one platform, costs that cannot be passed on, no successor, and cash tied up in stock and receivables.

| Code | Question | Fails when (assumptions in brackets) |
|---|---|---|
| B53 | Can the business run without one person? | No deputy, or know-how not written down |
| B54 | Is revenue spread? | Largest customer above 30 %, top three above 60 %, or more than 30 % of revenue from investors who are also customers. Also applies to start-ups, new businesses and OEM suppliers |
| B55 | Is succession planned? | No successor and the owner is 60 or older (or age unknown); a personal guarantee on loans (a common block to handing over) |
| B56 | Are cost increases passed on? | Less than half of cost increases passed to customers |
| B57 | Are skills being handed on? | More than 30 % of staff aged 60+ without a transfer plan |
| B58 | Does one platform or channel decide sales? | One marketplace, app store or channel above 50 % of sales; terms it can change alone make it worse |
| B59 | Is the owner paid fairly for the hours? | Profit divided by all hours worked below the owner's target hourly rate; more than 60 hours a week |
| B60 | Does working capital fit the cash? | Cash conversion cycle (inventory + receivable − payable days) above 90 days, or longer than the days of costs the cash covers |

For a sole proprietor, team checks (B6, B19, B20, B23, B57) are skipped. Going concern (B46) applies.

## Writing the facts

```json
"venture_type": "sme",
"small": {"key_person": {"who": "owner", "deputy": false, "documented": false},
          "succession": {"owner_age": 68, "successor": null, "personal_guarantee": true},
          "pass_through": {"passed_share": 0.4},
          "workforce": {"age_60_plus_share": 0.35, "transfer_plan": null}},
"customers": {"top1_share": 0.45, "top3_share": 0.7, "investor_revenue_share": null},
"channels": {"top_channel": "one marketplace", "top_channel_share": 0.85, "unilateral_terms": true},
"owner": {"profit_annual": 3000000, "hours_per_week": 62, "target_hourly": 2000},
"working_capital": {"inventory_days": 75, "receivable_days": 14, "payable_days": 0, "cash_days": 60}
```

Outside-in, most of this is not public: the review turns it into questions. A long customer list or a public statement can lean a check, but only the shares settle it.

## Why these checks

- **Succession.** In Teikoku Databank's 2025 survey of about 270,000 firms, 50.1 % had no successor; 51.2 % of SMEs and 57.3 % of small firms. Personal guarantees are a known block to handing over a firm.
- **Price pass-through.** Japan's Act on Fair Subcontracting (in force 2026-01-01, replacing the Subcontract Act) widens coverage and requires customers to negotiate prices; the review asks whether the firm has used it.
- **Owner's pay.** A business that pays its owner less than a job would is not yet a business; count all hours, not only billable ones, and remember social insurance and tax come out of the profit.
- **Platform dependence.** A marketplace can change fees, ranking and account rules alone (persona R091, stance guard).

## Regulation the technical panel adds (Japan, dated)

Tags `subcontracting`, `ecommerce`, `sole_proprietor` with `markets: ["JP"]` raise: the Act on Fair Subcontracting; the qualified invoice system (20 % rule ends with the taxable period including 2026-09-30; sole proprietors get a 30 % rule for 2027–2028); online-sales rules (Specified Commercial Transactions Act disclosures, stealth-marketing ban, PSE/PSC marks). Each is marked "verify current rules".
