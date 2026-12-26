# Inverter: Build Guide

Status: Rev 0.1 draft (2026-12-26). **Calculated only. Nobody has built or reviewed it.** Written for the **120 V version (Variant A)**; lines marked **B** are the changes for 120/240 V. Design: [architecture](./Inverter_Architecture.md). Parts: [parts list](./Inverter_BOM.md).

> **This can kill.** The DC bus is 400 V across `HV+` and `HV-`. Its shared capacitor bank stores about 2,400 J, and **this module's own switch-off does not discharge that bank.** Neutral is tied to the middle of the bus, so touching either rail while touching earth is a 200 V shock.

**Who must be involved**

| Work | Who |
| :--- | :--- |
| Winding, measuring, metalwork, Tests 1–3 (at most ±30 V) | You, working carefully |
| Checking the design, layout, spacing and trips before ±200 V | **Power-electronics engineer** |
| Tests 4–6 at up to ±200 V, and any short-circuit test | **Engineer present** |
| Anything connected to a house, its Neutral or its earth | **Licensed electrician**, after the engineer has passed the module |

No code compliance is claimed.

**Not ready yet:**
- The control firmware does not exist. You can do Parts 1–7 and Test 1 without it.
- The radio-interference filter is not designed. The module must not be used in a house without one.
- The signal board is drawn but [not reviewed](./Signal_Board/Engineer_Review.md). Do not order it yet.

**There is no transformer in this module.** You wind one large inductor (**B:** two), one small inductor, and ten turns through a current sensor. Exact data: [`windings.json`](./Magnetics/windings.json), made and checked by [`winding_check.py`](./Magnetics/winding_check.py).

## 1. Tools

LCR meter (10 kHz) · oscilloscope with a **differential probe rated for 600 V or more** · meter rated CAT III 600 V · 1000 V insulation tester · two 30 V, 3 A bench supplies that can be joined in series · 24 V, 3 A supply · signal generator · 400 °C solder pot · drill and vise · calipers · torque screwdriver · thermometer or thermal camera · ratchet crimper.

Gloves and boots do not make live work safe. Work with the power off, and measure first.

## 2. Output inductor `L1`

![Finished L1](./Magnetics/L1_assembled.png)

[Exploded view](./Magnetics/L1_exploded.png) · [Section](./Magnetics/L1_section.png)

**48 turns on three stacked `78908A7` rings.** No air gap to set. **B:** wind a second, identical one, `L2`.

> **Changed from the first design.** The first wire bundle (65 strands, about 5.7 mm) did not fit: with a working gap, three layers hold only 45 turns. The new 36-strand rope fits in two layers. Inductance is unchanged; copper loss doubles from about 8 to 16 W.

| | |
| :--- | :--- |
| Rope | 36 strands of 26 AWG: 3 ropes of 12, twisted together the opposite way. 4.6 mm² |
| Rope size | About 4.3 mm. **Reject it above 4.5 mm** |
| Cut | **9.0 m** per strand |
| Layer 1 | 28 turns (room for 29) |
| Layer 2 | 20 turns (room for 23) |
| Finished size | About 97 mm across, 69 mm tall, 1.2 kg |

1. **Test the rope first.** Twist a 0.5 m sample. Lay 10 turns side by side on a rod: they must measure **45 mm or less**.
2. **Stack** the three rings with thin double-sided high-temperature tape. Line up the edges.
3. **Wrap the stack** with glass or Kapton tape, about 0.3 mm thick, no bare edges. The ring's coating alone is not enough.
4. **Mark a 24° gap** (about 16 mm at the outer edge). Leave it open in both layers. It keeps the start and finish apart.
5. **Load the rope on a flat shuttle** less than 25 mm wide. The last turns pass through a hole about 30 mm wide.
6. **Layer 1:** leave 250 mm of tail at one edge of the gap. Wind 28 turns, touching in the hole and spread evenly outside.
7. **Tape:** two layers of Kapton over the whole winding.
8. **Layer 2:** cross the gap and carry on **the same way round** for 20 evenly spaced turns. Leave 250 mm of tail at the other edge of the gap.
9. **Sleeve and tie** both tails. They have up to 400 V between them.
10. **Tin** each end until every strand is soldered, then crimp on ring lugs.
11. **Fit the 10 kΩ sensor and a thermal disc** on the outside, over two more layers of Kapton. Both must be insulated types.

| Lead | Goes to |
| :--- | :--- |
| Start | Switch point of leg 1 (`Q1` source, `Q2` drain) |
| Finish | Through the `J_IL1` sensor to the filter capacitor |

## 3. Balancer inductor `L_BAL` and its sensor

![Finished L_BAL](./Magnetics/L_BAL_assembled.png)

[Exploded view](./Magnetics/L_BAL_exploded.png) · [Section](./Magnetics/L_BAL_section.png)

**164 turns of single 16 AWG wire on one `78908A7` ring.** The parts list had no chosen part here. Winding it uses a core you already need.

1. Wrap the ring as above, and mark the same 24° gap.
2. Cut **15.3 m**. That includes 1.1 m for the sensor winding.
3. **Layer 1:** 90 turns (room for 98). Two layers of Kapton.
4. **Layer 2:** 74 turns the same way round (room for 91). Finished size: about 85 × 23 mm.
5. Leave the long finish tail uncut.

**Sensor winding `W_IBAL`**

![Sensor winding](./Magnetics/W_IBAL_assembled.png)

[Exploded view](./Magnetics/W_IBAL_exploded.png) · [Section](./Magnetics/W_IBAL_section.png)

6. Slide PTFE sleeving, **2.5 mm outside at most**, over the long tail. The sensor maker advises against bare conductors.
7. Pass it through the `HO 50-S-0100` window **10 times**, all the same way, in two rows of five. Enter on the arrow side. Count passes through the window, not loops outside.
8. The end goes to `HV_MID`. The inductor's start goes to the balancer's switch point (`Q5` source, `Q6` drain).

## 4. Measure what you wound

| Test | Expect |
| :--- | :--- |
| `L1` at 10 kHz | **256 µH (235–276)**. One turn is about 4% |
| `L1` resistance | About 30 mΩ; needs a four-wire meter |
| `L_BAL` at 10 kHz | **995 µH (915–1075)** |
| `L_BAL` resistance | About 170 mΩ |
| Each winding to its ring, 1000 V tester | Over 100 MΩ |
| Sensor winding: 5 V on the sensor, 1.0 A DC through the wire | Output moves **160 mV** (±5 mV) |

- Inductance too low usually means a missed turn. Too high means one too many.
- The LCR meter cannot show how the core behaves at 60–85 A. The engineer should check that with a pulse test.

## 5. Power stage

```text
 HV+  -[50 A fuse]-[K_DC pole]-[I]- C_local -+- Q1 -+
                                             |      +- L1 -[J_IL1]-+- C_F -[J_IO1]-[K_AC]-[leakage]- L1 out
 HV_MID ------------ straight through -------+------|--------------+--------------------[leakage]- N out
                                             |      |
 HV-  -[50 A fuse]-[K_DC pole]-[I]- C_local -+- Q2 -+
 Balancer: Q5 HV+ to L_BAL, Q6 L_BAL to HV-, other end of L_BAL to HV_MID.  [I] = busbar joint, no sensor
```

1. **Box:** earthed metal. Lay every part out on card before buying it. Allow air around `L1`.
2. **Heatsink:** 0.4 °C/W or better with its fan (**B:** 0.25). It carries `Q1`, `Q2`, `Q5`, `Q6` (**B:** also `Q3`, `Q4`). Earth it.
3. **Switches:** the metal back of each one is **live, up to 400 V**.
   - Put a ceramic insulator under every switch, with thin thermal grease on both sides.
   - Use clips, or screws with insulating bushes. Follow the maker's torque.
   - Test each back to the heatsink at 1000 V: **over 100 MΩ**, before wiring.
4. **Bars:** C110 copper, 3 × 20 mm. Run `HV+`, `HV_MID` and `HV-` as a flat stack, with 0.5 mm Nomex between that extends at least 8 mm past the copper.
5. **Capacitors:** the film capacitors go **within about 30 mm** of the switches, one from each rail to `HV_MID`. The electrolytics go next to them. This loop decides whether switching spikes stay below 650 V.
6. **Bleeders:** 22 kΩ from each rail to `HV_MID`, with no switch, each with its LED.
7. **Wires:** 10 mm² for rails, `HV_MID`, L1 and N. Keep the switch point short: it radiates noise.
8. **Gate wires:** twist gate with Kelvin source, under 100 mm, away from the switch point. Never use the power source pin for the gate return.
9. **Spacing:** at least 8 mm from any bus or output part to control wiring, and to the box. The engineer must confirm the figure.
10. **Label** the box: "400 V DC. Two sources: DC bus and house wiring. Stays live after switch-off."

| Switch | Drain | Source |
| :--- | :--- | :--- |
| `Q1` (**B:** `Q3`) | `HV+` | Switch point leg 1 (leg 2) |
| `Q2` (**B:** `Q4`) | Switch point leg 1 (leg 2) | `HV-` |
| `Q5` | `HV+` | Balancer switch point |
| `Q6` | Balancer switch point | `HV-` |

**Neutral and earth:** `HV_MID`, Neutral and earth are already joined at one place outside this module. Run an earth wire to the box, but **do not join Neutral or `HV_MID` to the box here.** A second join would send Neutral current through the earth wiring and upset the leakage sensor.

## 6. Contactors and leakage sensor

1. **`K_DC`:** one contactor in `HV+` and one in `HV-`. Coils in parallel on `J_COIL2`; auxiliary contacts **in series** on `J_FB2`.
2. **`K_AC`:** one contactor in L1. **B:** one more in L2; coils in parallel on `J_COIL1`, auxiliary contacts in series on `J_FB1`. An ordinary AC contactor is not enough: after a switch failure it must break **200 V DC**.
3. **`K_PRE`:** one pole and one 100 Ω resistor across each `K_DC` contactor. Bolt a thermal cut-off to each resistor and wire both in series into `J_THERM`.
4. **Coil polarity matters** on the proposed `GV200`: red is +. Do not add coil diodes.
5. **Never join Neutral to a contactor or fuse.**
6. **Leakage sensor:** pass **L1 and N together** (**B:** L1, L2 and N) once through the 20.1 mm hole, after `K_AC`. The earth wire must **not** go through.
7. The sensor needs a small carrier board to reach `J_LEAK`. Take its pin order from the drawing in LEM's datasheet; this project has not drawn that board.

The sensor is described as suitable for up to ±30 A per wire. Normal load peaks at 28 A, but a motor start reaches 57 A. **The engineer must decide whether it is suitable.**

## 7. Signal board wiring

| Terminal | Connect |
| :--- | :--- |
| `J_G1`, `J_G2` (**B:** `J_G3`, `J_G4`) | Gate, Kelvin source, drain of `Q1`, `Q2` (`Q3`, `Q4`) |
| `J_G5`, `J_G6` | The same for `Q5`, `Q6` |
| `J_DC` | + module, + bus, `HV_MID`, − module, − bus. "Bus" is the supply side of `K_DC`, after the fuse |
| `J_AC1` (**B:** `J_AC2`) | Inverter side, then line side, of `K_AC` |
| `J_IL1`, `J_IO1` (**B:** `J_IL2`, `J_IO2`) | `HO 50-S-0100` sensors, one pass each, arrow toward the load |
| `J_IBAL` | Balancer sensor |
| `J_LEAK` | Leakage sensor carrier |
| `J_NTC_HS`, `J_NTC_L` | Heatsink and `L1` sensors |
| `J_THERM` | Every thermal disc and cut-off, **all in series** |
| `J_EXT` | A link, unless modules run in parallel |
| `J_COIL1`–`3`, `J_FB1`–`3` | `K_AC`, `K_DC`, `K_PRE`: coils and normally-closed auxiliary contacts |
| `J_FAN` | 24 V fan |
| `J_AUX`, `J_COIL_IN` | Logic 24 V; coil 24 V switched by the E-Stop system |
| `J_SYNC1`, `J_SYNC2`, `J_TERM` | Only for parallel modules |

- Put a **1 A, 500 V fuse** in each `J_DC` and `J_AC` sense wire, at the tap, except `HV_MID`. An open `HV_MID` wire gives false readings.
- Do not fit the control card until the board has passed the first two lines of Test 1.
- Close `K_DC` and `K_AC` one after the other. Two `GV200` coils draw 3.2 A for 75 ms; the board's coil fuse is 5 A and each output is sized for 3.8 A.

## 8. First power-up

Do these in order. **If a line fails, stop, switch off, discharge and find out why.** Do not raise the voltage to see what happens.

### Test 1: 24 V only, no bus

Only the 24 V supply is connected. Current limit 2 A, then 5 A for the coils.

| Check | Pass |
| :--- | :--- |
| 5 V and 3.3 V rails | 4.9–5.1 V and 3.25–3.35 V |
| Each gate connector, power on, no card | About **−5 V**, gate to source |
| Fit the card (**needs firmware from here**). Gate waveforms | +15/−5 V; 150 ns with both off; never both on |
| Reset the trip, then pull the plug from `J_LEAK` | Trip light on. The trip levels come from the card, so this means nothing without it |
| 10 turns of wire through the `J_IL1` sensor, raise DC slowly | Trips at **7.9–9.2 A**, both directions |
| DC through the balancer winding, bridge disconnected | Trips at **7.9–9.2 A** |
| 24 VAC through a variable resistor, one wire through the leakage sensor | Trips at **30–33 mA** |
| Leakage self-test | Trips |
| E-Stop, then each thermal disc unplugged | All contactors drop, gates off, **with firmware halted too** |
| Any latched trip | All contactors drop and stay out until reset |

The 190 V output and 218 V rail trips need 186–223 V DC on the sense wires. Leave them for the engineer (Test 4).

### Test 2: ±30 V, no load

Two 30 V supplies in series; the middle is `HV_MID`. Current limit **0.5 A each**. Nothing on the output.

| Check | Pass |
| :--- | :--- |
| Pre-charge | Rails within 1.5 V in about 0.15 s; then `K_DC` closes and `K_PRE` opens |
| Rail readings | Match your meter within 2%. 30 V is 0.36 V at the card |
| 60 Hz output, set to 18 V RMS | 18 V ±0.5 V; under **0.1 V** of DC |
| `L1` ripple current | About **1.2 A** peak to peak |
| Balancer running | Rails equal within 0.5 V |
| After switch-off | Below 5 V within 25 s |

### Test 3: ±30 V, resistor load

Current limit 2 A each. **10 Ω, 50 W** resistor from L1 to N.

| Check | Pass |
| :--- | :--- |
| Output | 18 V ±0.5 V; 1.8 A RMS; clean sine wave |
| `L1`, switches, after 15 minutes | Less than 5 °C above the room |
| Unplug the load while running | Output peak stays below 32 V |

### Stop: engineer's review

Show the engineer the photos, measurements, scope traces and [review list](./Signal_Board/Engineer_Review.md). **Do not go on alone.**

### Test 4: up to ±200 V, engineer present

Use a current-limited isolated ±200 V supply, **not** the house's DC bus. Clear bench, E-Stop in reach, second person who can switch off.

1. Prove the trips at the sense connectors: each rail **213–223 V**, output **186–195 V** peak.
2. Double-pulse test the switches: peak below **520 V** at 60 A (80% of the 650 V rating). Set gate resistors, dead time and the shorted-switch trip.
3. Pulse-test `L1`: at least **168 µH at 85 A**.
4. Raise the bus: ±50, ±100, ±150, ±200 V, with a light load at each step. Check spikes and heat before the next.

### Test 5: load, on a resistor bank

| Load | Pass |
| :--- | :--- |
| 5, 10, 15, 20 A RMS; hold 20 A for 1 hour | 120 V ±3 V; distortion below 3%. Heatsink below 80 °C, `L1` below 100 °C, both steady |
| 40 A RMS for 3 s | No trip; then the overload trip acts |
| Half-wave load, 1500 W | Both rails stay below 210 V |

`L1` should run about 40 °C above the air around it: a rough estimate.

### Test 6: faults, by the engineer

Short-circuit tests start at ±30 V and rise in steps, first with firmware running, then halted. At ±200 V the calculated peak is 69 A with firmware and at most **100 A** without. Then test the loss of each contactor, sensor plug and supply.

**Connecting to a house comes only after all six tests, the interference filter, the engineer's written approval, and a licensed electrician.** People need ordinary GFCI protection as well: this module trips at about 30 mA, not 5 mA.

## 9. Before you open the box, every time

1. Stop the inverter. Open and lock **both** the DC feed and the AC output outside the box. Parallel modules and the bus bank can both feed it.
2. Wait **two minutes**. The local capacitors need about 40 s to fall to 5 V, if the bleeders work.
3. Prove your meter on a known live source.
4. **Measure:** each rail to `HV_MID` and `HV+` to `HV-`, on **both** sides of `K_DC`; then L1 (**B:** and L2) to N on both sides of `K_AC`.
5. Prove the meter again. Work only if every reading was **below 5 V**.
6. If a rail is still charged, use a 1 kΩ, 50 W resistor on insulated leads, never a screwdriver. Then find the broken bleeder.
