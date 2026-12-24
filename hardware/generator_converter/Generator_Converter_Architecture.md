# 5 kW Generator Converter: Full-Bridge LLC (110–275 VDC → 96 VDC Bus)

Status: Rev 0.2 draft (2026-12-24). Calculated and simulated only. Nothing has been built, and the generator's voltage has not been measured. Checked with [`gen_fbllc_verify.py`](./Simulations/gen_fbllc_verify.py) (operating range) and [`gen_fbllc_spice.py`](./Simulations/gen_fbllc_spice.py) (circuit and faults). Parts: [`Generator_Converter_BOM.md`](./Generator_Converter_BOM.md).

**Working assumption (2026-12-24):** the test coil gives 2.3 V AC at 300 rpm, so the voltages below hold. It gets measured during the build, and the turns ratio is updated then if needed.

This is for the 5 kW permanent-magnet axial-flux generator. It belongs to the [Version 2 generator module](../Generator_Module_Hardware_V2.md). Version 1, the `24 V` truck alternator, stays documented in [`Generator_Module_Hardware.md`](../Generator_Module_Hardware.md); see §9.

---

## 1. Why an LLC and not a buck

| | Interleaved buck | Phase-shifted full bridge | **Full-bridge LLC (selected)** |
| :--- | :--- | :--- | :--- |
| Handles 110–275 V in | Easily | Yes | Yes, because safe power falls with speed (§4) |
| Isolation | None | Yes | Yes |
| **One shorted main switch** | **Generator tied straight to the bus: ~300 A, 96 V → 108 V in ~13 ms** | Transformer blocks DC | Transformer and `C_r` block DC |
| Primary turn-off / rectifier stress | Hard switched | Ringing on the rectifier | Soft turn-on, rectifier clamped to the output |
| Shared with the Boost module | Little | Some | Cores, rectifiers, drivers, sensors, fault latch, control method |
| Cost and simplicity | **Best** | Middle | Middle |

The shorted switch decides it. This generator has permanent magnets, so its voltage cannot be turned off while the shaft turns. A contactor needs 10–25 ms to open, which is no faster than the bus reaches its trip level. A buck would need a second, independent disconnect to be acceptable.

The `~300 A` comes from the generator's calculated winding resistance and reactance, against a `330 mF` bus with nothing else absorbing the current.

---

## 2. Electrical specification

| Parameter | Value | Notes |
| :--- | :--- | :--- |
| Input, loaded | 114 V (1800 rpm) to 231 V (3600 rpm, 5 kW) | Three-phase bridge output, calculated |
| Input, no load | up to ~261 V, 274 V peak, with a cold generator at 3600 rpm | ~342 V peak at 4500 rpm |
| Gate inhibit on input overvoltage | 320 V | Hardware comparator |
| Output | 91.2–100.8 V normal | Gates off above 108 V |
| Rated input power | 5 kW at 3600 rpm, 3.5 kW at 2800, 1.8 kW at 1800 | The generator's limits, not the engine's |
| Output current | ~50 A at 5 kW | |
| Efficiency | ~95% estimated | ~250 W of loss at 5 kW, before the input bridge's ~45 W |
| Isolation | same `≥ 4 kVrms` barrier rules as the Boost | |

---

## 3. Power stage

```text
 GENERATOR (star point floating)                                            96 VDC BUS
  A,B,C -> [32 A gG fuses] -> [3-ph bridge 800 V/60 A] -> [lockable DC isolator]
      -> [32 A DC fuse] -> C_IN 1.36 mF + 200 uF film
      -> FULL BRIDGE Q1-Q4 -> C_r 0.75 uF -> L_r 14.3 uH total -> T1 12T
                                                                  || 4 kV barrier
      T1 6T+6T centre tap -> D1/D2 dual SiC -> C_OUT -> [I_96] -> [Q_ISOL] -> [100 A Class-T] -> LV_BUS+
                                                                   centre tap -> LV_BUS-
```

| Part | Baseline | Basis |
| :--- | :--- | :--- |
| `Q1–Q4` | 4× `IXFN150N65X2`, 650 V, 17 mΩ, SOT-227 | ~23 A RMS each at 5 kW, ~18 W each hot |
| `D1/D2` | 1× `GHXS100B065S-D3` (already in the Boost BOM) | Sees ~2× bus voltage; ~80 W total |
| `T1` core | 1× TDK `U93/76/30` N87 pair (Boost part) | 83 mT at 5 kW, 171 mT worst case |
| `T1` gap | ~1.5 mm shim across both faces, as in the Boost | `L_m` = 50 µH with 12 turns |
| `T1` windings | 12 T of ~7.5 mm²; 6 T + 6 T bifilar of ~10 mm² | 26 AWG bundles; ~14% window fill |
| `L_r` external | ~10 µH: 8 T on an `E55/28/21` N87 pair, ~2.8 mm total gap | Trim so leakage + external = 14.3 µH; ~180 mT at 51 A |
| `C_r` | 0.748 µF: 11× 68 nF polypropylene in parallel, on copper bars | 33 A RMS total, ~3 A each, ~230 V peak. **Do not use two of the Boost's 1.5 µF parts in series:** they are listed at 24 A RMS each |
| `C_IN` | 2× 680 µF 450 V + 2× 100 µF 450 V film, with a permanent 10 kΩ bleeder | Film carries ~22 A RMS, electrolytics ~2 A; ~59 J at 274 V; ~27 s to 48 V |
| `C_OUT` | 8× 820 µF 200 V + 100 µF film | Electrolytics up to ~15 A RMS total (~1.8 A each), film ~20 A RMS |
| Dead time | 300 ns | Soft turn-on held in simulation from 0.5 to 6 nF per switch |

`f_r` = 48.6 kHz, `L_m/L_r` = 3.5. The Boost uses 6; the lower ratio is what gives enough gain at low engine speed.

---

## 4. Simulated operating points (96 V bus unless noted)

| Speed and power | Input | Frequency | Tank RMS / peak | `C_r` peak | Most the tank can pass |
| :--- | ---: | ---: | ---: | ---: | ---: |
| 3600 rpm, 5.0 kW | 231 V | 58.5 kHz | 33 / 46 A | 165 V | > 80 kW |
| 3600 rpm, 2.0 kW | 238 V | 67.4 kHz | 17 / 26 A | 71 V | > 90 kW |
| 2800 rpm, 3.5 kW | 179 V | 43.5 kHz | 25 / 37 A | 176 V | 10.8 kW |
| 1800 rpm, 1.8 kW | 114 V | 31.4 kHz | 21 / 30 A | 211 V | 4.0 kW |
| 1800 rpm, 1.8 kW, 104 V bus | 114 V | 30.5 kHz | 22 / 30 A | 227 V | 3.9 kW |

- **Winding errors:** `L_r ±15%`, `L_m ∓15%`, `C_r ±5%` still deliver full power at all three speeds.
- **Circuit simulation:** soft turn-on at every point tried, ~200 V across each output diode, and 96–97% before transformer core, switching, gate-drive and auxiliary losses.
- **Light load:** below ~300 W at full speed the frequency runs past 100 kHz, so firmware switches to burst mode.
- **Two hazards to design for:**
  1. At 3600 rpm the tank could pass far more than the generator can give if the frequency drops toward 48 kHz. The frequency floor must therefore follow the measured input voltage, backed by the hardware tank-current trip (**70 A peak**).
  2. At 1800 rpm the working frequency sits only 1–3 kHz above the peak-gain point. The loop must stop lowering frequency when power stops rising. Do not load the generator below 1800 rpm.

---

## 5. Current request from the microgrid

The generator is a current source to the bus. It never regulates bus voltage.

```text
I_ref = min( Coordinator request,
             engine limit(rpm),      <- set for the engine fitted
             generator limit(rpm),   <- 5 / 3.5 / 1.8 kW at 3600 / 2800 / 1800 rpm
             thermal derating,
             bus taper: full at 100.8 V, zero at 102.5 V )
```

- **First engine-limit table (6.5 HP engine):** 2.0 kW at 3600 rpm, 1.5 kW at 2800, 0.8 kW at 1800, zero below. A bigger engine later changes only this table.
- **Ramp:** slow enough for the governor; start at ~200 W/s and tune. If rpm sags, cut current at once.
- **CAN:** use `CMD_NODE_CONTROL` bytes 3–4 as the maximum bus current. That field is not yet defined for the Generator. `TELEM_GENERATOR` works as it is.
- **Lost Coordinator (> 500 ms):** ramp to zero, cool down, stop. This matches the existing node rule.

---

## 6. Joining the live 96 V bus: no `Q_PRE` needed

The converter charges its own output capacitors from the generator, matches the bus within 1.5 V, then closes `Q_ISOL`. The input capacitors charge gently as the engine runs up. This settles the open pre-charge question for the Generator, and needs a second voltage sensor on the bus side of `Q_ISOL`.

---

## 7. Control card fit: no card changes

Pins are the host headers of control card Rev 2.1 ([pinout](../STM32_control_card/STM32_Control_Card_Pinout.md)), written `header:pin`. Header positions for the host board are in [`HOST_INTERFACE.md`](../STM32_control_card/host_interface/HOST_INTERFACE.md).

| Function | Card signal | Pin |
| :--- | :--- | :--- |
| Bridge leg A / leg B | `PWM_A1/A2`, `PWM_B1/B2` | `J_PWM:13,14,15,16` |
| Hardware trip (tank, input OV, output OV, drivers) | `FLT1_TRIP` | `J_PWM:17` |
| E-Stop + thermal snap discs | `FLT3_AUX` | `J_GPIO:2` |
| Gate enable / latch reset | `GATE_EN` / `FAULT_LATCH_RST` | `J_PWM:19`, `J_GPIO:11` |
| Speed sensors 1 and 2 (6 pulses/turn) | `ENG_RPM_CAP`, `ENG_CAP2` | `J_GPIO:9,6` |
| Ignition permit | `ENG_IGN_EN` | `J_GPIO:3` |
| Throttle (optional) | `ENG_PWM1` | `J_GPIO:5` |
| Input V, module 96 V, bus-side 96 V | `AIN_01–03` | `J_ANALOG:14,13,12` |
| Bus current, input current, tank current | `AIN_04–06` | `J_ANALOG:11,10,9` |
| Heatsink, transformer | `AIN_07–08` | `J_ANALOG:8,7` |
| Three generator coil sensors (PT1000) | `AIN_09–11` | `J_ANALOG:20,19,18` |
| Generator blower command / proof | `CONT_CMD1` / `CONT_FB1` | `J_POWER_COMMS:7,12` |
| `Q_ISOL` command / mirror | `CONT_CMD2` / `CONT_FB2` | `J_POWER_COMMS:11,13` |
| Fuel valve command / feedback | `CONT_CMD3` / `CONT_FB3` | `J_POWER_COMMS:3,14` |
| Heatsink fan | `FAN_PWM`, `FAN_TACH` | `J_POWER_COMMS:1,2` |

This uses 4 of 12 PWM outputs and 11 of 16 analog inputs. The [signal board](./Signal_Board/README.md) holds the drivers, isolated sensing, trips and coil drivers. Every PWM, enable and command line has its 10 kΩ pull-down there, and each coil sensor has its own isolated channel.

---

## 8. Protection

- **Gates off stops power** in both directions, but **does not make the input dead**: it stays up to ~275 V until the shaft stops and `C_IN` bleeds down.
- **The engine shutdown stays hard-wired.** The separate speed relay (4000 rpm), both stop buttons and the coil and duct temperature trips must stop the engine with no help from this card. Add the system's `AUX_COIL_24V` to that loop.
- **Generator side floats.** One earth fault there trips nothing by itself, so an insulation monitor or equivalent is needed. An electrician should choose it.
- **Losing the bus** (`Q_ISOL` or fuse opens): in simulation the output levelled off at 104–105 V, so the **108 V trip does not fire**. Firmware must stop the gates when bus current falls to near zero while current is commanded, or when module and bus voltages differ by more than 3 V.
- **A shorted main switch also shorts `C_IN`** through its partner. The generator's fuses do not limit that discharge. The [signal board](./Signal_Board/README.md) detects this at the gate drivers. Enclose the bridge.

### Simulated faults at 5 kW (70 A and 108 V trips, 1 µs total delay)

| Fault | Result |
| :--- | :--- |
| One main switch shorted | Bus stayed at 95–96 V. This is the case that ruled out a buck |
| Output shorted | Tripped; tank peaked at 77 A |
| Frequency stuck low at 3600 rpm | Tripped; tank peaked at 76 A |
| Bus lost, 3600 rpm | No trip; output levelled off at ~104 V |
| Bus lost, 1800 rpm at 1.8 kW | No trip; output levelled off at ~105 V |

These use simplified device models with a stiff input. They do not show the current from `C_IN` into a shorted leg.

---

## 9. Version 1 and Version 2

The Version 1 documents are unchanged. Version 2 has its own:

- [`Generator_Module_Hardware_V2.md`](../Generator_Module_Hardware_V2.md)
- [`Generator_Module_IO_Requirements_V2.md`](../STM32_control_card/Generator_Module_IO_Requirements_V2.md)
- [`Generator_Node_V2.md`](../../architecture/nodes/Generator_Node_V2.md)

These shared documents still describe Version 1, and need a decision if Version 2 is adopted:

| Document | Says now | Version 2 |
| :--- | :--- | :--- |
| `STM32_Control_Card_Pinout.md` §4 | 11 generator PWM outputs, 13 analog | 4 and 11 |
| `CAN_Messages_Definitions.md` | Current field undefined for the Generator; `0x06` cranks the engine | Maximum bus current; start permit |
| `Project_Punchlist.md` pre-charge item | Open for the Generator | Not needed (§6) |
| `System_Safety_and_Protection_Architecture.md` §2 | `Q_PRE` + `Q_ISOL`, 80 A cranking | `Q_ISOL` only, no cranking |
| `System_Architecture.md` §4.2 | 24 V alternator joined to `LV_BUS-` | Isolated, floating generator side |

---

## 10. Before buying or building

1. During the build, spin the test coil before winding the transformer. If it is more than ~10% from 2.3 V AC at 300 rpm, update the turns ratio.
2. Read these from the makers' datasheets: MOSFET output charge, recovery and thermal resistance; `C_r` and film-capacitor current at 30–120 kHz; diode loss.
3. Repeat the circuit simulation with the makers' device models.
4. Bring up from a current-limited bench supply at 30 V, then 110 V, before connecting the generator.
5. Have a power-electronics engineer review isolation, fusing and the trip circuits. Input voltage here can kill.
