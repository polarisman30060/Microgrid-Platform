# Solar MPPT Module

Status: Rev 0.1 draft (2026-12-25). **Prototype design. Calculated and simulated only; nothing is built or measured.** A power-electronics engineer must review it before anything is built. No code compliance is claimed.

| File | What it holds |
| :--- | :--- |
| [`Solar_MPPT_Architecture.md`](./Solar_MPPT_Architecture.md) | Variant A power card: ratings, circuit, protection, results. Outline of B and C |
| [`Control_Card/README.md`](./Control_Card/README.md) | Small control card: chip, pins, connectors |
| [`Solar_MPPT_Build_Guide.md`](./Solar_MPPT_Build_Guide.md) | How to build, test and install one module |
| [`Solar_MPPT_BOM.md`](./Solar_MPPT_BOM.md) | Complete parts list per module, prices seen |
| [`Proposals_for_Shared_Documents.md`](./Proposals_for_Shared_Documents.md) | Figures elsewhere that do not hold, CAN needs, what the gateway must provide |
| `Netlists/` | [`solar_mppt_netlist.py`](./Netlists/solar_mppt_netlist.py): every part and connection of both boards, with checks. The two JSON files are for drawing the schematics |
| `Simulations/` | Four scripts, each under a minute. `mppt_ratings.py` and `mppt_control.py` need only Python; `mppt_spice.py` and `mppt_shutdown.py` also need `ngspice` |

## Decisions for the owner

1. **Which panels?** Model, or at least voltage, current and wattage. The draft fits one 54-, 60- or 72-cell panel up to 600 W.
2. **How many?** The 96 V capacitor bank is specified for 15 kW of solar, about 34 panels of 440 W. 500 panels would be about 220 kW and 2,300 A at 96 V, which this bus cannot carry.
3. ~~One module per panel, or fewer?~~ **Answered: one per panel.** Reasons in [§9 of the architecture](./Solar_MPPT_Architecture.md#9-one-module-per-panel-or-per-string).
4. **Must panels answer at night?** If yes, each takes about 1 W from the 24 V supply at all times. If no, the module could run from its own panel.

Until 1, 2 and 4 are answered, the circuits assume one panel of up to 600 W, below 70 V in the coldest weather, that answers at night.
