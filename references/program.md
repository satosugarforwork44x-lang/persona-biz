# A programme that keeps producing new businesses (B94–B103)

Some reviews are not about one venture but about the machine that is meant to produce them year after year: an internal idea contest, an intrapreneurship scheme, a corporate accelerator, a stage-gate process from idea to business decision, often run with an outside partner. Set scene `program` (or `facts.program` in a `new_business` case) and group Y joins: office lead, executive sponsor, the head of the unit that must take the winners, an engineer who proposes, the proposer's line manager (guard), judges, the outside partner, a rejected proposer who will not apply again, HR, a startup in open-innovation programmes, and a guard who reports applicant counts as success. Group H (social dilemmas) sits at the table with full weight, because a programme is a public good inside the company.

## Why a programme fails differently from a venture

A venture fails when its market or its numbers do not hold. A programme fails when the people change:

- **One carrier.** A sponsor or an office lead who does everything is a free-riding opportunity for everyone else; when they move or burn out, the programme stops (Kerr & Bruun 1983).
- **How a project is stopped decides whether people try again.** Most projects should stop at a gate. People accept a negative outcome when the process was fair and explained (Brockner et al. 1994; Kim & Mauborgne 1997); proposers who are dropped without reasons do not apply again, and their colleagues notice.
- **Counting the wrong thing.** Applicant numbers and events are easy to raise and say nothing about whether businesses come out (Kerr 1975).
- **Nowhere to land.** Ideas are rarely the weak link; conversion is (Hansen & Birkinshaw 2007). A winner without a budget and an owner after the last gate goes back to a drawer.
- **Participants carry the cost.** Own time, a career penalty for a stopped project, a manager who can veto: the company keeps the gain, the participant the risk (Burgelman 1983; Edmondson 1999).
- **Outside help that never leaves.** If the partner runs most of it and nobody inside is trained, the programme ends with the contract.

## Checks

| Code | Question | Facts (`facts.program.…`) | Flags |
|---|---|---|---|
| B94 | Does it run without one particular person? | `people.key_roles[{role, backup, documented}]` | a key role without a deputy or a written runbook |
| B95 | Are stops and rejections explained? | `decisions.kill_reasons_given`, `feedback_to_rejected` | either false |
| B96 | Is success measured by outcomes? | `metrics.tracked` | only activity (applicants, ideas, events, participants, media) |
| B97 | Do winners have somewhere to land? | `receiving.budget_after_gate`, `owner_after_gate`, `landing_options` | no budget or no owner after the last gate |
| B98 | Who pays for taking part? | `participants.time_allocation`, `career_safe`, `manager_veto` | own time only; a stop counts against the proposer; the line manager can veto |
| B99 | Is judgement consistent and explainable? | `decisions.criteria_written`, `decision_log`, `judge_calibration` | any missing |
| B100 | Is the money there for as long as projects take? | `funding.committed_years` | fewer than 3 years (assumption) |
| B101 | Who owns the idea? | `ip.ownership_rule`, `inventor_reward`, `startup_terms` (when `open_innovation`) | any missing |
| B102 | Does the pipeline renew? | `funnel.applicants[]`, `reapply_rate`, `first_time_share` | applicants down 30 % or more over the years given (assumption), or renewal not measured |
| B103 | Can the client run it alone? | `people.external_share`, `transfer.client_team_trained`, `runbook`, `exit_plan` | outside partner runs 70 % or more (assumption) and the client team is not trained or has no runbook |

`scripts/program.py case.json` prints the funnel (applicants per year, pass rate at each gate, launches per applicant, cost per launch) and the ten checks.

## Options

For a programme the options are about how it keeps running, ranked by the checks that fired: spread the load (B94), fix where winners land (B97), make stopping fair and visible (B95), take the cost off participants (B98), hand the programme over (B103), pause and redesign the call (B102); run the next cycle as planned only when the checks pass.

## Limits

- The thresholds (3 years, 30 %, 70 %) are assumptions; replace them with the client's own history.
- A programme can pass every check and still produce little if the company has no strategy for where new businesses should go; read B81 (fit) for the projects it produces.
- These checks review a programme design from public research. They do not reproduce any particular firm's method, and examples stay fictional.
