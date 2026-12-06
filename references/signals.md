# Reading indirect signals (outside-in reviews)

Public statements are not all there is. What a company does — whom it hires, how it files patents, where its money comes from — leaks information it does not announce. Record each observation as a signal in `facts.signals`, with date and source, and the issue codes it bears on. The report attaches signals to the open questions. **A signal is an inference, never a fact**: it reorders and sharpens questions; it does not close them.

```json
{"kind": "hiring", "observation": "Mass-production strategy lead advertised", "date": "2026-07", "source": "W09",
 "reading": "Scale-up planned but not yet staffed", "implies": ["B10", "B35"]}
```

## Catalogue

| Kind | Observation | Typical reading | Other explanations (check before trusting) | Codes |
|---|---|---|---|---|
| hiring | Mass-production, process or quality engineers | Moving from lab to factory; yield and capability not yet solved in house | Replacing someone who left | B10, B13, B35 |
| hiring | The same senior role re-posted for months | Hard to fill: niche skills, location or pay | Several openings with one title | B10, B6 |
| hiring | Sales, customer success, account managers | Revenue push; product considered ready | Expansion into a new region | B1, B36 |
| hiring | No postings for a long time | Stable team, or no money to hire | Hiring through networks only | B35 |
| hiring | Salary band high for company size | Funded recently | Single critical hire | B35 |
| patent | Number of patent families, not of documents | Breadth of protection | One family can cover many countries | B34 |
| patent | PCT filing or national filings abroad | International market planned | Defensive filing | B34 |
| patent | Japan: request for early publication (出願公開請求, Patent Act Art. 64) | Wants provisional compensation rights sooner (Art. 65) or to show the filing to investors and customers | Prior art defence | B34 |
| patent | Japan: early or accelerated examination (早期審査) | Needs granted rights soon (investors, licences, litigation) | Programme for start-ups lowers the bar | B34 |
| patent | Applicant is a university, the company only licenses | Rights depend on licence terms (exclusivity, field, milestones) | Assignment later | B34 |
| patent | Applications withdrawn or lapsed | Narrowing focus or saving cost | Better patents filed instead | B34, B21 |
| funding | Venture rounds (amount, lead investors) | Runway and investor confidence | Tranches tied to milestones | B35 |
| funding | Grants (Japan: NEDO and others; US: SBIR) | Non-dilutive money for technical milestones; often not for mass production | — | B35 |
| funding | Paid-in capital, loans from public lenders | Size of the cushion; debt adds repayment pressure | Capital is not cash | B35 |
| funding | Japan: public financial statements (決算公告) | Real numbers | Only stock companies (株式会社) must publish; a 合同会社 (LLC) has no such duty, so silence means little | B3, B35 |
| facility | Leases a plant, buys production equipment, ISO 9001 / IATF 16949 | Commits to manufacturing | Pilot line only | B10, B13 |
| customer | Customer press releases, joint conference talks, supplier awards | Real demand and qualification | Paid pilots | B1, B13 |
| focus | Job ads and site describe one application more than others | Has picked a beachhead | Marketing choice | B21 |
| silence | No news, no posts, no hiring | Stalled, or quiet before a round | Stealth on purpose | B35 |

## Rules

- Company-level signals only. Do not track or profile individual employees (their personal profiles, moves, posts). A job posting is the company's statement; a person's career is theirs.
- Date every signal; old postings and old patents mislead.
- Prefer two independent signals before leaning on a reading.
- Paywalled databases (company registries, funding databases) can hold the facts; say when a fact sits behind one rather than guessing it.
- Never present an inference as a finding in a report that leaves the reviewer's hands.

## Distress: check before anything else (B46)

Public records show distress before the press does. Search them first, in this order, and record each as a signal of kind `credit` or `filing` (direct evidence); mark events that happened `confirmed: true`.

| Source | What to look for | Reading |
|---|---|---|
| Credit research (Tokyo Shoko Research, Teikoku Databank; abroad: Dun & Bradstreet, Creditreform) | Bankruptcy, restructuring, sponsor search, business transfer, special liquidation | Failed or in doubt |
| Official gazette notices (官報: 決算公告, 減資公告, 合併・解散公告) | Capital and reserves cut to zero or near zero; negative net assets in published accounts | A capital reduction that wipes out reserves usually covers accumulated losses: distress, months before a workout |
| Filed accounts | Revenue against net loss (loss above 10x revenue at commercial stage), negative net assets, debt maturities | In doubt |
| Securitisations and large loans | Maturity dates and amounts | A wall of debt at a fixed date |
| Company news | "New management", "new company", "business succession" | Often the polite announcement of a transfer after failure |

Self-reported valuations and press saying "unicorn status retained" are proxies (kind `valuation`): they cannot clear B35 or B46. After a business transfer, the old entity's investors and creditors carry the loss; the new owner bought the business, usually for a fraction of the capital invested.

## Format

Each signal is `{kind, observation, date, source, reading, lean (risk | ok | neutral), strength, implies: [codes], confirmed}`. A signal without `implies` or with another `lean` would be ignored silently; the report lists such signals under "Case warnings" at the top. A confirmed risk event (a filing, a court record) on an open question is shown among the things that decide the case.
