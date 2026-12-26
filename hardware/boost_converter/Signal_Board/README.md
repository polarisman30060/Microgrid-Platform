# Boost Converter Signal Board

Status: Rev 0.1 prototype (2026-12-25). The circuit, schematic and PCB layout are done, and EasyEDA's checks show 0 errors and 0 open connections. Do not order it yet: no engineer has reviewed it ([review list](./Engineer_Review.md)), and nothing is built or bench tested. Belongs to the [10 kW Boost module](../Boost_Converter_Architecture.md).

The control card plugs into this board. It carries gate drives, isolated measurements, trips and coil drivers. No power current flows through it.

**The circuit itself is [`signal_board_netlist.py`](./signal_board_netlist.py):** every part, value and connection, plus the checks. [`signal_board_netlist.json`](./signal_board_netlist.json) is made from it (`--write`) for drawing the schematic. Change the Python file first, then rerun it. Parts to order: [`Boost_Signal_Board_BOM.csv`](./Boost_Signal_Board_BOM.csv) (479 parts).

**Schematic:** open [`Boost_Signal_Board.eprj3`](../Schematic/Boost_Signal_Board/Boost_Signal_Board.eprj3) in EasyEDA Pro (16 pages). The schematic and the PCB were each compared with the netlist pin by pin.

It replaces the November written spec and reuses the [generator signal board's](../../generator_converter/Signal_Board/README.md) circuits.

## What changed from the November spec

| Item | Before | Now | Why |
| :--- | :--- | :--- | :--- |
| Tank current trip | 130 A peak | **175 A peak** | The rated 15 kW surge reaches 144–150 A ([simulation](../Simulations/tank_time_domain.py)), so the old trip would have stopped it |
| 96 V current trip | 175 A | **208 A** | Surge input is about 171 A; the old trip was inside the sensor's error |
| Gate driver | 4 × `UCC21520` dual | 8 × `UCC21750` | Detects a shorted switch. The tank trip cannot see that fault |
| Gate supply | 15 V brick split to +12.3/−2.7 V | +15/−5 V brick | The `UCC21750` needs it |
| Voltage sensing | 3 × `AMC1311` + 5 V bricks | 4 × `AMC3311` | The bricks were rated below the 4 kV barrier; these need none |
| 96 V sensing | Module side only | Module **and bus side** | `Q_ISOL` may only close on a cold bus; now checked by wire, not only by CAN |
| Joining the fault signals | `TLV3502` outputs tied together | Through `BAT54A` diodes | Push-pull outputs must not be tied together |
| `FLT1_TRIP` | High = tripped | **Low = tripped** | A dead or unplugged board reads as a trip |
| Coil driver | `NVD5117PL` | `NTD5C688NL` | The old part is P-channel and cannot work here |
| Tank current reading | Rectified and filtered | Raw waveform | Simpler; sample it from the HRTIM |
| Dead time | Set by the `UCC21520` | Firmware only | See below |

## Isolated circuits

There are 11. The script checks that only the isolators join them.

| Circuit | Reference | Isolator |
| :--- | :--- | :--- |
| Control | `GND_CTRL` | — |
| Eight gate drives | Each switch's Kelvin source | `UCC21750` + `MGJ2D241505SC` |
| 96 V voltages, module and bus side | `LV_BUS-` | 2 × `AMC3311` |
| ±200 V rails | `HV_MID` and `HV-` | 2 × `AMC3311` |

`HV_MID` and `HV-` are joined through the divider but sit 200 V apart. Give each its own copper area on the PCB.

## Trips

| Trip | Level | Path |
| :--- | :--- | :--- |
| Tank current, each phase, either direction | 175 A peak (170–180) | Comparator |
| Either 200 V rail too high | 218 V (214–223) | Comparator |
| 96 V input current | 208 A (194–223) | Comparator; the sensor makes it slower |
| Shorted switch | ~640 A cold, ~360 A hot | Driver turns its own switch off softly, then sets the latch |
| Gate supply lost, or voltage amplifier failed | — | Straight to the latch |
| E-Stop or a thermal disc (`T1`, `T2`, `L_r1`, `L_r2`) | 24 V chain opens | AND gate and `FLT3_AUX`; no latch |

- **Speed:** signal to gate-off command is about 0.2 µs typical, 1.1 µs worst case.
- **Power-up:** the latch starts tripped. Firmware must clear it.
- **Clearing a trip:** set `GATE_EN` low, wait at least 2 ms, pulse `FAULT_LATCH_RST`, check `FLT1_TRIP` is high, then raise `GATE_EN` with the PWM outputs low.

## Scaling for firmware

| Input | Signal | Scale at the ADC |
| :--- | :--- | :--- |
| `AIN_01`, `AIN_10` | 96 V, module side and bus side | 119.6 V = 3.00 V |
| `AIN_02`, `AIN_03` | +200 V and −200 V rails, both positive | 249.2 V = 3.00 V |
| `AIN_04` | 96 V current, `HO 150-S` | 1.50 V = zero, 3.2 mV/A |
| `AIN_05` | 400 V current, `HO 50-S` | 1.50 V = zero, 9.6 mV/A |
| `AIN_06`, `AIN_07` | Tank current, phase 1 and 2 | 1.65 V = zero, 8.33 mV/A, ±198 A |
| `AIN_08`, `AIN_09` | Heatsink, magnetics | 10 kΩ NTC with 10 kΩ to 3.3 V |

- **Dead time must come from the HRTIM: 300 ns.** The board stops both switches of a leg being on together, but adds no dead time.
- **Frequency ceiling: 110 kHz.** Above it the gate supplies are overloaded.
- Zero the current sensors at start, before current flows.
- `FAN_PWM` is inverted: no signal gives full fan speed. Fan 2's speed signal is on `ENG_RPM_CAP`.

## Outputs and contacts

- **Coils,** all fed from `AUX_COIL_24V`: `CONT_CMD1` local input-bank discharge relay, `CONT_CMD2` `Q_ISOL`, `CONT_CMD3` ±200 V discharge relays. When and why: [Architecture §8.1](../Boost_Converter_Architecture.md).
- **Contact feedback:** 10 mA at 24 V, plus a capacitor pulse. The `EV200` mirror contact is listed with a 100 mA minimum, so also compare `AIN_01` with `AIN_10`.
- **Tank current transformer:** `B64290L0048X087` ring, 200 turns of 32 AWG, one pass of the tank lead.

## Open items

1. **Discharge resistor fire risk.** If `Q_ISOL` welds shut and its 24 V is lost, the local 10 Ω resistor stays across the 96 V bus at about 920 W. Firmware cannot stop it. Fit a thermal cut-off or fuse in series with the resistor.
2. Set the shorted-switch trip with a double-pulse test. On-resistance when hot is estimated here.
3. One distributor lists `MGJ2D241505SC` as "not recommended for new designs", another as in production. Check with Murata before ordering. The generator board uses the same part.
4. Fans: `AFB1224VH` has two wires only (Delta's drawing), so it gives no speed control or speed signal. Choose a 4-wire 24 V fan.
5. The heatsink and magnetics sensors must be insulated from the 96 V and 200 V parts they touch.
6. Have a power-electronics engineer review the trips and the isolation spacing before ordering boards: [review list](./Engineer_Review.md).
