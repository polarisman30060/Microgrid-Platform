# 2.5 kW Battery Converter: Bill of Materials

Status: Rev 0.2 draft (2026-12-26). Everything for one converter. **Do not order the power stage or boards yet:** an engineer's review comes first. How to build it: [build guide](./Battery_Converter_Build_Guide.md).

| Mark | Meaning |
| :---: | :--- |
| **A** | Order code known; price copied from the Boost or Generator list (Boost checked 2026-11-22). May be out of date |
| **B** | Order code known; **price and stock not checked** |
| **C** | **Not chosen.** A type to match; nobody has picked a part |

## 1. Power stage

| Part | Order code or type | Qty | Unit USD | Mark | Notes |
| :--- | :--- | ---: | ---: | :---: | :--- |
| Switches `Q1–Q8` | IXYS `IXFN300N20X3`, 200 V, SOT-227 | 8 | 54.98 | A | Ten were cheaper in total ($41.64 each) and leave two spares |
| Pack film capacitors | 100 µF, ≥ 100 VDC, ≥ 10 A RMS at 150 kHz | 4 | | C | Candidate TDK `B32778G4107K000`; confirm its current |
| Pack electrolytics | 1000 µF, 100 V, 105 °C, ≥ 3 A RMS at 100 kHz | 4 | | C | |
| Output film capacitors | 100 µF, ≥ 200 VDC, ≥ 10 A RMS at 150 kHz | 2 | | C | Same candidate |
| Output electrolytics | Nichicon `LGU2D821MELA`, 820 µF, 200 V | 4 | | B | |
| Leg capacitors | Vishay `MKP386M522100JT3`, 2.2 µF, screw-mount | 4 | | B | |
| Bleeder, 96 V side | 10 kΩ, 5 W, ≥ 200 V | 1 | | C | |
| Bleeder, pack side | 4.7 kΩ, 3 W, ≥ 100 V | 1 | | C | |

## 2. Magnetics

Sizes, turns and fit: [`windings.json`](./Magnetics/windings.json).

| Part | Order code or type | Qty | Unit USD | Mark | Notes |
| :--- | :--- | ---: | ---: | :---: | :--- |
| `T1` core | TDK `B67345B0001X087`, U 93/76/30 half | 2 | 28.43 | A | Not `B67345B0002X087`, which is the I-bar |
| `L_EXT` core | TDK `B66335G0000X187`, E 55/28/21 half | 2 | 5.44 | A | |
| `L_EXT` bobbin | TDK `B66252B0000M001` | 1 | | B | One seller lists it as discontinued. Can be made from G10 |
| `CT` ring | TDK `B64290L0048X087` | 1 | 6.52 | A | **TDK is withdrawing it: last orders 2027-03-19.** Buy for all modules together |
| Litz wire | 1250 × 0.1 mm (38 AWG), 10 mm², nylon or silk served, **5.8 mm outside at most** | 10 m | | C | See cut list. **Not 26 AWG** |
| 32 AWG wire | Heavy build, 200 °C | 11 m | | B | One small spool |
| G10/FR4 sheet, 300 × 300 mm | 1.6 mm, 3 mm, 6 mm | 1 each | | B | Flanges; tube; clamp plates |
| Gap shims | G10/FR4 or Nomex: 0.5 mm for `T1`; 0.1, 0.25, 0.5, 1.0 mm for `L_EXT` | Set | | B | `L_EXT` may need up to 3.5 mm per leg |
| Nomex 410 paper | 0.5 mm, about 0.5 m² | 1 | | B | Also between the bars |
| Nomex margin tape | 8 mm wide | 1 roll | | B | |
| Kapton tape, 2 mil | 25 and 50 mm wide | 1 roll each | | B | |
| Sleeving | 4 kV PTFE or silicone-glass, 6 mm bore, wall up to 0.8 mm | 3 m | | B | Two sleeved ropes must pass the `CT` hole together |
| Epoxy | High-temperature, 3M `DP460` type | 1 | | B | |
| M6 stainless rod | 4 × 190 mm, 2 × 95 mm, plus 24 nuts and washers | Set | | B | Outside the cores only |
| Thermal discs | Normally closed, 95 °C, insulated | 2 | | C | |
| NTC sensors | 10 kΩ, B3950, insulated, 105 °C or better | 2 | | C | |

**Litz cut list**

| Winding | Pieces | Length each |
| :--- | ---: | ---: |
| `T1` pack side | 2 | 1.5 m |
| `T1` bus side | 1 | 2.5 m |
| `L_EXT` | 1 | 1.1 m |
| **Needed** | | **6.6 m** |
| Spare: a trial, or one ruined winding | | 3.4 m |
| **Buy** | | **10 m** |

## 3. Protection and switching

| Part | Order code or type | Qty | Unit USD | Mark | Notes |
| :--- | :--- | ---: | ---: | :---: | :--- |
| Pack fuse | Littelfuse `JLLN100`, Class T, 100 A, 125 VDC | 1 | 25.76 | A | At the pack. Plus one spare |
| Pack fuse holder | Class T, 100 A (Littelfuse `LFT30100` series) | 1 | | C | Confirm the exact number |
| Bus fuse | Class T, 50 A, 125 VDC (Littelfuse `JLLN050`) | 1 | | C | Confirm the number. Plus one spare |
| Bus fuse holder | Class T, to suit | 1 | | C | |
| Main contactor `Q_ISOL` | TE `EV200HAANA`, with mirror contact | 1 | ~176 | B | Price is for `EV200AAANA`. A smaller type ≥ 50 A, ≥ 150 VDC would do |
| Battery switch | ≥ 100 A, ≥ 60 VDC, lockable | 1 | | C | Electrician to confirm |
| Pre-charge button | Momentary, ≥ 60 VDC, ≥ 2 A DC | 1 | | C | |
| Pre-charge resistor | 47 Ω, 25 W, aluminium-housed | 2 | | C | Second one is for the discharge lead |
| Sense-wire fuses | 1 A, ≥ 125 VDC, with holders | 3 | | C | For `J_VPK` and `J_V96` |
| Control supply feed fuse | ≥ 80 VDC, sized for the 24 V supply | 1 | | C | |
| 96 V bus discharge relay and 8.2 Ω resistor | | 1 | | C | Startup node only; in the system bank list |

## 4. Circuit boards and sensors

| Part | Order code or type | Qty | Unit USD | Mark | Notes |
| :--- | :--- | ---: | ---: | :---: | :--- |
| Signal board PCB | Not drawn yet | 1 | | C | |
| Signal board parts | 445 parts: [`Battery_Signal_Board_BOM.csv`](./Signal_Board/Battery_Signal_Board_BOM.csv) | Set | | B | Twelve lines have no LCSC number |
| Control card | Rev 2.1, [own list](../STM32_control_card/STM32_Control_Card_BOM.md) | 1 | 75.50 | A | Plus its PCB |
| Card standoffs | M3, 11 mm: 3 brass, 1 nylon | 4 | | B | Generator board figure; confirm on this board |
| Pack current sensor | LEM `HO 100-S-0100` | 1 | | B | |
| Bus current sensor | LEM `HO 50-S-0100` | 1 | 19.99 | A | |
| Sensor plugs | JST `PHR-5` | 2 | | B | |
| NTC plugs | JST `PHR-2` | 2 | | B | |
| BMS plug | JST `PHR-4` (RS-485) or `PHR-3` (serial) | 1 | | B | Buy both; the BMS is unknown |
| Contacts for these plugs | JST `SPH-002T-P0.5S` | 25 | | B | With spares |
| Fan plug | Molex 4-pin fan housing for `47053-1000`, with contacts | 1 | | C | |

## 5. Battery side of the node

| Part | Order code or type | Qty | Unit USD | Mark | Notes |
| :--- | :--- | ---: | ---: | :---: | :--- |
| Isolated 48 V → 24 V supply | Mean Well `RSD-150C-24`, 33.6–62.4 VDC in, 24 V 6.3 A | 1 | | B | Candidate. **Isolation rating not confirmed**; needs ≥ 2.5 kVrms |
| Its output diode stage and fuses | Ideal diode (`LM74700` type) or Schottky | 1 | | C | |
| BMS | DALY Smart, 16S, 48 V, 100 A | 1 | | C | **Confirm exact model and link** |

The pack itself is not in this list.

## 6. Cooling, bars and cable

| Part | Order code or type | Qty | Unit USD | Mark | Notes |
| :--- | :--- | ---: | ---: | :---: | :--- |
| Heatsink | ≤ 0.2 °C/W with one fan, flat face for eight SOT-227 | 1 | | C | The Boost's 250 × 300 × 45 mm type is large enough |
| Fan | Delta `AFB1224VH`, 120 × 25 mm, 24 V | 1 | 20.62 | A | **Do not order: two wires only, no speed control or signal. Choose a 4-wire type.** Add a guard |
| Thermal grease | Non-conductive | 1 | | B | |
| Copper bar, pack side and tank | C110, 3 × 25 mm | 2 m | | B | 80 A |
| Copper bar, 96 V side | C110, 3 × 20 mm | 1.5 m | | B | 33 A |
| Pack cable | 25 mm², fine-strand, 105 °C, red and black | To suit | | B | |
| 96 V cable | 10 mm² or more, 105 °C | To suit | | B | Electrician to size |
| Earth cable | 10 mm², green/yellow | 2 m | | B | |
| Gate and sense wire | 0.5 mm², 600 V, 105 °C, several colours | 20 m | | B | |
| Coil, fan and 24 V wire | 0.75 mm², 105 °C | 10 m | | B | |
| BMS and CAN cable | Shielded twisted pair | To suit | | B | |

## 7. Hardware and box

| Part | Type | Qty | Mark | Notes |
| :--- | :--- | ---: | :---: | :--- |
| M4 screws, switch terminals | Length to suit the bars, with spring washers | 40 | B | 32 used |
| M4 screws, switch mounting | Length to suit the heatsink, with spring washers | 20 | B | 16 used |
| M6 bolts, nuts, spring washers | Stainless or plated, for bars and lugs | 30 | B | |
| Lugs, 10 mm² | M4 and M6 holes | 12 | B | Tank leads: four pack rope ends, two bus, two `L_EXT` |
| Lugs, 25 mm² | To suit the fuse, switch and bars | 12 | B | |
| Insulating bushes and washers | Nylon or G10, 10 mm outside, for M4 and M6 | 20 | B | |
| Bar supports | Insulating standoffs, ≥ 20 mm | 12 | B | |
| Ferrules, heat-shrink, cable ties, markers | High-temperature | Set | B | |
| Box | Earthed metal, tool-opened lid, room for the heatsink outside or ducted | 1 | C | **Size unknown until the layout is drawn** |
| Cable glands, earth stud, warning labels | To suit | Set | C | Include the pre-charge label |

## 8. What to buy when

1. **Now:** Section 2, except the thermal discs if you have not chosen them. You can wind and measure the magnetics.
2. **After the engineer's review:** Sections 1, 3 and 6.
3. **After the signal board is drawn and reviewed:** Section 4.
4. **After the layout is drawn:** the box and Section 7.
5. Read every rating marked "confirm" in the maker's datasheet.

**No total cost is given:** too many prices are unchecked. The parts marked A come to about $656, without spares or shipping.
