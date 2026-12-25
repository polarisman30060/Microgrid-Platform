# Generator Converter Signal Board

Status: Rev 0.1 (2026-12-24). Schematic drawn and PCB laid out; neither reviewed by an engineer, nothing built or measured. Belongs to the [5 kW generator converter](../Generator_Converter_Architecture.md).

The control card plugs into this board. It carries gate drives, isolated measurements, trips and coil drivers. No power current flows through it.

**The circuit itself is [`signal_board_netlist.py`](./signal_board_netlist.py):** every part, value and connection, plus the checks. [`signal_board_netlist.json`](./signal_board_netlist.json) is made from it (`--write`) for drawing the schematic. Change the Python file first, then rerun it. This page explains the choices.

**Schematic:** open [`Generator_Signal_Board.eprj3`](../Schematic/Generator_Signal_Board/Generator_Signal_Board.eprj3) in EasyEDA Pro (14 pages). It was drawn from the netlist and compared with it pin by pin. The PCB is in the same project.

**Mounting (owner, 2026-12-24):** in the converter enclosure on top of the generator. How to build and test the board: [`Assembly_Guide.md`](./Assembly_Guide.md). Expect engine heat and vibration: terminals along the edges, and screw support beyond the control card's standoffs.

## Isolated circuits

There are 10. The script checks that only the isolators join them.

| Circuit | Reference | Isolator |
| :--- | :--- | :--- |
| Control | `GND_CTRL` | — |
| Four gate drives | Each switch's Kelvin source | `UCC21750` + `MGJ2D241505SC` |
| Generator DC voltage | `HVN` | `AMC3311` |
| 96 V voltages, module and bus side | `LV_BUS-` | 2 × `AMC3311` |
| Coil sensors A, B, C | One each, because a sensor may touch its winding | 3 × `AMC3311` |

## PCB

160 × 176 mm, 4 layers, all parts on top.

| Layer | Use |
| :--- | :--- |
| Top | Parts and tracks |
| Inner 1 | One separate ground plane per isolated circuit |
| Inner 2 | Tracks |
| Bottom | Tracks, with control ground around them |

- **Bottom edge:** the four gate drives and the generator voltage input. **Left edge:** 96 V and coil sensors. **Top and right edges:** 24 V control wiring.
- **Isolation spacing:** 8 mm between control tracks and isolated circuits, and at least 6 mm between isolated circuits. The parts that bridge the gap set less: 7.1 mm between pads at the gate drivers, and 6.1 mm at the gate supply bricks, which have a 1.5 mm slot cut under them.
- **Control card:** sits over the middle on four standoffs. The one nearest its CAN plug must be nylon. No copper or parts lie under that corner.
- **Height:** the card sits 11 mm above this board. The tallest part under it is 4.6 mm, and the area under the card's debug header is empty because its pins hang down there.
- **Labels:** every part number is readable and clear of pads and other labels.
- **Parts to order:** [`Generator_Signal_Board_BOM.csv`](./Generator_Signal_Board_BOM.csv) lists all 417 parts with maker and LCSC numbers.
- **Holes:** 3.2 mm, four at the board corners and four for the card.

## What differs from the Boost signal board

| Item | Boost | Here | Why |
| :--- | :--- | :--- | :--- |
| Gate driver | `UCC21520` dual | 4 × `UCC21750` | Detects a shorted switch, which the converter design requires |
| Gate supply | One 15 V brick split to +12.3/−2.7 V | +15/−5 V brick | The `UCC21750` needs up to 12.8 V to start |
| Voltage sensing | `AMC1311` + separate 5 V bricks | `AMC3311`, supply built in | Removes six bricks; reports its own failure |
| Joining the fault signals | `TLV3502` outputs tied together | Through `BAT54A` diodes | Those outputs are push-pull and must not be tied together |
| Gate enable | OR gate plus inverter | One 3-input AND gate | `GATE_EN`, no trip, and E-Stop chain closed |
| `FLT1_TRIP` | High = tripped | **Low = tripped** | A dead or unplugged board reads as a trip |
| Coil driver | `NVD5117PL` | `NTD5C688NL` | **`NVD5117PL` is a P-channel part and cannot work as a low-side switch** |
| Tank current | Rectified and filtered | Raw waveform at `AIN_06`, 1.65 V = zero | Simpler; sample it from the HRTIM |

## Trips

| Trip | Level | Path |
| :--- | :--- | :--- |
| Tank current, either direction | 69 A peak (67–71) | Comparator |
| Input overvoltage | 319 V (309–329) | Comparator |
| Output overvoltage | 108 V (106–111) | Comparator |
| Shorted switch | ~268 A cold, ~123 A hot | Driver turns its own switch off softly, then sets the latch |
| Gate supply lost, or voltage amplifier failed | — | Straight to the latch |
| E-Stop, thermal discs, insulation monitor | 24 V chain opens | AND gate and `FLT3_AUX`; no latch |

- **Speed:** signal to gate-off is about 0.2 µs typical. The driver datasheet can be read as allowing 0.8 µs at its enable pin, so the worst case is 1.1 µs. The converter's fault simulation used 1 µs.
- **Power-up:** the latch starts tripped until all supplies are good. Firmware must clear it.
- **Driver fault one-shot:** the driver clears its fault only when enabled again, so its fault signal sets the latch through a capacitor. Tied directly, it would lock the board until power was removed. The 1.5–2.1 µs delay lets the soft turn-off finish first.
- **Clearing a trip:** set `GATE_EN` low, wait at least 2 ms, pulse `FAULT_LATCH_RST`, check `FLT1_TRIP` is high, then raise `GATE_EN` with the PWM outputs low.

## Scaling for firmware

| Input | Signal | Scale at the ADC |
| :--- | :--- | :--- |
| `AIN_01` | Generator DC voltage | 401 V = 3.00 V |
| `AIN_02`, `AIN_03` | 96 V, module and bus side | 119.6 V = 3.00 V |
| `AIN_04` | Bus current, `HO 100-S` | 1.50 V = zero, 4.8 mV/A |
| `AIN_05` | Input current, `HO 50-S` | 1.50 V = zero, 9.6 mV/A |
| `AIN_06` | Tank current | 1.65 V = zero, 16.7 mV/A, ±99 A |
| `AIN_07`, `AIN_08` | Heatsink, transformer | 10 kΩ NTC with 10 kΩ to 3.3 V |
| `AIN_09`–`AIN_11` | Coils A, B, C (PT1000) | `V = 3.75 × R / (R + 2490)`; 1.07 V at 0 °C, 1.51 V at 180 °C; about ±4 °C |

- Zero the current sensors at start, before current flows.
- Coil input near 0 V means a shorted sensor or failed amplifier; near 3.3 V means an open sensor. Both count as a fault.
- **An input reading of 0 V does not prove the generator is dead.** Compare it with engine speed.
- The switch-pair inputs are cross-connected, so commanding both switches of a leg turns both off. Firmware must still set the 300 ns dead time.
- `FAN_PWM` is inverted: no signal gives full fan speed.

## Outputs and contacts

- **Coils:** blower contactor, `Q_ISOL`, fuel valve and ignition relay, all fed from `J_COIL_IN`, the genset's E-Stop-switched 24 V. An E-Stop drops all four without firmware.
- **Ignition:** the relay sits off the board, in the engine shutdown panel. Its normally-closed contact grounds the magneto, so a loss of power stops the engine. Magneto voltage never enters this board.
- **Contact feedback:** 10 mA at 24 V, plus a capacitor pulse to keep contacts clean. The `EV200` mirror contact is listed with a 100 mA minimum, so also check `Q_ISOL` by comparing `AIN_02` with `AIN_03`.
- **Throttle servo:** connect only signal and 0 V to `J_THR`. The 5 V pin comes from the board's 1 A supply and must stay open; the servo has its [own supply](../Genset_Integration.md).
- **Speed sensors:** NPN proximity type, 24 V, through optocouplers.

## Parts to get right

- **Gate supply brick:** buy Murata `MGJ2D241505SC` (LCSC `C22409301`). YLPTEC and EVISUN sell copies under the same number; the shock protection depends on this part's insulation. EasyEDA has no Murata entry, so the schematic uses the EVISUN symbol with the Murata footprint and order number.
- **Control card sockets:** the card's plugs are on its underside, so socket contact 1 meets card pin 2, contact 2 meets card pin 1, and so on. The schematic uses the socket's numbers; the script checks each contact's position against the card.
- **`HO-S` current sensor connector:** 1 = +5 V, 2 = 0 V, 3 = output, 4 = reference (open), 5 = overcurrent flag (open). From LEM's drawing, datasheet version 7, page 16.
- **`BAT54A`:** use onsemi `BAT54ALT1G`. Some library symbols for this number show the diodes the wrong way round.
- **Terminals above 250 V** (`J_VIN`, `J_G1`–`J_G4`): 7.62 mm Phoenix `GMKDS 3`, not the 5.08 mm type used elsewhere.
- **Gate resistors:** 2512 size. Each turn-on resistor dissipates about 0.28 W at 100 kHz.

## Limits and open items

1. `AUX_LOGIC_24V` must stay within 21.6–26.4 V for the gate supplies. The control card accepts up to 30 V.
2. Confirm before ordering: the `MGJ2D241505SC` safety rating in Murata's datasheet, and the `EV200` coil inrush (3.8 A listed).
3. Confirm from the `IXFN150N65X2` datasheet: gate charge between −5 and +15 V, and on-resistance when hot. Both are estimates here.
4. Set the final shorted-switch trip and gate resistors with a double-pulse test.
5. An electrician chooses the insulation monitor. Its contact goes to `J_IMD`; fit a link until then.
6. Have a power-electronics engineer review the trip circuits and the isolation spacing, especially the 7.1 mm at the gate drivers and 6.1 mm at the slotted bricks. This board carries up to 342 V.

## Datasheets used

[UCC21750](https://www.ti.com/product/UCC21750) · [AMC3311](https://www.ti.com/document-viewer/AMC3311/datasheet) · [TLV3502](https://www.ti.com/document-viewer/TLV3502/datasheet) · [SN74LVC1G74](https://www.ti.com/document-viewer/SN74LVC1G74/datasheet) · [SN74LVC1G11](https://www.ti.com/product/SN74LVC1G11) · [OPA2376](https://www.ti.com/product/OPA2376) · [SN74AHCT125](https://www.ti.com/product/SN74AHCT125) · [LEM HO-S](https://www.lem.com/sites/default/files/products_datasheets/ho-50__250-s_v7.pdf) · [TSR 1](https://www.tracopower.com/products/tsr1.pdf) · [NVD5117PL](https://www.onsemi.com/pdf/datasheet/nvd5117pl-d.pdf)
