# Inverter Module

Status: Rev 0.1 draft (2026-12-25). Calculated and simulated only; nothing is built or measured. **Prototype design:** a power-electronics engineer must review it before building, and a licensed electrician before any connection to a house. No code compliance is claimed.

Turns the ±200 V split bus into 120 VAC (Variant A) or 120/240 VAC (Variant B).

| File | Holds |
| :--- | :--- |
| [`Inverter_Architecture.md`](./Inverter_Architecture.md) | Converter design, protection, start and stop, card pins |
| [`Inverter_Sync_Proposal.md`](./Inverter_Sync_Proposal.md) | 60 Hz sync between modules, and loss of the master |
| [`Inverter_Build_Guide.md`](./Inverter_Build_Guide.md) | How to wind, assemble and first test it |
| [`Magnetics/`](./Magnetics/windings.json) | Data for each hand-wound part, and the [script](./Magnetics/winding_check.py) that checks it fits |
| [`Inverter_BOM.md`](./Inverter_BOM.md) | Parts list; prices and stock unchecked |
| [`Shared_Document_Proposals.md`](./Shared_Document_Proposals.md) | Changes needed in documents other modules share |
| [`Simulations/inverter_sim.py`](./Simulations/inverter_sim.py) | Circuit simulation, about 15 s |
| [`Simulations/inverter_calc.py`](./Simulations/inverter_calc.py) | Hand calculations |
| [`Signal_Board/`](./Signal_Board/README.md) | Signal board circuit and [EasyEDA project](./Schematic/Inverter_Signal_Board/README.md). Prototype, not reviewed |

## Decisions (owner, 2026-12-25)

1. **Variant A (120 V) first,** on a signal board that also takes the second leg.
2. **Surge is 40 A RMS (57 A peak) for about 3 s.**
3. **Silicon carbide switches** replace the planned MOSFET.
4. **A 3 A rail balancer is fitted.**
5. **Ground fault: 30 mA in the module,** plus ordinary GFCI outlets or breakers to protect people. Hardware does this for 60 Hz leakage; for DC it is a firmware trip with a 120 mA hardware backup ([why](./Signal_Board/README.md#trips)).
