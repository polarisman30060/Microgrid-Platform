# Inverter Module

Status: Rev 0.1 draft (2026-12-25). Calculated and simulated only; nothing is built or measured. **Prototype design:** a power-electronics engineer must review it before building, and a licensed electrician before any connection to a house. No code compliance is claimed.

Turns the ±200 V split bus into 120 VAC (Variant A) or 120/240 VAC (Variant B).

| File | Holds |
| :--- | :--- |
| [`Inverter_Architecture.md`](./Inverter_Architecture.md) | Converter design, protection, start and stop, card pins |
| [`Inverter_Sync_Proposal.md`](./Inverter_Sync_Proposal.md) | 60 Hz sync between modules, and loss of the master |
| [`Inverter_BOM.md`](./Inverter_BOM.md) | Parts list; prices and stock unchecked |
| [`Shared_Document_Proposals.md`](./Shared_Document_Proposals.md) | Changes needed in documents other modules share |
| [`Simulations/inverter_sim.py`](./Simulations/inverter_sim.py) | Circuit simulation, about 15 s |
| [`Simulations/inverter_calc.py`](./Simulations/inverter_calc.py) | Hand calculations |

The signal board is not started. It waits for the decisions below.

## Decisions for the owner

| # | Question | Recommendation |
| ---: | :--- | :--- |
| 1 | Which variant first? | **Variant A (120 V)**, on a signal board laid out for both legs so Variant B only adds parts |
| 2 | What does "40 A surge" mean? | **40 A RMS (57 A peak) for about 3 s.** At 40 A peak, a hard-starting 1/2 HP pump did not start in simulation |
| 3 | Replace the MOSFET? | **Yes, with a SiC part.** The planned one is unsafe in this circuit |
| 4 | Fit a small rail balancer? | **Yes, 3 A.** Otherwise one hair dryer on low can shut down the bus when little else is running |
| 5 | Ground-fault level? | **30 mA in the module** to protect wiring and equipment, plus ordinary GFCI outlets or breakers to protect people |
