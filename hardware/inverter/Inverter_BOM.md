# Inverter Parts List

Status: Rev 0.2 draft (2026-12-26). One inverter: **A** = 120 V, **B** = 120/240 V. **Do not order everything yet:** see [Before ordering](#before-ordering).

**No price or stock has been checked for this list.** Prices shown are copied from the [Boost list](../boost_converter/Boost_Converter_BOM.md) (2026-11-22). Blank = unknown.

| Mark | Meaning |
| :--- | :--- |
| **Selected** | Order code chosen, main ratings read in the maker's datasheet |
| **Candidate** | Order code found, but a rating still needs confirming |
| **CHOOSE** | Only the requirement is known. No part picked |

## 1. Power stage

| Part | Order code or requirement | A | B | Unit USD | Mark |
| :--- | :--- | ---: | ---: | ---: | :--- |
| Switches, legs and balancer | onsemi `NTH4L025N065SC1`, 650 V SiC, TO-247-4L | 4 | 6 | | Selected. Buy 2 spare |
| Insulators for them | Alumina or AlN, TO-247 size, ≥ 1000 V, ≤ 1 °C/W | 4 | 6 | | CHOOSE |
| Clips, or screws with insulating bushes | For TO-247 | 4 | 6 | | CHOOSE |
| Filter capacitor `C_F` | KEMET `C4AF9BW5100T3JK`, 10 µF, 310 VAC, 630 VDC | 1 | 2 | | Candidate. Its 320 A pulse limit is only 5% above the simulated 304 A short |
| Bus film capacitors | TDK `B32774X4226K000`, 22 µF, 500 VDC, 14.5 A at 10 kHz | 2 | 4 | | Candidate. Confirm 6.8 A at 50 kHz |
| Bus electrolytics | 470 µF, ≥ 250 VDC (350 V preferred), 105 °C, snap-in | 2 | 2 | | CHOOSE |
| Bleeders | 22 kΩ, 5 W, ≥ 350 V | 2 | 2 | | CHOOSE |
| Rail-live lights | LED with resistors rated ≥ 350 V | 2 | 2 | | CHOOSE |
| Output surge arrester | 150 VAC class, 20 mm disc | 1 | 2 | | CHOOSE. Must survive 200 V DC for 25 ms |
| Interference filter | Not designed | 1 | 1 | | **MISSING.** Needed before house use |

## 2. Parts you wind

Data and fit check: [`windings.json`](./Magnetics/windings.json). Lengths include 5% spare, twist and tails.

| Part | Order code or requirement | A | B | Mark |
| :--- | :--- | ---: | ---: | :--- |
| Ring cores | Magnetics `78908A7` (XFlux 26µ): 3 per output inductor, 1 for the balancer | 4 | 7 | Selected |
| Magnet wire for `L1` (**B:** and `L2`) | 26 AWG heavy build, 200 °C (MW35-C). 36 strands × **9.0 m** each = 324 m per inductor, plus an 18 m sample | 342 m | 666 m | Type selected. A 2 lb spool holds about 750 m; $35–45 in the Boost list |
| Magnet wire for `L_BAL` and `W_IBAL` | 16 AWG heavy build, 200 °C (MW35-C), one length of **15.3 m** | 16 m | 16 m | Type selected |
| Core wrap | Glass-cloth tape, 180 °C, 0.15 mm, 19–25 mm wide | 1 roll | 2 rolls | CHOOSE |
| Kapton tape | 2 mil, 25 mm wide | 1 roll | 1 roll | CHOOSE |
| Double-sided tape, thin, high-temperature | Holds the rings together | 1 roll | 1 roll | CHOOSE |
| Lead sleeving, large | PTFE or silicone-glass, 600 V, about 5–6 mm bore | 1 m | 2 m | CHOOSE |
| Lead sleeving, small | PTFE, 600 V, fits 1.4 mm wire, **≤ 2.5 mm outside** | 1.5 m | 1.5 m | CHOOSE |
| Shuttle | Flat strip, < 25 mm wide | 1 | 1 | Made |
| Ring mounts | Non-metal plate and nylon ties. No steel bolt touching the winding | 2 | 3 | Made |

## 3. Protection and switching

| Part | Order code or requirement | A | B | Unit USD | Mark |
| :--- | :--- | ---: | ---: | ---: | :--- |
| Rail fuses | Eaton `FWP-50A14FA`, 14 × 51 mm, 50 A | 2 | 2 | | Candidate. Sources give 700 or 800 VDC; either is enough |
| Fuse holders | 14 × 51 mm, ≥ 500 VDC, ≥ 50 A, touch-safe | 2 | 2 | | CHOOSE |
| `K_DC`, `K_AC` contactors | Gigavac (Sensata) `GV200`, 24 V coil, 800 VDC, normally-closed auxiliary. Datasheet code `GV200CBC-1` (24 in leads) | 3 | 4 | | Candidate, see below |
| `K_PRE` | Two poles, ≥ 250 VDC, makes and breaks 2 A, 24 V coil, normally-closed auxiliary | 1 | 1 | | CHOOSE |
| Pre-charge resistors | 100 Ω, 50 W wirewound, 10 J pulse | 2 | 2 | | CHOOSE |
| Resistor thermal cut-offs | Normally closed, bolt-on, insulated | 2 | 2 | | CHOOSE |
| Thermal discs | Normally closed, 90–95 °C, insulated: heatsink and each output inductor | 2 | 3 | | CHOOSE |
| Sense-wire fuses with in-line holders | 1 A, ≥ 500 V AC/DC | 6 | 8 | | CHOOSE |
| DC and AC isolators outside the box | Lockable | 1 set | 1 set | | Electrician to choose |

**Ask Gigavac before buying `GV200`:**
1. Is it suitable for 60 Hz AC, and for breaking 200 V DC in either direction? The datasheet rates breaking in one direction only.
2. Is `GV200CBC-1` sold? The code is built from the datasheet's numbering table.
3. The board clamps coil voltage at about 53 V. The coil's own clamp needs more, so release may be slower. Does that matter?

## 4. Boards and sensors

| Part | Order code or requirement | A | B | Unit USD | Mark |
| :--- | :--- | ---: | ---: | ---: | :--- |
| Signal board PCB | 254 × 176 mm, [EasyEDA project](./Schematic/Inverter_Signal_Board/README.md) | 1 | 1 | | Drawn, **not reviewed** |
| Signal board parts | [Board parts list](./Signal_Board/Inverter_Signal_Board_BOM.csv), 106 lines | 472 | 595 | | All have order codes; 43 need [approval](./Signal_Board/Engineer_Review.md#5-parts-to-confirm) |
| Control card | [Own parts list](../STM32_control_card/STM32_Control_Card_BOM.md) | 1 | 1 | 75.50 | Price from the generator list, without its PCB |
| Card standoffs | M3, 11 mm: 3 brass, 1 nylon | 4 | 4 | | As the generator |
| Current sensors | LEM `HO 50-S-0100`: inductor, output, balancer | 3 | 5 | 19.99 | Selected. Price is for `HO 50-S` |
| Leakage sensor | LEM `CTSR 0.3-P` | 1 | 1 | | Candidate. Confirm it accepts 57 A motor starts |
| Its carrier board | Small prototype board to a 4-way JST PH plug | 1 | 1 | | Not drawn |
| Temperature sensors | 10 kΩ, B3950, insulated: heatsink ring lug, inductor bead | 2 | 2 | | CHOOSE |

The gate supplies (Murata `MGJ2D241505SC`) are in the board parts list.

## 5. Plugs for the signal board

| Part | Order code | A | B | Mark |
| :--- | :--- | ---: | ---: | :--- |
| Current sensor plugs, 5-way | JST `PHR-5` | 3 | 5 | Selected |
| Leakage sensor plug, 4-way | JST `PHR-4` | 1 | 1 | Selected |
| Temperature sensor plugs, 2-way | JST `PHR-2` | 2 | 2 | Selected |
| Contacts for all of these | JST `SPH-002T-P0.5S` | 30 | 40 | Selected; includes spares |
| Fan plug, 4-way | For Molex `47053-1000` | 1 | 1 | CHOOSE |

The gate, sense, coil and feedback connectors on the board are screw terminals and need no plug.

## 6. Cooling and box

| Part | Order code or requirement | A | B | Unit USD | Mark |
| :--- | :--- | ---: | ---: | ---: | :--- |
| Heatsink | With fan: ≤ 0.4 °C/W (A), ≤ 0.25 °C/W (B). The Boost's 300 × 250 × 45 mm type (≤ 0.13 °C/W) is more than enough | 1 | 1 | 65–90 | CHOOSE. Price is the Boost estimate |
| Fan | Delta `AFB1224VH`, 120 × 25 mm, 24 V | 1 | 1 | 20.62 | **Do not order: two wires only, no speed control or signal. Choose a 4-wire type.** |
| Thermal grease | | 1 | 1 | | CHOOSE |
| Box | Earthed metal, lockable, ventilated. **Size not fixed:** lay the parts out on card first | 1 | 1 | | CHOOSE |
| Mounting panel | To suit the box | 1 | 1 | | CHOOSE |
| Insulating cover over live bars | Polycarbonate, 3 mm | 1 | 1 | | Made |
| Warning labels | "400 V DC", "Two sources", "Stays live after switch-off" | Set | Set | | |

## 7. Bars, wire and terminals

Lengths are **estimates** until the box is laid out.

| Part | Requirement | A | B |
| :--- | :--- | ---: | ---: |
| Copper bar | C110, 3 × 20 mm | 1.5 m | 2 m |
| Bar insulation | Nomex 410, 0.5 mm, 8 mm past the copper | 0.25 m² | 0.4 m² |
| Power wire: rails, `HV_MID`, L1, L2, N | 10 mm², fine-strand, 600 V, 105 °C, ≤ 8 mm outside | 5 m | 7 m |
| Balancer, pre-charge | 2.5 mm², 600 V, 105 °C | 3 m | 3 m |
| Gate and sense wire | 0.5 mm², **600 V**, 105 °C, several colours | 15 m | 25 m |
| 24 V, coil and feedback wire | 0.75 mm², 300 V, 105 °C | 20 m | 25 m |
| Sensor cable | 0.22 mm² (24 AWG), shielded | 5 m | 8 m |
| Earth wire | 10 mm², green/yellow, with M6 lugs | 1.5 m | 1.5 m |
| Ring lugs | 10 mm² with M8 (contactors) and M5; 4–6 mm² for the rope; 2.5 mm² | Set | Set |
| Ferrules, heat-shrink, ties, wire markers | 0.5–2.5 mm² | Set | Set |
| Cable glands | To suit the cables | Set | Set |
| Power terminals: `HV+`, `HV_MID`, `HV-`, L1, (L2), N, earth | ≥ 600 V, ≥ 50 A, touch-safe | 6 | 7 |

The two 24 V supplies come from the shared system, so none is listed.

## Before ordering

1. **Safe to buy now:** Section 2. It lets you wind and measure everything.
2. **After the engineer's review:** the signal board, power stage and sensors.
3. **After Gigavac answers:** contactors.
4. **After the electrician agrees:** isolators, box, power terminals and house-side wiring.
5. Every CHOOSE line needs a part number, and every line needs a price and stock check.

Datasheets used: [78908A7](https://www.mag-inc.com/Media/Magnetics/Datasheets/0078908A7.pdf), [NTH4L025N065SC1](https://www.onsemi.com/pdf/datasheet/nth4l025n065sc1-d.pdf), [GV200](https://cdn.shopify.com/s/files/1/0607/9699/3689/files/gv200.pdf), [B32774X](https://www.tdk-electronics.tdk.com/inf/20/20/ds/MKP_B32774XYZ_778XYZ.pdf), [C4AF](https://www.farnell.com/datasheets/3109111.pdf), [FWP-50A14FA listing](https://www.digikey.it/en/products/detail/eaton-bussmann-electrical-division/FWP-50A14FA/1645379).
