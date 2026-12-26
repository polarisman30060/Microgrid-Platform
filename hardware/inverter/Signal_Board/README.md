# Inverter Signal Board

Status: Rev 0.1 (2026-12-25). The circuit, schematic and PCB layout are done, and EasyEDA's checks show 0 errors and 0 open connections. **Do not order it yet:** no engineer has reviewed it ([review list](./Engineer_Review.md)), and nothing is built or bench tested.

The control card plugs into this board. It carries gate drives, isolated measurements, trips, coil drivers and the sync link. No power current flows through it.

**The circuit is [`signal_board_netlist.py`](./signal_board_netlist.py):** every part, value and connection, plus the checks. Change it first, then rerun it with `--write` to refresh [`signal_board_netlist.json`](./signal_board_netlist.json) and the [parts list](./Inverter_Signal_Board_BOM.csv).

**One board, two variants:** Variant A (120 V) uses 472 parts. Variant B adds 123 for the second leg. The script checks both.

**Schematic and PCB:** open [`Inverter_Signal_Board.eprj3`](../Schematic/Inverter_Signal_Board/Inverter_Signal_Board.eprj3) in EasyEDA Pro (18 pages). The schematic and the PCB were each compared with the netlist pin by pin.

## What is reused

| Circuit | From | Change |
| :--- | :--- | :--- |
| Card sockets, power, latch, driver one-shot, gate enable | Generator board | None |
| Gate drives, now six | Generator board | Faster shorted-switch detection, set for the SiC switch |
| Coil drivers, contact feedback, E-Stop input, fan | Generator board | **A latched trip or E-Stop now drops all three contactors in hardware** |
| Joining trips through `BAT54A` diodes; low = tripped | Generator board | None |
| Voltage sensing | New: `AMC3330` | Handles AC and the negative rail with one shared reference |
| Leakage, sync | New | |

## Isolated circuits

There are 9: control, `HV_MID` (all high-voltage sensing), the sync pair, and one for each of the six switches.

## Trips

| Trip | Level | Acts through |
| :--- | :--- | :--- |
| Inductor current, either direction | 85 A peak (79–92) | Comparator |
| Balancer current | 8.5 A peak (7.9–9.2) | Comparator |
| Either 200 V rail too high | 218 V (213–223) | Comparator |
| Output voltage too high | 190 V peak (186–195) | Comparator, 100 µs filter |
| **Leakage, 60 Hz** | **32 mA RMS (30–33)** | Comparator |
| Leakage, DC | 120 mA, plus up to 24 mA of sensor error | Comparator |
| Shorted switch | ~206 A cold, ~163 A hot | Driver, then latch |
| Gate supply lost, or a voltage sensor failed | — | Latch |
| E-Stop, thermal disc, external trip | 24 V chain opens | Gates and contactors off; no latch |

- **30 mA DC leakage is a firmware trip only.** The sensor's zero can be off by 24 mA, so firmware must zero it at start. Hardware covers 30 mA for 60 Hz and 120 mA for DC.
- **Overcurrent speed:** about 4 µs, 5 µs at worst, mostly the current sensor. At the highest trip level and slowest speed, with firmware frozen, the simulated short peaked at 100 A. The switch is rated for 323 A pulses.
- **Clearing a trip:** `GATE_EN` low, wait 2 ms, pulse `FAULT_LATCH_RST`, check `FLT1_TRIP` is high. Contactors work only after this.

## Scaling for firmware

| Input | Signal | Scale at the ADC |
| :--- | :--- | :--- |
| `AIN_01`–`AIN_04` | Rails: + module, − module, + bus, − bus. All read positive | 248.7 V = 3.00 V |
| `AIN_05`, `06`, `09`, `10` | L1 inverter side, L1 line side, L2 inverter side, L2 line side | 1.65 V = zero, 6.03 mV/V |
| `AIN_07`, `08`, `11`, `12` | L1 inductor, L1 output, L2 inductor, L2 output | 1.50 V = zero, 9.6 mV/A |
| `AIN_13` | Leakage | 1.65 V = zero, 10.2 mV/mA |
| `AIN_14` | Balancer, 10 turns through the sensor | 1.50 V = zero, 96 mV/A |
| `AIN_15`, `AIN_16` | Heatsink, inductor | 10 kΩ NTC with 10 kΩ to 3.3 V |

- Zero every current and AC voltage channel at start. An AC voltage zero error becomes DC on the house wiring.
- **Dead time comes from firmware: 150 ns.** The board only stops both switches of a leg being on together.
- `ENG_PWM1` high runs the leakage sensor's self-test. It should trip the latch, so run it before closing contactors and clear the latch after.
- `SYNC_OUT` is **low = pulse**, and so is `SYNC_IN`. Keep `SYNC_OUT` high when idle.
- `FAN_PWM` is inverted: no signal gives full fan speed.

## Fitting notes

- **Leakage sensor:** `CTSR 0.3-P` sits on a small carrier board. L1, L2 and N all pass through it. Unplugged, it reads as a trip.
- **Paralleled modules:** fit one shared leakage sensor outside. Its contact goes to `J_EXT` on every module, and a plug linking Uout to Uref goes on `J_LEAK`.
- **`J_EXT`:** fit a link if unused.
- **`J_TERM`:** fit the link only on the two modules at the ends of the sync cable.
- **Coils:** each output is sized for up to 3.8 A of pull-in current.

## Open items

1. An engineer must review the trips, isolation spacing and contactor logic before a PCB is ordered: [review list](./Engineer_Review.md).
2. Double-pulse test: gate resistors, dead time and shorted-switch level. The worst hot switch could trip at 91 A, by estimate.
3. A broken `HV_MID` sense wire is not detected in hardware. Firmware should compare the rails with the bus.
4. Confirm the gate supply `MGJ2D241505SC` tolerates this stage's fast edges, and check its production status with Murata.
5. The parts list now includes the 43 parts chosen while drawing the board. They still need [approval](./Engineer_Review.md#5-parts-to-confirm), and the 30.9 kΩ resistors have no LCSC number. Prices and stock are unchecked throughout.
