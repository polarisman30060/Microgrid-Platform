# Proposed Changes to Shared Documents

From the inverter design (2026-12-25). **None are applied:** other modules use these files. The control card needs no change.

| File | Change | Why |
| :--- | :--- | :--- |
| `hardware/Inverter_Modules_Hardware.md` | Replace `FCH023N65S3L4` with `NTH4L025N065SC1`; state surge as 40 A RMS for 3 s; point to `hardware/inverter/` | [Architecture §3, §6](./Inverter_Architecture.md) |
| `architecture/System_Architecture.md` §4.4 | Same surge wording. Say the Boost cannot drain a rail that rises | §5, §6 |
| `docs/System_Safety_and_Protection_Architecture.md` §2 | The AC line contactor must also break 200 V DC. The inverter hardware latch drops its contactors | A shorted switch puts DC on the line |
| `docs/Bus_Capacitance_Droop_and_Transient_Spec.md` §2.1 | Worst 120 V ripple is ~45 A RMS, not ~34. Mention half-wave loads and the balancer | Calculated |
| `architecture/System_State_MAchine.md` Stage 6 | Paralleled inverters close `K_AC` on a dead output and ramp together. Stagger only later joins | One module cannot start the whole house |
| `architecture/nodes/Inverter_Node.md` | Paralleled groups use one shared leakage sensor. Close the master-handoff question if the sync proposal is accepted | §8, [sync](./Inverter_Sync_Proposal.md) |
| `hardware/STM32_control_card/Inverter_Module_IO_Requirements.md` | Update sync pins, overcurrent trip, 16 analog inputs, pre-charge kept | §7–§10 |
| `hardware/STM32_control_card/STM32_Control_Card_Pinout.md` §4 | Inverter column: 12 or 16 analog inputs, 3 contact feedbacks, balancer on `CHC1/2`. No pin changes | §10 |
| `protocol/CAN_Messages_Definitions.md` | Drop the 20 ms inverter sharing command. Use bytes 1–2 as a voltage trim, sent at most every 250 ms | Sharing works without CAN |
| `protocol/CAN_Messages_Definitions.md` | Add inverter slow telemetry: rank, overload %, phase error, rail imbalance | Punchlist item |
| `protocol/Fault_Codes.md` | Add codes for output overvoltage or DC on output, live line before closing, and pre-charge timeout | §7, §9 |
| `docs/Project_Punchlist.md` | Mark sync as proposed; mark pre-charge as kept for the inverter | |

**For the Boost:** confirm its response when one rail rises above 218 V while the other sags. The balancer prevents it, but the Boost would otherwise shut the house down.
