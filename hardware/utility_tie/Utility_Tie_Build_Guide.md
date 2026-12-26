# Utility-Tie Charger: Build Guide

Status: Rev 0.1 draft (2026-12-26). **Calculated only. Nobody has built this, and no engineer has reviewed it.** Expect to adjust gaps and lengths as you measure. No code or standards compliance is claimed.

This guide builds the version with **one second stage** (about 5 kW, 30 A 240 V circuit). Notes marked **Second stage later** show where the other one goes. Design: [architecture](./Utility_Tie_Architecture.md). Parts: [BOM](./Utility_Tie_BOM.md). Winding sizes and fit checks: [`windings.json`](./Magnetics/windings.json), made by [`make_windings.py`](./Magnetics/make_windings.py).

> ## This can kill
> - **The 400 V link holds 544 J.** It stays lethal for **over a minute after power is removed, even after an emergency stop**. An E-Stop opens the contactors but does not empty the capacitors.
> - **Almost everything on the utility side is live,** including the gate-drive end of the signal board, the coils, and the wires to the line-voltage sensor. Those sensor wires stay live until the breaker is off.
> - Never clip an earthed oscilloscope lead to the line, link or gate circuits. Use a differential probe rated for the voltage.

### Who does what

| Work | Who |
| :--- | :--- |
| Winding, measuring, mechanical work, tests at 24 V and up to 60 V DC (Parts 1–9, and Part 10 tests A–E) | You |
| Review of the design **before you order or build the power parts** | Power-electronics engineer |
| Barrier withstand test on `T1` | Test shop or engineer |
| Anything above 60 V, and tests F–I | Engineer present |
| Circuit, breaker, disconnect, line fuses, earth, and every connection to the utility or house wiring | **Licensed electrician** |

**Not ready yet:** the control firmware does not exist, the box and its layout are not chosen, and the filter is only an outline. You can wind and measure the magnetics and build the signal board now. Power tests C onward need firmware.

---

## The discharge-and-measure routine

Make this before you connect any link capacitor: a **1 kΩ, 100 W, at least 500 V resistor** with two insulated probes. It takes 400 V to 50 V in about 14 s and below 5 V in about 30 s (calculated).

**Every time you see ⚠ DISCHARGE:**

1. Switch off and lock the breaker or unplug the supply. Unplug or isolate the 96 V bus too.
2. Wait **5 minutes**. The bleeders need about 70 s to reach 50 V, or 2.5 minutes if one has failed.
3. Test your meter on a known voltage.
4. **Measure** link plus to link minus. If it is over 5 V, hold the discharge resistor across it for 30 s and measure again.
5. Measure the 96 V output capacitors the same way.
6. Test the meter on the known voltage again. Now you may touch.

The link-live lamp is only a hint. A dark lamp does not mean safe.

---

## 1. Tools

- LCR meter that reads at 1 kHz, 10 kHz and 100 kHz
- Signal generator and two-channel oscilloscope; a differential probe rated at least 600 V for the later tests
- Meter rated CAT III 600 V or better
- 1000 V insulation tester
- 400 °C solder pot, drill, vise, calipers, fine file
- Saw and drill bits for G10. Wear a mask and gloves: its dust is harmful
- Torque screwdriver, heavy crimp tool
- Isolated bench supplies: 24 V 3 A, and 0–60 V with an adjustable current limit
- The discharge resistor above, insulated gloves, safety glasses

## 2. Wire and ropes

All power windings use **26 AWG heavy-build 200 °C (MW35-C) magnet wire**. One stage takes about 1760 m, or 2020 m with waste: **three 2 lb spools**.

| Rope | Make-up | Size over enamel (estimate) | Used in |
| :--- | :--- | ---: | :--- |
| **R60** | 3 bundles of 20 strands, twisted together | ~5.6 mm | All `T1` windings |
| **R30** | One bundle of 30 | ~3.2 mm | `LR1` |
| **R42** | One bundle of 42 | ~3.8 mm | `LB1`, `LB2`, `LDM` |

1. Cut the strands to length. Clamp one end in the vise and the other in the drill.
2. Twist gently, about one turn per 25–30 mm. For R60, twist three bundles, then twist them together the **opposite** way.
3. **Wind a few turns on a scrap tube and measure.** If R60 is over **5.9 mm** or R42 over **4.2 mm**, twist again before cutting the rest.
4. After winding, strip and tin each end until **every** strand is soldered. Missed strands cause heat.

---

## 3. Transformer `T1`

**12 turns primary; 6 + 6 turns secondary.** The core, turns, gap, barrier and connections match the generator converter's transformer.

![T1 assembled](./Magnetics/T1_assembled.png)
![T1 exploded](./Magnetics/T1_exploded.png)
![T1 section](./Magnetics/T1_section.png)

**Four details differ from the generator guide,** because its sizes do not quite fit:

| Item | Generator guide | Here | Why |
| :--- | :--- | :--- | :--- |
| Secondary rope | 78 strands, ~6.4 mm | **60 strands, ~5.6 mm** | 12 of the thicker ropes need 76–81 mm. Only 74.8 mm is there. The estimated heat is about the same |
| Width between margins | "About 80 mm" | **74.8 mm** | 94 mm tube, less two 1.6 mm flanges, less two 8 mm margins |
| Flanges | 62 × 62 mm | **68 × 70 mm** | The winding is ~12.5 mm deep; the old flange stands out 12.4 mm on one side |
| Tube inside | 28.5 × 30.5 mm | **29.0 × 31.2 mm** | A core at the top of its tolerance is 28.5 × 30.6 mm |

| Cut | Number | Length |
| :--- | ---: | ---: |
| Primary strands | 60 | 2.7 m |
| `SEC1` strands | 60 | 2.1 m |
| `SEC2` strands | 60 | 2.1 m |

Look at the bobbin from outside the core, with the core window behind it. **Primary leads leave on the left, secondary leads on the right.** Turns step sideways only on those two faces.

1. **Tube.** Measure your core legs first. From 3 mm G10 cut two pieces 35 × 94 mm and two 31.2 × 94 mm. Glue them into a tube, 29.0 × 31.2 mm inside, 35 × 37.2 mm outside. The 3 mm wall keeps copper out of the hot field at the core gap; do not thin it.
2. **Flanges.** From 1.6 mm G10 cut two pieces 68 × 70 mm with a 35 × 37.2 mm hole. Slot each from rim to tube: 9 mm wide on the left, 18 mm on the right. Glue them flush with the tube's ends. Between them: **90.8 mm**. Total height: no more than **94 mm**.
3. **Check:** the tube slides over the leg by hand, and no edge is sharp.
4. **Margins.** Build an 8 mm wide margin strip against each flange, as thick as the primary. This leaves **74.8 mm**.
5. **Primary.** Sleeve the start lead. Enter through the bottom left slot, wind **12 turns** of R60 side by side in one layer, and leave through the top left slot in sleeving. Width used: about 67 mm. Tape down.
6. **Barrier.** One turn of 0.5 mm Nomex with 15 mm overlap, then three full layers of Kapton. Everything runs the **full width, flange to flange**, with no wrinkles. This is what separates the utility from the battery bus.
7. **Margins again,** level with the secondary.
8. **Secondary.** Mark the ropes `SEC1` red and `SEC2` black. Sleeve the starts, enter through the bottom right slot, and wind both together, side by side, **6 turns each**, the **same way round** as the primary. Leave through the top right slot in sleeving. Width used: about 67 mm.
9. **Outer wrap.** Two layers of Kapton, one of Nomex. Fix the thermal disc and the `J_NTC_MAG` sensor outside this wrap, never on bare copper.
10. **Centre tap.** Join `SEC1` **finish** and `SEC2` **start** in one lug.
11. **Core.** Slide the bobbin on one leg. Put a **1.5 mm shim in both leg joints**.
12. **Clamp.** Two 6 mm G10 plates, 115 × 98 mm, and four M6 stainless rods **outside** the core. Rod centres: 10 mm outside the wound leg's outer face and 85 mm inward from it, 41 mm each side of centre. Tighten evenly until the shims cannot move, no more: ferrite cracks. **Never put a bolt through the core window;** it acts as a shorted turn.

| Lead | Goes to |
| :--- | :--- |
| Primary start | `LR1` |
| Primary finish | Midpoint of the `C_r` capacitors |
| `SEC1` start | `D3`, first anode |
| `SEC1` finish + `SEC2` start | 96 V negative |
| `SEC2` finish | `D3`, second anode |

### Measure `T1`

| Test | How | Pass |
| :--- | :--- | :--- |
| Magnetising inductance | LCR at 10 kHz on the primary, secondary open | **50 µH ± 5%**. Thicker shims lower it. Expect 1.5–1.7 mm |
| Turns ratio | 10 V pk-pk, 50 kHz on the primary | 5 V ± 0.2 V on each secondary half |
| Polarity | Same, across the two outer secondary leads | 10 V. If ~0 V, one half is reversed |
| Leakage | LCR at 100 kHz on the primary; short one secondary half, then the other | About 2–5 µH, halves within 10%. **Write it down** |
| Insulation | 1000 V tester: primary to secondary, each to core | Over 100 MΩ |

**Stop if the insulation test fails.** Passing it does not prove the 4 kV barrier. The test shop does that before `T1` ever sees the utility.

**Heat:** `T1` should lose about 45 W at 5 kW (estimated), about half of it from the magnetic field acting on the 26 AWG strands. It needs moving air. Finer strands would run cooler; ask the engineer before you wind.

**Second stage later:** `T2` is identical.

---

## 4. Resonant coil `LR1`

**8 turns on an `E55/28/21` pair,** in two layers of 4. The coil plus `T1`'s leakage must total **14.3 µH**.

![LR1 assembled](./Magnetics/LR1_assembled.png)
![LR1 exploded](./Magnetics/LR1_exploded.png)
![LR1 section](./Magnetics/LR1_section.png)

**Differs from the generator guide:** two 30-strand ropes side by side, not three of 20. Same copper, but the wider ribbon needs about 34 mm and the former has 33.4 mm. This one needs about 27 mm.

1. Cut 60 strands, 2.0 m each. Make **two** R30 ropes.
2. Lay them flat side by side and wrap with Kapton: a ribbon about 6.5 × 3.3 mm.
3. On the `B66252B0000M001` former, wind **4 turns** from one flange to the other. One layer of Kapton. Then **4 turns** back, the same way round. Both leads end at the same flange, on a face outside the core window.
4. Press the turns flat. The winding must stay under **8.3 mm** deep; expect 7–7.7 mm.
5. Two layers of Kapton. Fix a thermal disc outside.
6. Fit the cores with **1.5 mm shims under all three legs**. Clamp with two 80 × 30 × 6 mm G10 plates and two M6 rods outside the core, 34 mm each side of centre.

### Trim it

1. Wire `LR1` in series with the `T1` primary, with the same leads as in the finished unit.
2. Short one secondary half. Measure the pair at 100 kHz.
3. Change all three shims equally until it reads **14.3 µH ± 3%** (13.9–14.7). Thicker lowers it. Expect about 1.4–2.0 mm.
4. Short the other half instead. The two readings must agree within 5%.
5. Glue the shims, clamp, and measure again.

**Second stage later:** `LR2` is identical, but trim it with `T2`.

---

## 5. Boost coils `LB1` and `LB2`

**40 turns on two stacked 74 mm rings.** Make two. Both are needed even with one second stage.

![LB1 assembled](./Magnetics/LB1_assembled.png)
![LB1 exploded](./Magnetics/LB1_exploded.png)
![LB1 section](./Magnetics/LB1_section.png)

**Correction:** the design said one layer. One layer of this rope holds only 31 turns, so it takes two.

1. Tape two `0077735A7` rings together, faces flat, with half-lapped Kapton all round.
2. Mark 0° and 180°. Leave a **30° gap** centred on 0°.
3. Cut 42 strands, 8.8 m each. Make one R42 rope and mark its middle.
4. Put the middle at 180°. This way you pull only half the rope through the hole at a time.
5. Wind **13 turns** toward the gap with one end, then **13** toward the gap with the other. Count each pass through the hole as one turn.
6. **Both halves must run round the ring as one continuous spiral.** If the second half is reversed, the coil reads almost zero.
7. One half-lapped layer of Kapton.
8. Wind **7 more turns** on each side, back over the first layer, still spiralling the same way round the core section.
9. Tape the ends down, and fix a thermal disc on the outside.

| Test | Pass |
| :--- | :--- |
| Inductance at 10 kHz | **282 µH ± 8%** (259–304) |
| `LB1` against `LB2` | Within 10% |
| Resistance, cold | About 27 mΩ. Over 32 mΩ means unsoldered strands |
| 1000 V, winding to a foil strip on the core | Over 100 MΩ |

A reading near 241 or 325 µH means about 3 turns too few or too many. Inductance falls to about 229 µH at 33 A; that is normal for this core.

---

## 6. Tank current transformer `CT1`

**200 turns of 32 AWG on one small ring;** the tank wire passes straight through once.

![CT1 assembled](./Magnetics/CT1_assembled.png)
![CT1 exploded](./Magnetics/CT1_exploded.png)
![CT1 section](./Magnetics/CT1_section.png)

1. Wrap the ring in one layer of Kapton. Wind 10.5 m of wire onto a small shuttle.
2. Leave a 60° gap. Wind **140 turns** in one layer. All 200 in one layer is too tight by hand.
3. One layer of Kapton, then **60 turns** more, the same way through the hole.
4. Two layers of Kapton. Bring both ends out together as a twisted pair.
5. Pass the tank wire through once, in **4 kV sleeving that reaches at least 20 mm beyond the ring on both sides**. The tank is live to the utility; the 200-turn winding connects to the control circuit.

| Test | Pass |
| :--- | :--- |
| Inductance at 1 kHz | 84–140 mH |
| Ratio | 1.0 A RMS at 50 kHz through the hole ten times gives 50 mA ± 1 mA into a 3.3 Ω resistor |
| 1000 V, tank wire to winding | Over 100 MΩ |

**Never run current through the hole with the winding open.** The voltage climbs until something breaks. Short the winding when it is not plugged in.

**Core supply:** TDK is withdrawing `B64290L0048X087` with no substitute. Last orders are 2027-03-19. Buy both, plus a spare, early.

**Second stage later:** `CT2` is identical.

---

## 7. Line choke `LDM`

> **Do not wind this yet.** The filter is only an outline, and the engineer may change it. The low-voltage tests do not need it.

**25 turns of two R42 ropes on two stacked `0077735A7` rings.**

![LDM assembled](./Magnetics/LDM_assembled.png)
![LDM exploded](./Magnetics/LDM_exploded.png)
![LDM section](./Magnetics/LDM_section.png)

1. Prepare the rings as for `LB1`. Cut 84 strands, 5.8 m each, and make **two** R42 ropes. Use them side by side as one.
2. Start from the middle at 180°. Wind 7 turns each way toward the gap.
3. One layer of Kapton. Then 5 turns back on one side and 6 on the other.
4. Pass: **110 µH ± 8%** (101–119) at 10 kHz. It falls to about 83 µH at 64 A, against a target of 80.

It loses about 21 W at 45 A and 5 W at 22.5 A (estimated). The common-mode chokes are bought, not wound.

---

## 8. Power assembly

### Layout

The box and layout are **not designed yet**. Before buying a box, set every part out full size on cardboard, with room for the second stage. Keep three zones apart:

```text
 [LINE + LINK, live to the utility]   | >= 8 mm |   [96 V]   | >= 8 mm |   [CONTROL]
  fuses, filter, K_AC, K_PRE, bridge  |         |   D3, C_OUT|         |   signal board low side,
  LB1, LB2, Q1-Q4, link cans, LR1     |   T1    |   Q_ISOL   |         |   24 V, CAN
```

- **8 mm is the project's target, not an approved figure.** The engineer confirms the spacing for equipment wired to the utility.
- Two heatsinks, about 300 × 250 × 45 mm each, both **earthed**.

| Heatsink | Fitted now | Second stage later |
| :--- | :--- | :--- |
| 1 | Input bridge, bypass diode, `Q1`, `Q2`, `D1/D2` | — |
| 2 | `Q3`, `Q4`, `D3` | `Q5`, `Q6`, `D4`: drill their holes now |

### Fit the parts

1. **Drill and deburr** both heatsinks before mounting anything. The surface under each module must be flat and free of burrs.
2. **Modules:** thin, even thermal grease. Tighten in two passes to the maker's torque. Check each terminal against its datasheet drawing, because the parts look alike.
3. **Heatsink sensors:** ring-lug NTCs, `J_NTC_HS1` near the bridge, `J_NTC_HS2` near `D3`.
4. **Magnetics** in the fan airflow, `T1` first. Hold the ring coils with nylon straps on a G10 plate.
5. **Link capacitors:** ten cans. Check polarity on every one. Leave 5 mm between cans and keep their vents clear.
6. **Bleeders:** two 10 kΩ resistors, each wired **directly** across the link with its own wires, no switch. Fit them, and the link-live lamp, **before** the link is ever charged.
7. **`C_r`:** eleven 68 nF capacitors. **Six** from the midpoint to link plus, **five** to link minus. Pass: 0.748 µF ± 5% measured from the midpoint to both rails joined together, before the bars are fitted.
8. **Output capacitors:** eight 820 µF cans, the film capacitor and the 4.7 kΩ bleeder, close to `D3`.
9. **Second stage later:** leave space beside the first for `T2`, `LR2`, `CT2`, eleven more `C_r` and eight more output cans.

⚠ **DISCHARGE** applies from here on, whenever the capacitors may have been charged, **even by a tester**.

### Copper bars

Sized for both second stages at about 2 A/mm² or less (calculated).

| Bar | Current | Copper |
| :--- | :--- | :--- |
| 96 V plus and minus | 53 A now, 111 A later | **20 × 3 mm** |
| Link plus and minus | 27 A average plus ripple | **15 × 3 mm** |
| Tank, `T1` and `LR1` leads | 32 A RMS at 50 kHz | The winding ropes themselves; keep them short |

1. Run plus and minus **flat on top of each other**, with 0.5 mm Nomex between that extends at least 8 mm past the copper on every side.
2. Put a snubber capacitor straight across `Q3/Q4`, and one across each boost switch with its diode, with the shortest leads you can manage.
3. Round all edges. No bar may be able to move onto another if a screw loosens.

### Connections

| From | To |
| :--- | :--- |
| L1, L2 (or N) | 60 A fuses → surge parts and filter → `K_AC`, with `K_PRE` and the PTC resistors across it → input bridge |
| Bridge plus | `LB1` start, `LB2` start, bypass diode anode |
| `LB1` finish | Through `HO 50-S` (`J_ICA`) to `Q1` drain and `D1` anode |
| `LB2` finish | Through `HO 50-S` (`J_ICB`) to `Q2` drain and `D2` anode |
| `D1`, `D2` and bypass diode cathodes | Link plus |
| `Q1`, `Q2` sources and bridge minus | Link minus |
| Link plus → `Q3` drain; `Q3` source + `Q4` drain | Switch node; `Q4` source → link minus |
| Switch node | Through `CT1` → `LR1` → `T1` primary start |
| `T1` primary finish | `C_r` midpoint |
| `D3` cathodes | `C_OUT` plus → through `HO 150-S` (`J_I96`) → `Q_ISOL` → 150 A fuse → `LV_BUS+` |

The arrow on each current sensor points the way the power flows. Neither link rail is earthed. **Do not join 96 V negative to earth here.**

---

## 9. Signal board and control wiring

Do not order the board until the [engineer's review list](./Signal_Board/Engineer_Review.md) is closed. Circuit and limits: [signal board README](./Signal_Board/README.md).

| Terminal | Connect |
| :--- | :--- |
| `J_G1`, `J_G2` | Gate, Kelvin source, drain of boost switches `Q1`, `Q2` |
| `J_G3`, `J_G4` | Same for `Q3` (upper), `Q4` (lower) |
| `J_G5`, `J_G6`, `J_CT2` | **Empty.** Second stage later: `Q5`, `Q6`, `CT2` |
| `J_VAC` | L1 and L2 (or N), ahead of `K_AC`, each through its own 1 A fuse at the tap. **Live until the breaker is off** |
| `J_LINK` | Link plus, link minus, each through its own 1 A fuse at the tap |
| `J_V96` | Module plus, bus plus (after `Q_ISOL`), common minus |
| `J_ICA`, `J_ICB`, `J_I96` | The three LEM sensors |
| `J_CT1` | `CT1`, twisted pair |
| `J_NTC_HS1`, `J_NTC_HS2`, `J_NTC_MAG` | Heatsinks 1 and 2; `T1` |
| `J_THERM` | Thermal discs of `LB1`, `LB2`, `T1`, `LR1` **in series**. Second stage later: add `T2`, `LR2` |
| `J_COIL1`/`J_FB1`; `J_COIL2`/`J_FB2`; `J_COIL3`/`J_FB3` | Coil and feedback contact of `K_PRE`; `Q_ISOL`; `K_AC` |
| `J_AUX`, `J_COIL_IN`, `J_FAN_IN` | 24 V logic; E-Stop-switched 24 V; 24 V fans |
| `J_FAN1`–`J_FAN4` | Two fans per heatsink |

- Twist each gate wire with its source wire, under 150 mm. The Kelvin source wire goes to its own source screw and carries no power current.
- **`J_LINK` matters most.** If a wire comes loose, the board reads 0 V and the control could overcharge the link without a trip. Use ferrules, tug each one, and clamp the cable.
- Keep control wires at least 8 mm from line, link and 96 V parts, and cross them at right angles.

**Earth:** join the box, lid, both heatsinks and panel to one stud on bare metal. Pass: under 0.1 Ω from each to the stud. The utility earth is the electrician's work.

---

## 10. First power-up

Do these in order. **Stop at the first result outside its limits.** Tests C onward need firmware with matching low-voltage limits, which has not been written. Use **isolated** supplies.

### A. Before any power (you)

⚠ **DISCHARGE** first.

| Check | Pass |
| :--- | :--- |
| Line and link parts joined together, to earth, 500 V tester, signal board and surge parts unplugged | Over 100 MΩ |
| 96 V side to earth, and 96 V side to line and link | Over 100 MΩ |
| Link plus to minus, ohmmeter | About 5 kΩ once the capacitors settle. About 10 kΩ means one bleeder is open |
| Upper and lower gate wires | Match the table in Part 9 |

The insulation tester charges the capacitors. ⚠ **DISCHARGE** again.

### B. Signal board, 24 V only (you)

Bench supply limited to 0.5 A, no power parts live.

| Check | Pass |
| :--- | :--- |
| 5 V and 3.3 V rails | 4.9–5.1 V; 3.25–3.35 V |
| Each gate output, off | −4.5 to −5.5 V to its Kelvin source |
| Fault latch at switch-on | Starts tripped |
| Unplug one thermal disc, then press the E-Stop | Coil 24 V goes away each time |

The link and 96 V overvoltage trips need 419–438 V and 106–111 V. **The engineer proves those** with a current-limited high-voltage supply, before test G.

### C. Gates on, no power (you, with firmware)

| Check | Pass |
| :--- | :--- |
| Gate on | +14 to +16 V |
| `Q3`, `Q4` | Never on together; 300 ns ± 50 ns between them |
| `Q1`, `Q2` | Half a cycle apart, 65 kHz |
| Unplug `CT1` and feed **isolated** DC into `J_CT1`, for under 5 s | Trips between **0.335 and 0.355 A**, both directions (67–71 A in the tank) |
| Bench current through 10 turns of wire in each `HO 50-S`, if they fit | Trips between **5.0 and 6.2 A** (50–62 A) |
| Any trip | All gates off, and they stay off until reset |
| E-Stop | All gates off, and coil 24 V goes away |

### D. Second stage from a bench supply (you, with firmware)

`Q_ISOL` open, line unplugged. Put **60 V DC, limited to 2 A**, on the link. Load `C_OUT` with a 10 Ω, 50 W resistor. Run at 50 kHz, starting high and coming down slowly.

| Check | Pass |
| :--- | :--- |
| `C_r` midpoint before the first pulse | 30–36 V |
| Output | **12.5–14.5 V** (one quarter of the link, less a diode drop) |
| Tank current shape | Smooth, no spikes |
| Current in the two halves of `D3` | Within 10% |
| After 15 minutes | Nothing over 40 °C |

Then test the tank-current loop at this voltage. With a fixed frequency, normal link ripple swings the power widely, so this loop must work before going higher.

⚠ **DISCHARGE.** Even 60 V in these capacitors gives a strong spark.

### E. Link charging and boost from low AC (you, with firmware)

Feed the line terminals from an **isolated 24 V AC transformer, about 100 VA, with a 3 A fuse**. Breaker locked off, house wiring not connected.

| Check | Pass |
| :--- | :--- |
| `K_PRE` closed alone | Link climbs smoothly to **29–36 V** in about 11 s |
| `K_AC` then closes | No spark, no fuse blown |
| `K_AC` commanded with an empty link | **Firmware refuses.** No hardware stops this |
| `J_LINK` unplugged while running | Firmware stops at once |
| Boost to 60 V, 100 Ω 50 W load | 57–63 V; the two coil currents within 10% of each other |
| Line current | In step with the line voltage |

⚠ **DISCHARGE.**

### F. Review (engineer)

Give the engineer your written measurements, and the barrier test report for `T1`. **Do not go on without written agreement.**

### G. Higher voltage, isolated and limited (engineer present)

1. Link from a current-limited DC supply: 100, 200, 300, then 400 V, second stage lightly loaded. Output is about one quarter of the link: about 24, 49, 74 and 99 V, falling a few volts with load.
2. Prove the shorted-switch trip with a double-pulse test, and the link and output overvoltage trips.
3. ⚠ **DISCHARGE after every step.** From here the link can kill, and an E-Stop does not empty it.

### H. Utility connection (electrician, engineer present)

1. The electrician installs and checks the circuit, breaker, disconnect, line fuses and earth. A 30 A, 240 V circuit suits one second stage, at 24 A or less.
2. Everyone clear, lid closed, a way to cut the power from outside the box.
3. Charge the link only. Pass: ~340 V on a 240 V line, in about 11 s and never over 20 s.
4. Open the breaker. Time the link. Pass: below 50 V within **80 s**. Longer means a failed bleeder.
5. ⚠ **DISCHARGE,** then inspect.

### I. Load (engineer present)

Load a resistor bank first, not the batteries. Hold each step for 30 minutes: 0.5, 1, 2, 3, 4, then 5 kW.

| Check | Pass |
| :--- | :--- |
| `T1` outer winding | Below 90 °C and no longer rising |
| `LB1`, `LB2`, `LR1` | Below 90 °C |
| Heatsinks | Below 65 °C |
| Bus current at 5 kW | About 52 A at 96 V |
| Power drawn at 5 kW out | About 5.4 kW (estimated 92–93% efficient) |

If `T1` passes 90 °C before 5 kW, stop at the last good step. Improve the airflow, or rewind it with finer strands.

Connect the 96 V battery bus only after every step has passed, and only once the engineer agrees.

---

## 11. Before you open the box, every time

1. Breaker off **and locked**. An E-Stop is not enough.
2. Isolate the 96 V bus.
3. ⚠ **DISCHARGE:** wait 5 minutes, **measure**, discharge if needed, measure again.
4. Check that the line terminals and `J_VAC` are dead.

## 12. Adding the second stage

⚠ **DISCHARGE** first.

1. Build and measure `T2`, `LR2`, `CT2` as in Parts 3, 4 and 6. Trim `LR2` with `T2`.
2. Fit `Q5`, `Q6`, `D4`, eleven `C_r`, eight output cans, one more film capacitor on the link and one on the output, and one snubber.
3. Wire `J_G5`, `J_G6`, `J_CT2`, and add both new discs to the `J_THERM` chain.
4. Repeat tests A, C, D and G for the new stage **alone**, then both together. Running both together has not been simulated.
5. The electrician re-sizes the circuit: a 60 A, 240 V circuit for the full 45 A.
