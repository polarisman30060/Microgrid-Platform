# 5 kW Generator Converter: Build Guide

Status: Rev 0.1 draft (2026-12-24). **Calculated only; nobody has built this yet.** Expect to adjust gaps and lengths as you measure. Design and limits: [architecture](./Generator_Converter_Architecture.md). Parts: [BOM](./Generator_Converter_BOM.md). Next: [signal board assembly](./Signal_Board/Assembly_Guide.md), then [enclosure and wiring](./Genset_Enclosure_and_Wiring_Guide.md).

> **This can kill.** The input reaches 275 V, and 342 V if the engine overspeeds. It stays live whenever the shaft turns, and the input capacitors hold a lethal charge after it stops. Have a power-electronics engineer review the design and your work before connecting the generator.

**Not ready yet:** the converter's control firmware has not been written. You can build and measure the transformer and inductor now (Parts 1–4). Powering the bridge (Part 7) needs that firmware.

## Before you wind anything

Spin the generator's test coil at 300 rpm. The design assumes **2.3 V AC**. If it is more than about 10% off, stop: the transformer turns must change.

## 1. Materials

| Item | Amount | Use |
| :--- | :--- | :--- |
| TDK `U93/76/30` N87 core halves | 2 | Transformer |
| TDK `E55/28/21` N87 core halves, with bobbin | 2 | Resonant inductor |
| 26 AWG heavy-build 200 °C magnet wire (MW35-C) | ~600 m; one 2 lb spool | All windings |
| G10/FR4 sheet: 1.6, 3 and 6 mm | 1 each | Bobbin, flanges, clamp plates |
| Gap shims: FR4 or Nomex, 1.5 mm plus 0.1–0.25 mm pieces | Set | Core gaps |
| Nomex 410 paper, 0.5 mm; 8 mm margin tape | 1 roll each | Barrier |
| Kapton tape, 2 mil, 25 and 50 mm wide | 1 roll each | Barrier, wrapping |
| 4 kV PTFE or silicone-glass sleeving, 6–8 mm | 2 m | Winding leads |
| Copper lugs: M4 to suit SOT-227 screws, M6 for bars | Lot | Terminations |
| Stainless M6 threaded rod, high-temperature epoxy | Lot | Clamping |
| 95 °C normally-closed thermal discs; 10 kΩ NTC | 2; 2 | Protection |

Tools: LCR meter (10 or 100 kHz), signal generator and oscilloscope, 1000 V insulation tester, 400 °C solder pot, drill, vise.

## 2. Transformer `T1`

**12 turns primary; 6 + 6 turns secondary, centre-tapped.** The core, bobbin and barrier are the same as the Boost transformer, and [its guide](../boost_converter/Boost_Converter_Magnetics_Build_Guide.md) describes that shop work. The turns and wire differ, so use the numbers here.

| Winding | Rope | Length to cut | Size | Width used |
| :--- | :--- | :--- | :--- | :--- |
| Primary, 12 turns | 60 strands: 3 ropes of 20, twisted together | 2.5 m | ~5.5 mm round, 7.7 mm² | ~66 of 80 mm |
| `SEC1`, 6 turns | 78 strands: 3 ropes of 26, twisted together | 2.0 m | ~6.3 mm round, 10 mm² | ~76 of 80 mm with `SEC2` |
| `SEC2`, 6 turns | Same as `SEC1` | 2.0 m | Same | Shares the layer |

Wind a short trial of each rope first. Hand-twisted ropes vary in size, and the secondary has little width to spare.

1. **Bobbin.** Make a tube from 3 mm G10: 28.5 × 30.5 mm inside, 94 mm tall. Glue a 1.6 mm flange, about 62 × 62 mm, on each end. The 3 mm wall keeps copper away from the hot field at the core gap, so do not thin it.
2. **Margins.** Wrap 8 mm margin tape against both flanges. This leaves about 80 mm to wind in.
3. **Ropes.** Twist each small rope gently, about one turn per 25–30 mm. Then twist three together the opposite way.
4. **Primary.** Wind 12 turns side by side in one layer. Bring both ends out on the **left**, in sleeving. Tape down.
5. **Barrier.** Fill the margins level with the winding. Wrap one full turn of 0.5 mm Nomex with 15 mm overlap, then three full layers of Kapton. Both must cover the full width, flange to flange.
6. **Secondary.** Mark the ropes `SEC1` (red) and `SEC2` (black). Wind both together, side by side, for 6 turns in one layer, in the same direction. Bring all four ends out on the **right**, in sleeving that starts under the tape.
7. **Outer wrap.** Two layers of Kapton and one of Nomex. Fix one thermal disc and the `J_NTC_T1` sensor on the outside, never on bare copper.
8. **Ends.** Strip and tin each bundle until every strand is soldered, then fit lugs. A few missed strands cause extra heating.
9. **Join the centre tap:** `SEC1` **end** + `SEC2` **start** in one lug.
10. **Core.** Slide the bobbin on one leg. Put a **1.5 mm shim in both leg joints**. Clamp with 6 mm G10 plates and four M6 rods **outside** the core. A bolt through the core window acts as a shorted turn and overheats.

| Lead | Goes to |
| :--- | :--- |
| Primary start | External inductor `L_r` |
| Primary end | Bridge leg B |
| `SEC1` start | Output diode `D1` anode |
| `SEC1` end + `SEC2` start | 96 V negative (`LV_BUS-`) |
| `SEC2` end | Output diode `D2` anode |

## 3. Measure the transformer

| Test | How | Expect |
| :--- | :--- | :--- |
| Magnetising inductance | LCR on primary, secondary leads open | **50 µH ± 5%**. Thicker shim lowers it |
| Turns ratio | 10 Vpp, 50 kHz on the primary | 5 Vpp on each secondary half |
| Polarity | Same, across both outer secondary leads | 10 Vpp. If ~0 V, one half is reversed |
| Leakage | LCR on primary, short **one** secondary half; then the other | Roughly 3–5 µH, the halves within ~10% of each other. **Write it down** |
| Insulation | 1000 V tester: primary to secondary, each winding to core | Over 100 MΩ |

The insulation tester does not prove the 4 kV barrier. That needs a proper withstand test at a test shop.

## 4. Resonant inductor `L_r`

**8 turns on the `E55/28/21` pair, about 10 µH.** Leakage plus this inductor must total **14.3 µH**.

1. Cut three ropes of 20 strands, 2 m long. Lay them **flat side by side** and wrap with Kapton, making a ribbon about 8 × 2.6 mm. The round transformer rope does not fit this core.
2. Wind 4 turns, one layer of Kapton, then 4 more turns.
3. Shim all three legs equally, starting at about **1.5 mm**. Thicker shim lowers the inductance.
4. Connect it in series with the transformer primary, wired as in the finished converter. Short one secondary half and measure the whole loop. Trim the shim until it reads **14.3 µH ± 3%**.
5. Repeat with the other secondary half shorted. The two readings should agree within 5%.
6. Glue the shims, clamp, measure again, and fit the second thermal disc.

Then measure the capacitor bank. Eleven 68 nF parts give **0.748 µF**; with 14.3 µH that resonates at **48.7 kHz**.

## 5. Power stage

```text
 [bridge rectifier]->[DC isolator]->[32 A DC fuse]->[C_IN + bleeder]
        ->[Q1-Q4 on heatsink]->[C_r bank]->[tank CT]->[L_r]->[T1]
                                              4 kV barrier  ||
        [LV_BUS+]<-[100 A fuse]<-[Q_ISOL]<-[I sensor]<-[C_OUT]<-[D1/D2 on heatsink]
```

- **Enclosure:** everything below mounts in the box on top of the generator. Build and test it on its panel on the bench first.
- **Heatsink:** `Q1–Q4`, the output diode and the input bridge give off roughly 200 W together. The Boost's 250 × 300 mm heatsink with two 120 mm fans is sized for 187 W; confirm it for your fans. Earth it.
- **Semiconductors:** thin thermal grease. Follow the makers' torque figures.
- **Input capacitors:** mount the film capacitors right at the bridge. Run + and − as wide copper bars on top of each other, with Nomex or G10 between that extends at least 8 mm past the copper.
- **Bleeder:** 10 kΩ permanently across `C_IN`, with no switch. It needs about 27 s to reach 48 V and about a minute to fall to about 5 V. **Always measure before touching.**
- **Resonant capacitors:** bolt or solder all 11 between two copper bars so each carries an equal share.
- **Output capacitors:** eight electrolytics and the film capacitor, close to the diode, on short bars.
- **Primary to secondary:** keep at least 8 mm everywhere outside the transformer. Tie the leads down so they cannot move.
- **Copper size:** at least 16 mm² for the 96 V side (50 A) and 10 mm² for the tank (33 A). Keep leads short.

### Bridge connections

| Switch | Drain | Source |
| :--- | :--- | :--- |
| `Q1` | Input + | Leg A |
| `Q2` | Leg A | Input − |
| `Q3` | Input + | Leg B |
| `Q4` | Leg B | Input − |

Leg A goes to `C_r`, then through the tank current transformer to `L_r`. Leg B goes to the transformer's primary end.

## 6. Signal board wiring

| Terminal | Connect |
| :--- | :--- |
| `J_G1`–`J_G4` | Gate, Kelvin source, drain of `Q1`–`Q4`. Twist gate and source; keep them under ~150 mm. Use one source screw for the gate return only |
| `J_VIN` | Input + and −, after the fuse |
| `J_V96` | Module +, bus + (after `Q_ISOL`), common − |
| `J_CT` | Tank current transformer, 200 turns on `B64290L0048X087`, the tank lead passing once |
| `J_IIN`, `J_IBUS` | LEM `HO 50-S` on the input, `HO 100-S` on the 96 V output |
| `J_NTC_HS`, `J_NTC_T1` | Heatsink and transformer sensors |
| `J_THERM` | Both thermal discs **in series** |
| `J_IMD` | Insulation monitor contact; a link until it is fitted |
| `J_TA`, `J_TB`, `J_TC` | Generator coil sensors |
| `J_COIL2`, `J_FB2` | `Q_ISOL` coil and mirror contact |
| `J_AUX`, `J_COIL_IN` | `PS_CTRL` 24 V, and the shutdown chain's switched 24 V |

The rest are engine and fan connections: see [`Genset_Integration.md`](./Genset_Integration.md).

## 7. First power-up

Do these in order, and stop at anything unexpected. **Needs the control firmware, which does not exist yet.**

1. **Signal board alone, 24 V only.** Check 5 V, 3.3 V, and +15/−5 V at each gate output. Trip each fault and confirm the gates go off.
2. **Gates on, no input power.** Check the waveforms on all four gates: 300 ns dead time, and never both switches of one leg on.
3. **30 V from a current-limited bench supply (2 A),** with a resistor load on the output and `Q_ISOL` open. Check the tank current is smooth and both output diodes share equally.
4. **110 V, current-limited.** Raise the load in steps. Check the temperature of `L_r`, `T1`, the capacitors and the heatsink at each step.
5. **Prove the trips** at low voltage: tank current, input and output overvoltage, E-Stop, thermal discs.
6. **Engineer's review,** then the generator at low speed and light load.

Never connect the 96 V battery bus until step 5 has passed.
