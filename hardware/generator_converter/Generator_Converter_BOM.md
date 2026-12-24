# 5 kW Generator Converter: Bill of Materials

Status: Rev 0.3 draft (2026-12-24). Covers one complete converter inside the [integrated genset](./Genset_Integration.md). **Do not order everything yet:** see the last section.

- **Boost** = also used in the [Boost module](../boost_converter/Boost_Converter_BOM.md); prices copied from there (checked 2026-11-22). Blank prices have not been checked.
- **Choose** = a type to match, not a checked part number.
- The generator itself (rotors, stator, frame) is not in this list. Its buying list is in the 3D model's "Build it" tab.

## 1. Power stage

| Part | Type | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Main switches `Q1–Q4` | IXYS `IXFN150N65X2`, 650 V, 145 A, SOT-227 | 4 | | Confirm output charge and recovery |
| Output diodes `D1/D2` | SemiQ `GHXS100B065S-D3`, dual, SOT-227 | 1 | 40.08 | Boost |
| Input bridge | Vishay `VS-60MT80KPbF`, three-phase, 800 V, 60 A | 1 | | 94 × 35 × 30 mm, screw terminals |
| Resonant capacitors `C_r` | 68 nF, 630 VDC / 400 VAC polypropylene, TDK `B32642B` class | 11 | | Confirm ~3 A RMS and ~160 V RMS at 30–70 kHz |
| Input film capacitors | TDK `B32778G4107K000`, 100 µF, 450 VDC | 2 | | Confirm ~11 A RMS each at 60–120 kHz |
| Input electrolytics | Chemi-Con `EKMR451VSN681MA50S`, 680 µF, 450 V, 105 °C, 35 × 50 mm | 2 | | Need ~1 A RMS each. A 5000 h type such as `ELHS451VSN681MA50S` lasts longer |
| Output film capacitor | 100 µF, ≥ 200 VDC, ≥ 20 A RMS at 60–120 kHz | 1 | | Choose |
| Output electrolytics | Nichicon `LGU2D821MELA`, 820 µF, 200 V | 8 | | Listed at 3.06 A at 50 kHz; need ~1.8 A |
| Bleeder | 10 kΩ, 50 W aluminium-housed, ≥ 500 V (Arcol `HS50 10K` class) | 1 | | Dissipates 8–12 W. Mount on the heatsink or panel |

## 2. Transformer and inductor

| Part | Type | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Transformer core | TDK `B67345B0001X087`, `U93/76/30` half | 2 | 28.43 | Boost |
| Inductor core | TDK `B66335G0000X187`, `E55/28/21` half | 2 | 5.44 | Boost |
| Inductor bobbin | For `E55/28/21` | 1 | | Choose |
| Magnet wire | 26 AWG heavy build, 200 °C (`MW35-C`), 2 lb spool | 1 | 35–45 | ~600 m used |
| G10/FR4 sheet, 300 × 300 mm | 1.6, 3 and 6 mm | 1 each | | Bobbin, flanges, clamp plates |
| Gap shims | FR4 or Nomex: 1.5 mm, plus 0.1–0.25 mm | Set | | |
| Nomex 410 paper, 0.5 mm | Sheet, about 0.5 m² | 1 | | Barrier |
| Margin tape, 8 mm; Kapton tape, 25 and 50 mm | Roll | 1 each | | |
| Sleeving, 4 kV PTFE or silicone-glass | 6–8 mm bore | 2 m | | Winding leads |
| M6 stainless threaded rod, nuts, washers | 4 rods for `T1`, 2 for `L_r` | Set | | Outside the core only |
| Thermal discs | Normally closed, 95 °C, insulated | 2 | | `T1` and `L_r` |
| NTC sensors | 10 kΩ, B3950, ring lug, 105 °C or better | 2 | | Heatsink and `T1` |

## 3. Protection and switching

| Part | Type | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Main contactor `Q_ISOL` | TE `EV200HAANA` (with mirror contact) | 1 | ~176 | Boost price is for `EV200AAANA` |
| Bus fuse | Littelfuse `JLLN100`, Class T, 100 A, 125 VDC | 1 | 25.76 | Prices vary a lot between sellers |
| Bus fuse holder | Class T, 100 A, 300 V, one pole (Littelfuse `LFT30100` series) | 1 | | Confirm the exact number |
| Generator DC fuse | Eaton Bussmann `PV-32A14F`, 14 × 51 mm, 32 A, 1000 VDC | 1 | | |
| DC fuse holder | Eaton `CHPV141U`, 14 × 51 mm, 1500 VDC, DIN rail | 1 | | |
| Phase fuses | 14 × 51 mm, 32 A gG, 690 VAC | 3 | | Plus 3 spares. Ask the maker about 480 Hz |
| Phase fuse holder | 14 × 51 mm, 3-pole, 690 VAC, DIN rail | 1 | | Choose |
| 24 V supply feed fuse | 10 A, ≥ 150 VDC, 10 × 38 mm, with holder | 2 | | One per supply |
| DC isolator | Lockable, through-panel handle, ≥ 400 VDC, 32 A | 1 | | Electrician to confirm |
| Insulation monitor | For an ungrounded generator, up to 342 VDC | 1 | | Electrician to choose |
| Microgrid-end breaker | Two-pole DC, ~70 A, ≥ 125 VDC | 1 | | Not in the genset. Electrician to size |

## 4. Circuit boards and sensors

| Part | Type | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Signal board PCB | 160 × 176 mm, 4 layers, 1.6 mm, [EasyEDA project](./Schematic/Generator_Signal_Board/) | 1 | | Usual minimum order is 5 |
| Signal board parts | 417 parts on 76 lines: [`Generator_Signal_Board_BOM.csv`](./Signal_Board/Generator_Signal_Board_BOM.csv) | Set | | Maker and LCSC numbers for every part |
| Control card | Rev 2.1, [own parts list](../STM32_control_card/STM32_Control_Card_BOM.md) | 1 | 75.50 | Plus its 6-layer PCB |
| Card standoffs | M3, **11 mm**: 3 brass, 1 nylon | 4 | | Nylon goes nearest the CAN plug |
| Bus current sensor | LEM `HO 100-S-0100` | 1 | | |
| Input current sensor | LEM `HO 50-S-0100` | 1 | 19.99 | Boost |
| Tank current transformer | TDK `B64290L0048X087` core, 200 turns of 32 AWG | 1 | 6.52 | Boost |
| Current sensor plugs | JST `PHR-5` housing | 2 | | Contacts `SPH-002T-P0.5S`, 14 with spares |
| Temperature sensor plugs | JST `PHR-2` housing | 2 | | Same contacts |
| Fan plug | Molex 4-pin fan housing for `47053-1000` | 1 | | |
| Coil sensors | PT1000, insulated, 180 °C, for casting into the stator | 3 | | One per phase |

## 5. Control power

| Part | Type | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| 24 V supplies `PS_CTRL`, `PS_COOL` | Mean Well `RSD-150D-24`, 67–143 VDC in, 24 V 6.3 A | 2 | | 189 × 77 × 36 mm. Confirm its insulation rating |
| Servo supply `PS_SERVO` | Pololu `D36V50F6`, 6 V, 5.5 A | 1 | | |

## 6. Shutdown

| Part | Type | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Speed relay `K_SPEED` | Pilz `PNOZ s30`, order no. 750330 | 1 | | Confirm sensor type, 400 Hz, lost-sensor trip |
| Safety relay `K_SAFE` | Two-channel, manual reset, 24 VDC, 22.5 mm | 1 | | Choose |
| Permit relay `K_PERMIT` | 24 VDC, forcibly guided contacts, with socket | 1 | | Choose |
| Ignition relay `K_IGN` | 24 VDC, forcibly guided, one normally-closed contact rated for the magneto | 1 | | Choose; measure the magneto first |
| Blower relay `K_BLOW` | 24 VDC, 10 A DC contact, with a second contact for proof | 1 | | Driven by `J_COIL1`; proof to `J_FB1` |
| Emergency stops | 22 mm latching mushroom, two normally-closed contacts, IP65 | 2 | | On the enclosure |
| Reset button | 22 mm, momentary, illuminated, IP65 | 1 | | |
| Lid switch | Normally closed, forced opening, IP65 | 1 | | |
| Coil thermostats | Motor-winding type, normally closed, 100 °C, ≥ 600 V insulation | 3 | | Cast in beside the PT1000s |
| Air-outlet switches | Bimetal, normally closed, 60 °C | 2 | | |
| Speed sensors | M8 inductive, NPN, 4 mm range, 10–30 VDC, 400 Hz or better | 2 | | At the coupling |

## 7. Engine controls and cooling

| Part | Type | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Throttle servo | 6 V, metal gear, sealed, at least 1 N·m | 1 | | Choose after measuring the governor arm |
| Servo bracket, link, return spring | | 1 set | | Made to suit |
| Fuel valve | **24 VDC**, normally closed, petrol-rated, 1/4 in hose ends | 1 | | Position contact optional |
| Generator blower | **24 VDC**, 3 in in-line, ignition-protected, ≥ 25 L/s at 250 Pa | 1 | | |
| Heatsink fans | Delta `AFB1224VH`, 120 × 25 mm, or a splash-proof equal | 2 | 20.62 | Boost |
| Stirring fan | 80 mm, 24 VDC, 105 °C air | 1 | | Inside the box |

## 8. Bars, cable and terminals

| Part | Type | Qty | Notes |
| :--- | :--- | ---: | :--- |
| Copper bar, 96 V side | C110, 3 × 25 mm | 2 m | 50 A |
| Copper bar, input and bridge | C110, 3 × 20 mm | 2 m | |
| Cable, tank | Fine-strand, 10 mm² | 1.5 m | Keep short |
| Cable, 96 V inside the box | 16 mm², 105 °C | 2 m | |
| Cable, 96 V to the microgrid | 2 × 16 mm² plus earth | To suit | |
| Cable, generator and rectifier | 4–6 mm², 600 V, 105 °C | 6 m | |
| Control wire | 0.5 and 0.75 mm², 105 °C, several colours | 30 m each | |
| Coil sensor and thermostat wire | 0.5 mm², 600 V, 105 °C or better | 10 m | |
| CAN cable | Shielded 120 Ω pair plus a 0.5 mm² pair | To suit | |
| CAN connector pair | M12, A-coded, 5-pin, shielded, IP67, with panel socket | 1 | |
| 96 V connector pair | 2-pole, 100 A, 16 mm², touch-safe, with interlock (TE `HVA 1200` class) | 1 | Choose |
| Ring lugs | M4, M5, M6, M8 to suit the cables | Set | |
| Ferrules | 0.5–6 mm² | Set | |
| Isolating barrier | 0.5 mm Nomex between + and − bars, 8 mm past the copper | 1 | |
| Heat-shrink, cable ties, wire markers | High-temperature | Set | |


## Before ordering

1. **Safe to buy now:** transformer and inductor cores and winding materials (Section 2). They let you build and measure the magnetics.
2. **After the test coil gives about 2.3 V AC at 300 rpm:** the power stage and protection.
3. **After an engineer has reviewed the board:** the signal board and its parts.
4. **After the electrician has checked them:** isolator, breaker, insulation monitor, 96 V plug and shutdown parts.
5. Read every rating marked "confirm" in the maker's datasheet.
