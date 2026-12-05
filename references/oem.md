# OEM quotes: the cost–spec squeeze

## The pattern

An OEM supplier answers an RFQ with a BOM build-up, prototypes and a price. Purchasing on the customer side guards a target price; engineering guards the specification; supplier quality asks for process capability at PPAP (VDA: PPF). The usual failure is not one bad decision but a loop:

1. **Cost first**: the BOM is trimmed to reach the target price; the design mean moves towards the limit.
2. **Improvement request**: customer engineering finds the margin too small on prototypes and asks for changes.
3. **Cost ratchet**: the changes raise cost after the price was fixed; purchasing complains.
4. **Endings**:
   - quote above target → **red flag from purchasing, lost bid** (B12);
   - performance not met at prototypes → **technical trust lost** (B11);
   - award without technical clearance → **in series the mean meets the requirement, the spread does not**, and every lot is a fight (B13);
   - or the good ending: a spec placed at the **sweet spot**, priced with a contingency for changes (B14).

`margin.py` makes the squeeze visible before the quote goes out.

## The calculation

For a lower limit $L$ (for example airflow) and an upper limit $U$ (for example noise), with design mean $\mu$ and spread $\sigma$ from prototypes:

$$C_{pk}=\frac{\mu-L}{3\sigma}\quad\text{or}\quad C_{pk}=\frac{U-\mu}{3\sigma},\qquad p_{\text{out}}=\Phi(-3\,C_{pk})$$

Mean needed for a capability $c$, and the extra unit cost if moving the mean costs $k_i$ per unit of requirement $i$:

$$\mu^{*}_i(c)=L_i+3\sigma_i c\;\;(\text{or }U_i-3\sigma_i c),\qquad \Delta C(c)=\sum_i k_i\,\max\bigl(0,\;|\mu^{*}_i(c)-\mu_i|_{\text{towards safety}}\bigr)$$

The **sweet spot** is the highest common $c$ with $\Delta C(c)\le P_{\text{target}}-P_{\text{quote}}$.

Example (`examples/case.oem_rfq.example.json`, fictional): airflow mean 45.6 m³/h against a limit of 45.0 with σ = 0.6 gives $C_{pk}=0.33$, so about 16 % of parts would fall below the limit in series although the mean passes. Reaching $C_{pk}=1.67$ costs 0.34 EUR per unit and lands 0.04 EUR above the target price; the sweet spot inside the target is $C_{pk}\approx1.58$. That gap is what to negotiate: a slightly lower capability target for the first lots with a reduction plan, a price at the target with a change contingency, or a cheaper lever.

## Levers besides moving the mean

| Lever | Effect | Note |
|---|---|---|
| Reduce σ (process, tolerances, supplier capability) | raises $C_{pk}$ without moving the mean | often cheaper in series than more material; needs ramp-up time (yield first: Bohn & Terwiesch 1999) |
| Robust design | less sensitivity to noise factors; aim at the target, not at the limit | quality loss grows with distance from target even inside the limits (Taguchi & Clausing 1990) |
| Re-allocate margin between requirements | spend where $k_i$ is low | the script shows $k_i$ per requirement |
| Price the change risk | contingency in the quote (B14) | avoids the ratchet becoming a claim |
| Activity-based cost of the variant | stop low-volume trims hiding in averages; time-driven ABC needs only cost per minute of capacity and minutes per activity | Cooper & Kaplan 1988; Kaplan & Anderson 2004 (HBR) |

## Who argues what (roster groups C and D)

| Persona | Pushes towards | Typical sentence |
|---|---|---|
| Customer purchasing (R012) | target price | "Your quote is above target; show me the breakdown." |
| Customer engineering (R013) | margin to each requirement | "Prototype B is too close to the limit." |
| Customer supplier quality (R014) | capability at PPAP | "Cpk 1.67 at PPAP, no exceptions." |
| Sales (R016) | winning the award | "We can optimise later." (watch B19) |
| Cost estimator (R017) | BOM and contingency | "Every change after award has a price." |
| Design engineer (R018) | spec margin | "Show σ, not only the mean." |
| Management (R024) | life margin and reputation | "Losing trust costs more than losing one bid." |

## Literature

Within the reading list, the closest support is: price first and cost from it, not cost-plus (Kim & Mauborgne 2000); volume-based allocation distorts variant cost (Cooper & Kaplan 1988); operational effectiveness and cost cutting are not a strategy (Porter, "What Is Strategy?"); yield before capacity at ramp-up (Bohn & Terwiesch 1999); added value bounds what a supplier can capture (Brandenburger & Stuart 1996). No paper in the reading list reports the full squeeze above as a case; target costing literature describes it as the tension between functionality, quality and cost (Cooper & Slagmulder 1997). The widely quoted "design commits 70–80 % of cost" is disputed (Barton, Love & Taylor 2001; Ulrich & Pearson).

$C_{pk}$ thresholds such as 1.33 and 1.67 come from customer requirements and automotive practice (AIAG SPC, VDA), which are outside the reading list; use the customer's own numbers.
