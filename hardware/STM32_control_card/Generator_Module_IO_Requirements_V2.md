# Generator Module Control-Card I/O Requirements — Version 2

Status: V2 draft (2026-12-24) for the [Version 2 generator module](../Generator_Module_Hardware_V2.md). Version 1 ([`Generator_Module_IO_Requirements.md`](./Generator_Module_IO_Requirements.md)) is kept unchanged. Pins are the host headers of control card Rev 2.1 ([pinout](./STM32_Control_Card_Pinout.md)), written `header:pin`. No card changes are needed.

This table is the source for V2 signals. The Generator column in the pinout's §4 still describes Version 1.

## Signals

| Function | Direction | Card signal | Pin | Notes |
| :--- | :--- | :--- | :--- | :--- |
| LLC bridge leg A | Out | `PWM_A1`, `PWM_A2` | `J_PWM:13,14` | 10 kΩ pull-downs on the host |
| LLC bridge leg B | Out | `PWM_B1`, `PWM_B2` | `J_PWM:15,16` | 10 kΩ pull-downs on the host |
| Hardware trip | In | `FLT1_TRIP` | `J_PWM:17` | **Low = tripped** (the Boost uses high). Tank current ~70 A peak, input ~320 V, output ~108 V, driver and sensor faults |
| E-Stop and thermal discs | In | `FLT3_AUX` | `J_GPIO:2` | Loss of `AUX_COIL_24V`, transformer and inductor discs |
| Gate enable | Out | `GATE_EN` | `J_PWM:19` | Off by default |
| Fault latch reset | Out | `FAULT_LATCH_RST` | `J_GPIO:11` | As on the Boost |
| Speed sensors 1 and 2 | In | `ENG_RPM_CAP`, `ENG_CAP2` | `J_GPIO:9,6` | 6 pulses per turn; level-shift from 24 V. `TIM3` is 16-bit: firmware must count timer overflows at low speed |
| Ignition permit | Out | `ENG_IGN_EN` | `J_GPIO:3` | Off = engine stopped. Drives an off-board relay |
| Throttle, optional | Out | `ENG_PWM1` | `J_GPIO:5` | |
| Starter | Out | `ENG_STRT_EN` | `J_GPIO:12` | Not used: the engine has a pull cord. Leave unconnected |
| Input voltage | In | `AIN_01` | `J_ANALOG:14` | Isolated |
| Module-side 96 V | In | `AIN_02` | `J_ANALOG:13` | Isolated |
| Bus-side 96 V | In | `AIN_03` | `J_ANALOG:12` | Isolated; used to match the bus |
| Bus current | In | `AIN_04` | `J_ANALOG:11` | Hall sensor |
| Input current | In | `AIN_05` | `J_ANALOG:10` | Hall sensor |
| Tank current | In | `AIN_06` | `J_ANALOG:9` | Current transformer |
| Heatsink, transformer temperature | In | `AIN_07`, `AIN_08` | `J_ANALOG:8,7` | |
| Generator coil temperature, 3 phases | In | `AIN_09–11` | `J_ANALOG:20,19,18` | PT1000 against live windings: isolated front end |
| Generator blower command, proof | Out, In | `CONT_CMD1`, `CONT_FB1` | `J_POWER_COMMS:7,12` | |
| `Q_ISOL` command, mirror | Out, In | `CONT_CMD2`, `CONT_FB2` | `J_POWER_COMMS:11,13` | |
| Fuel valve command, feedback | Out, In | `CONT_CMD3`, `CONT_FB3` | `J_POWER_COMMS:3,14` | Fed from `AUX_COIL_24V` |
| Heatsink fan, tachometer | Out, In | `FAN_PWM`, `FAN_TACH` | `J_POWER_COMMS:1,2` | |

**Totals:** 4 of 12 HRTIM outputs, 11 of 16 analog inputs, 2 hardware trips, 3 commands with 3 feedbacks.

Circuits and scaling: [generator signal board](../generator_converter/Signal_Board/README.md).

## Boundaries

- No generator, coil-sensor or `96 V` conductor connects directly to the card.
- Bridge outputs, `GATE_EN`, `ENG_IGN_EN` and `CONT_CMD1–3` must be off on reset, power loss or card removal.
- The hard-wired engine shutdown must not depend on any signal here.

## Open items

- Fuel level and oil sensing for the chosen engine. `AIN_12–16` are free.
