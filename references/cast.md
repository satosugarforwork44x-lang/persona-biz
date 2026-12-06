# Choosing the cast (who reviews the case)

A roster of about a hundred archetypes is too many for one review, and most of them have nothing to say about a given business: an OEM purchasing manager about a temple, a care manager about a chip-cooling start-up. `scripts/cast.py` chooses the cast before anything is judged.

1. **Profile the case.** Scene, venture type, business type (`demand.preset`), technology facts, AI block, OEM block, public funding, local market, family ownership, perspective.
2. **Fit each roster group** to the profile: 0 (out), 0.5 (marginal), 1 (normal), 1.5 (central). Examples: OEM groups only in OEM cases; technology and competition only for technology ventures; small-business, demand and public-funding groups for local, publicly funded or family-run operators; market and brand only marginal in welfare (buzz matters little there); intellectual property out for welfare and member temples.
3. **Gate the checks.** Checks that only make sense for some businesses apply when the profile fits or the facts are given: demand and trade area (B61, B62, B66) for local businesses; public funding and staffing (B63, B67) for publicly funded ones; governance (B64) for welfare, religious and publicly funded ones; owner pay (B65) for family-run and religious ones; technology checks (B37–B45) for technology ventures; single sources (B15) for hardware and OEM.
4. **Cover every applicable check** with as few personas as possible (greedy set cover, weighted by persona weight × group fit).
5. **Seat** the proposer, every decider of a central group, then other deciders and central reviewers up to the cast size (16, an assumption: a meeting people can hold; `cast_size` in the case overrides it, `"cast": "full"` uses everyone who fits).

The technical panel (`tech_panel.md`) joins on top: it is derived from the concerns themselves.

The report shows the profile, each chosen persona with the reason (which checks it covers, or "decider", "proposes alternatives", "central to …"), the groups left out and why, and any check no fitting persona covers.

## Report order

1. Overall verdict (knock-outs first).
2. **In short**: the three issues that decide it (a failed going concern always first), the three questions to ask first (the swing questions), the strongest dimension.
3. Cast.
4. Evaluation by dimension, issues, questions.
5. Appendix: assumptions, signals, alternatives, demand and trade-area tables, technical panel, passes, OEM margin, review-meeting worksheet.
