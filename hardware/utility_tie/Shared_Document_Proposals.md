# Utility-Tie: Proposed Changes to Shared Documents

Status: proposals only (2026-12-25). None of these files has been edited, because other work shares them. They follow the recommended design in [`Utility_Tie_Architecture.md`](./Utility_Tie_Architecture.md) and the owner's decisions of 2026-12-25. **No control card change is needed.**

| Document | Now | Proposed | Follows decision |
| :--- | :--- | :--- | :--- |
| `docs/System_Safety_and_Protection_Architecture.md` §2 | Utility-Tie: ~115 A, 150–175 A fuse, `Q_PRE` + `Q_ISOL` | 105 A (111 A maximum), 150 A fuse, `Q_ISOL` only, plus `K_PRE` on the line side | 2 |
| Same, §4.2 | Generator is the only E-Stop exception | Add: the charger's internal link stays above 50 V for over a minute after an E-Stop | — |
| `docs/Bus_Capacitance_Droop_and_Transient_Spec.md` §3 | Utility-Tie bank 2–5 mF, charged through a resistor | 13 mF (6.6 mF with one stage), charged by its own converter to match the bus | 2 |
| `docs/Hardware_Standards_and_Control_Power.md` | `Q_PRE` on `CONT_CMD1` for every module | Add the Utility-Tie exception: `CONT_CMD1` drives link charging | 2 |
| `docs/Project_Punchlist.md` | Utility-Tie pre-charge open | Close it | 2 |
| `hardware/STM32_control_card/Utility_Tie_Module_IO_Requirements.md` | `CMD1` = line, `CMD2` = `Q_PRE`, `CMD3` = `Q_ISOL`; `AMC1311` on the AC line; one tank sensor | Signal map in Architecture §8. `Q_ISOL` moves to `CMD2`, as on the generator and Boost; `AMC3330` on the AC line; two tank sensors; a bus-side 96 V sensor | 1, 2 |
| `hardware/STM32_control_card/STM32_Control_Card_Pinout.md` §4 | Utility-Tie column | Same update | 1, 2 |
| `hardware/Utility_Tie_Hardware.md` | November baseline | Point to this folder; state that 10.8 kW is input power | All |
| `architecture/nodes/Grid_Interface_Node.md` | Opens the contactors at once on any grid disturbance | On a short dip, stop the gates and keep the contactors closed; open them if it lasts | — |

## CAN protocol

- `CMD_NODE_CONTROL` bytes 3–4: state that for the Grid node this is **96 V output current**. The line-current limit is set at installation to suit the breaker and is not adjustable over CAN.
- `TELEM_GRID_INTERFACE` works as it is.
- New fault codes to consider: link overvoltage, link charging timeout, boost coil overcurrent, second-stage tank overcurrent.
- `FLT_GRD_ANTI_ISLAND`: this unit cannot feed the utility, so the code would only mean a ground fault or line disconnect. Consider renaming it.

## Winding guides (2026-12-26, from [`make_windings.py`](./Magnetics/make_windings.py))

Calculated from datasheet sizes and estimated rope sizes. Neither guide has been edited.

| Document | Now | Finding |
| :--- | :--- | :--- |
| Generator build guide §2 | Secondary: two 78-strand ropes, 76 mm wide, in "about 80 mm" | The space is 74.8 mm: 94 mm, less two flanges and two 8 mm margins. **It does not fit.** 60-strand ropes do, with about the same heat |
| Same | 62 × 62 mm flanges | 12.4 mm of edge for a ~12.5 mm deep winding in one direction. Use 68 × 70 mm |
| Same, and Boost magnetics guide §3 | Tube 28.5 × 30.5 mm inside | A core at the top of TDK's tolerance is 28.5 × 30.6 mm. Use 29.0 × 31.2 mm |
| Generator build guide §4 | Ribbon of three 20-strand ropes, 4 turns per layer | About 34 mm needed with the sideways step; the TDK former has 33.4 mm. Two 30-strand ropes need 27 mm |
| Boost magnetics guide §3 | Winding zone 78–80 mm between 8 mm margins and flanges ~91 mm apart | That leaves about 75 mm; the primary is 77.4 mm and the secondary ~76 mm |
| Same, §1 | AC resistance only 1.15–1.20 times DC | Likely too low for 26 AWG in this field. The same method gives this charger's transformer over twice its DC loss. Recheck the Boost losses |
| All users of `B64290L0048X087` | In stock | TDK is withdrawing it with no substitute; last orders 2027-03-19 |
