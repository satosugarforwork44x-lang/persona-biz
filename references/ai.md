# AI in a business case: build, buy, or host

Use with scene `system` (a new internal system or AI tool), or add an `ai` block to any other case (an AI feature in a new business, an AI quoting assistant in an OEM case, the target's AI in an acquisition). Issues B25–B33 and the archetypes of group J then join the review. For a whole IT plan or portfolio (several initiatives, build or buy across them, customer data at vendors, staff-built tools, the IT side of selling a unit) use scene `it_strategy` (`it_strategy.md`).

## What is usually being bought

Most vendors do not build their own language model. They combine public model APIs with prompts, retrieval over the customer's documents, integration and support. In-house teams use the same APIs. The choice is therefore rarely "their model or ours"; it is who **runs, maintains and is accountable for** the system, and what that costs over years.

| Cost block | In-house with a model API | Vendor service (wraps a public model) | Self-hosted open model |
|---|---|---|---|
| Model fees | tokens × provider price | tokens × price × vendor markup, or inside a licence | none per token |
| Servers | small (app, vector store) | inside the licence | GPU server rent dominates |
| People | maintenance, evaluation, security review | vendor's maintenance contract; still an owner inside | most maintenance hours |
| Vendor fees | — | setup, licence, maintenance contract | — |
| Exit | low (own code and data) | migration of prompts, data, integrations | medium |

`scripts/ai_tco.py` computes, per option:

$$C_{\text{model}}=N_{\text{req}}\frac{t_{\text{in}}p_{\text{in}}+t_{\text{out}}p_{\text{out}}}{10^{6}}(1+m),\qquad \text{TCO}(T)=C_{\text{once}}+T\,(C_{\text{model}}+C_{\text{servers}}+h\,r+C_{\text{vendor}})+C_{\text{exit}}$$

with requests per month $N_{\text{req}}$, tokens per request $t$, prices per million tokens $p$, vendor markup $m$, maintenance hours $h$ at rate $r$. In the fictional example, model fees are about a tenth of the monthly cost; maintenance hours decide between building and buying (in-house wins at the assumed hours, the vendor wins if they double). Always run the maintenance-hours scenarios: that number is the weakest assumption.

**Prices change.** Every price needs a source and a date (B26). Providers change prices and retire model versions on their own schedule (B32).

## Evidence

| Finding | Use | Source |
|---|---|---|
| AI raised quality and speed on tasks inside the "jagged frontier" and lowered correctness on a similar-looking task outside it, among 758 consultants | Evaluate on your own tasks with your own cases before deciding (B31); a fluent wrong answer is the main risk | Dell'Acqua et al. 2023 (HBS working paper; Organization Science) |
| Outsourcing manufacturing eroded the "industrial commons" — the capabilities that feed the next products | If the vendor holds all know-how of an AI system central to your work, you lose the ability to change it (B33) | Pisano & Shih 2009 (HBR) |
| Outsourcing can surrender core competences that took years to build | Keep evaluation, data and prompts of core processes in house | Prahalad & Hamel 1990 (HBR) |
| AI changes the operating model: data pipelines, algorithms and experimentation as a "factory" | The running system, not the prototype, is the asset | Iansiti & Lakhani 2020 (HBR) |
| Start with modest, well-scoped process automation rather than moonshots | Pilot on one process with a pass line (B23) | Davenport & Ronanki 2018 (HBR) |
| Purchased AI tools were reported to succeed about twice as often as in-house builds; companies tend to buy for well-understood problems, which flatters vendors | Do not assume either side wins; compare on the same task and the same horizon | MIT NANDA report 2025, via press † (selection effect noted by critics) |
| Value a supplier can capture is bounded by the value it adds | A wrapper with no added value has little to justify its markup (B25) | Brandenburger & Stuart 1996 |
| Activity costs from two numbers: cost per unit of time and time per activity | Cost maintenance hours honestly | Kaplan & Anderson 2004 (HBR) |

## Risks that cost does not show

| Risk | Example | Issue | Reference |
|---|---|---|---|
| Data leaves the company | engineers pasted confidential source code and meeting notes into a public chatbot; the company banned such tools and built internal ones | B27, B29 | an electronics maker, 2023 (news) † |
| The AI pulls out data it should not | instructions hidden in a document make the assistant reveal other documents or call tools | B28 | OWASP Top 10 for LLM Applications (prompt injection, sensitive information disclosure, excessive agency) † |
| Governance | no owner, no logs, no incident plan, staff use unapproved tools ("shadow AI") | B29 | MIC/METI AI Guidelines for Business (version 1.2, 2026) †; NIST AI RMF 1.0 † |
| Lock-in | prompts, embeddings and integrations only exist at the vendor | B30 | — |
| Customer data | OEM drawings or specifications fed to an external AI breach the customer's information security terms | B27, B29 (persona R059) | customer contract, TISAX † |

## Questions for the vendor (and for yourself when building)

1. Which model, which version, from which provider; how are version changes and price changes passed on?
2. Where is data processed and stored, for how long, by which subprocessors; is it used for training?
3. What does the vendor add that we could not get from the model provider directly (B25)?
4. What can the AI read and do; how is untrusted input handled; was injection tested (B28)?
5. How do we leave: export of data, prompts, evaluation set, integrations; at what cost (B30)?
6. Who inside our company understands the system after delivery (B33)?
7. On how many of our own cases was it evaluated, against which baseline (B31)?
