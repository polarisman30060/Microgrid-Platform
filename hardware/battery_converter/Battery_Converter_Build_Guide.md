# 2.5 kW Battery Converter: Build Guide

Status: Rev 0.1 draft (2026-12-26). **Calculated and simulated only; nobody has built this, and no engineer has reviewed it.** Expect to adjust gaps and lengths as you measure. Design and limits: [architecture](./Battery_Converter_Architecture.md). Parts: [BOM](./Battery_Converter_BOM.md). Winding data and fit checks: [`windings_check.py`](./Magnetics/windings_check.py).

> **This can kill, burn and start fires.**
> - The **96 V side** can give a fatal shock, and other modules can keep the bus live when this one is off.
> - The **48 V pack** can drive thousands of amps through a dropped spanner. It has no off switch at its own terminals.
> - **Both capacitor banks stay charged after switch-off.** Before touching anything: open the battery switch, isolate the 96 V bus, wait **3 minutes**, then measure both banks. Work only below 5 V.
> - Remove rings and watches. Use insulated tools, eye protection, and one hand where you can. Do not work alone.

**Not ready yet**

| Missing | You can still do |
| :--- | :--- |
| Control firmware is not written | Parts 1–5 and 7 |
| Signal board PCB is not drawn | Parts 1–5 |
| Box and layout are not chosen | Parts 1–4 |

**Who must do what**

| Person | Step |
| :--- | :--- |
| **Power-electronics engineer** | Review the design before you buy the power stage. Dead-time (double-pulse) test, 4 kV withstand test, and approval before Part 8 step 7 |
| **Licensed electrician** | Pack and bus fusing, cable sizes, earthing, and the connection to the 96 V bus |

---

## 1. Tools

- LCR meter reading 1–20 µH at 100 kHz, with short clip leads
- Oscilloscope and signal generator; an **isolated differential probe** for the bridges
- DC clamp meter that reads 0.1 A
- Two isolated bench supplies, 30 V 10 A, with current limit
- 1000 V insulation tester
- 400 °C solder pot, or a large iron and flux
- Hydraulic or hex lug crimper for 10–25 mm² cable
- Torque screwdriver, 1–2 N·m
- Drill, fine saw, files, vise, calipers
- Load resistors: 15 Ω 200 W

---

## 2. Transformer `T1`

**4 turns on the pack side, 8 turns on the bus side.**

![T1 assembled](Magnetics/T1_assembled.png)
![T1 exploded](Magnetics/T1_exploded.png)
![T1 section](Magnetics/T1_section.png)

| Winding | Wire | Cut | Spread across |
| :--- | :--- | :--- | :--- |
| Pack, 4 turns | **2 ropes side by side,** 10 mm² litz each | 2 × 1.5 m | 72 of 74.8 mm |
| Bus, 8 turns | 1 rope of the same litz | 2.5 m | 72 of 74.8 mm |

**Measure the litz first.** The design assumes 5.5 mm outside. Up to 5.8 mm fits; if yours is thicker, stop and ask. Use the 0.1 mm strand litz only: 26 AWG wire would overheat.

1. **Bobbin.** Make a tube from 3 mm G10: **29.0 × 31.2 mm inside, 94 mm tall.** Test it on both core halves; it must slide freely. The 3 mm wall keeps the copper away from the hot field at the gap, so do not thin it.
2. **Flanges.** Glue a 72 × 74 mm flange of 1.6 mm G10 to each end, centred on the tube. Cut a notch about 20 mm wide in the **front** and **back** edge of each flange, ending 10 mm from the tube. The core covers neither place.
3. **Margins.** Wrap 8 mm margin tape against each flange, built up as thick as the wire. This leaves 74.8 mm to wind in.
4. **Pack winding.** Lay two ropes side by side and treat them as one.
   - Bring the starts in through the **front notch of the bottom flange**, in 4 kV sleeving that reaches past the margin.
   - Wind 4 turns towards the top. Space the ropes evenly, about 7.4 mm centre to centre.
   - Bring the ends out through the **front notch of the top flange**, also sleeved. Mark the starts with a dot.
   - Hold with two layers of Kapton.
5. **Barrier.** Wrap one full turn of 0.5 mm Nomex, then three full layers of Kapton. **Every layer must reach from flange to flange.** Put the 15 mm Nomex overlap on the front or back, not between the core legs. Never cut the barrier to let a wire through.
6. **Bus winding.** Build up the margins again. Wind 8 turns of one rope **in the same direction**, bottom to top, about 8.3 mm centre to centre. Bring both ends out through the **back** notches, sleeved. Mark the start.
7. **Outer wrap.** Two layers of Kapton, one of Nomex. Fix one thermal disc and the magnetics NTC on the outside, never on bare copper.
8. **Ends.** Tin each rope until every strand is soldered. Join the two pack ropes **only in their lugs**.
9. **Core.** Slide the bobbin onto one leg. Put a **0.5 mm shim under both legs**, 28 × 30 mm each.
10. **Clamp.** Use two 120 × 110 mm plates of 6 mm G10 and four M6 stainless rods **outside** the core. A bolt through the core window acts as a shorted turn and overheats. Tighten gently; ferrite cracks.

### Measure `T1`

| Test | How | Pass |
| :--- | :--- | :--- |
| Magnetising inductance | LCR on the pack winding, bus open | **15.7 µH ± 10%** (14.1–17.3). Too high: thicker shims |
| Turns ratio | 5 Vpp, 75 kHz on the pack winding | 10 Vpp on the bus winding, ± 3% |
| Dots | Scope both starts against their ends | Both rise together |
| Leakage | LCR on the bus winding, pack lugs shorted together | 0.6–1.5 µH, about 0.85 expected. **Write it down** |
| Insulation | 1000 V tester: pack to bus, each winding to core | Over 100 MΩ |

**If leakage is over 1.5 µH, stop.** Too little room is left for `L_EXT`. Look for uneven spacing or long leads.

The insulation tester does not prove the 4 kV barrier. A test shop must do the withstand test.

---

## 3. Inductor `L_EXT`

**3 turns on the `E55/28/21` pair, in the 96 V lead.** It makes up whatever inductance `T1` and the bars do not provide.

![L_EXT assembled](Magnetics/L_EXT_assembled.png)
![L_EXT exploded](Magnetics/L_EXT_exploded.png)
![L_EXT section](Magnetics/L_EXT_section.png)

1. Cut the 14 pins off the bobbin.
2. Cut 1.1 m of the 10 mm² litz. Wind 3 turns, about 8 mm centre to centre. Bring both ends out on the same open side.
3. Hold with four layers of Kapton. Sleeve, tin and lug the ends.
4. Fit the core with the **same shim under all three legs**. Start at **1.9 mm**.
5. Clamp with two 84 × 30 mm G10 plates and two M6 rods outside the core. Fix the second thermal disc on the winding tape.

**Final trim, after the bars are fitted (Part 5):**

1. Open the battery switch and isolate the bus. Check both banks are below 5 V.
2. At the pack bridge, clamp a short copper strap between leg A and leg B.
3. Lift the two tank leads off legs C and D. Measure between them at 100 kHz.
4. Change the shims until it reads **2.6 µH ± 3%** (2.52–2.68). Thicker shims lower it. Expect 1.0–3.5 mm.
5. Glue the shims, clamp, and measure again. **Remove the strap and refit the leads.**

---

## 4. Tank current transformer `CT`

![CT assembled](Magnetics/CT_assembled.png)
![CT exploded](Magnetics/CT_exploded.png)
![CT section](Magnetics/CT_section.png)

1. Cut 11 m of 32 AWG heavy-build wire onto a small shuttle.
2. Wind **200 turns in one layer** around the ring, side by side on the inside. Count in tens. Leave a gap between start and finish.
3. Cover with four layers of Kapton. Solder on flexible leads and mark the start.
4. Pass **both** pack start ropes through the hole once, together, inside 4 kV sleeving.

| Test | Pass |
| :--- | :--- |
| Resistance | 4.8 Ω ± 15% |
| Inductance, 1–10 kHz | About 110 mH ± 25% |

**Never run the converter with `J_CT` unplugged.** The open winding can reach a high voltage, and the main trip would not work.

---

## 5. Power stage

```text
 pack+ -> [100 A fuse at the pack] -> [battery switch] -> [I_PACK] -> PACK+ bar
                                       [button + 47 ohm] across the switch
 PACK+ / PACK- bars -> C_PACK -> Q1-Q4 -> CT -> T1 || T1 -> L_EXT -> Q5-Q8 -> C_OUT -> 96 V bars
 96 V + bar -> [I_96] -> [Q_ISOL] -> [50 A fuse] -> LV_BUS+          96 V - bar -> LV_BUS-
```

### Heatsink and switches

1. Use a flat heatsink of 0.2 °C/W or better with its fan. **Earth it.**
2. Mark out `Q1–Q4` at one end and `Q5–Q8` at the other. Allow 45 × 35 mm per switch and **at least 20 mm** between the two groups.
3. Drill and tap M4, 30.0 mm between each switch's two holes. Deburr. Check against a real switch first.
4. Thin, even thermal grease. Mounting screws 1.3–1.5 N·m, terminal screws 1.1–1.3 N·m (Boost module figures; check the maker's sheet). Use spring washers.
5. Keep the gates shorted to their sources until the signal board is wired. Static kills these parts.
6. Fix the heatsink NTC between the two groups.

| Switch | Drain | Source |
| :--- | :--- | :--- |
| `Q1` / `Q3` | PACK+ | Leg A / leg B |
| `Q2` / `Q4` | Leg A / leg B | PACK− |
| `Q5` / `Q7` | 96 V+ (module side) | Leg C / leg D |
| `Q6` / `Q8` | Leg C / leg D | 96 V− |

### Bars and capacitors

1. **Lay + and − on top of each other,** with 0.5 mm Nomex between that reaches 8 mm past the copper on every edge. Wide, close bars keep voltage spikes low.
2. Where a bolt passes one bar to reach the other, open that hole to 10 mm and fit an insulating bush.
3. Bolt one 2.2 µF leg capacitor straight across each leg: `Q1/Q2`, `Q3/Q4`, `Q5/Q6`, `Q7/Q8`.
4. Film capacitors next, close to the switches. Electrolytics after them. **Check polarity twice; a reversed electrolytic bursts.**
5. Fit the bleeders permanently: 4.7 kΩ across the pack bars, 10 kΩ across the 96 V bars.
6. Keep pack-side and 96 V-side copper at least 8 mm apart everywhere, and 20 mm where you can.

### Tank connections

| Lead | Goes to |
| :--- | :--- |
| Pack start (dot), 2 ropes | Through `CT` to leg A |
| Pack end, 2 ropes | Leg B |
| Bus start (dot) | `L_EXT`, then leg C |
| Bus end | Leg D |

Keep the pack leads as short as possible and side by side. Every extra 50 nH there counts as 200 nH in the trim. **Now do the final trim in Part 3.**

### Check with the insulation tester

Disconnect the signal board and LEM sensors first. Short each side's bars together before testing, so the switches and capacitors see no voltage.

| Between | Pass |
| :--- | :--- |
| Pack side and 96 V side | Over 100 MΩ |
| Each side and the heatsink | Over 100 MΩ |

---

## 6. Box, switch and wiring

**The box is not chosen.** Lay the real parts out on card first. It needs earthed metal, a tool-opened lid, air in and out through the heatsink fins, and separate areas for pack, 96 V and control wiring.

1. **Pack fuse:** within about 150 mm of the pack's positive terminal.
2. **Battery switch and button:** the button and 47 Ω resistor go in series, across the open switch. Fix this label beside them:

   > **HOLD THE BUTTON FOR 2 SECONDS. KEEP HOLDING AND CLOSE THE SWITCH.**

3. **Control supply feed:** take the 24 V supply's input from **ahead of** the battery switch, through its own fuse. This wire stays live when the switch is open; label it.
4. **`Q_ISOL`:** in the 96 V + lead, on the bus side of the bus current sensor. Check the coil and main terminal polarity marks.
5. **Cable:** 25 mm² on the pack side (80 A), 10 mm² or more on the 96 V side (33 A). The electrician confirms both.
6. **Earth:** box, lid, heatsink and fan plate to one earth stud. **Do not earth the pack.**

### Signal board terminals

| Terminal | Connect |
| :--- | :--- |
| `J_G1–J_G8` | Gate, Kelvin source, drain of `Q1–Q8`. Twist gate and source, under 150 mm. Use one source screw for the gate return only |
| `J_VPK` | PACK+ and PACK− bars, 1 A fuse in the + wire |
| `J_V96` | 1: 96 V+ before `Q_ISOL`. 2: bus + after it. 3: 96 V−. 1 A fuses in 1 and 2 |
| `J_CT` | `CT` start and finish |
| `J_IPK`, `J_I96` | LEM `HO 100-S` on the pack +, `HO 50-S` on the 96 V + |
| `J_NTC_HS`, `J_NTC_MAG` | Heatsink and transformer sensors |
| `J_THERM` | Both thermal discs **in series** |
| `J_COIL2`, `J_FB2` | `Q_ISOL` coil and mirror contact |
| `J_COIL3`, `J_FB3` | 96 V bus discharge relay, startup node only |
| `J_RS485` **or** `J_UART` | BMS link; [README](./Signal_Board/README.md) shows the jumpers |
| `J_FAN` | Fan |
| `J_AUX`, `J_COIL_IN` | 24 V logic, and the E-Stop chain's switched 24 V |

**Never join the BMS ground to PACK−.** Many screw terminals look alike: label both ends, and check every wire before power.

---

## 7. Test the signal board alone

Needs the board, but no pack, no bus and no power bridges connected. Use 24 V at 2 A limit, on both `J_AUX` and `J_COIL_IN`, and close the `J_THERM` loop. Leave the control card out. The **red LED lit means tripped**. To clear a trip, touch `FAULT_LATCH_RST` (its socket contact) to 3.3 V through 1 kΩ for a moment.

| # | Do | Pass |
| ---: | :--- | :--- |
| 1 | Power `J_AUX` | 5 V and 3.3 V within 3%. Each gate output at −5 V |
| 2 | Look at the red LED, then clear the trip | Lit at power-up, then goes out. `FLT1_TRIP` low, then high |
| 3 | Raise 0–70 V on `J_VPK`, 50 mA limit | Trips between **64.6 and 67.4 V** |
| 4 | Raise 0–112 V on `J_V96` pins 1–3, 50 mA limit. **Shock hazard** | Trips between **105.6 and 110.1 V** |
| 5 | Unplug `CT`. Feed DC current into `J_CT`, both directions, **under 10 s each** | Trips between **0.85 and 0.90 A** (170–180 A in the tank) |
| 6 | Open `J_THERM`, then the E-Stop | `FLT3_AUX` falls from 3.3 V to 0 V each time |

Step 5 needs a floating bench supply in current limit. Refit `CT` afterwards.

---

## 8. First power-up

**Needs the control firmware, which does not exist yet.** Do these in order. Stop at any failure, switch off, and discharge before looking.

Leave the pack and the 96 V bus disconnected until step 7. Use bench supplies.

| # | Do | Pass |
| ---: | :--- | :--- |
| 1 | **Gates only, bars unpowered.** Scope all eight gates | +15/−5 V; 200 ns between one switch of a leg going off and the other on; never both on |
| 2 | **Dead-time (double-pulse) test** on one leg of each bridge, low voltage first. **Engineer** | Off in well under 200 ns; no dip that shows both on |
| 3 | **12 V, 3 A limit on the pack bars.** Pack bridge only, pulse width raised slowly from zero. No load | 96 V bars settle near 22 V. Tank peak about 2.6 A at full width |
| 4 | **24 V, 10 A limit.** Same again | Bars near 46 V. Tank peak about 5 A |
| 5 | **24 V in, both bridges on,** 15 Ω 200 W load, phase raised slowly from 0° to about 5° | About 48 V and 150 W out. Tank about 8 A RMS, 12 A peak. DC in the tank under 1 A |
| 6 | Run step 5 for 30 minutes. Then trip the E-Stop | All below 60 °C. Gates stop at once |
| 7 | **Engineer approves in writing.** Then the pack through the battery switch, and a **resistor load** on the 96 V side, not the bus | Pre-charge leaves under 1 V across the switch before it closes |
| 8 | Raise power: 250, 500, 1000, 1750, 2500 W, 30 minutes each | Tank peak under 116 A at 2.5 kW. Heatsink under 65 °C. `T1` and `L_EXT` under 90 °C |
| 9 | **Electrician checks the bus connection.** Then join the 96 V bus at low power | Both sides of `Q_ISOL` within 1.5 V before it closes |
| 10 | Charge the pack at 250 W, then up in steps | BMS limits obeyed; the pack never passes 58.4 V |

- **In step 3, never start at full pulse width.** It drives a very large current into the empty capacitors.
- **DC in the tank over 2 A** means the two halves of the switching are uneven. Trim it in firmware before raising power.
- Figures in steps 3–5 are for ideal parts. Within about 20% is fine; more needs a reason.

---

## 9. Every time you open the box

1. Stop the converter. Open the battery switch and lock it.
2. Isolate the 96 V bus **at both ends**.
3. Wait 3 minutes. The bleeders need about 1 minute (pack side) and 2 minutes (96 V side) to reach 5 V.
4. Measure both pairs of bars. If a bleeder has failed, discharge through a 47 Ω 25 W resistor on insulated leads, never with a screwdriver.
5. The pack terminals and the 24 V supply's feed are **still live**.
