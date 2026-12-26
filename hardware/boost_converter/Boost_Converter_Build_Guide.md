# 10 kW Boost Module: Build Guide

Status: Rev 0.1 draft (2026-12-26). **Calculated only. Nobody has built this, and no engineer has reviewed it.** Expect to adjust gaps and lengths as you measure.

Design: [architecture](./Boost_Converter_Architecture.md). Parts: [BOM](./Boost_Converter_BOM.md). Winding: [magnetics guide](./Boost_Converter_Magnetics_Build_Guide.md). Layout and bars: [mechanical](./Boost_Converter_Mechanical_and_Power.md). Board: [signal board](./Signal_Board/README.md).

> **This can kill.**
> - The output is **400 V DC** between `HV+` and `HV-`, fed by a very large capacitor bank. It stays live after power is removed.
> - The 96 V side can deliver thousands of amps into a short. A dropped tool can explode. Remove rings and watches.
> - Have a power-electronics engineer review the design before you order the signal board or build the power stage, and be present for every test above 60 V.

**Not ready yet:** the control firmware does not exist, and the signal board has not been reviewed. You can wind and measure the magnetics now (Part 2). You can also prepare the heatsink and bars, once you hold the real parts to measure.

## The discharge-and-measure routine

Every time you see **⚠ DISCHARGE**:

1. Disconnect the 96 V bus **and** the ±200 V bank, and lock both off. Either side can feed the module's output or input.
2. Wait 5 minutes. The module's own 96 V bank should empty in about a second through its relay, but never rely on it.
3. Test your meter on a known voltage.
4. Measure `96 V+` to `96 V-`, `HV+` to `HV_MID`, and `HV_MID` to `HV-`. If any is over 5 V, hold a 1 kΩ, 100 W resistor with insulated probes across it. For the module's own 20 mF bank, 1 kΩ takes about a minute from 96 V; use 100 Ω, 100 W for that one.
5. Test the meter on the known voltage again. Now you may touch.

## 1. Order of work

| Step | Needs | You can do it now? |
| :--- | :--- | :--- |
| Wind and measure `T1`, `T2`, `L_r1`, `L_r2`, both CTs | Cores, wire, G10, tapes, LCR meter | **Yes** |
| Drill the heatsink, cut the bars | The real SOT-227 parts, capacitors and signal board (or its paper outline) | After those parts arrive |
| Assemble and test the signal board on 24 V | Engineer's review, boards, parts | No |
| Power tests | Firmware and an engineer | No |

## 2. Magnetics

Wind two of everything. Full steps are in the [magnetics guide](./Boost_Converter_Magnetics_Build_Guide.md); sizes and fit checks are in [`windings.json`](./Magnetics/windings.json).

![T1 finished](./Magnetics/T1_assembled.png)

| Part | Must measure |
| :--- | :--- |
| `T1`, `T2` | 12.50 µH ± 2% on the primary, secondaries open |
| `T1` + `L_r1`, `T2` + `L_r2`, with their bars | 2.08 µH ± 1.5% each, all secondary leads shorted together |
| CT1, CT2 | About 110 mH ± 25%, 4.8 Ω ± 15% |
| Insulation, each `T` | Over 100 MΩ at 1000 V, primary to secondary and each winding to core |

The insulation tester does not prove the 4 kV barrier. A test shop must do the withstand test.

## 3. Heatsink and switches

1. **Check the layout with a paper template first.** Lay out the 12 SOT-227 parts, the signal board and the gate wires full size. No gate wire may be longer than **100 mm**.
2. Mark the primary switches in four rows: `Q1`/`Q3`, `Q2`/`Q4`, `Q5`/`Q7`, `Q6`/`Q8`. Row positions are in the [mechanical document](./Boost_Converter_Mechanical_and_Power.md#11-signal-board-position). Keep the output diodes at least **20 mm** from the primary group.
3. Drill and tap M4, 30.0 mm between each part's two holes. Deburr until a straight edge does not catch.
4. Spread thermal grease thin and even. Mounting screws 1.3–1.5 N·m; terminal screws 1.1–1.3 N·m. Check the maker's sheet, and use spring washers.
5. **Static kills these gates.** Keep each gate shorted to its Kelvin source until its signal-board wire is on.
6. Fix the heatsink sensor between the switches. Stand a 3 mm G10 wall between the primary and output groups.
7. Earth the heatsink.

## 4. Bars and capacitors

1. **96 V pair:** two 3.2 × 25.4 mm copper bars, `96 V+` on top. Put 0.5 mm Nomex or G10 between them, **37 mm wide**, so it stands 6 mm past the copper on each side.
2. Where a bolt passes through one bar to reach the other, drill that bar 10 mm and fit an insulating bushing.
3. Bolt one 2.2 µF capacitor straight across the pair at each of the four legs. Bolt on the two 10,000 µF cans. **Check their polarity twice.**
4. **Switch nodes:** 3.2 × 19 mm straps join `Q1`–`Q2`, `Q3`–`Q4`, `Q5`–`Q6` and `Q7`–`Q8`.
5. **Resonant capacitors:** four 1.5 µF per phase between two 3.2 × 19 mm strips.
6. **Output:** three 3.2 × 12.7 mm bars on 10 mm insulators, at least 10 mm apart.
7. Before any part with a gate is wired, check insulation: `96 V+` to `96 V-`, each output bar to the next, and every bar to the heatsink. **Disconnect the capacitors and diodes first,** or the reading means nothing.

### Power connections

| Switch | Drain | Source | | Switch | Drain | Source |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Q1` | 96 V+ | `SW_A` | | `Q5` | 96 V+ | `SW_C` |
| `Q2` | `SW_A` | 96 V− | | `Q6` | `SW_C` | 96 V− |
| `Q3` | 96 V+ | `SW_B` | | `Q7` | 96 V+ | `SW_D` |
| `Q4` | `SW_B` | 96 V− | | `Q8` | `SW_D` | 96 V− |

```text
Phase 1:  SW_A -> C_r1 -> through CT1 -> L_r1 -> T1 primary start ... T1 primary end -> SW_B
Phase 2:  SW_C -> C_r2 -> through CT2 -> L_r2 -> T2 primary start ... T2 primary end -> SW_D

T1 SEC_A -> D1 anode, D3 cathode        D1, D2 cathodes -> 50 A fuse -> HV+
T1 SEC_B -> D2 anode, D4 cathode        D3, D4 anodes   -> 50 A fuse -> HV-
T1 centre tap -> HV_MID, no fuse        Phase 2 is the same with D5-D8
```

Before connecting the diodes, find each package's anodes and cathodes with a meter's diode range. Do not trust the position of a terminal from a drawing.

**The common point** `HV_MID` joins earth at one place in the system, at the capacitor bank. Do not add a second earth bond here.

## 5. Contactor, fuses and discharge

1. 96 V path: bus, 200 A Class T fuse, `Q_ISOL`, current sensor, bars.
2. Fit the spring-closed discharge relay and its 10 Ω resistor across the module's 96 V bank. Put a **thermal cut-off in series with the resistor**: if `Q_ISOL` welds shut, the resistor would run at about 920 W.
3. There is no pre-charge. **`Q_ISOL` must only close when both sides are under 5 V.** Closing it onto a live bus can weld it.

## 6. Signal board

Order it only after the engineer's [review](./Signal_Board/Engineer_Review.md).

1. Assemble it in the order of the generator board's [assembly guide](../generator_converter/Signal_Board/Assembly_Guide.md): the circuits and most parts are the same. Use this board's own [parts list](./Signal_Board/Boost_Signal_Board_BOM.csv).
2. Mount it to the left of the heatsink on 20 mm standoffs, 10 mm from the switches, `J_G1` nearest the fans.
3. Wire `J_G1`–`J_G8`: twist gate and Kelvin source. Use one of the two source terminals for the gate return only.
4. Wire both CTs. **Never run with a CT unplugged:** its winding can reach a high voltage, and the main trip would not work.
5. Run the four thermal discs (`T1`, `T2`, `L_r1`, `L_r2`) and the E-Stop as one series chain.
6. Fans need **four wires**: power, ground, speed control, speed signal. The `AFB1224VH` in earlier parts lists has only two, so do not order it.

## 7. First power-up

Stop at anything unexpected. Steps 3 onward need firmware. An engineer must be present from step 6.

| # | Test | Pass |
| ---: | :--- | :--- |
| 1 | Signal board alone, 24 V, 0.5 A limit | 5 V, 3.3 V, and +15/−5 V at all eight gates. `FLT1_TRIP` reads tripped |
| 2 | Trip every fault by hand, no bus power | All eight gates go off each time |
| 3 | Gates running, no bus power | 300 ns dead time on every leg; never both switches on. Phase 2 is 90° behind phase 1 |
| 4 | **Phase 1 only.** Disconnect the 96 V bus and the ±200 V bank. Fit a small load capacitor (about 100 µF, at least 250 V, on each rail) and a load resistor. Feed **12 V** from a 2 A limited bench supply. That gives about 26 V per rail, 52 V across both | Smooth tank current. The two rails are equal within 2% |
| 5 | The same for phase 2, then both together. Stay at 12 V in | Phase currents within 10% |
| 6 | ⚠ DISCHARGE. Double-pulse test of one switch at rising voltage | Overshoot stays below 160 V on the 200 V switches. Set the shorted-switch trip here |
| 7 | Prove the trips at reduced voltage: tank, input current, rail overvoltage, E-Stop, each disc | Every one stops the gates |
| 8 | 96 V from a current-limited source: 500 W, then 1, 2.5 and 5 kW on one phase | Heatsink under 65 °C, windings under 95 °C, after 30 minutes at each step |
| 9 | Both phases to 10 kW | Same limits |
| 10 | Connect the real battery bus and ±200 V bank | Only after 1–9 pass and the engineer agrees |

In step 4 the output capacitors matter: without them the rails have nothing to hold them steady. Give each a bleeder resistor.

## 8. Before you call it finished

- [ ] Every power screw torqued and marked with paint
- [ ] No strand of gate or sense wire within 10 mm of the output bars
- [ ] Measured inductances, shim sizes and winding resistances written on each part
- [ ] Cover fitted and earthed; warning label on both the 96 V and 400 V ends
- [ ] Test shop's withstand result for `T1` and `T2` filed
