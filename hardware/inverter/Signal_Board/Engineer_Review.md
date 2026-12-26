# Inverter Signal Board: Engineer's Review List

For a power-electronics engineer. Rev 0.1 prototype, 2026-12-25. Nothing here is decided, and the board must not be ordered until it is.

EasyEDA's schematic, board and open-connection checks show no errors, but they do not judge isolation or trip levels.

## 1. Isolation spacing

Smallest gap on any copper layer, measured on the finished layout from pads, tracks, vias and the outlines of the copper areas. The project's target for reinforced isolation is at least 8 mm ([punchlist](../../../docs/Project_Punchlist.md)).

| Between | Gap | Question |
| :--- | :--- | :--- |
| `GND_CTRL` and each gate drive, at the gate supply bricks `PS1`–`PS6` | 6.1 mm | The part's own pins set this gap. Is it enough with the slot under each brick? |
| `GND_CTRL` and the sync pair (`GND_SYNC`), at `U_SPS` (`ADuM6020`) | 7.1 mm | The pads of EasyEDA's footprint set this gap. Accept, or use longer-creepage pads? |
| `HV_MID` sensing and `GND_CTRL` | 8.0 mm | Confirm |
| Neighbouring gate-drive grounds | 8.0 mm | Confirm |
| Drain sense pin and its neighbour, at the DESAT diodes (`D6`, `D10`, `D14`, `D18`, `D22`, `D26`) | 2.6 mm | Same circuit, up to about 450 V apart. The diode's own pads are 2.7 mm apart |
| Rail inputs to each other, at `J_DC` | 1.3 mm | Same circuit, up to 223 V apart |
| Resistors in the sense chains | 0.86 mm | Same circuit, up to 112 V apart |

- `HV_MID` is bonded to Neutral and Earth in the house. Confirm the insulation class, overvoltage category, pollution degree and altitude to design for.
- Check that the isolated parts are rated for this use: `AMC3330`, `UCC21750`, `MGJ2D241505SC`, `ADuM6020`, `ISO1042`.
- `J_DC`, `J_AC1` and `J_AC2` stay live while the bus or house is live. Do they need a cover or lockout?

## 2. Trip levels

| Trip | Level (range) | Question |
| :--- | :--- | :--- |
| Inductor current | 85 A peak (79–92) | Highest normal peak is 69 A in simulation |
| Balancer current | 8.5 A peak (7.9–9.2) | Confirm |
| Either 200 V rail | 218 V (213–223) | Confirm against the capacitor and switch ratings |
| Output voltage | 190 V peak (186–195), 100 µs filter | Close to the rail voltage. Is it useful as a backup? |
| Leakage, 60 Hz | 32 mA RMS (30–33) | Confirm |
| Leakage, DC | 120 mA, plus up to 24 mA of sensor error | 30 mA DC is a firmware trip only. Accept? |
| Shorted switch | About 206 A cold, 163 A hot | Estimate. The worst hot switch could trip at 91 A. Set by a double-pulse test |

## 3. Safety

- **A broken `HV_MID` sense wire is not detected in hardware.** Firmware should compare the rails with the bus. Is that enough?
- **A shorted upper switch can put 200 V DC on the house wiring** until the contactors open. `K_AC` must be able to break 200 V DC.
- **Dead time:** 150 ns, from firmware only.
- **Sense-wire fuses:** none are on this board. Confirm fuses at the rail and line taps.
- **Temperature sensors** must be insulated from the live parts they touch.

## 4. Layout to confirm

- The 100 pF and 220 pF filter parts and the comparators were placed by a script that shortens wiring. Check noise margin on the current and leakage trips.
- Tracks were routed by script. Check the paths of the gate signals and the 5 V supply.
- The 24 V coil supply changes layers through 5 parallel vias, and the 24 V logic supply through 2 at each point. Each coil transistor has 5 ground vias. Coils draw up to 3.8 A at pull-in. Confirm the vias and track widths (2.5 mm and 1.2 mm).
- **`J_DC` wire entry:** the deeper side of the `KF142R-7.62-5P` faces the board edge, and its body overhangs by about 0.3 mm. Check against the maker's drawing that the wires enter from that side.

## 5. Parts to confirm

The parts list leaves 43 lines without an order code. These were chosen to draw the board; they are proposals, and the parts list does not show them yet. Stock and prices are unchecked.

| For | Drawn as | LCSC |
| :--- | :--- | :--- |
| 30.9 kΩ 0.1% 1206, 32 pieces | `RT1206BRD0730K9L` | **None found**; EasyEDA lists this size only at 1% |
| Voltage sensors | `AMC3330DWER` | C2999368 |
| Sync isolators | `ADUM6020-5BRIZ`, `ISO1042DWVR` | C661386, C2671714 |
| Sync surge clamp | `NUP2105LT1G` | C14486 |
| Interlock gate | `SN74LVC1G00DBVR` | C7826 |
| 2.7 V zener | `MMSZ4682T1G` | C236213 |
| `J_DC`, rated 800 V 15 A | `KF142R-7.62-5P` | C7435830 |
| `J_AC1`, `J_AC2` | `GMKDS 3/ 2-7,62` | C5183940 |
| `J_SYNC1`, `J_SYNC2` | `1715734` | C480520 |
| `J_EXT`, coil and contact feedback terminals | `1715721` | C480516 |
| Current sensor plugs, 5-way | `B5B-PH-K-S(LF)(SN)` | C157993 |
| `J_LEAK`, 4-way | `B4B-PH-K-S(LF)(SN)` | C131334 |
| `J_TERM` | `PZ254V-11-02P` | C492401 |
| 499 Ω, 1.8 kΩ, 2 kΩ, 2.55 kΩ (0.1%) | `RT0805BRD07…` | C865521, C706227, C865384, C728648 |
| 3 kΩ, 4.22 kΩ, 5.9 kΩ, 20 kΩ (0.1%) | `RT0805BRD07…` | C728652, C865526, C865580, C469660 |
| 38.3 kΩ, 100 kΩ, 255 kΩ (0.1%) | `RT0805BRD07…` | C326641, C122537, C865330 |
| 60.4 Ω, 1 MΩ (1%) | `RC0805FR-0760R4L`, `RC0805FR-071ML` | C273897, C107700 |
| 33 pF, 220 pF, 2.2 nF C0G | `CL21C…` | C1814, C61747, C28260 |
| 4.7 nF 100 V | `CC0805CG100V472JN` | C54916695 |
| 1 µF film 50 V | `50MU105MC14532` | C3776011 |

- `MGJ2D241505SC`: one distributor lists it as not recommended for new designs. Ask Murata, and ask whether it tolerates this stage's fast edges.
