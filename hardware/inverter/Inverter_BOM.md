# Inverter Parts List

Status: Rev 0.1 draft (2026-12-25). **Do not order yet.** All prices and stock are **unchecked**: distributor sites were not reachable.

- **Checked** = ratings read in the maker's datasheet.
- **Choose** = a requirement, not a selected part.

| Part | Type | Qty A | Qty B | Status |
| :--- | :--- | ---: | ---: | :--- |
| **Power stage** | | | | |
| Main switches | onsemi `NTH4L025N065SC1`, 650 V SiC, TO-247-4L | 2 | 4 | Checked |
| Inductor cores | Magnetics `78908A7` (XFlux 26µ, 77.8 mm ring), stacks of three | 3 | 6 | Checked |
| Inductor wire | 8.4 mm² of insulated strands (26 AWG bundle), 48 turns, ~7.2 m finished length per inductor | 1 | 2 | Calculated |
| Filter capacitor | 10 µF film, ≥ 250 VAC, X2 or AC-filter type | 1 | 2 | Choose |
| Bus film capacitor | 20 µF, ≥ 400 VDC, ≥ 8 A RMS at 50 kHz per leg | 2 | 2–4 | Choose |
| Bus electrolytic | 470 µF, ≥ 250 VDC, 105 °C | 2 | 2 | Choose; 350 V preferred |
| Bleeder | 22 kΩ, 5 W, ≥ 350 V, plus an LED | 2 | 2 | Choose |
| Output surge arrester | 150 VAC class, 20 mm disc | 1 | 2 | Choose; confirm it survives 200 V DC for 25 ms |
| **Balancer** | | | | |
| Switches | Same SiC part | 2 | 2 | Checked |
| Inductor | ~1 mH, 10 A without saturating (the trip is 8.5 A) | 1 | 1 | Choose |
| **Protection and switching** | | | | |
| Rail fuses | 50 A, ≥ 500 VDC, with holders. The Boost uses `FWP-50A14FA` | 2 | 2 | Confirm DC rating |
| `K_DC` | ≥ 250 VDC per pole, ≥ 40 A, breaks either direction, 24 V coil, mirror contact | 2 poles | 2 poles | Choose |
| `K_AC` | As `K_DC`. **Must break 200 V DC**, not only AC | 1 pole | 2 poles | Choose |
| `K_PRE` | Two poles, ≥ 250 VDC, makes and breaks 2 A, 24 V coil | 1 | 1 | Choose |
| Pre-charge resistor | 100 Ω, 50 W wirewound, survives 10 J, with thermal cut-off | 2 | 2 | Choose |
| Thermal disc | Normally closed, 90–95 °C | 2 | 3 | Choose |
| **Sensing** | | | | |
| Inductor and output current | LEM `HO 50-S-0100`, ±125 A, 3.5 µs | 2 | 4 | Checked |
| Balancer current | LEM `HO 50-S-0100` with 10 turns | 1 | 1 | Checked |
| Leakage | LEM `CTSR 0.3-P`, AC and DC, 20.1 mm hole | 1 | 1 | Checked; one per group when paralleled |
| **Boards and cooling** | | | | |
| Control card | Rev 2.1, [own parts list](../STM32_control_card/STM32_Control_Card_BOM.md) | 1 | 1 | |
| Signal board | [Circuit](./Signal_Board/README.md) and [parts](./Signal_Board/Inverter_Signal_Board_BOM.csv): 472 parts (A), 595 (B). [PCB](./Schematic/Inverter_Signal_Board/README.md) drawn, prototype, not reviewed | 1 | 1 | |
| Gate supplies | Murata `MGJ2D241505SC`, +15/−5 V, counted with the signal board | 4 | 6 | As the generator board |
| Heatsink and fan | ≤ 0.4 °C/W (A) or 0.25 °C/W (B), 24 V fan with speed signal | 1 | 1 | Estimated |

`HFE82V-40` was considered for the contactors. Its DC rating and mirror contact could not be confirmed.
