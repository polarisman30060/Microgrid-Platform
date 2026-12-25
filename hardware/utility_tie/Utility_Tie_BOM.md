# Utility-Tie Charger: Bill of Materials

Status: Rev 0.1 draft (2026-12-25), for the [recommended design](./Utility_Tie_Architecture.md) at full 10.8 kW. **Do not order yet:** an engineer's review comes first. The owner chose to fit one second stage first, so use the "One stage" column for the first build.

- **Prices and stock have not been checked for this module.** Prices shown are copied from the [Boost list](../boost_converter/Boost_Converter_BOM.md) (dated 2026-11-22). Blank means unknown.
- **Gen** = same part as the [generator converter](../generator_converter/Generator_Converter_BOM.md). **Boost** = in the Boost list.
- **Choose** = a type to match, not a checked part number.
- **One stage** = quantity if only one half bridge is fitted at first.

## 1. Stage 1: line to 400 V

| Part | Type | Qty | One stage | Unit USD | Notes |
| :--- | :--- | ---: | ---: | ---: | :--- |
| Input bridge | Single-phase module, ≥ 100 A, ≥ 1200 V, screw terminals, isolated base | 1 | 1 | | Choose. IXYS `VBO105` family has a 100 A, 800 V version; 800 V is too low here, so check for a 1200 V one |
| Boost switches | IXYS `IXFN150N65X2`, SOT-227 | 2 | 2 | | Gen |
| Boost diodes | SemiQ `GHXS100B065S-D3`, dual | 1 | 1 | 40.08 | Boost |
| Bypass diode | Silicon, ≥ 60 A, ≥ 1000 V, isolated base | 1 | 1 | | Choose |
| Coil cores | Sendust (Kool Mµ class) ring, 26µ, ~74 × 45 × 36 mm, ~88 nH/turn² | 4 | 4 | | Choose; two stacked per coil |
| Link electrolytics | Chemi-Con `EKMR451VSN681MA50S`, 680 µF, 450 V, 2.36 A at 120 Hz | 10 | 10 | | Gen. A 5000 h type lasts longer |
| Link film capacitors | 100 µF, ≥ 500 VDC, ≥ 15 A rms at 50–130 kHz | 2 | 1 | | Choose. The generator's 450 V part has too little margin here |
| Switch-leg snubbers | 1–2.2 µF, ≥ 630 VDC film, screw or short lead | 4 | 3 | | Choose; one per half bridge, one per boost leg |
| Bleeders | 10 kΩ, 50 W, ≥ 500 V, aluminium-housed | 2 | 2 | | Gen |
| Link-live indicator | LED with resistor chain rated ≥ 500 V | 1 | 1 | | Choose |

## 2. Stage 2: 400 V to 96 V

| Part | Type | Qty | One stage | Unit USD | Notes |
| :--- | :--- | ---: | ---: | ---: | :--- |
| Half-bridge switches | `IXFN150N65X2` | 4 | 2 | | Gen |
| Output diodes | `GHXS100B065S-D3`, dual | 2 | 1 | 40.08 | Boost |
| Transformer core halves | TDK `B67345B0001X087`, `U93/76/30` | 4 | 2 | 28.43 | Boost |
| Resonant coil core halves | TDK `B66335G0000X187`, `E55/28/21` | 4 | 2 | 5.44 | Boost |
| Resonant coil bobbin | For `E55/28/21` | 2 | 1 | | Choose |
| Resonant capacitors | 68 nF, 630 VDC / 400 VAC polypropylene, TDK `B32642B` class | 22 | 11 | | Gen. Confirm ~3 A rms with 200 V DC on top |
| Output electrolytics | Nichicon `LGU2D821MELA`, 820 µF, 200 V | 16 | 8 | | Gen |
| Output film capacitor | 100 µF, ≥ 200 VDC, ≥ 20 A rms | 2 | 1 | | Gen (choose) |
| Output bleeder | 4.7 kΩ, 5 W | 1 | 1 | | ~2 W; about 45 s to 48 V |
| Magnet wire | 26 AWG heavy build, 200 °C, 2 lb spool | 3 | 2 | 35–45 | Estimated amount, boost coils included |
| Barrier, bobbin and clamp materials | As generator list §2 | 2 sets | 1 set | | |

## 3. Line side and switching

| Part | Type | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Line fuses and holders | 60 A, ≥ 250 VAC, high breaking capacity | 2 | | Electrician to choose |
| Line contactor `K_AC` | Schneider `LC1D40ABD`, 24 V DC coil | 1 | | Listed: 60 A AC-1, 19 W to pull in, 7.4 W to hold |
| Link-charging relay `K_PRE` | Two-pole, ≥ 10 A at 250 VAC, 24 VDC coil, spare contact | 1 | | Choose |
| Charging resistors | PTC inrush type, ≥ 150 J each, ~100 Ω total | 4 | | Choose (Vishay `PTCEL` class); two per line |
| Common-mode chokes | 1–2 mH, 60 A, 250 VAC | 2 | | Choose |
| Differential choke | 80 µH at 64 A peak | 1 | | Choose or wind |
| Filter film capacitors | X2, 275–310 VAC, ~9 µF in all | Set | | Choose |
| Earth capacitors | Y2, 4.7–10 nF | 4 | | Choose; limits earth leakage |
| Surge varistors | 20 mm or larger, 275–300 VAC, thermally protected | 3 | | Choose |
| Bus contactor `Q_ISOL` | TE `EV200HAANA` | 1 | ~176 | Gen; price is for `EV200AAANA` |
| Bus fuse and holder | Class T, 150 A, 125 VDC (`JLLN150` class) | 1 | | Confirm number |

## 4. Boards, sensors and cooling

| Part | Type | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Signal board | [Circuit](./Signal_Board/README.md) and [PCB](./Schematic/Utility_Tie_Signal_Board/README.md) drawn, prototype, not reviewed | 1 | | |
| Signal board parts | [`Utility_Tie_Signal_Board_BOM.csv`](./Signal_Board/Utility_Tie_Signal_Board_BOM.csv) | Set | | 440 parts |
| Fuses for the line and link sense wires | 1 A, ≥ 500 V AC/DC, in-line, at the tap | 4 | | Choose |
| Control card | [Own parts list](../STM32_control_card/STM32_Control_Card_BOM.md) | 1 | 75.50 | |
| Boost coil current sensors | LEM `HO 50-S` | 2 | 19.99 | Boost |
| 96 V current sensor | LEM `HO 150-S` | 1 | 20.12 | Boost |
| Tank current transformers | TDK `B64290L0048X087`, 200 turns of 32 AWG | 2 | 6.52 | Boost |
| Thermal discs | Normally closed, 95 °C, insulated | 6 | | One per coil and transformer |
| Heatsinks | ~300 × 250 × 45 mm, ≤ 0.13 °C/W with fans | 2 | | Boost type, ~$65–90 there (estimate) |
| Fans | Delta `AFB1224VH`, 120 mm, 24 V | 4 | 20.62 | Boost. Confirm the version has speed control |

Copper bar, cable, lugs, enclosure and wiring parts come with the mechanical design.
