# 5 kW Generator Converter: Bill of Materials

Status: Rev 0.1 draft (2026-12-24). **Do not order from this yet.** See the last section.

"Boost" means the part is already in [`Boost_Converter_BOM.md`](../boost_converter/Boost_Converter_BOM.md); prices are copied from there (checked 2026-11-22). Blank prices have not been checked.

## Power stage

| Function | Part | Qty | Unit USD | Source and status |
| :--- | :--- | ---: | ---: | :--- |
| Main switches `Q1–Q4` | IXYS `IXFN150N65X2`, 650 V, 145 A, SOT-227 | 4 | | New. Confirm output charge and recovery |
| Output diodes `D1/D2` | SemiQ `GHXS100B065S-D3` | 1 | 40.08 | Boost |
| Input bridge | Three-phase diode bridge, 800 V, 60 A | 1 | | On the generator parts list |
| Transformer core | TDK `B67345B0001X087` (`U93/76/30` half) | 2 | 28.43 | Boost |
| Resonant inductor core | TDK `B66335G0000X187` (`E55/28/21` half) | 2 | 5.44 | Boost |
| Resonant capacitors | 68 nF 630 VDC / 400 VAC polypropylene, TDK `B32642B` class | 11 | | New. Confirm ~3 A RMS and ~160 V RMS at 30–70 kHz |
| Input film | TDK `B32778G4107K000`, 100 µF, 450 VDC | 2 | | New. Confirm ~11 A RMS each at 60–120 kHz |
| Input electrolytics | 680 µF, 450 V, 105°C | 2 | | Part to choose |
| Output film | 100 µF, ≥ 200 VDC, ≥ 20 A RMS | 1 | | Part to choose; the input film part suits if its current rating allows |
| Output electrolytics | Nichicon `LGU2D821MELA`, 820 µF, 200 V | 8 | | New. Listed at 3.06 A at 50 kHz; needs ~1.8 A |
| Bleeder | 10 kΩ, ≥ 15 W, ≥ 500 V, or a series set | 1 | | Dissipates 5–8 W |

## Protection and switching

| Function | Part | Qty | Unit USD | Source and status |
| :--- | :--- | ---: | ---: | :--- |
| Main contactor `Q_ISOL` | TE `EV200AAANA`, or `EV200HAANA` for the mirror contact | 1 | 176.03 | Boost |
| Bus fuse | 100 A Class-T with holder | 1 | | Part to choose |
| Generator DC fuse | 32 A, ≥ 500 VDC | 1 | | Part to choose |
| DC isolator | Lockable, ≥ 400 VDC, 32 A | 1 | | Electrician to confirm |
| Thermal discs | Normally closed, 95°C | 2 | | Transformer and inductor |

## Host signal board

| Function | Part | Qty | Unit USD | Source and status |
| :--- | :--- | ---: | ---: | :--- |
| Isolated gate drivers | TI `UCC21520DWR` | 2 | 4.76 | Boost |
| Gate bias supplies | Murata `NXJ2S2415MC-R7` | 4 | 6.32 | Boost. Confirm its isolation suits 275 VDC working |
| Voltage sensing | TI `AMC1311BDWVR` | 3 | 5.90 | Boost |
| Sensing bias supplies | Recom `R1SX-0505/H-R` | 3 | 5.38 | Boost |
| Comparators | TI `TLV3502AIDR` | 2 | 5.15 | Boost |
| Fault latch | TI `SN74LVC1G74DCUR` | 1 | 0.63 | Boost |
| Bus current | LEM `HO 150-S` | 1 | 20.12 | Boost |
| Input current | LEM `HO 50-S` | 1 | 19.99 | Boost |
| Tank current transformer core | TDK `B64290L0048X087` | 1 | 6.52 | Boost |
| Coil temperature, isolated | Three PT1000 channels | 1 | | Circuit to design |
| Coil and valve drivers | onsemi `NVD5117PLT4G` | 3 | 4.15 | Boost |
| Card sockets, 2×10 | Sullins `PPTC102LFBN-RC` (candidate) | 4 | | Boost. One each for `J_ANALOG`, `J_GPIO`, `J_PWM`, `J_POWER_COMMS`; confirm the mating height |

Heatsink, copper bar, wire and insulation follow the Boost's list, for about 250 W of loss including the input bridge.

## Before ordering

1. Measure the test coil (affects transformer turns, not the cores).
2. Read the ratings marked "confirm" from the makers' datasheets.
3. Finish the signal-board schematic, which may change the third table.
