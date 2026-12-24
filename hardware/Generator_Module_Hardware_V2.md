# Generator Module Hardware — Version 2

Status: V2 draft (2026-12-24). Design and simulation only; nothing is built or measured.

Version 1 ([`Generator_Module_Hardware.md`](./Generator_Module_Hardware.md), 24 V truck alternator) was replaced on 2026-12-24 and is kept for reference only. **Do not mix the two.** Converter detail lives in [`Generator_Converter_Architecture.md`](./generator_converter/Generator_Converter_Architecture.md).

## What changed from Version 1

| | Version 1 | Version 2 |
| :--- | :--- | :--- |
| Generator | 24 V, 200 A truck alternator | 5 kW permanent-magnet axial-flux, three-phase |
| Field winding | Yes, PWM controlled | None. Voltage follows speed and cannot be switched off |
| Rectifier | Active three-phase bridge | Plain three-phase diode bridge |
| Converter | Non-isolated bidirectional buck-boost | Isolated full-bridge LLC, generator to bus only |
| Generator-side voltage | 24 V | 114–231 VDC loaded, **up to ~275 VDC unloaded** |
| Generator-side reference | Negative joined to `LV_BUS-` | Floating; needs earth-fault detection |
| Engine cranking from the bus | Yes | No. Pull cord (decided 2026-12-24) |
| Pre-charge contactor | `Q_PRE` + `Q_ISOL` | `Q_ISOL` only; the converter matches the bus |

## Module scope

- **Engine:** 6.5 HP (212 cc) petrol at first, limited to about 2 kW. About 13 HP is needed for 5 kW continuous.
- **Generator:** ~231 VDC at 3600 rpm and 5 kW after the rectifier; 480 Hz at 3600 rpm.
- **Converter:** 5 kW rated, following a current request from the Coordinator.
- **Control:** the common control card, with no card changes. Signals: [`Generator_Module_IO_Requirements_V2.md`](./STM32_control_card/Generator_Module_IO_Requirements_V2.md).
- **Signal board** (gate drives, sensing, trips, coil drivers): [`Signal_Board`](./generator_converter/Signal_Board/README.md).
- **Node behaviour and CAN:** [`Generator_Node_V2.md`](../architecture/nodes/Generator_Node_V2.md).

## Power path

Generator → 32 A gG fuse per phase → diode bridge → lockable DC isolator → DC fuse → LLC → `Q_ISOL` → 100 A Class-T fuse → `96 VDC` bus.

## Safety boundaries

- The generator side is lethal whenever the shaft turns, whatever the converter is doing.
- Engine shutdown is hard-wired: overspeed relay (4000 rpm), two stop buttons, and coil and duct temperature trips. It must work with the control card dead or removed.
- `AUX_COIL_24V` must be in that loop, so a system E-Stop also stops the engine.
- The fuel valve is normally closed with a **24 V** coil. The current generator parts list shows a 12 V valve.
- The generator frame is earthed; its star point is not.

## Open items

- Measure the test coil during the build. The design assumes 2.3 V AC at 300 rpm (decided 2026-12-24).
- Insulation monitor type and trip action (electrician).
- Qualified review of the rotor, guards, shutdown and converter.
