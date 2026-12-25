# Battery Converter Signal Board

Status: Rev 0.1 (2026-12-25). **Circuit written and checked by script only.** No schematic or PCB is drawn, nothing is built or measured, and no power-electronics engineer has reviewed it. Do not order anything from it yet. Belongs to the [2.5 kW battery converter](../Battery_Converter_Architecture.md).

The control card plugs into this board. It carries gate drives, isolated measurements, trips, coil drivers and the BMS link. No power current flows through it.

**The circuit itself is [`signal_board_netlist.py`](./signal_board_netlist.py):** every part, value and connection, plus the checks. Change that file first, then run it with `--write` to remake [`signal_board_netlist.json`](./signal_board_netlist.json) (for drawing the schematic) and [`Battery_Signal_Board_BOM.csv`](./Battery_Signal_Board_BOM.csv) (445 parts, prices and stock unchecked).

## Where the circuits come from

| Block | Source |
| :--- | :--- |
| Gate drives, trip latch, tank trip, 96 V sensing, coil drivers, fan, power | Boost signal board, unchanged circuits |
| Pack voltage sensing and 66 V trip | Same `AMC3311` circuit, new divider |
| BMS link | **New, not used on any earlier board.** Its isolated supply is the control card's CAN supply part |

## Isolated circuits

There are 12. The script checks that only the isolators join them.

| Circuit | Reference | Isolator |
| :--- | :--- | :--- |
| Control | `GND_CTRL` | — |
| Eight gate drives | Each switch's Kelvin source | `UCC21750` + `MGJ2D241505SC` |
| 96 V voltages, module and bus side | `LV_BUS-` | 2 × `AMC3311` |
| Pack voltage | Pack − at the converter | `AMC3311` |
| BMS link | The BMS's own ground | `ISO7731F` + `ADuM6020` |

**Never join the BMS ground to the converter's pack −.** When the BMS opens, the two can differ by the full pack voltage.

## Trips

| Trip | Level | Path |
| :--- | :--- | :--- |
| Tank current, either direction | 175 A peak (170–180) | Comparator |
| Pack overvoltage | 66.0 V (64.6–67.4) | Comparator |
| 96 V overvoltage, module side | 107.8 V (105.6–110.1) | Comparator |
| Shorted switch | ~640 A cold, ~360 A hot (estimate) | Driver turns its own switch off softly, then sets the latch |
| Gate supply lost, or voltage amplifier failed | — | Straight to the latch |
| E-Stop or a thermal disc (`T1`, `L_EXT`) | 24 V chain opens | AND gate and `FLT3_AUX`; no latch |

- **Low = tripped** on `FLT1_TRIP`, so an unplugged board reads as a trip.
- **Speed:** signal to gate-off command is about 0.2 µs typical, 1.1 µs worst case (calculated).
- **Power-up:** the latch starts tripped. Firmware must clear it.
- **Clearing a trip:** set `GATE_EN` low, wait at least 2 ms, pulse `FAULT_LATCH_RST`, check `FLT1_TRIP` is high, then raise `GATE_EN` with the PWM outputs low.
- **DC overcurrent is firmware only:** pack above 85 A, bus above 36 A.

## Scaling for firmware

| Input | Signal | Scale at the ADC |
| :--- | :--- | :--- |
| `AIN_01` | Tank current, pack side | 1.65 V = zero, 8.33 mV/A, ±198 A |
| `AIN_02` | Pack current, `HO 100-S` | 1.50 V = zero, 4.8 mV/A |
| `AIN_03` | 96 V current, `HO 50-S` | 1.50 V = zero, 9.6 mV/A |
| `AIN_04` | Pack voltage | 73.2 V = 3.00 V |
| `AIN_05`, `AIN_08` | 96 V, module side and bus side | 119.6 V = 3.00 V |
| `AIN_06`, `AIN_07` | Heatsink, magnetics | 10 kΩ NTC with 10 kΩ to 3.3 V |

- **Dead time must come from the HRTIM: 200 ns.** The board stops both switches of a leg being on together, but adds no dead time.
- Zero the current sensors at start, before current flows.
- `FAN_PWM` is inverted: no signal gives full fan speed.

## BMS link

The DALY model is not confirmed, so the board takes either link. Connect one only.

| BMS has | Plug | `JP_RX` | `JP_TERM` |
| :--- | :--- | :--- | :--- |
| RS-485 | `J_RS485` (4-way: A, B, GND, GND) | 1–2 | Fit if this is the end of the cable |
| Serial (UART), 3.3 or 5 V | `J_UART` (3-way: TX to BMS, RX from BMS, GND) | 2–3 | Off |

- `BMS_DE` high sends on RS-485, low listens. It does nothing on the serial plug.
- The serial output is 3.3 V. Check that the BMS accepts it.

## Outputs and contacts

- **Coils,** fed from `AUX_COIL_24V`: `CONT_CMD2` is `Q_ISOL`, `CONT_CMD3` is the 96 V bus discharge relay (startup node only).
- **Contact feedback:** 10 mA at 24 V. The `EV200` mirror contact is listed with a 100 mA minimum, so also compare `AIN_05` with `AIN_08`.
- **Not used:** `CONT_CMD1` and `CONT_FB1`.
- **Tank current transformer:** `B64290L0048X087` ring, 200 turns of 32 AWG, one pass of the pack-side tank lead.

## Open items

1. **Confirm the DALY model** and its link, signal level and plug wiring.
2. **BMS isolated supply:** the `ADuM6020` pins match the control card's symbol, but its efficiency (30%) is an estimate and its layout rules were not read. Follow its datasheet for capacitors and radiated noise.
3. Check the `SM712` pins against its datasheet; they were not looked up.
4. Set the shorted-switch trip with a double-pulse test. Hot on-resistance is estimated.
5. Check the `MGJ2D241505SC` is still in production (the Boost list has the same question).
6. Twelve lines in the parts CSV have no LCSC number yet; they are left blank.
7. Have a power-electronics engineer review the trips and isolation spacing before drawing the PCB.
