# Utility-Tie Charger Signal Board

Status: Rev 0.1 prototype (2026-12-25). The circuit, schematic and PCB layout are done, and EasyEDA's checks show 0 errors and 0 open connections. **Do not order it yet:** no engineer has reviewed it ([review list](./Engineer_Review.md)), and nothing is built or bench tested. Belongs to the [utility-tie charger](../Utility_Tie_Architecture.md).

The control card plugs into this board. It carries gate drives, isolated measurements, trips and coil drivers. No power current flows through it.

**The circuit itself is [`signal_board_netlist.py`](./signal_board_netlist.py):** every part, value and connection, plus the checks. With `--write` it makes [`signal_board_netlist.json`](./signal_board_netlist.json) for drawing the schematic in EasyEDA, and the parts list [`Utility_Tie_Signal_Board_BOM.csv`](./Utility_Tie_Signal_Board_BOM.csv) (440 parts). Change the Python file first, then rerun it.

**Schematic and PCB:** open [`Utility_Tie_Signal_Board.eprj3`](../Schematic/Utility_Tie_Signal_Board/Utility_Tie_Signal_Board.eprj3) in EasyEDA Pro (14 pages). The schematic and the PCB were each compared with the netlist pin by pin.

Gate drives, trip logic, voltage sensing, coil drivers and contact inputs come from the [generator](../../generator_converter/Signal_Board/README.md) and Boost signal boards. Their notes on parts to get right, and on clearing a trip, apply here too.

## What is new here

| Item | Here | Why |
| :--- | :--- | :--- |
| Line voltage | `AMC3330` | Reads both polarities; the `AMC3311` cannot |
| Boost coil current filter | 100 pF (0.6 µs) | The usual 10 nF gives 60 µs, too slow for a 65 kHz loop and the coil trip |
| Boost switches | One driver each, no cross-lock | They have no partner switch |
| Fans | Own 24 V input and fuse, four speed signals | Two heatsinks with two fans each |

## Isolated circuits

There are 10. The script checks that only the isolators join them.

| Circuit | Reference | Isolator |
| :--- | :--- | :--- |
| Control | `GND_CTRL` | — |
| Six gate drives | Each switch's Kelvin source | `UCC21750` + `MGJ2D241505SC` |
| Line voltage | `ACN` (L2 or N) | `AMC3330` |
| Link voltage | `LINKN` | `AMC3311` |
| 96 V voltages, module and bus side | `LV_BUS-` | 2 × `AMC3311` |

The line, link and gate circuits are all live to the utility. Keep them clear of the 96 V circuit as well as control.

## Trips

| Trip | Level |
| :--- | :--- |
| Boost coil current, each | 56 A peak (50–62) |
| Tank current, each, either direction | 69 A peak (67–71) |
| Link overvoltage | 429 V (419–438) |
| 96 V output overvoltage | 108 V (106–111) |
| Shorted switch, all six | ~268 A cold, ~123 A hot (estimated) |
| Gate supply lost, or voltage amplifier failed | Straight to the latch |
| E-Stop or a thermal disc | 24 V chain opens; AND gate and `FLT3_AUX`, no latch |

- **Speed:** 0.2 µs typical and 1.1 µs worst case from signal to gate-off. Coil trips add about 4 µs for the sensor and filter; the [simulation](../Simulations/ut_pfc_sim.py) uses 5.5 µs in all.
- `FLT1_TRIP` is **low = tripped**. The latch starts tripped, and firmware must clear it.

## Scaling for firmware

| Input | Signal | Scale at the ADC |
| :--- | :--- | :--- |
| `AIN_01` | Line voltage | 1.65 V = zero, 2.72 mV/V, ±441 V. Steady ~0.15 V = failed amplifier |
| `AIN_03`, `AIN_04` | Boost coil currents, `HO 50-S` | 1.50 V = zero, 9.6 mV/A |
| `AIN_05` | Link voltage | 496 V = 3.00 V |
| `AIN_06`, `AIN_11` | 96 V, module and bus side | 119.6 V = 3.00 V |
| `AIN_07` | 96 V current, `HO 150-S` | 1.50 V = zero, 3.2 mV/A |
| `AIN_08`, `AIN_12` | Tank currents 1 and 2 | 1.65 V = zero, 16.7 mV/A, ±99 A |
| `AIN_09`, `AIN_13`, `AIN_10` | Heatsinks 1 and 2, magnetics | 10 kΩ NTC with 10 kΩ to 3.3 V |

- **Dead time comes from the HRTIM: 300 ns.** **Frequency ceiling: 110 kHz,** apart from the short soft start.
- Zero the current sensors before current flows.
- Stop if the link reads below the line's crest while `K_AC` is closed, or if the two 96 V readings differ by more than 3 V while `Q_ISOL` is closed.
- `FAN_PWM` is inverted: no signal gives full speed. Fan speeds are on `FAN_TACH`, `ENG_RPM_CAP`, `ENG_CAP2` and `ENG_PWM1` (as a capture input).

## Coils and contacts

`CONT_CMD1` drives `K_PRE`, `CONT_CMD2` `Q_ISOL`, `CONT_CMD3` `K_AC`. Feedback inputs use the same numbers. All coils run from `AUX_COIL_24V`. **Nothing in hardware stops `K_AC` closing onto an empty link;** firmware must check the link voltage first.

## With one second stage fitted

Build the whole board. Leave `J_G5`, `J_G6` and `J_CT2` unconnected, keep `PWM_D1/D2` off, and wire only the thermal discs that are fitted.

## Open items

1. Have a power-electronics engineer review the trips, the isolation spacing and the loose link-sense wire: [review list](./Engineer_Review.md).
2. Fuse the line and link sense wires at their taps. **The line sense wires stay live until the breaker is off.**
3. Set the shorted-switch trip with a double-pulse test. Confirm the current sensor's zero error; 25 mV is assumed.
4. The 6.19 kΩ 0.1% resistor, `RT0805BRD076K19L`, is not in EasyEDA's library and has no LCSC number. EasyEDA lists `C2999368` for `AMC3330DWER`, `C870372` for 110 kΩ, `C870727` for 41.2 kΩ and `C865380` for 2.74 kΩ. The parts list does not show these four yet. Prices and stock are unchecked.

## Datasheets used

[AMC3330](https://www.ti.com/lit/ds/symlink/amc3330.pdf), for its pins and ±1 V range. The rest are listed with the [generator board](../../generator_converter/Signal_Board/README.md#datasheets-used).
