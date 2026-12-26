# Utility-Tie Charger: 120/240 VAC → 96 VDC Bus

Status: Rev 0.3 draft (2026-12-26). **Calculated and simulated only; nothing is built or measured.** This is a prototype design that connects to the utility. It needs a power-electronics engineer's review before building and a licensed electrician before connection. No code or standards compliance is claimed.

The owner's three choices are in §2. Signal board: [`Signal_Board/`](./Signal_Board/README.md). Building it: [`Utility_Tie_Build_Guide.md`](./Utility_Tie_Build_Guide.md). Parts: [`Utility_Tie_BOM.md`](./Utility_Tie_BOM.md). Changes needed in shared documents: [`Shared_Document_Proposals.md`](./Shared_Document_Proposals.md).

| Label | Meaning |
| :--- | :--- |
| Simulated | From a script in [`Simulations/`](./Simulations/) |
| Calculated | Hand formula |
| Estimated | Depends on a figure not yet read from a datasheet |

---

## 1. Specification

| Parameter | Value | Notes |
| :--- | :--- | :--- |
| Input | 240 VAC (L1/L2) or 120 VAC (L1/N), 60 Hz | Simulated from 211 to 264 V, and 108 to 120 V |
| Line current limit | 45 A, or less to suit the breaker | Fixed at installation, never set over CAN |
| Power | **10.8 kW in, about 10.0 kW out** at 240 V | See "Findings" below |
| Bus voltage | 91.2–100.8 V, tapering to zero at 102.5 V | Gates off above 108 V |
| Bus current | 105 A at 96 V, 111 A maximum | |
| Internal link | 400 VDC, 10.4 V peak-to-peak ripple | Simulated |
| Power factor | 0.998 or better at 16 A and above | Simulated, perfect phase lock assumed |
| Efficiency | about 92.8% at 240 V, 90% at 120 V | Estimated |
| Direction | Utility to bus only | The input bridge and output diodes both block reverse flow |
| Isolation | `≥ 4 kVrms` barrier in the transformers | Same construction rules as the Boost |

### Findings: draft figures that did not hold

1. **10.8 kW is input, not output.** 45 A × 240 V = 10.8 kW. Delivering 10.8 kW would take about 48 A at 240 V and more on low voltage, beyond the 80% rule of thumb for a 60 A breaker. The bus gets about 10.0 kW, not the 115 A in the safety document.
2. **At 120 V it gives about 4.9 kW,** and only on a 60 A, 120 V circuit, which homes rarely have. A normal 20 A outlet gives 1.7 kW.
3. **The draft had no way to charge the 400 V link gently.** Closing the main contactor onto 6.8 mF of empty capacitors would pass hundreds of amps. The draft used all three contactor outputs elsewhere.
4. **`AMC1311` cannot read the AC line as drafted.** Its input covers 0–2 V only, and the line swings both ways. `AMC3330` (±1 V) suits.
5. **"Anti-islanding" does not apply** in the usual sense: this unit cannot feed the utility. It only needs voltage and frequency limits.

---

## 2. Decisions (owner, 2026-12-25)

| | Chosen | Not chosen |
| :--- | :--- | :--- |
| **1. Second stage** | **Two 5 kW half bridges,** each using the generator converter's transformer, coil and capacitors unchanged | One 10 kW full bridge with a new, larger transformer |
| **2. Joining the 96 V bus** | **Match the bus voltage, no `Q_PRE`,** like the generator. Its contactor output then controls the link's gentle charging | Keep `Q_PRE`; link charging then needs another output, which the card's three contactor outputs do not have |
| **3. Power** | **Build for 10.8 kW but fit one second stage first** (about 5 kW, 30 A 240 V circuit). Add the other when needed | All 10.8 kW at once (60 A 240 V circuit) |

On decision 3: each battery module takes at most 2.5 kW, so 10 kW of charging needs four of them, unless the house is using power at the same time.

### Why two half bridges

| | A: one 10 kW full bridge | **B: two 5 kW half bridges** | C: two 5 kW full bridges |
| :--- | :--- | :--- | :--- |
| Main switches / PWM outputs | 4 / 4 | **4 / 4** | 8 / 8 |
| Transformer | New design, 105 A secondary | **Generator's, unchanged** | Generator's with a new 24-turn primary |
| Coil and resonant capacitors | New | **Generator's, unchanged** | New |
| Tank current, each | 35 A | 31–37 A | 16–19 A |
| Core field at 96 V | 138 mT | 97 mT | 96 mT |
| Frequency over the bus range | 42–62 kHz | 44–54 kHz | 44–55 kHz |
| Works with one stage failed or not fitted | No | **Yes, at half power** | Yes, at half power |
| Main drawback | Heavy winding and 105 A of output rectifiers in one circuit | Two of everything to wind | Four more switches and drivers, to save about 40 W |

Why the generator's tank fits: a half bridge on 400 V drives the transformer with ±200 V, the same as the generator's full bridge at 200 V. That is inside its 114–231 V range. B also needs only the six PWM outputs already assigned.

The generator's converter could not be used as it is: its full bridge on 400 V would need less than half its natural voltage gain.

---

## 3. Power circuit

```text
 L1 ─[fuse]─[surge parts]─[EMI filter]─┬─[K_AC]──────────┬─ BRIDGE ─┬─ L1 coil ─ Q1/D1 ─┐
 L2/N ─[fuse]──────────────────────────┴─[K_PRE + PTCs]──┘          └─ L2 coil ─ Q2/D2 ─┤
                                                                      bypass diode ──────┤
        ┌──────────────────── LINK 400 V: 10 × 680 uF, film, bleeders ───────────────────┘
        ├─ half bridge 1 (Q3/Q4) ─ L_r ─ T1 ═╪═ D3 dual ─┐
        └─ half bridge 2 (Q5/Q6) ─ L_r ─ T2 ═╪═ D4 dual ─┴ C_OUT ─[I_96]─[Q_ISOL]─[150 A fuse]─ LV_BUS+
                                         4 kV barrier
```

### Stage 1: line to 400 V

| Part | Baseline | Basis |
| :--- | :--- | :--- |
| Bridge | Single-phase module, ≥ 100 A, ≥ 1200 V, isolated base | 45 A rms, ~85 W (estimated) |
| `Q1`, `Q2` | 2 × `IXFN150N65X2` | Generator part. 65 kHz each, half a cycle apart; ~42 W each (estimated) |
| `D1`, `D2` | 1 × `GHXS100B065S-D3` | Two separate diodes in one block; 13.5 A average each |
| Boost coils | 40 turns on two stacked 74 mm, 26µ sendust rings; 282 µH empty, ~229 µH at 33 A | Two layers of 5.4 mm² rope (one layer does not fit); ~21 W each (estimated) |
| Link capacitors | 10 × 680 µF, 450 V | 21 A rms in all (simulated), of which 19 A at 120 Hz; each can is rated 2.36 A at 120 Hz |
| Bypass diode | Line-rated silicon, ≥ 60 A, ≥ 1000 V | Carries link charging and line surges around the coils and `D1`/`D2` |
| Bleeders | 2 × 10 kΩ, 50 W | 16 W each. Down to 50 V in ~70 s, or ~2.5 min if one fails |

Ten cans, not fewer: ripple current sets the count. The link holds **544 J, which can kill.**

### Stage 2: 400 V to 96 V, each of two

| Part | Baseline |
| :--- | :--- |
| Switches | 2 × `IXFN150N65X2`, 300 ns dead time |
| `T1`/`T2` | `U93/76/30`, 12 : 6 + 6 turns, 50 µH; ~45 W at 5 kW (estimated). [Build guide](./Utility_Tie_Build_Guide.md) §3 |
| `L_r` | 14.3 µH including leakage, same guide §4 |
| `C_r` | 11 × 68 nF, split 6 to link plus and 5 to link minus, so its midpoint is near half voltage before the first pulse. Peak ~445 V with loose windings (calculated) |
| Output diodes | 1 × `GHXS100B065S-D3`, ~201–207 V reverse (simulated) |
| `C_OUT` | 8 × 820 µF 200 V + 100 µF film; ≤ 17.4 A rms in the electrolytics (simulated) |

Each half bridge runs at **its own frequency** with its own tank-current loop. Run together at one frequency, small winding differences would load them unevenly. They share the output capacitors, so allow for no ripple cancellation.

### EMI filter (outline only)

Two common-mode chokes of 1–2 mH at 60 A, 80 µH of differential choke with a 10 Ω damping resistor across it, about 9 µF of X2-class film, and Y2 capacitors of 4.7–10 nF to earth. The 65 kHz choice keeps the main ripple (65 and 130 kHz) below 150 kHz, where conducted-emission limits usually start. **Not checked against any limit.** It needs a measurement with a line impedance network. Fit surge varistors across the line, and a discharge resistor across the X capacitors.

---

## 4. Simulation results

### Line side ([`ut_pfc_sim.py`](./Simulations/ut_pfc_sim.py))

| Case | Line current | Power factor | Distortion | Coil peak | Link |
| :--- | ---: | ---: | ---: | ---: | ---: |
| 240 V, full | 45.1 A | 0.9996 | 1.3% | 34.5 A | 393–405 V |
| 240 V, half | 22.1 A | 0.9988 | 1.9% | 18.0 A | 397–403 V |
| 240 V, 1 kW | 4.3 A | 0.961 | **26%** | 5.7 A | 399–400 V |
| 264 V, 10.8 kW | 40.9 A | 0.9995 | 1.2% | 30.9 A | 395–405 V |
| 211 V, 45 A | 45.0 A | 0.9996 | 1.8% | 35.1 A | 395–404 V |
| 120 V, 45 A | 44.8 A | 0.9990 | 4.0% | 35.5 A | 397–402 V |
| 120 V, 16 A | 15.5 A | 0.9983 | 3.3% | 14.3 A | 399–401 V |
| Dirty line (5% 5th, 3% 7th) | 45.1 A | 0.9978 | 1.2% | 34.3 A | 394–405 V |
| Coils 25% and 10% low | 45.1 A | 0.9995 | 1.5% | 35.3 A | 394–405 V |

Light load is poor because the coil current stops between pulses. Run one coil below about 2 kW, or improve the control there.

### Second stage, 5 kW each ([`ut_llc_range.py`](./Simulations/ut_llc_range.py), [`ut_llc_spice.py`](./Simulations/ut_llc_spice.py), [`ut_llc_loop.py`](./Simulations/ut_llc_loop.py))

| Link / bus | Frequency | Tank rms / peak | Notes |
| :--- | ---: | ---: | :--- |
| 400 / 96 V | 49.7 kHz | 32 / 44 A | 97% before core, switching and gate losses |
| 385 / 100.8 V | 44.2 kHz | 33 / 48 A | Weakest link, highest normal bus |
| 412 / 91.2 V | 54.6 kHz | 33 / 46 A | |

- Soft turn-on held in all three, and with 1.5 to 6 nF per switch.
- Full power is still available at a 102.5 V bus, and with windings 15% loose or tight.
- **The current loop is critical.** The tank runs almost at resonance, so with a fixed frequency the link's normal ripple swings a 5 kW stage from **0.8 kW to an overcurrent trip**. With a loop updated every switching period, power stays within about ±12% and the tank peak at 51 A, or 53 A with doubled ripple. Test this loop at low voltage first.
- **Frequency floor.** At 385 V and 100.8 V, the working frequency is only about 2 kHz above the peak-gain point. The floor must follow the measured link and bus voltages.

### Faults and disturbances (simulated)

| Case | Result |
| :--- | :--- |
| Second stage stops at full load | Link reached 418 V; no trip |
| Line dips to 60% for 3 cycles, returns at its crest | Second stage stops at 365 V; coil peak 43 A; no trip |
| Firmware hangs with a boost switch on | Trip; coil peak 69 A |
| Voltage loop runs away with no load | Trip; link peak 431 V |
| 96 V output shorted | Trip; tank peak 81 A |
| Upper half-bridge switch shorted | **Bus stayed at 96 V.** The lower switch's driver must stop the short across the link; that current is not modelled |
| Frequency stuck 4 kHz low | Trip; tank peak 73 A |
| Bus lost at full power | No trip; output levelled at 99 V, so firmware must detect it by comparing the two 96 V sensors |

---

## 5. Protection

| Trip | Level | Largest normal value (simulated) |
| :--- | ---: | ---: |
| Boost coil current, each | 56 A (50–62) | 43 A (line dip) |
| Tank current, each, either direction | 69 A (67–71) | 53 A running; 60 A in a 15 ms soft start |
| Link overvoltage | 429 V (419–438) | 418 V |
| 96 V output overvoltage | 108 V (106–111) | 102.5 V |
| Shorted switch, all six | Gate driver detects it | — |
| E-Stop, thermal discs | 24 V chain opens | — |

- All six gates stop together on any trip. The tank and output trips match the generator board's circuits. Set the soft start slower than 15 ms: 60 A is too close to 70 A with tolerances.
- **A loose link-voltage wire is dangerous.** The sensor would read zero, so the control would raise the link and the trip would not act. Firmware must stop at once if the link reads below the line's crest while `K_AC` is closed. The engineer should decide whether a second, independent trip is needed.
- Firmware limits: pause the boost at 418 V, stop the second stage below 365 V, stop if the line leaves its voltage or frequency window.
- **Stopping the gates does not disconnect the link.** The bridge keeps it at the line's crest (~340 V) until `K_AC` opens, then the bleeders need over a minute. If a boost switch or the link shorts, only the line fuses and breaker clear it.
- **The line-voltage sensor sits ahead of `K_AC`,** so that wiring stays live with the unit off. Only the breaker removes it.
- Neither link rail is at earth. The 96 V ground-fault breaker cannot see faults on the utility side.
- **Fuses (calculated):** 60 A in each line; 150 A Class T on `LV_BUS+` (111 A × 1.25 = 139 A). An electrician confirms both.

---

## 6. Contactors, start and stop

| Device | Output | Part type |
| :--- | :--- | :--- |
| `K_PRE`, link charging | `CONT_CMD1` | Small two-pole relay with PTC resistors, across `K_AC` |
| `Q_ISOL`, 96 V bus | `CONT_CMD2` | `EV200HAANA`, as in the generator |
| `K_AC`, line | `CONT_CMD3` | `LC1D40ABD`: 60 A resistive, 24 V DC coil, mirror contact |

All coils run from `AUX_COIL_24V`, so an E-Stop drops them without firmware.

**Start**
1. Check line voltage and frequency for 5 s, all contactors open, and the bus live (above 84 V). This charger does not start a dead bus.
2. Close `K_PRE`. The link reaches 97% of the line's crest in ~11 s through 100 Ω (calculated). If it takes over 20 s, open and report a fault.
3. Close `K_AC`, open `K_PRE`. The last ~10 V gives a surge under ~70 A (calculated, without the line's own resistance).
4. Raise the link to 400 V.
5. Soft-start a half bridge until `C_OUT` is within 1.5 V of the bus, then close `Q_ISOL`.
6. Ramp the current to the lower of: the Coordinator's limit, the installed line limit, the thermal limit and the bus-voltage taper.

**Stop:** ramp to zero, stop the second stage, stop the boost, open `K_AC`, open `Q_ISOL`. On a lost Coordinator (over 500 ms), do the same.
**Before opening the case:** breaker off and locked, wait 5 minutes, then **measure** the link.

PTC resistors limit themselves if the link is shorted. Ordinary resistors would dissipate ~700 W at 264 V.

---

## 7. Losses, cooling and circuit size (estimated)

From [`ut_losses.py`](./Simulations/ut_losses.py). Hot on-resistance and switching times are not from datasheets. **Corrected 2026-12-26:** the transformer estimate rose from about 20 W to 45 W each, because the first figure left out most of the heating by the magnetic field between the strands.

| | 240 V, 45 A | 120 V, 45 A, one stage |
| :--- | ---: | ---: |
| Out | 10.0 kW | 4.9 kW |
| Lost | ~775 W | ~550 W |
| Heatsink 1: bridge and boost | 206 W, +27 °C | 201 W, +26 °C |
| Heatsink 2: second stage | 269 W, +35 °C | 131 W, +17 °C |

**Use two of the Boost's heatsinks.** On one, the rise would be about 62 °C.

| Breaker | 120 V | 240 V |
| :--- | ---: | ---: |
| 20 A | 1.7 kW | 3.6 kW |
| 30 A | 2.6 kW | 5.4 kW |
| 40 A | 3.5 kW | 7.2 kW |
| 50 A | 4.3 kW | 8.9 kW |
| 60 A | 4.9 kW | 10.0 kW |

These are output figures with the charger held to 80% of the breaker, 45 A at most. One second stage is limited to about 5 kW.

---

## 8. Control card fit: no card changes

| Function | Card signal |
| :--- | :--- |
| Boost switches 1, 2 | `PWM_A1`, `PWM_B1` |
| Half bridge 1, 2 | `PWM_C1/C2`, `PWM_D1/D2` |
| Hardware trip; E-Stop and thermal discs | `FLT1_TRIP`; `FLT3_AUX` |
| Gate enable; latch reset | `GATE_EN`; `FAULT_LATCH_RST` |
| Line voltage (`AMC3330`) | `AIN_01` |
| Boost coil currents | `AIN_03`, `AIN_04` |
| Link voltage; 96 V module side; 96 V bus side (`AMC3311`) | `AIN_05`; `AIN_06`; `AIN_11` |
| 96 V current | `AIN_07` |
| Tank currents 1, 2 | `AIN_08`, `AIN_12` |
| Heatsinks 1, 2; magnetics | `AIN_09`, `AIN_13`; `AIN_10` |
| Contactors and mirrors | `CONT_CMD1–3`, `CONT_FB1–3` |
| Fans | `FAN_PWM`, `FAN_TACH` |

The two coil currents add up to the line current, so the draft's separate line sensor (`AIN_02`) is dropped.

---

## 9. Before buying or building

1. Read from datasheets: MOSFET switching energy and hot resistance, bridge loss, link-capacitor life, sendust loss and roll-off, `C_r` rating with 200 V DC plus ~150 V AC.
2. Repeat the circuit simulation with makers' device models.
3. Not simulated: common-mode noise, line surges, phase-lock errors, control below about 1 kW, and the two stages together.
4. Bring up from an isolated, current-limited supply: second stage first, at low voltage; then the boost from a low-voltage isolated AC source.
5. The electrician decides the circuit, breaker, wire, disconnect and any utility or permit rules.
