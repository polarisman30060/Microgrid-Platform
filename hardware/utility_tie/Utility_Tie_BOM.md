# Utility-Tie Charger: Bill of Materials

Status: Rev 0.2 draft (2026-12-26), for the [design](./Utility_Tie_Architecture.md) and [build guide](./Utility_Tie_Build_Guide.md). **Do not order power parts yet:** an engineer's review comes first.

- **One** = quantity for the first build, with one second stage. **Both** = the full 10.8 kW unit.
- **No price or stock has been checked for this module.** Prices shown are copied from the [Boost list](../boost_converter/Boost_Converter_BOM.md), dated 2026-11-22. A dash means unknown.

| Mark | Meaning |
| :--- | :--- |
| ✔ | Order code chosen |
| ◐ | Type known, exact number still to confirm |
| ✘ | **Not chosen.** The text is what to look for |

## 1. Line side

| Part | Order code or type | One | Both | Unit USD | Mark | Notes |
| :--- | :--- | ---: | ---: | ---: | :---: | :--- |
| Line fuses and holders | 60 A, ≥ 250 VAC, high breaking capacity | 2 | 2 | — | ✘ | Electrician to choose; smaller for a 30 A circuit |
| Line contactor `K_AC` | Schneider `LC1D40ABD` | 1 | 1 | — | ✔ | 24 V DC coil, mirror contact |
| Link-charging relay `K_PRE` | Two-pole, ≥ 10 A 250 VAC, 24 VDC coil, spare contact | 1 | 1 | — | ✘ | |
| Charging resistors | PTC inrush type, ≥ 150 J each, ~100 Ω in all (Vishay `PTCEL` class) | 4 | 4 | — | ✘ | Two per line |
| Common-mode chokes | 1–2 mH, 60 A, 250 VAC | 2 | 2 | — | ✘ | Bought, not wound |
| Choke damping resistor | 10 Ω, wire-wound | 1 | 1 | — | ✘ | Across `LDM`; power rating not calculated |
| Filter film capacitors | X2, 275–310 VAC, ~9 µF in all | Set | Set | — | ✘ | Filter is only an outline |
| X-capacitor discharge resistor | Sized to the capacitors chosen | 1 | 1 | — | ✘ | |
| Earth capacitors | Y2, 4.7–10 nF | 4 | 4 | — | ✘ | Sets earth leakage |
| Surge varistors | ≥ 20 mm, 275–300 VAC, thermally protected | 3 | 3 | — | ✘ | |

## 2. Stage 1: line to 400 V

| Part | Order code or type | One | Both | Unit USD | Mark | Notes |
| :--- | :--- | ---: | ---: | ---: | :---: | :--- |
| Input bridge | Single-phase, ≥ 100 A, ≥ 1200 V, isolated base, screw terminals | 1 | 1 | — | ✘ | IXYS `VBO105` was seen at 800 V, which is too low |
| Boost switches `Q1`, `Q2` | IXYS `IXFN150N65X2` | 2 | 2 | — | ✔ | |
| Boost diodes `D1/D2` | SemiQ `GHXS100B065S-D3`, dual | 1 | 1 | 40.08 | ✔ | |
| Bypass diode | Silicon, ≥ 60 A, ≥ 1000 V, isolated base | 1 | 1 | — | ✘ | |
| Link electrolytics | Chemi-Con `EKMR451VSN681MA50S`, 680 µF 450 V | 10 | 10 | — | ✔ | A 5000 h type lasts longer |
| Link film capacitors | 100 µF, ≥ 500 VDC, ≥ 15 A rms at 50–130 kHz | 1 | 2 | — | ✘ | |
| Snubber capacitors | 1–2.2 µF, ≥ 630 VDC film | 3 | 4 | — | ✘ | One per boost leg and per half bridge |
| Link bleeders | 10 kΩ, 50 W, ≥ 500 V (Arcol `HS50 10K` class) | 2 | 2 | — | ◐ | Safety part |
| Link-live lamp | LED with resistor chain rated ≥ 500 V | 1 | 1 | — | ✘ | |

## 3. Stage 2: 400 V to 96 V

| Part | Order code or type | One | Both | Unit USD | Mark | Notes |
| :--- | :--- | ---: | ---: | ---: | :---: | :--- |
| Half-bridge switches `Q3`–`Q6` | `IXFN150N65X2` | 2 | 4 | — | ✔ | |
| Output diodes `D3`, `D4` | `GHXS100B065S-D3`, dual | 1 | 2 | 40.08 | ✔ | |
| Resonant capacitors | 68 nF, 630 VDC / 400 VAC polypropylene, TDK `B32642B` class | 11 | 22 | — | ◐ | Confirm ~3 A rms with 200 V DC on top |
| Output electrolytics | Nichicon `LGU2D821MELA`, 820 µF 200 V | 8 | 16 | — | ✔ | |
| Output film capacitor | 100 µF, ≥ 200 VDC, ≥ 20 A rms | 1 | 2 | — | ✘ | |
| Output bleeder | 4.7 kΩ, 5 W | 1 | 1 | — | ◐ | |
| Bus contactor `Q_ISOL` | TE `EV200HAANA` | 1 | 1 | ~176 | ✔ | Price is for `EV200AAANA` |
| Bus fuse and holder | Class T, 150 A, 125 VDC (`JLLN150` class) | 1 | 1 | — | ◐ | |

## 4. Parts you wind: cores and formers

| Part | Order code | One | Both | Unit USD | Mark | Notes |
| :--- | :--- | ---: | ---: | ---: | :---: | :--- |
| `T1`, `T2` core halves | TDK `B67345B0001X087`, `U93/76/30` | 2 | 4 | 28.43 | ✔ | Not `B0002`, which is the bar |
| `LR1`, `LR2` core halves | TDK `B66335G0000X187`, `E55/28/21` | 2 | 4 | 5.44 | ✔ | |
| `LR1`, `LR2` former | TDK `B66252B0000M001` | 1 | 2 | — | ✔ | |
| `LB1`, `LB2` rings | Magnetics `0077735A7`, Kool Mµ 26µ | 4 | 4 | — | ✔ | Two per coil |
| `LDM` rings | Magnetics `0077735A7` | 2 | 2 | — | ◐ | Provisional: wait for the filter design |
| `CT1`, `CT2` rings | TDK `B64290L0048X087` | 1 + 1 spare | 2 + 1 spare | 6.52 | ✔ | **Being withdrawn, no substitute; last orders 2027-03-19.** Buy all three now |

## 5. Parts you wind: wire

26 AWG heavy build, 200 °C (`MW35-C`). Lengths include leads.

| Winding | Strands | Cut each | Wire | For |
| :--- | ---: | ---: | ---: | :--- |
| `T1` primary | 60 | 2.7 m | 162 m | One |
| `T1` `SEC1` and `SEC2` | 2 × 60 | 2.1 m | 252 m | One |
| `LR1` | 2 × 30 | 2.0 m | 120 m | One |
| `LB1` and `LB2` | 2 × 42 | 8.8 m | 739 m | One |
| `LDM` | 2 × 42 | 5.8 m | 487 m | One, when approved |
| **Total, one stage** | | | **1760 m; 2020 m with 15% spare** | |
| `T2` and `LR2` | As `T1`, `LR1` | | 534 m | Both |
| **Total, both** | | | **2290 m; 2640 m with 15% spare** | |

| Wire | One | Both | Unit USD | Mark | Notes |
| :--- | ---: | ---: | ---: | :---: | :--- |
| 26 AWG `MW35-C`, 2 lb spool (~750 m) | **3** | **4** | 35–45 | ◐ | The earlier list said 2 and 3: too few |
| 32 AWG heavy build | 10.5 m + spare | 21 m + spare | — | ◐ | `CT1`, `CT2`. A 50 m reel covers all |

## 6. Parts you wind: insulation and clamps

| Part | Type | One | Both | Mark | Use |
| :--- | :--- | :--- | :--- | :---: | :--- |
| G10/FR4, 3 mm | Two 35 × 94 mm and two 31.2 × 94 mm per transformer | 1 sheet, 300 × 300 mm | 1 sheet | ◐ | Tube |
| G10/FR4, 1.6 mm | Two 68 × 70 mm per transformer | 1 sheet | 1 sheet | ◐ | Flanges |
| G10/FR4, 6 mm | Two 115 × 98 and two 80 × 30 mm per stage | 1 sheet | 1 sheet | ◐ | Clamps |
| Shims, FR4 or Nomex | 1.5 mm, plus 0.1–0.25 mm pieces | Set | 2 sets | ◐ | Core gaps |
| Nomex 410 paper, 0.5 mm | About 0.5 m² | 1 | 1 | ◐ | Barrier, bar insulation |
| Margin tape, 8 mm | Nomex or Kapton | 1 roll | 1 roll | ◐ | |
| Kapton tape, 2 mil | 25 and 50 mm wide | 1 roll each | 1 roll each | ◐ | |
| Sleeving, 4 kV | PTFE or silicone-glass, 6–8 mm bore | 3 m | 5 m | ◐ | Winding and tank leads; must pass over a ~5.6 mm rope |
| M6 stainless threaded rod | Per stage: four ~190 mm and two ~95 mm | 1 m | 2 m | ◐ | Outside the cores only |
| M6 nuts, washers, spring washers | Stainless | 12 / 24 / 12 | 24 / 48 / 24 | ◐ | |
| High-temperature epoxy | 3M `DP460` class | 1 | 1 | ◐ | |
| Nylon straps and G10 plates | To hold the ring coils | Set | Set | ✘ | Comes with the layout |

## 7. Boards and sensors

| Part | Order code or type | One | Both | Unit USD | Mark | Notes |
| :--- | :--- | ---: | ---: | ---: | :---: | :--- |
| Signal board PCB | [EasyEDA project](./Schematic/Utility_Tie_Signal_Board/README.md) | 1 | 1 | — | ✔ | **Not reviewed; do not order.** Usual minimum is 5 |
| Signal board parts | [`Utility_Tie_Signal_Board_BOM.csv`](./Signal_Board/Utility_Tie_Signal_Board_BOM.csv), 440 parts | Set | Set | — | ◐ | Fit all, even with one stage. One LCSC number missing: [open items](./Signal_Board/README.md#open-items) |
| Control card | [Own parts list](../STM32_control_card/STM32_Control_Card_BOM.md) | 1 | 1 | 75.50 | ✔ | Plus its PCB |
| Card standoffs | M3, 11 mm: 3 brass, 1 nylon | 4 | 4 | — | ◐ | As on the generator board |
| Boost coil sensors | LEM `HO 50-S-0100` | 2 | 2 | 19.99 | ✔ | |
| 96 V current sensor | LEM `HO 150-S-0100` | 1 | 1 | 20.12 | ✔ | |
| Heatsink and transformer sensors | NTC 10 kΩ, B3950, insulated ring lug, ≥ 105 °C | 3 | 3 | — | ✘ | |
| Thermal discs | Normally closed, 95 °C, insulated | 4 | 6 | — | ✘ | `LB1`, `LB2`, `T1`, `LR1`; then `T2`, `LR2` |

## 8. Cooling

| Part | Order code or type | One | Both | Unit USD | Mark | Notes |
| :--- | :--- | ---: | ---: | ---: | :---: | :--- |
| Heatsinks | ~300 × 250 × 45 mm, ≤ 0.13 °C/W with fans | 2 | 2 | ~65–90 | ✘ | Boost type; price is an estimate there |
| Fans | Delta `AFB1224VH`, 120 mm, 24 V | 4 | 4 | 20.62 | ◐ | **Do not order: two wires only, no speed control or signal. Choose a 4-wire type.** |
| Thermal grease | Non-conductive | 1 | 1 | — | ◐ | |

## 9. Copper, wire and connectors

Lengths wait for the box layout.

| Part | Order code or type | One | Both | Mark | Notes |
| :--- | :--- | :--- | :--- | :---: | :--- |
| Copper bar, 96 V | 20 × 3 mm | To layout | To layout | ✘ | Sized for 111 A |
| Copper bar, link | 15 × 3 mm | To layout | To layout | ✘ | |
| Line-side cable inside the box | Copper, for 45 A | To layout | To layout | ✘ | Electrician to size |
| 96 V output cable | For the 150 A fuse | To layout | To layout | ✘ | Electrician to size |
| Gate wire | Twisted pairs, ≥ 600 V insulation | 1 m | 2 m | ✘ | Each run under 150 mm |
| Line and link sense wire | ≥ 600 V insulation | To layout | To layout | ✘ | |
| Control wire | 0.5 mm², two colours | 20 m | 20 m | ✘ | Estimate |
| Sense-wire fuses, in-line | 1 A, ≥ 500 V AC and DC, with holders | 4 | 4 | ✘ | Two on the line, two on the link |
| Ring lugs | M4 for the modules, M6 for bars; other sizes to suit parts | Set | Set | ✘ | |
| Module screws | M4 with spring washers | 24 terminal, 12 mounting | 36 / 18 | ◐ | Four terminals and two mounting holes per SOT-227; bridge and bypass diode extra |
| Current sensor plugs | JST `PHR-5` | 3 | 3 | ✔ | |
| Temperature sensor plugs | JST `PHR-2` | 3 | 3 | ✔ | |
| Contacts for both | JST `SPH-002T-P0.5S` | 25 | 25 | ✔ | 21 plus spares |
| Fan plugs | Molex 4-pin housing for `47053-1000` | 4 | 4 | ◐ | |
| Ferrules | To suit the wire | Set | Set | ✘ | |

## 10. Box and safety

| Part | Type | Qty | Mark | Notes |
| :--- | :--- | ---: | :---: | :--- |
| Box | Earthed steel, lockable, with fan filters | 1 | ✘ | **No layout yet, so no size.** Leave room for the second stage |
| Panel, G10 barriers | To layout | Set | ✘ | |
| Emergency stop | 22 mm, latching, two normally-closed contacts | 1 | ✘ | In the 24 V coil supply |
| 24 V supply | Logic, coils (up to 3.8 A at pull-in) and four fans | 1 | ✘ | Source follows the platform's control-power standard |
| Earth stud and braids | M6 or larger | Set | ✘ | Electrician to confirm |
| Warning label | "Stored charge: wait 5 minutes and measure" | 1 | ✘ | On the lid |
| Discharge resistor | 1 kΩ, 100 W, ≥ 500 V, with insulated probes | 1 | ✘ | Safety tool; make it first |
| Breaker, disconnect, house wiring | Electrician to choose | — | ✘ | Not in the box |

## What to buy now

You can buy the magnetics in sections 4–6 now, except the `LDM` rings, once you have settled on the wire. Hold everything else until the engineer has reviewed the design. Ask first about finer strands for `T1`: that would change the wire.
