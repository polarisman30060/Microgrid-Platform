# Inverter Converter Design

Status: Rev 0.1 draft (2026-12-25). Tags: **[C]** calculated, **[S]** simulated, **[E]** estimated. Nothing is measured. See [`README.md`](./README.md) for the review needed before building.

## 1. Which earlier figures hold

| Earlier figure | Result |
| :--- | :--- |
| One half-bridge leg per hot line, `HV_MID` = Neutral = Earth | **Holds** [S] |
| 30 V of headroom above the 170 V peak | **Holds.** Clean 40 A RMS output with the bus down at 380 V [S] |
| 20 A RMS continuous | **Holds** electrically; needs a heatsink test [C] |
| 40 A peak surge | **Too low for motors.** It is only 1.4× the normal 28 A peak (§6) |
| `FCH023N65S3L4` switches | **Fails.** Slow body diode (§3) |
| Boost transformer balances unequal loads | **Mostly.** It can charge a low rail but cannot drain a high one (§5) |
| Current control alone handles a short | **Holds only while firmware works.** A separate hardware trip is needed (§7) |
| Leakage sensor in each module | **Fails for paralleled modules** (§8) |
| Bus capacitor ripple of ~34 A RMS, worst case | **Low.** 45 A RMS per half with 10 kW on one 120 V line [C]; still inside the bank's 90–120 A target |

## 2. Power stage

```text
 HV+ -[fuse]-[K_DC pole 1]-+-[C local]-+
                           |           Q1 (upper)
      100 ohm + K_PRE      |           +--[L 255 uH]--[I_L]--+--[I_OUT]--[K_AC]--[leakage CT]-- L1
      around each pole     |           Q2 (lower)            C_F 10 uF + MOV        |
 HV- -[fuse]-[K_DC pole 2]-+-[C local]-+                     |                      |
 HV_MID (= N = PE, never fused or switched) -----------------+----------------------+---------- N
```

Variant B repeats `Q1`, `Q2`, `L`, `C_F` and `K_AC` for L2, with its reference 180° away.

| Item | Value | Basis |
| :--- | :--- | :--- |
| Switching frequency | 50 kHz | Inaudible; low loss with SiC; time for one control step per cycle |
| Dead time | 150 ns, from the HRTIM | [E] Confirm with a double-pulse test |
| Inductor `L`, one per leg | 255 µH at zero, 249 at 28 A, 182 at 85 A | [C] 48 turns on three stacked Magnetics `78908A7`; ~16 W copper with the [rope that fits](./Inverter_Build_Guide.md#2-output-inductor-l1), up to 11 W core |
| Inductor ripple | 7.8 A peak to peak at most | [C] |
| Filter capacitor `C_F` | 10 µF, AC-rated film | [C] Corner 3.1 kHz, ripple 2 V peak to peak, 0.45 A RMS at 60 Hz |
| Local bus capacitors, each rail | 470 µF + 20 µF film | [C] Film carries 6.8 A RMS at 50 kHz per leg |
| Fuses | 50 A, 500 VDC, in both `HV+` and `HV-` | From the safety document |
| Heat at 20 A | ~50 W per leg, ~98% efficient before fan and control power | [C] ±30% on switching loss |

## 3. Switch choice

In a half-bridge, one switch turns on into the other's conducting body diode in every PWM cycle.

| | `FCH023N65S3L4` (planned) | `NTH4L025N065SC1` (selected) |
| :--- | :--- | :--- |
| Type | Silicon superjunction, 650 V | Silicon carbide, 650 V, same TO-247-4L case |
| Diode recovery time | 600 ns | 25 ns |
| Diode recovery charge | 17.9 µC | 0.17 µC |
| Recovery loss at 20 A | **~170 W per leg** [C] | Inside the 6 W switching loss |
| Total loss per leg | Not workable | ~20 W at 20 A, ~64 W at 40 A RMS [C] |

- Heat is not the only problem. A slow diode forced off hard draws a recovery current well above 100 A [C] and can destroy the switch.
- The selected part accepts the +15/−5 V gate supply used on the generator board. Its datasheet allows −5 to +18 V and lists 25 mΩ at 15 V.
- 650 V parts on a 435 V trip limit leave 215 V for ringing. Keep the switch loop short and confirm on the bench.

Datasheets: [FCH023N65S3L4](https://www.onsemi.com/pdf/datasheet/fch023n65s3l4-d.pdf), [NTH4L025N065SC1](https://www.onsemi.com/pdf/datasheet/nth4l025n065sc1-d.pdf), [78908A7](https://www.mag-inc.com/Media/Magnetics/Datasheets/0078908A7.pdf).

## 4. Output quality [S]

| Load | Output | Distortion |
| :--- | :--- | ---: |
| None | 120.0 V | 0.4% |
| 20 A resistive | 120.0 V | 0.6% |
| 20 A, 0.7 power factor | 120.0 V | 0.5% |
| 900 W of electronics | 120.1 V | 2.7% |
| 40 A RMS, bus sagging to 380 V | 120.0 V | 0.7% |
| Variant B, 20 A on L1 only | Both legs 120.0 V | 0.6% / 0.4% |

Control: capacitor voltage loop with resonant terms at 60, 180, 300 and 420 Hz around an inductor current loop, run at 50 kHz. The model leaves out sensor noise and switching edges, so expect worse on the bench. A filter for radio interference is not designed yet.

## 5. Split bus and midpoint

- **Midpoint current equals the load's neutral current:** 20 A for one leg, up to 83 A for a whole 10 kW system on one line. It is a normal 60 Hz current and the bank handles it (±2.6 V) [C].
- **The problem is a load that uses only half of each wave,** such as a hair dryer on its low setting. The inductor returns energy to the *opposite* rail. The Boost's diodes cannot remove it.
- One 1500 W heater on low, with nothing else running, drove a rail past the 218 V trip in **1.24 s** [S]. That would stop the Boost and the whole house.
- About 380 W of ordinary load on the same bus cancels it [C], so it would appear mostly at night.
- **Fix:** a small balancer on the spare `PWM_C1/C2` outputs: two switches and an inductor between `HV_MID` and the rails, 3 A. In simulation both rails stayed at 200 V. One per bus is enough, so later modules can leave it out.

## 6. Surge and motor start

Hardware is sized for **40 A RMS (57 A peak) for about 3 s**. The motors are simple models, so treat these as estimates.

| Load | 40 A peak limit | 60 A peak limit |
| :--- | :--- | :--- |
| Fridge, 15 A RMS locked | Starts, 0.30 s | Starts, 0.30 s |
| 1/2 HP pump, 45 A, easy start | Starts, 0.60 s, voltage dips to 95 V | Starts, 0.31 s, dips to 116 V |
| 1/2 HP pump, 45 A, hard start | **Does not start** | Starts, 0.40 s, dips to 116 V |
| 3 ton air conditioner, 240 V, 75 A | Not tried | One module: 0.71 s, **dips to 90 V**. Two modules: 0.24 s, no dip |

Software overload trip, starting values: hold 20 A forever, trip when the sum of (I² − 20²) over time passes 3600 A²s. That is 3 s at 40 A and about 7 s at 30 A.

## 7. Protection

| Layer | Level | Acts through |
| :--- | :--- | :--- |
| Firmware current clamp | 60 A peak | Control loop. Trips if the output also stays below half voltage for 10 ms, so a motor start does not count |
| **Hardware overcurrent** | **85 A peak**, either direction | Comparator → latch → all gates off |
| Shorted switch | ~206 A cold, ~163 A hot [C] | `UCC21750` drivers → latch |
| Either rail too high | 218 V | Comparator → latch |
| Output voltage too high | 190 V, 100 µs filter | Comparator → latch |
| Leakage to earth | 32 mA RMS at 60 Hz; 120 mA DC. Firmware trips at 30 mA DC | Comparator → latch |
| E-Stop, thermal disc | 24 V chain opens | AND gate and `FLT3_AUX` |

**Dead short at the voltage peak [S]:**

| Case | Switch and inductor peak | Result |
| :--- | ---: | :--- |
| Firmware working | 69 A | Held at the clamp |
| **Firmware frozen** | **91 A** (100 A with worst tolerances) | Hardware latched off after 83 µs |

So 85 A sits above the worst normal peak (69 A), and even 100 A is far below the switch's 323 A pulse rating. The inductor gives the slow current rise that makes this safe; the 3.5 µs current sensor is fast enough. The filter capacitor alone puts a ~300 A spike into the short. That passes through `K_AC`, not the switches.

**Shorted upper switch.** This is the worst failure, because turning the gates off does nothing. The output rang to 466 V and then stayed at **200 V DC on the house wiring** until a contactor opened [S]. Three things are required:
1. The hardware latch must drop `K_AC` and `K_DC` directly, not through firmware.
2. `K_AC` must be able to break **200 V DC**. An ordinary AC contactor may not.
3. A surge arrester across each output to limit the first spike.

A shorted switch is found when its partner next turns on and the driver sees the short; the output-voltage trip is only a backup, because 190 V is close to the rail. Test both.

House loads still see up to 200 V DC for the 10–25 ms the contactors take.

**Branch breakers.** A 60 A limit will not trip an ordinary 15 or 20 A breaker quickly. A short on one circuit therefore switches off the whole module. More modules in parallel help.

## 8. Ground fault

- With Neutral bonded to Earth at `HV_MID`, ordinary GFCI outlets and breakers should work downstream.
- **A current sensor around L and N works for a single module only.** Paralleled modules share the neutral by cable resistance, not by control, so each would see a false imbalance. Paralleled groups need one sensor around the common output, with its trip wired to every module.
- The sensor must see DC as well as AC, because this design can put DC on the output. `LEM CTSR 0.3-P` does, has a test input, and passes 20 mm of cable. Its zero can be off by 24 mA, so only firmware can trip at 30 mA DC, after zeroing it.
- 30 mA does **not** protect people the way a 5 mA GFCI does. Use GFCI outlets for that.
- An earth fault on `HV+` or `HV-` is a direct short of that rail. The rail fuses clear it.

## 9. Contactors, pre-charge, start and stop

| Device | Command / feedback | Job |
| :--- | :--- | :--- |
| `K_DC`, two poles | `CONT_CMD2` / `CONT_FB2` | Disconnects `HV+` and `HV-` |
| `K_AC`, one or two poles | `CONT_CMD1` / `CONT_FB1` | Disconnects L1, or L1 and L2 together |
| `K_PRE`, two poles | `CONT_CMD3` / `CONT_FB3` | 100 Ω into each rail |

**Pre-charge is kept.** The inverter must rejoin a live bus after an overload reset. Charging takes 0.24 s to within 1.5 V, 2 A peak, 10 J per resistor [C]. If the rails are not up in 0.5 s, open `K_PRE`: a shorted module would put 400 W in the resistor. Each resistor needs a thermal cut-off.

**First start.** All modules in a group close `K_AC` while the output is dead and still at 0 V, then ramp up together over 100 ms. Starting them one at a time would put the whole house on the first module.

1. Check both sides: rails, output dead, contact feedback open, sensors zeroed, leakage sensor self-test. Then clear the latch: a set latch holds every contactor open.
2. Close `K_PRE`, wait for the rails to match, close `K_DC`, open `K_PRE`.
3. Confirm sync, close `K_AC`, ramp.

**Joining a live output:** match within 5 V and 1° measured across `K_AC`, then close it.
**If the line side is live and no inverter in the group is running, never close.** Something else is feeding the house.
**Stop:** ramp to zero, open `K_AC`, gates off, open `K_DC`. Bleeders take the local capacitors to 50 V in 15 s.
**E-Stop:** gates off at once; every contactor drops by spring.

## 10. Control card fit: no card changes

| Signal | Pin |
| :--- | :--- |
| Leg 1, leg 2, balancer | `PWM_A1/A2`, `PWM_B1/B2`, `PWM_C1/C2` |
| Trip, enable, latch reset, E-Stop chain | `FLT1_TRIP`, `GATE_EN`, `FAULT_LATCH_RST`, `FLT3_AUX` |
| Sync out, sync in | `SYNC_OUT`, `SYNC_IN` |
| Rails, module side, + and − | `AIN_01`, `AIN_02` |
| Rails, bus side, + and − | `AIN_03`, `AIN_04` |
| L1 volts, inverter side and line side | `AIN_05`, `AIN_06` |
| L1 inductor and output current | `AIN_07`, `AIN_08` |
| L2, the same four | `AIN_09`–`AIN_12` |
| Leakage, balancer current | `AIN_13`, `AIN_14` |
| Heatsink, inductor temperature | `AIN_15`, `AIN_16` |

This uses all 16 analog inputs in Variant B and 12 in Variant A. The assignment is provisional until ADC timing is checked.

## 11. Before building

1. An engineer reviews the trips, isolation, fusing and earthing.
2. Double-pulse test the switches; set gate resistors, dead time and the shorted-switch trip.
3. Bring up from a current-limited ±30 V supply, then ±200 V, into a resistor. No house wiring.
4. Test the short circuit at reduced voltage first, with firmware deliberately halted.
5. Measure the inductor's saturation, and heatsink temperature at 20 A and after surge.
