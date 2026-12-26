# 2.5 kW Battery Converter: Isolated Dual Active Bridge (48 V Pack ↔ 96 VDC Bus)

Status: Rev 0.1 prototype design (2026-12-25). **Calculated and simulated only. Nothing is built or measured.** A power-electronics engineer must review it before anyone builds it.

Checks: [`dab_verify.py`](./Simulations/dab_verify.py) (operating range) and [`dab_spice.py`](./Simulations/dab_spice.py) (circuit, soft-start and faults). Parts: [`Battery_Converter_BOM.md`](./Battery_Converter_BOM.md). Building it: [`Battery_Converter_Build_Guide.md`](./Battery_Converter_Build_Guide.md). Winding data: [`Magnetics/`](./Magnetics/windings.json). Changes needed in shared documents: [`Proposed_Shared_Changes.md`](./Proposed_Shared_Changes.md).

**Owner's decisions:** all four recommendations were accepted on 2026-12-25 (§11). Signal board: [`Signal_Board/`](./Signal_Board/README.md).

---

## 1. What changed from the draft

| Draft figure | Result | Now |
| :--- | :--- | :--- |
| Series inductance 2.2–2.8 µH on the 48 V side | **Does not hold.** At most 1.4–1.75 kW can pass. The value is right only if counted on the 96 V side | **0.65 µH on the 48 V side, the same as 2.6 µH on the 96 V side** |
| Series capacitor 10–20 µF | **Does not hold.** With the right inductor it resonates at 44–62 kHz, next to the 75 kHz switching | None (§11, decision 1) |
| Soft-start by ramping the phase from 0° | **Does not hold.** Full-width pulses into a dead bus drive 213–312 A peak at any phase | Ramp the **pulse width** first (§6) |
| 6:12 turns | Ratio holds, turns do not: the winding's own leakage would use most of the allowed inductance | **4:8** on the same core |
| 300 ns dead time (as on the other boards) | Current reverses before the next switch closes, so soft switching is lost at some points | **200 ns** |
| 100 V and 150 V TO-247 switches, `IPW036N10N5` and `IPW110N15N5` | A web search found neither part number. 100 V also leaves too little margin in a fault (§5) | 200 V `IXFN300N20X3`, the Boost's switch |
| Efficiency 95.5–97% | Estimate is 94.5–95.8% at 2.5 kW | See §4 |
| `UCC21520`, `AMC1311`, `ACS37002` | Work, but do not match the corrected boards. The `ACS37002` would also put 66 A through a circuit board | `UCC21750`, `AMC3311`, LEM `HO-S` |

These drafts hold: dual active bridge, 75 kHz, 1:2 ratio, 8 PWM outputs, fuse sizes, and reversing power by phase alone.

---

## 2. Electrical specification

| Parameter | Value | Notes |
| :--- | :--- | :--- |
| Pack voltage | 40.0–58.4 V | Gates off above 66 V; firmware stops at 40 V discharging |
| Bus voltage | 91.2–100.8 V normal, 84–108 V fault limits | |
| Power, both directions | 2.5 kW continuous, 3 kW for up to 10 s | The 10 s limit is provisional |
| Pack current | 66 A at 40 V and 2.5 kW; 80 A at 3 kW | Includes estimated losses |
| Bus current | 27.4 A at 91.2 V; 33 A at 3 kW | |
| Efficiency at 2.5 kW | ~95% estimated | |
| Isolation, pack to bus | Built to the Boost's `≥ 4 kVrms` rules | Architecture asks for 2.5–4 kVrms |
| Switching frequency | 75 kHz fixed | |

The BMS sets the real limits. Firmware uses the lowest of: this table, the BMS charge and discharge limits, the Coordinator's request, and temperature derating.

---

## 3. Power stage

```text
 48 V PACK (floating)                                                      96 VDC BUS
 pack + DALY BMS -> [100 A Class-T] -> [battery switch + pre-charge button]
   -> [I_PACK] -> C_PACK -> BRIDGE Q1-Q4 -> [tank CT] -> T1 4T
                                                          || isolation barrier
              T1 8T -> L_EXT -> BRIDGE Q5-Q8 -> C_OUT -> [I_96] -> [Q_ISOL] -> [50 A fuse] -> LV_BUS+
                                                          Q5-Q8 return -> LV_BUS-
```

| Part | Baseline | Basis |
| :--- | :--- | :--- |
| `Q1–Q8` | 8× `IXFN300N20X3`, 200 V, 3.5 mΩ, SOT-227 | ~50 A RMS each on the pack side, ~24 A on the bus side |
| `T1` core | 1× TDK `U93/76/30` N87 pair | 58 mT at 58.4 V |
| `T1` gap | 0.5 mm shim in **both** joints (1.0 mm total) | Magnetising inductance ~15.5 µH; tolerates DC (§7) |
| `T1` windings | 4 T of 2 × 10 mm²; 8 T of 10 mm², each spread over ~72 mm | **Litz with 0.1 mm strands** |
| `L_EXT` | ~1.2–1.4 µH: 3 T on an `E55/28/21` N87 pair | In the 96 V lead. Shim ~1.9 mm per leg to start; trim until the whole loop is 2.6 µH; ~165 mT in the worst fault |
| `C_PACK` | 4× 1000 µF 100 V + 4× 100 µF film | At 2.5 kW: film 33 A RMS total, electrolytics 9 A |
| `C_OUT` | 4× 820 µF 200 V + 2× 100 µF film | At 2.5 kW: film 17 A RMS total, electrolytics 3 A |
| Leg capacitors | 4× 2.2 µF screw-mount, one per bridge leg | Same as the Boost |
| Dead time | 200 ns, set in the HRTIM | Confirm on the bench (§10) |

- **Do not use the other modules' 26 AWG wire.** Its strands would lose about 43 W to eddy currents here, against about 3 W for 0.1 mm litz.
- **Keep the pack-side loop short.** Every 50 nH on the 48 V side counts as 200 nH of the 2.6 µH.
- **The tank sensor goes on the pack side.** If `T1` saturates, the extra current flows only there.

---

## 4. Operating points

Each bridge can narrow its pulses (`D1` pack side, `D2` bus side). Firmware looks both up in a table and moves power with the phase.

| 2.5 kW discharge | `D1` / `D2` | Phase | Pack-side RMS / peak | Loss (estimate) |
| :--- | :---: | ---: | ---: | ---: |
| 40.0 V pack, 91.2 V bus | 0.94 / 0.86 | 30° | 69 / 89 A | 137 W |
| 40.0 V, 100.8 V | 1.00 / 0.80 | 28° | 68 / 102 A | 135 W |
| 51.2 V, 96.0 V | 0.90 / 0.92 | 21° | 58 / 82 A | 109 W |
| 58.4 V, 91.2 V | 0.78 / 1.00 | 21° | 66 / 116 A | 131 W |
| 58.4 V, 100.8 V | 0.90 / 0.98 | 17° | 58 / 97 A | 110 W |

- **Charging** has almost the same currents and losses, with the phase reversed.
- **Soft switching:** all 12 points at 2.5 kW discharging, 9 of 12 charging. The three misses are at a 58.4 V pack, where taper charging should already have cut the power. At half load 6–8 of 12 are soft. A miss costs a few watts and more noise, not a failure.
- **Reversing** from full discharge to full charge took 10 cycles (0.13 ms) in simulation, with no trip.
- **Idle:** switching at no load wastes roughly 30 W from the pack. Firmware should stop the gates in the 95–97 V idle band and restart when needed.
- **Loss limits:** device capacitance, recovery and switching times are estimates. Stray inductance is not modelled.

**Cooling:** plan for 140 W continuous and 190 W for 10 s. A 0.2 °C/W heatsink with one 120 mm fan gives about a 28 °C rise.

---

## 5. Protection

| Trip | Level | Action |
| :--- | :--- | :--- |
| Tank current, either direction | **175 A peak** | Hardware, all gates off |
| Pack overvoltage | **66 V** | Hardware |
| Bus-side overvoltage | **108 V** | Hardware |
| Shorted switch | At each gate driver | Hardware, soft turn-off |
| E-Stop, or thermal disc on `T1` or `L_EXT` | 24 V chain opens | Hardware (`FLT3_AUX`) |
| Pack current > 85 A, bus current > 36 A | 100 ms | Firmware |
| Pack < 38 V, bus < 84 V | | Firmware |
| BMS link lost | 1 s, provisional | Firmware: ramp to zero, stop |
| Module and bus voltage differ > 3 V with `Q_ISOL` closed | | Firmware |

**Why 175 A:** the highest legitimate peak is 151 A (3 kW, 58.4 V pack, 84 V bus, inductance 15% low). The Boost board's trip circuit gives 175 A (170–180), so it can be reused unchanged.

**Pack overvoltage is new.** The draft had no such trip, but the BMS can open while the converter is charging at full power.

### Simulated faults (1 µs trip delay)

| Fault at 2.5 kW | Result |
| :--- | :--- |
| Output shorted | Tripped; tank peaked at **258 A** |
| Phase stuck at 90° | Tripped; 210 A |
| Bus lost while discharging | Tripped at 108 V, about 2.7 ms later |
| BMS opens while charging at 58.4 V | Tripped at 66 V |
| Pack-side switch shorted | Tripped; bus stayed at 95.5–96.1 V |
| Bus-side switch shorted | Tripped; the module's own output dipped to 43 V, pack unaffected |

- **Why 200 V switches:** turning off 258 A in ~100 ns through ~20 nH adds about 52 V (hand estimate). That is 110 V on the pack side, above a 100 V part's rating.
- **Gates off stops power both ways.** The transformer blocks DC. The pack-side capacitors still hold pack voltage.
- **Fuses clear what electronics cannot:** a short in the wiring, or both switches of one leg failed.

---

## 6. Start and shutdown

### Connecting the pack
`C_PACK` is 4.4 mF. Connecting it straight to the pack would spark and could trip the BMS. **The draft did not cover this.** Hold the pre-charge button (47 Ω) for 2 s, then close the battery switch. The 24 V supply that keeps the microgrid's controls alive is fed from ahead of this switch.

### Cold bus, first Battery Node (0 → 96 V)
1. Check: no faults, BMS allows discharge, both sides of `Q_ISOL` below 5 V, `C_OUT` within 1.5 V of the bus.
2. Energise the bus discharge relay open (`CONT_CMD3`), then close `Q_ISOL` and check its mirror contact.
3. **0 to ~10 V:** pack bridge only, pulse width rising from zero to about 10–14%. The bus bridge's body diodes rectify. About 30–40 A tank peak.
4. **10 to 96 V:** both bridges, from the table, holding about 12 A into the bus. Tank peak stays below 90 A.
5. Time: ~2.6 s for 330 mF, ~3.4 s with 430 mF (five Boosts connected).
6. Stop if the bus has not risen above 5 V after 300 ms: something is shorted.

### Joining a live bus
Charge `C_OUT` from the pack in the same way, match the bus within 1.5 V, then close `Q_ISOL`. No pre-charge contactor or resistor. This needs a second voltage sensor, on the bus side of `Q_ISOL`.

### Normal stop
Ramp power to zero, gates off, open `Q_ISOL` below 1 A, check the mirror contact, then return `C_OUT`'s charge to the pack. A 10 kΩ bleeder is the backup (~35 s time constant).

### E-Stop
Gates stop in hardware and `Q_ISOL` opens. The pack side stays at up to 58.4 V until the battery switch is opened.

---

## 7. Transformer saturation without a blocking capacitor

Small timing differences between switches push DC through the windings. The 1.0 mm gap is there to absorb it.

| Simulated at 51.2 V and 2.5 kW: every leg 40 ns wrong, all errors adding | Result |
| :--- | :--- |
| DC in the windings | 9 A pack side, 3 A bus side |
| Extra flux | 68 mT, on top of 58 mT |
| Total, against ~390 mT saturation when hot | **~126 mT** |

The gate driver's listed worst-case mismatch is 30 ns; 40 ns allows for the gate circuit. At commissioning, measure the DC in the tank lead with a DC clamp meter and trim it to near zero in firmware.

---

## 8. Control card fit: no card changes

| Function | Card signal | Pin |
| :--- | :--- | :--- |
| Pack bridge legs A, B | `PWM_A1/A2`, `PWM_B1/B2` | `J_PWM:13,14,15,16` |
| Bus bridge legs C, D | `PWM_C1/C2`, `PWM_D1/D2` | `J_PWM:3,4,5,6` |
| Hardware trip (**low = tripped**) | `FLT1_TRIP` | `J_PWM:17` |
| E-Stop + thermal discs | `FLT3_AUX` | `J_GPIO:2` |
| Gate enable, latch reset | `GATE_EN`, `FAULT_LATCH_RST` | `J_PWM:19`, `J_GPIO:11` |
| Tank, pack, bus current | `AIN_01–03` | `J_ANALOG:14,13,12` |
| Pack voltage, module 96 V | `AIN_04–05` | `J_ANALOG:11,10` |
| Heatsink, magnetics temperature | `AIN_06–07` | `J_ANALOG:9,8` |
| **Bus-side 96 V (new)** | `AIN_08` | `J_ANALOG:7` |
| `Q_ISOL` command, mirror | `CONT_CMD2`, `CONT_FB2` | `J_POWER_COMMS:11,13` |
| 96 V bus discharge relay, mirror (startup node only) | `CONT_CMD3`, `CONT_FB3` | `J_POWER_COMMS:3,14` |
| Spare without `Q_PRE` | `CONT_CMD1`, `CONT_FB1` | `J_POWER_COMMS:7,12` |
| BMS link | `BMS_TX`, `BMS_RX`, `BMS_DE` | `J_POWER_COMMS:9,10,8` |
| Fan | `FAN_PWM`, `FAN_TACH` | `J_POWER_COMMS:1,2` |

---

## 9. Signal board

The circuit is written as a checked [netlist script](./Signal_Board/signal_board_netlist.py); see its [README](./Signal_Board/README.md) for trips, scaling and connections. The schematic and PCB are not drawn.

- **Reused from the Boost:** gate drives, trip latch, tank trip, 96 V sensing, coil drivers.
- **New:** pack voltage sensing with a 66 V trip, and the isolated BMS link. The BMS ground is a separate circuit from the converter's pack −.

---

## 10. Before buying or building

1. Draw the signal board in EasyEDA from its netlist, then review it.
2. Read from the makers' datasheets: MOSFET output charge, recovery and switching delays; film capacitor current at 150 kHz.
3. Confirm 200 ns dead time with a double-pulse test. Too short shorts a leg; the estimate for this switch and gate circuit is ~100 ns to turn off.
4. Wind `T1`, measure its leakage, then trim `L_EXT`.
5. Confirm the DALY model, its link (UART or RS-485), its protocol and its short-circuit trip time.
6. Bring up from a current-limited supply at low voltage first.
7. Have a power-electronics engineer review isolation, fusing and trips.

---

## 11. Owner's decisions (accepted 2026-12-25)

| # | Question | Decision | Why |
| :---: | :--- | :--- | :--- |
| 1 | Fit a DC-blocking capacitor? | **No** | The gap copes with a worst case in simulation. Real protection would need two banks, one per winding, carrying ~70 A and ~34 A RMS |
| 2 | Keep the `Q_PRE` pre-charge contactor? | **No, match the voltage** | The converter can already do it. Saves a contactor and resistor, and matches the Generator |
| 3 | How does the pack connect? | **Hand switch with a pre-charge button** | Cheapest and simple. The automatic option is a second contactor, which also protects the BMS if it trips and reconnects by itself |
| 4 | Which switches? | **The Boost's SOT-227 parts** | Safe voltage margin, bolt to bars, same spares and gate circuit. Eight cost ~$440 at the Boost's November price. TO-247 parts would be cheaper but need a new layout and overshoot check |
