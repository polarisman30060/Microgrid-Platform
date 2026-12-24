# Generator Module Control-Card I/O Requirements — Version 2

Status: V2 draft (2026-12-24) for the [Version 2 generator module](../Generator_Module_Hardware_V2.md). Version 1 ([`Generator_Module_IO_Requirements.md`](./Generator_Module_IO_Requirements.md)) is kept unchanged. Pin names follow the draft [pinout](./STM32_Control_Card_Pinout.md). No card changes are needed.

This table is the source for V2 signals. The Generator column in the pinout's §4 still describes Version 1.

## Signals

| Function | Direction | Card signal | Pin | Notes |
| :--- | :--- | :--- | :--- | :--- |
| LLC bridge leg A | Out | `PWM_A1`, `PWM_A2` | `J2:1,2` | 10 kΩ pull-downs on the host |
| LLC bridge leg B | Out | `PWM_B1`, `PWM_B2` | `J2:5,6` | 10 kΩ pull-downs on the host |
| Hardware trip | In | `FLT1_TRIP` | `J2:19` | Tank current > 70 A peak, input > 320 V, output > 108 V, driver faults |
| E-Stop and thermal discs | In | `FLT3_AUX` | `J2:20` | Loss of `AUX_COIL_24V`, transformer and inductor discs |
| Gate enable | Out | `GATE_EN` | `J2:25` | Off by default |
| Fault latch reset | Out | `GPIO_PF4` | `J2:32` | As on the Boost |
| Speed sensors 1 and 2 | In | `ENG_RPM_CAP`, `ENG_CAP2` | `J2:28,29` | 6 pulses per turn; level-shift from 24 V |
| Ignition permit | Out | `ENG_IGN_EN` | `J2:30` | Off = engine stopped |
| Throttle, optional | Out | `ENG_PWM1` | `J2:26` | |
| Starter | Out | `ENG_STRT_EN` | `J2:31` | Not used: the engine has a pull cord. Leave unconnected |
| Input voltage | In | `AIN_01` | `J1:9` | Isolated |
| Module-side 96 V | In | `AIN_02` | `J1:10` | Isolated |
| Bus-side 96 V | In | `AIN_03` | `J1:11` | Isolated; used to match the bus |
| Bus current | In | `AIN_04` | `J1:12` | Hall sensor |
| Input current | In | `AIN_05` | `J1:13` | Hall sensor |
| Tank current | In | `AIN_06` | `J1:14` | Current transformer |
| Heatsink, transformer temperature | In | `AIN_07`, `AIN_08` | `J1:15,16` | |
| Generator coil temperature, 3 phases | In | `AIN_09–11` | `J1:17–19` | PT1000 against live windings: isolated front end |
| Generator blower command, proof | Out, In | `CONT_CMD1`, `CONT_FB1` | `J1:32,35` | |
| `Q_ISOL` command, mirror | Out, In | `CONT_CMD2`, `CONT_FB2` | `J1:33,36` | |
| Fuel valve command, feedback | Out, In | `CONT_CMD3`, `CONT_FB3` | `J1:34,37` | Fed from `AUX_COIL_24V` |
| Heatsink fan, tachometer | Out, In | `FAN_PWM`, `FAN_TACH` | `J1:30,31` | |

**Totals:** 4 of 12 HRTIM outputs, 11 of 16 analog inputs, 2 hardware trips, 3 commands with 3 feedbacks.

## Boundaries

- No generator, coil-sensor or `96 V` conductor connects directly to the card.
- Bridge outputs, `GATE_EN`, `ENG_IGN_EN` and `CONT_CMD1–3` must be off on reset, power loss or card removal.
- The hard-wired engine shutdown must not depend on any signal here.

## Open items

- The coil sensors' isolated front end.
- Fuel level and oil sensing for the chosen engine. `AIN_12–16` are free.
