# Proposed Changes to Shared Documents

Status: proposals from the battery converter design (2026-12-25). **None is applied.** Other modules share these files, so the owner decides. Reasons and figures: [`Battery_Converter_Architecture.md`](./Battery_Converter_Architecture.md).

| # | File | Change |
| :---: | :--- | :--- |
| 1 | `hardware/Battery_Isolation_Topology_Study.md` §2–§5, `hardware/Battery_and_BMS_Hardware.md` | `L_k` is 0.65 µH on the 48 V side (2.6 µH on the 96 V side), not 2.2–2.8 µH on the 48 V side. The power formula must use the bus voltage **divided** by the turns ratio |
| 2 | Same files, `Battery_Module_IO_Requirements.md` | Remove the 10–20 µF series capacitor (owner agreed 2026-12-25) |
| 3 | Same files | Switches `IXFN300N20X3`, turns 4:8, `UCC21750`, `AMC3311`, LEM `HO-S` |
| 4 | `architecture/System_State_MAchine.md` Stage 4 | "Ramps DAB phase shift φ from 0°" → "ramps pulse width, then phase". Phase alone gives over 200 A on a dead bus |
| 5 | `Battery_Module_IO_Requirements.md`, `STM32_Control_Card_Pinout.md` §4 (table only) | Add the bus-side 96 V reading on `AIN_08`; note `FLT1_TRIP` low = tripped; discharge relay on `CONT_CMD3` for the startup node. No card change |
| 6 | `docs/Hardware_Standards_and_Control_Power.md`, `System_Safety_and_Protection_Architecture.md` §2, `Project_Punchlist.md` | Battery has no `Q_PRE` (owner agreed 2026-12-25) |
| 7 | `protocol/CAN_Messages_Definitions.md` §3.4 | `TELEM_BATTERY_FAST` byte 7 bit 3 (`Q_PRE` closed) always 0, or reserved (owner agreed to drop `Q_PRE`). No layout change |
| 8 | `protocol/Fault_Codes.md` | Add `0x0206 FLT_BAT_TANK_OC` (bit 0, `LOCKOUT`) and `0x0207 FLT_BAT_PACK_OV` (`FAULT`, wire bit to choose) |
| 9 | `System_Safety_and_Protection_Architecture.md` §2 | State how the pack is connected to its converter's 4.4 mF of capacitors without inrush |
