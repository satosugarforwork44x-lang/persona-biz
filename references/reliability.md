# Reliability over life (B40)

A part that performs on day one can still fail the business in year three. The reliability persona (R075) asks which mechanisms the materials, the loop and the geometry make likely, and whether each has a test that passed. `score_case.py` derives the required mechanisms; the plan has to cover them.

| Mechanism | Required when | Why it matters | Typical test |
|---|---|---|---|
| `galvanic` | two or more metals wetted by the same fluid (part plus loop) | The less noble metal corrodes; dissolved copper ions can attack aluminium even without contact. Debris then clogs fine channels. | Mixed-metal loop test with the customer's fluid; ion and conductivity monitoring |
| `erosion_corrosion` | wetted | Flow speed is capped by the erosion limit of copper and tubing | Flow at maximum velocity, wall loss over time |
| `leak_hermeticity` | wetted | One leak above a server outweighs the thermal gain | Pressure decay, helium leak, burst |
| `thermal_fatigue` | CTE mismatch ≥ 5 ppm/K (assumption) with a mating part, or thermal cycling stated | Copper expands about 17 ppm/K, silicon about 2.6: joints and thin walls fatigue under cycling | Thermal cycling to the customer's profile; Coffin–Manson extrapolation |
| `clogging_fouling` | wetted and features ≤ 100 µm (assumption) | The finer the channel, the less debris, biofilm or corrosion product it takes to block it | Particle-loaded flow test; filtration requirement |
| `electrochemical_migration` | bias voltage between conductors and features ≤ 100 µm | Copper migrates from anode to cathode under humidity and bias (CAF in printed boards); smaller spacing shortens time to failure | Temperature–humidity–bias test (IPC-TM-650 2.6.25 style) |
| `porosity_residue` | additive process | Porosity leaks; residues from binders, gels or powder contaminate the fluid | CT scan, density, extractables in the fluid |

CTE values used (approximate handbook values, ppm/K): copper 17, aluminium 23, stainless 17, nickel 13, silver 19, titanium 8.6, silicon 2.6, SiC 4, alumina 7, FR-4 in-plane 15, Invar 1.5.

## Finer means less margin

Corrosion and migration consume a fixed thickness per year, whatever the feature size. With a wall or feature width $w$ and a loss rate $r$, the time to consume it is

$$t \approx \frac{w}{r}$$

so at the same rate a 10 µm feature lasts one tenth as long as a 100 µm feature. Give `wall_um`, `corrosion_um_per_year` (measured in the customer's fluid) and `life_years`; B40 fails when $t < 2\times$ life (the factor 2 is an assumption). Printed-board practice shows the same scaling for migration: reducing the spacing between features increases the risk of conductive anodic filaments.

## Sources

ASHRAE TC 9.9 and OCP guidance on wetted materials and inhibited fluids; server makers' water-cooling requirements (copper ions attack aluminium); Lando, Mitchell & Welsher 1979 and IPC-TM-650 2.6.25 for CAF. See `bibliography.md`.
