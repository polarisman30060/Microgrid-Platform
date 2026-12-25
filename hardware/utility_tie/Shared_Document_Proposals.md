# Utility-Tie: Proposed Changes to Shared Documents

Status: proposals only (2026-12-25). None of these files has been edited, because other work shares them. They follow the recommended design in [`Utility_Tie_Architecture.md`](./Utility_Tie_Architecture.md) and depend on the owner's decisions. **No control card change is needed.**

| Document | Now | Proposed | Depends on |
| :--- | :--- | :--- | :--- |
| `docs/System_Safety_and_Protection_Architecture.md` §2 | Utility-Tie: ~115 A, 150–175 A fuse, `Q_PRE` + `Q_ISOL` | 105 A (111 A maximum), 150 A fuse, `Q_ISOL` only, plus `K_PRE` on the line side | Decision 2 |
| Same, §4.2 | Generator is the only E-Stop exception | Add: the charger's internal link stays above 50 V for over a minute after an E-Stop | — |
| `docs/Bus_Capacitance_Droop_and_Transient_Spec.md` §3 | Utility-Tie bank 2–5 mF, charged through a resistor | 13 mF (6.6 mF with one stage), charged by its own converter to match the bus | Decision 2 |
| `docs/Hardware_Standards_and_Control_Power.md` | `Q_PRE` on `CONT_CMD1` for every module | Add the Utility-Tie exception: `CONT_CMD1` drives link charging | Decision 2 |
| `docs/Project_Punchlist.md` | Utility-Tie pre-charge open | Close it | Decision 2 |
| `hardware/STM32_control_card/Utility_Tie_Module_IO_Requirements.md` | `CMD1` = line, `CMD2` = `Q_PRE`, `CMD3` = `Q_ISOL`; `AMC1311` on the AC line; one tank sensor | Signal map in Architecture §8. `Q_ISOL` moves to `CMD2`, as on the generator and Boost; `AMC3330` on the AC line; two tank sensors; a bus-side 96 V sensor | Decisions 1, 2 |
| `hardware/STM32_control_card/STM32_Control_Card_Pinout.md` §4 | Utility-Tie column | Same update | Decisions 1, 2 |
| `hardware/Utility_Tie_Hardware.md` | November baseline | Point to this folder; state that 10.8 kW is input power | All |
| `architecture/nodes/Grid_Interface_Node.md` | Opens the contactors at once on any grid disturbance | On a short dip, stop the gates and keep the contactors closed; open them if it lasts | — |

## CAN protocol

- `CMD_NODE_CONTROL` bytes 3–4: state that for the Grid node this is **96 V output current**. The line-current limit is set at installation to suit the breaker and is not adjustable over CAN.
- `TELEM_GRID_INTERFACE` works as it is.
- New fault codes to consider: link overvoltage, link charging timeout, boost coil overcurrent, second-stage tank overcurrent.
- `FLT_GRD_ANTI_ISLAND`: this unit cannot feed the utility, so the code would only mean a ground fault or line disconnect. Consider renaming it.
