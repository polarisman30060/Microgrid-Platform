# Project Context
Version: 1.1
Last Updated: 2026-12-09

Short orientation for anyone (or any AI assistant) joining the project. It states goals and design philosophy only; every number lives in the document linked for it.

# Project Overview

The project is a modular residential microgrid platform designed around distributed intelligence, modular power conversion, modular energy storage, and fault-tolerant operation.

Primary goals:

- Modularity
- Scalability
- Serviceability
- Fault Tolerance
- Chemistry Independence
- Vendor Independence

# Core System Architecture

Two primary DC power buses and one un-interruptible auxiliary control lifeline. Voltage windows, ratings and the isolation map are in [`System_Architecture.md`](../architecture/System_Architecture.md) §3 and §7.

- **`96 VDC` Energy Bus = Energy Management Bus.** Every energy source and every storage system connects here (Battery DAB, Solar MPPT, Generator, Utility-Tie, future sources). `LV_BUS-` is single-point referenced to `PE` through a DC GFDI so the bus never floats.
- **`400 VDC` (`±200 V` split) Inverter Bus = Isolated, Earth-Referenced Power Conversion Bus.** It only supplies the inverters; nothing stores energy on it or feeds it except the isolated Boost FB-LLC modules, which is what lets `HV_MID` be bonded to `PE` as AC Neutral.
- **Split `24 VDC` Auxiliary Bus.** `AUX_LOGIC_24V` = un-interruptible control and Black Start lifeline; `AUX_COIL_24V` = hardwired, safety-interlocked power enable for coils, discharge relays and `ESTOP_OK`. Full specification: [`System_Safety_and_Protection_Architecture.md`](System_Safety_and_Protection_Architecture.md) §1.

# Coordinator & Safety Philosophy

The Waveshare ESP32-S3-Touch-LCD-7 acts as the System Coordinator: node discovery and startup sequencing, power allocation and battery fleet coordination, multi-module load sharing, local touchscreen HMI and Wi-Fi web monitoring ([`Coordinator_Functions.md`](../architecture/Coordinator_Functions.md)).

**Local Modules Own Safety. The Coordinator Owns Resource Allocation.** Local module controllers keep autonomous authority to disconnect and enter protective states without Coordinator approval, and CAN is supervisory only ([`Microgrid_Communications_Specifications.md`](../protocol/Microgrid_Communications_Specifications.md)).

# Battery Architecture & DALY BMS Strategy

The Battery Node is the public battery-facing interface to the microgrid, internally partitioning into a Battery Pack, a COTS DALY BMS, and a Bidirectional Charger/Discharger Converter.

- **Chemistry Independence:** Supports Flooded/AGM/Gel Lead-Acid, LiFePO4, Lithium-Ion, Sodium-Ion, and future chemistries without exposing internal details to the Coordinator.
- **DALY BMS Reference Implementation:** COTS DALY BMS units handle initial cell-level monitoring and protection, communicating strictly with the local Charger/Discharger controller using native DALY communications.
- **Abstraction Boundary:** The DALY protocol is internal only and is not the system standard. The local converter translates telemetry onto the unified Microgrid CAN Network.

# Storage Fleet Philosophy

The Coordinator controls storage at the fleet level (`CHARGING`, `DISCHARGING`, `IDLE`) and shall not intentionally command one Battery Node to charge while another Battery Node is discharging.

Energy flow priority:

1. Generation supplies loads.
2. Excess generation charges storage.
3. Storage supplies deficits.
4. Generator/Grid may support charging when desired.

# Development Environment

Repository: Microgrid-Platform

Development Tools: GitHub, GitHub Desktop, Visual Studio Code, PlatformIO, ESP-IDF, STM32CubeIDE, EasyEDA Pro.

Target Supervisor Hardware: Waveshare ESP32-S3-Touch-LCD-7 Rev 1.2 (`CH422G EXIO5 = HIGH` for CAN transceiver routing).

Target Module Controller: STM32G474VE (and compact STM32G474CE/RE packages for per-panel Solar MPPT nodes).
