# A company that public money keeps alive (B86)

A state fund, a policy bank or a ministry as owner, lender or guarantor can keep a losing business going long after a private owner would have sold or closed it. Three mechanisms reinforce each other:

- **Soft budget constraint** (Kornai 1986): losses do not stop the money, because the owner will not let the company fail. Managers learn this and stop treating losses as a deadline.
- **Escalation of commitment and sunk cost** (Staw 1976; Arkes & Blumer 1985): each new round is justified by what was already spent, or by the policy goal, not by the return on the next yen.
- **Political control** (Shleifer & Vishny 1994): decisions wait for the public owner, and closure has a political price, so the market moves faster than the owner decides.

Set `facts.public_backing` and group Q adds a state-fund investment officer (decider) and the taxpayer and public auditor (persuade).

| Code | Question | Facts (`facts.public_backing.…`) | Flags |
|---|---|---|---|
| B86 | Does the public backing have an exit? | `owner`, `owner_share`, `rescue_rounds`, `guarantee`, `loss_years`, `kill_criteria`, `exit_date`, `decision_lead_months`, `justification` | public owner ≥ 20 %, a rescue or a guarantee, **and** ≥ 3 loss years or ≥ 2 rescue rounds with no dated exit or kill criterion; major decisions taking over 12 months; continuation justified by money already spent or by policy ("national", "strategic industry", 国策, 日の丸) |

A deadline imposed from outside (a stock exchange's listing criterion, a court) is not an exit agreed with the owner; record it under `status`, not as `exit_date`.

**Options when B86 hits** (`remedies.py`), ahead of the usual ones: agree the exit with the public owner now (a dated kill criterion and a last round); separate the policy goal from the company (fund the goal through contracts or grants open to any maker, let the company stand on its own); sell or license the technology while it is worth something. For a company that has already failed, only the last remains. The report says plainly: public money that cannot say no is a soft budget, so someone has to set the date the losses will stop the spending.

**Engineers leaving** (`facts.talent_outflow[]`: `{to, field, count, source}`). When the people who hold the technology move to other makers, the report says so under B86 — the know-how trained with public money may live on in the country (a spillover), but the company funded to hold it no longer does — puts the technology sale or licence first, and tells a worker reviewing their own employer that their skills are priced in that wider market. Record where the information comes from; moves reported by people in the industry are often not public.

Thresholds (20 %, 3 years, 2 rounds, 12 months) are review triggers, not norms.

Tested in development on public information (not committed): a printed-OLED maker formed from two electronics groups' units with state-fund money, operating losses of 21–31 bn yen a year on revenue of 2–6 bn yen, several rounds, then civil rehabilitation with the technology business transferred (B46 failed, B86 hit; option: the technology); and a display maker formed from several groups' units with state-fund money, twelve loss years, negative equity and a listing deadline (B46 in doubt, B86 hit; options start with the exit date and separating the policy goal from the company).

## Sources

- Kornai, J. (1986). The soft budget constraint. *Kyklos*, 39(1).
- Staw, B. M. (1976). Knee-deep in the big muddy: A study of escalating commitment to a chosen course of action. *Organizational Behavior and Human Performance*, 16(1).
- Arkes, H. R., & Blumer, C. (1985). The psychology of sunk cost. *Organizational Behavior and Human Decision Processes*, 35(1).
- Shleifer, A., & Vishny, R. W. (1994). Politicians and firms. *Quarterly Journal of Economics*, 109(4).
