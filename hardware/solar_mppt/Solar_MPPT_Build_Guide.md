# Solar MPPT Module: Build Guide

Status: Rev 0.1 draft (2026-12-26). **Prototype, calculated and simulated only. Not reviewed, and nobody has built one.** Design: [architecture](./Solar_MPPT_Architecture.md). Parts: [parts list](./Solar_MPPT_BOM.md). Circuit: [`Netlists/`](./Netlists/).

> **A solar panel is live whenever light falls on it. It has no off switch.** One panel gives up to 70 V and 18 A, enough to start a fire or an arc that does not go out by itself. The 96 V bus is worse: batteries stand behind it. Never plug or unplug a panel or bus connector while current flows.

> **After disconnecting, wait 60 seconds, then measure.** On paper the output falls from 100 V to 30 V in 10 seconds and to about 5 V in 25 seconds. If the discharge resistors have failed it stays charged. Always measure before touching.

**Marks used below**

- **[PANEL]** depends on the panel model, which is not known yet.
- **[ENGINEER]** needs a power-electronics engineer. **[ELECTRICIAN]** needs a licensed electrician.
- **[FIRMWARE]** needs the control program, which has not been written.

## What you can do now

| Part | Possible now? |
| :--- | :--- |
| Buy samples, heat-test the box (Part 2) | Yes, once a box is chosen |
| Build the boards (Part 3) | No: the boards are not drawn yet |
| Tests A to D (Part 7) | After the boards exist. No program needed |
| Tests E to I (Part 7) | After the program exists |
| Roof installation (Part 8) | After the engineer's review and all tests |

**You wind nothing.** `L1A`, `L1B`, both small supply inductors and the CAN filter are bought ready-made.

## 1. Tools

- Temperature-controlled soldering iron, hot air or hot plate, magnifier. The transistors have hidden pads, so ordering the boards assembled is easier.
- Two multimeters, one rated CAT III 600 V. Oscilloscope with a 200 V probe. LCR meter.
- Bench supply 0–60 V, 5 A, with adjustable current limit. Second supply 24 V. For Tests F to I, a supply of 84–110 V, 8 A.
- Load resistors: 47 Ω 300 W, and 15 Ω 800 W with a fan. A diode rated 200 V, 15 A.
- Insulation tester with a 500 V range.
- The panel connector maker's own crimp tool. Other pliers make joints that overheat.
- Isolated programmer for STM32 (SWD).
- Torque screwdriver, drill, hole punches, safety glasses, insulated gloves.

## 2. Test the box before building

The heat estimate is the weakest number in this design.

1. Bolt a **19 W** heater (for example a 30 Ω, 50 W resistor on 24 V) to the inside wall where the power card will sit. Close the lid.
2. Mount the box as it will hang behind the panel, with **at least 30 mm of open air** around it, out of the sun.
3. Wait until the temperature stops changing, about 2–3 hours.

**Pass:** the box is no more than **27 °C** above the air. If it is hotter, choose a larger or finned box. The calculation assumed a 200 × 140 × 45 mm box.

## 3. Assemble the two boards

1. Check every bag against the CSV lists. Measure one `L1` inductor: **10 µH ± 20 %**.
2. Solder the power card: small parts first, then `Q_IN`, `Q1` and `D1`, then the inductors, then the tall capacitors.
3. Check direction: `D1`, all clamp diodes, the electrolytic capacitor, the driver, `D_PUMP`.
4. Solder the control card. Its 2 × 12 plug goes on the **underside**.
5. Wash off flux, especially between the cable side and panel side of the control card. Keep the 8 mm gap there completely clean.
6. Do Tests A to C now, before coating or boxing.
7. After Test C, coat both boards. Keep coating off connectors, programming pads, fuse contacts and the heat-transfer area.

**Joining the cards.** The plug is on the underside, so its pin numbers mirror the socket's. Line up the `12V` corner marks, not the numbers. One row out puts 12 V on the wrong pins. Fit insulating spacers so the header carries no weight. **Join and separate the cards only with everything off and discharged.**

## 4. Heatsinking

The box is the heatsink. `Q1`, `D1`, `Q_IN` and the inductors give their heat through the board and an **electrically insulating** pad to the box wall.

1. File the wall flat and clean it. No burrs: one can pierce the pad.
2. Lay the pad under the whole hot area. Pad thickness depends on the board layout: **not known yet**.
3. Tighten the screws evenly, crosswise. Torque depends on screw size and pad: use the makers' figures.
4. Insulation tester at 500 V, all power leads joined, against the box: **over 100 MΩ**. If lower, the pad is damaged.

## 5. Wire and seal the box

| Opening | Connector | Wire |
| :--- | :--- | :--- |
| Panel + and − | Same maker as the panel's plugs **[PANEL]**. Do not mix makers, even if they fit | 6 mm² / 10 AWG PV wire |
| 96 V + and − | A different type that **cannot mate** with a panel plug | 2.5 mm² / 14 AWG or thicker |
| 24 V, keep-alive, CAN | M12, 5 pins, male on the module | Supplied leads |
| Earth | Stainless stud, bare metal contact, star washer | Electrician's choice |

M12 pins: **1** common, **2** 24 V, **3** keep-alive, **4** CAN H, **5** CAN L. Do not use the genset's M12 cables: pins 2 and 3 differ.

1. Drill all holes on the side that will face **down**. Remove every chip before the boards go in.
2. Fit connectors with their seals, and the pressure vent, also facing down.
3. Crimp the wires. Pull each one firmly. Hold them so nothing hangs on the solder joints.
4. Mark + and − inside and out. **A reversed panel** is shorted through the transistors and can overheat them. **A reversed bus** is shorted through the clamp diodes and blows the fuse.
5. Fit the fuse. Close the lid with the gasket clean and dry, tightening crosswise.
6. **Leak test**, with nothing connected: cap every connector and spray the closed box with a garden hose from all sides for 3 minutes. Do not put it under water; the candidate box is rated for spray only. Dry the outside, then open it. **Pass:** completely dry inside. Close it again as in step 5.
7. Fit the warning label.

## 6. Programming point

`J_SWD` is a row of seven pads on the control card: 3.3 V, SWDIO, SWCLK, NRST, SWO, serial, ground.

> **These pads are at panel and bus potential, not at computer ground.** Program with the panel and bus disconnected and discharged, powered only from 24 V on the M12. Use an isolated programmer as well.

Program and test before sealing: there is no opening for it later. Updates over CAN are planned but not designed.

## 7. First power-up

Do these in order. **Stop at the first failure.** No panel until Test I, and no battery bus until Part 8.

**Oscilloscope:** its ground clip is joined to mains earth. Use bench supplies whose outputs are not earthed, and clip only to card ground (96 V −). For any other point, use a differential probe.

### Test A: no power, cards separate

| Measure | Pass |
| :--- | :--- |
| Panel + to panel − | About **350 kΩ**, slowly rising to it. A short means a wrong or damaged part |
| 96 V + to 96 V − (red lead on +) | Rises slowly to about **58 kΩ** |
| 96 V − to panel − | Below **0.1 Ω**: they are joined on purpose |
| Control card: 12 V to ground, 3.3 V to ground | Not a short |
| M12 pins joined, to card ground, 500 V tester, cards separate | Over **100 MΩ** |

This does not prove the full isolation rating. That needs a proper withstand test. **[ENGINEER]**

### Test B: control card alone

24.0 V on M12 pin 2, return on pin 1, limit **0.2 A**.

| Measure | Pass |
| :--- | :--- |
| Input current | Below **60 mA** |
| 5 V supply (cable side) | **4.86–5.17 V** |
| 12 V supply (panel side) | About **11–14 V**; it is unregulated |
| 3.3 V supply (panel side) | **3.16–3.43 V** |
| `DRV_FLT_N` | Below **0.3 V**: a missing power card reads as a trip |

### Test C: cards joined, 24 V only

Turn off, join the cards, turn on again.

| Measure to card ground | Keep-alive (M12 pin 3) off | Keep-alive at 24 V |
| :--- | ---: | ---: |
| `KA_OK` | below **0.5 V** | above **2.3 V** |
| `Q_OFF` gate | above **10 V** | below **0.3 V** |
| `DRV_FLT_N` | about **3.0 V** | about **3.0 V** |

Both columns must pass. **Keep-alive off must win every time.**

### Test D: the shutdown switch blocks

1. Bench supply on the panel leads: **20 V, limit 0.5 A**. 24 V on. Nothing on the 96 V side.
2. Keep-alive off, then on. The program is not running, so the switch must stay open both times.

**Pass:** the 96 V terminals stay below **1 V**, and the supply gives almost no current. If about 19 V appears, `Q_IN` or its gate circuit is faulty.

### Test E: the shutdown switch closes and opens **[FIRMWARE]**

A special test program runs only the pump, with `Q1` off. In normal use the program must never close the switch onto a dead bus. Here the 0.5 A limit makes it safe.

1. Same supply as Test D. Start the pump. **Pass:** `Q_IN` gate to source is **7–9.5 V**, and the 96 V terminals rise to about 19 V.
2. Remove the keep-alive wire. **Pass:** on the oscilloscope the gate falls at once, and the voltage after `Q_IN` drops below **5 V within 0.2 s**.
3. Restore everything, then remove the 24 V supply instead. **Pass:** the supply current falls to zero within a second. The voltage fades more slowly here, because the fast turn-off part has lost its power too.

### Test F: converting at low power **[FIRMWARE]**

```text
 [36 V, limit 2 A] -> panel leads [MODULE] 96 V leads -> [47 ohm, 300 W]
                                                    ^
                        [96 V supply] -> diode ->---+
```

The 96 V supply stands in for the bus. The load must always draw more than the module gives, because a bench supply cannot absorb power.

1. Turn on 24 V, then the 96 V supply, then keep-alive, then the 36 V supply.
2. Let the module ramp up. **Pass:** it feeds up to about 70 W, and the 96 V supply gives correspondingly less.
3. `Q1` drain peak: below **130 V**. The simulation gives about 121 V at full power.
4. Clamp meter against the reported input current: within **5 %**.

### Test G: prove the trips **[FIRMWARE]**

| Trip | How | Pass |
| :--- | :--- | :--- |
| Overvoltage | Raise the 96 V supply slowly | Stops between **106.9 and 109.1 V**. **Never go above 110 V:** the clamp diodes start to conduct just above it |
| Undervoltage | Lower it slowly | Stops at about **84 V** |
| Overcurrent | Set the trip to 5 A in the test program, raise the current | Stops within **5 %** of 5 A, plus 0.5 A |
| Temperature | Heat the case sensor gently | Power falls from **85 °C**, reaches zero at **95 °C** |
| Keep-alive | Pull the wire at full test load | Stops at once |
| CAN lost | Unplug the data wires | Follows the rules in the architecture document |

**[ENGINEER]** must check the overcurrent trip at its real 26 A setting.

### Test H: rapid shutdown and discharge **[FIRMWARE]** **[ENGINEER]**

1. Run as in Test F at 96 V. Remove the keep-alive and disconnect the 96 V supply and the load at the same moment.
2. Time the 96 V terminals with an oscilloscope or logging meter.

**Pass:** below **30 V within 15 seconds**. The calculation gives about 10 seconds, and the design limit is 30.

This tests the module alone. The finished roof must be tested as a whole. **[ELECTRICIAN]**

### Test I: heat, then a real panel **[FIRMWARE]** **[PANEL]**

1. Closed box. Raise power in steps: 100, 200, 400 W, then the panel's rating. Wait an hour at each step, and use the 15 Ω load above 180 W.
2. **Pass:** the box is no more than **27 °C** above the air at full power, and nothing smells or discolours.
3. **[ENGINEER]** reviews the design, your work and all results **before the first panel**.
4. Check the panel's label: open-circuit voltage × (1 + 0.0025 × (25 − your coldest °C)) must be **below 70 V**. Use the panel's own temperature figure if it has one.
5. **Cover the panel completely** with an opaque sheet. Measure its leads: near 0 V, and the correct way round when a corner is uncovered.
6. Connect the panel to the module while covered. Connect the 96 V side to the Test F arrangement, **not to the battery bus**. Uncover it.
7. Pass Tests G and H again with the panel, then run it for a sunny day before going near the real bus.

## 8. On the roof

**[ELECTRICIAN]** does all of this part, under local rules. This guide claims no code compliance.

1. **Surge arrester.** Fit a DC arrester where the 96 V roof cable enters the cabinet, and at any roof junction box. The module survives a 500 V surge in simulation but **not 1,000 V**. The arrester must accept 125 V DC or more continuously. Its model, and whether it limits the surge enough, is the engineer's decision. **[ENGINEER]** Keep its earth lead short and straight.
2. **Earth** the box, the panel frame and the rails.
3. **Mount** the box in the shade of the panel, connectors down, with at least 30 mm of air behind it. The bracket depends on the frame. **[PANEL]**
4. **Order of connecting:** 96 V breaker open → earth → M12 → 96 V → panel last, covered.
5. **Order of disconnecting:** keep-alive off → 96 V breaker open → wait 60 seconds and measure → cover the panel → panel → 96 V → M12 → earth.
6. **Whole-roof shutdown test:** with every module running, press the E-Stop. The roof cable must be below **30 V within 30 seconds**. Write the time down, and repeat yearly.

## 9. Record for each module

Serial number · date · panel model · Test A resistances · supply voltages · the overvoltage trip point · discharge time · box temperature rise · leak test · who checked it.
