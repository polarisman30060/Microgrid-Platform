# 2.5 kW Battery Converter: Bill of Materials

Status: Rev 0.1 draft (2026-12-25). One converter. **Do not order yet:** the [owner's decisions](./Battery_Converter_Architecture.md) (§11) and an engineer's review come first.

- **No price or stock was checked for this list.** Prices shown are copied from the Boost or Generator list (Boost: 2026-11-22) and may be out of date. Blank = unchecked.
- **Choose** = a type to match, not a checked part number.

## 1. Power stage

| Part | Type | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Switches `Q1–Q8` | IXYS `IXFN300N20X3`, 200 V, 300 A, SOT-227 | 8 | 54.98 | Boost part. Ten were cheaper than eight ($41.64 each) |
| Pack film capacitors | 100 µF, ≥ 100 VDC, ≥ 10 A RMS at 150 kHz | 4 | | Choose. Candidate: Generator's TDK `B32778G4107K000`; confirm current |
| Pack electrolytics | 1000 µF, 100 V, 105 °C, ≥ 3 A RMS at 100 kHz | 4 | | Choose |
| Output film capacitors | 100 µF, ≥ 200 VDC, ≥ 10 A RMS at 150 kHz | 2 | | Choose; same candidate |
| Output electrolytics | Nichicon `LGU2D821MELA`, 820 µF, 200 V | 4 | | Generator part |
| Leg capacitors | Vishay `MKP386M522100JT3`, 2.2 µF, screw-mount | 4 | | Boost part |
| Bleeder, 96 V side | 10 kΩ, 5 W | 1 | | ~1 W |
| Bleeder, pack side | 4.7 kΩ, 3 W | 1 | | Converter side of the battery switch |

## 2. Transformer and inductor

| Part | Type | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Transformer core | TDK `B67345B0001X087`, `U93/76/30` half | 2 | 28.43 | Boost part. Not `B67345B0002X087`, which is the I-bar |
| Inductor core | TDK `B66335G0000X187`, `E55/28/21` half | 2 | 5.44 | Boost part |
| Inductor bobbin | For `E55/28/21` | 1 | | Choose |
| **Litz wire** | 10 mm² copper, 0.1 mm strands (~1250), served | 8 m | | Two in parallel for the 4-turn winding, one for the 8-turn. **Not 26 AWG** |
| Gap shims | FR4 or Nomex: 0.5 mm for `T1`; set of 0.1–1.5 mm for `L_EXT` | Set | | |
| G10/FR4 sheet, Nomex 410, Kapton, 8 mm margin tape, 4 kV sleeving | As in the Generator list | Set | | |
| Thermal discs | Normally closed, 95 °C, insulated | 2 | | `T1` and `L_EXT` |
| NTC sensors | 10 kΩ, B3950, insulated | 2 | | Heatsink and magnetics |

## 3. Protection and switching

| Part | Type | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Pack fuse and holder | Class T, 100 A, 125 VDC (Littelfuse `JLLN100`) | 1 | 25.76 | Generator part; price is the fuse only. At the pack |
| Bus fuse and holder | Class T, 50 A, 125 VDC (Littelfuse `JLLN050`) | 1 | | Confirm number |
| Main contactor `Q_ISOL` | TE `EV200HAANA`, with mirror contact | 1 | ~176 | Boost price is for `EV200AAANA`. A smaller ≥ 50 A, ≥ 150 VDC type would do |
| Battery switch | ≥ 100 A, ≥ 60 VDC, lockable | 1 | | Choose |
| Pre-charge button and resistor | 47 Ω, 25 W, momentary button rated 60 VDC, 2 A | 1 | | Choose. 7.5 J per use |
| 96 V bus discharge relay and 8.2 Ω resistor | | 1 | | Startup node only; in the system bank list |

If the owner keeps `Q_PRE`, add one DC contactor and a 22–50 Ω, 50 W resistor. If the owner wants an automatic pack connection, replace the battery switch with a second main contactor and a small pre-charge relay.

## 4. Circuit boards and sensors

| Part | Type | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Signal board | Not designed yet | 1 | | After the owner agrees |
| Control card | Rev 2.1, [own list](../STM32_control_card/STM32_Control_Card_BOM.md) | 1 | 75.50 | Price from the Generator list; plus its PCB |
| Pack current sensor | LEM `HO 100-S-0100` | 1 | | Generator part |
| Bus current sensor | LEM `HO 50-S-0100` | 1 | 19.99 | Boost part |
| Tank current transformer | TDK `B64290L0048X087` core, 200 turns of 32 AWG | 1 | 6.52 | Boost part. On the pack-side tank lead |

## 5. Battery side of the node

| Part | Type | Qty | Notes |
| :--- | :--- | ---: | :--- |
| Isolated 48 V → 24 V supply | Mean Well `RSD-150C-24`: 33.6–62.4 VDC in, 24 V 6.3 A | 1 | Candidate. **Isolation rating not confirmed**; needs ≥ 2.5 kVrms. Feeds `AUX_LOGIC_24V` |
| Its output diode stage and fuses | Ideal diode (`LM74700` type) or Schottky | 1 | Choose |
| BMS | DALY Smart, 16S, 48 V, 100 A | 1 | Confirm exact model and link type |

## 6. Cooling and metalwork

| Part | Type | Qty | Unit USD | Notes |
| :--- | :--- | ---: | ---: | :--- |
| Heatsink | ≤ 0.2 °C/W with one fan, room for eight SOT-227 | 1 | | Earth it |
| Fan | Delta `AFB1224VH`, 120 × 25 mm | 1 | 20.62 | Boost part. Confirm speed control |
| Copper bar, pack side and tank | C110, 3 × 25 mm | 2 m | | 80 A |
| Copper bar, 96 V side | C110, 3 × 20 mm | 1.5 m | | 33 A |
| Pack cable | 25 mm², 105 °C, short | To suit | | |
| Bar insulation, lugs, M4/M6 hardware | Nomex or G10, 0.5 mm, 8 mm past the copper | Set | | |
