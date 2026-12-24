# Hardware Standards & Control Power Architecture

## Target EDA & PCB Architecture

- **Primary EDA Platform:** EasyEDA Pro
- **Hybrid Multi-Layer Strategy:**
  - **6-Layer Control Daughter Cards:** Noise-immune mixed-signal PCBs housing the local microcontroller, isolated analog telemetry conditioners, and isolated CAN transceivers.
  - **2-Layer Signal Power Stages:** Power interface boards carrying gate drive traces, local snubbers, and current sensors.
  - **Stacked Copper Busbars:** Heavy current delivery paths bypass PCB copper planes where currents exceed PCB trace limits, utilizing M4-bolted stacked copper busbars and chassis-mounted isolated power blocks.
- **Inter-Board Connector Interface:** Standardized dual-row `2.54mm` pitch headers routing isolated logic power, PWM gate signals, CAN buses, and differential telemetry between the 6-layer daughter card and 2-layer power stage.

---

## Standardized Module Microcontroller

- **MCU Part Number:** STMicroelectronics **STM32G474VET6** (and compact `STM32G474CE`/`RE` packages for per-panel Solar MPPT nodes)
- **Key Peripherals Utilized:**
  - **HRTIM1 (High-Resolution Timer):** `184 ps` clock resolution for complementary PWM generation, dead-time insertion, and sub-microsecond hardware fault overrides.
  - **FDCAN Controller (Classic CAN Mode):** Classic CAN only, through an isolated transceiver on the control card; settings in [`../protocol/CAN_Messages_Definitions.md`](../protocol/CAN_Messages_Definitions.md) §1.
  - **12-Bit ADCs:** Synchronized sampling of isolated voltage and current channels.
- **Local Diagnostics Display:** Directly mounted **Waveshare `1.3-inch` SPI IPS LCD + keypad HAT** (`ST7789`, `240×240`, replacing the earlier `1.3-inch` OLED concept; see [`../hardware/STM32_control_card/STM32_Control_Card_Architecture.md`](../hardware/STM32_control_card/STM32_Control_Card_Architecture.md)) on each accessible control card to display `GlobalNodeID`, firmware version, permanent serial number, and active operating states without external diagnostic tools (omitted on inaccessible roof-mounted Solar MPPT modules).

---

## System Lifeline Control Power Bus (Split Diode-OR'd `24 VDC` Auxiliary Bus)

Every module takes control power from `AUX_LOGIC_24V` (always on) and coil / interlock power from `AUX_COIL_24V` (through the E-Stop safety relay), each through its own per-tap fuse or eFuse. The full specification is in [`System_Safety_and_Protection_Architecture.md`](./System_Safety_and_Protection_Architecture.md) §1.

---

## Standardized Dual-Contactor & Hardware Latch Topology

Every power module interfacing with the `96VDC Energy Bus` utilizes an identical dual-contactor arrangement using true DC-rated hermetically sealed contactors (`≥ 150 VDC`, with integral auxiliary mirror contacts) powered by `AUX_COIL_24V`:

| Function | STM32G474 Pin (Draft Control Card) | Low-Side Driver | Purpose |
| :--- | :--- | :--- | :--- |
| **Pre-Charge Bypass Contactor (`Q_PRE`)** | `PB11` (`CONT_CMD1`, `J_POWER_COMMS:7`) | `NVD5117PL` / `IRLR2905` (DPAK) | Closes in series with a chassis-mounted ceramic power resistor (`10Ω–50Ω`, 50W) to equalize bus and module capacitance (`ΔV ≤ 1.5V`). |
| **Main Isolation Contactor (`Q_ISOL`)** | `PE12` (`CONT_CMD2`, `J_POWER_COMMS:11`) | `NVD5117PL` / `IRLR2905` (DPAK) | Closes once pre-charge completes to carry continuous power; opens immediately upon local hardware or software fault trips. |

*Boost exception (2026-12-09):* Boost modules have no `Q_PRE`. They close `Q_ISOL` only on a cold bus and ride up with the Battery DAB soft-start; `CONT_CMD1` instead drives a spring-closed `NC` discharge relay across the module's local `20 mF` input bank (see `hardware/boost_converter/Boost_Converter_Architecture.md` §8.1). Whether the Battery, Generator, Utility-Tie and Solar modules keep `Q_PRE` is still open.

*Note:* Earlier hardware baselines listed `PC6`/`PC7`; the draft [STM32 Control Card Pinout](../hardware/STM32_control_card/STM32_Control_Card_Pinout.md) reassigned `PC6`/`PC7` to `HRTIM1_CHF1/2` (required by the Generator module) and placed up to three contactor commands on `PB11`, `PE12`, and `PE13` (`J_POWER_COMMS:7, 11, 3`) with auxiliary feedbacks on `PE15`, `PD10`, `PE11` (`J_POWER_COMMS:12, 13, 14`).

- **Flyback Protection:** High-speed `MUR120` Schottky diodes placed directly across every contactor coil.
- **Degraded Mode Contactor Behavior:** Loss of CAN communication from the Coordinator (`> 500 ms`) transitions the module into `DEGRADED_AUTONOMOUS` mode rather than opening `Q_ISOL`, provided local electrical and thermal parameters remain within safe bounds.
