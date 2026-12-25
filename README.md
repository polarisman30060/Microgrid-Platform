# Microgrid Platform

Modular residential microgrid architecture based on:

- STM32G474VE module controllers
- ESP32-S3 supervisory controller
- Distributed fault-tolerant architecture
- Isolated CAN communications
- Modular power conversion stages
- Modular energy storage architecture

## Project Status

Architecture Development

The Coordinator firmware transmits its normal heartbeat and parses Battery 0 identity, heartbeat, and telemetry using the working CAN registry. Boost 0 has been reopened; the registry assigns unique main-bus GlobalNodeIDs and places Solar children on isolated gateway-local segments. Solar gateway payloads and physical gateway implementation remain open. All Nucleo simulator projects are grouped under [firmware/nucleo_simulators/](firmware/nucleo_simulators/), with a separate directory for each module. Board flashing and CAN-bench tests are pending. Coordinator support for additional node types remains future work. See the [Coordinator CAN implementation guide](docs/Coordinator_CAN_Implementation.md).

## Major Components

- Supervisor HMI
- Battery Management Modules
- Solar MPPT Modules
- Boost Converter Modules
- Inverter Modules
- Grid Interface Modules

## Documentation

- [Project engineering punchlist](docs/Project_Punchlist.md)
- [System safety, auxiliary lifeline, fusing & E-Stop architecture](docs/System_Safety_and_Protection_Architecture.md)
- [DC bus capacitance, soft-start pre-charge & autonomous droop spec](docs/Bus_Capacitance_Droop_and_Transient_Spec.md)
- **Common STM32 control card, Rev 2.1** (100-pin `STM32G474VET6`, 6 layers, four 2x10 host headers). Design complete; not yet ordered or built.
  - [Pinout](hardware/STM32_control_card/STM32_Control_Card_Pinout.md)
  - [Architecture](hardware/STM32_control_card/STM32_Control_Card_Architecture.md)
  - [Parts list](hardware/STM32_control_card/STM32_Control_Card_BOM.md)
  - [Mechanical and power](hardware/STM32_control_card/STM32_Control_Card_Mechanical_and_Power.md)
  - [Host board interface (header positions)](hardware/STM32_control_card/host_interface/HOST_INTERFACE.md)
  - [EasyEDA Pro project](hardware/STM32_control_card/Schematic/STM32_Control_Card/)
- [10 kW 2-phase FB-LLC Boost converter architecture & design](hardware/boost_converter/Boost_Converter_Architecture.md)
  - [Boost hardware package index (where each part of the design is specified)](hardware/boost_converter/Boost_Converter_Hardware.md)
  - [Mechanical, heatsink & laminated copper busbar blueprint](hardware/boost_converter/Boost_Converter_Mechanical_and_Power.md)
  - [Boost signal board: circuit, trips and scaling](hardware/boost_converter/Signal_Board/README.md)
  - [Boost signal board EasyEDA Pro project](hardware/boost_converter/Schematic/Boost_Signal_Board/)
  - [DIY transformer (`U93/76/30`) & resonant inductor (`E55`) build guide](hardware/boost_converter/Boost_Converter_Magnetics_Build_Guide.md)
  - [Boost converter DigiKey-sourced BOM (Qty 1 & Qty 10)](hardware/boost_converter/Boost_Converter_BOM.md)
- [5 kW generator converter (Version 2) architecture & design](hardware/generator_converter/Generator_Converter_Architecture.md)
  - [Generator bill of materials](hardware/generator/Generator_BOM.md)
  - [Integrated genset: connections, control power, shutdown](hardware/generator_converter/Genset_Integration.md)
  - [Build guide: transformer, inductor, power stage, first power-up](hardware/generator_converter/Generator_Converter_Build_Guide.md)
  - [Parts list](hardware/generator_converter/Generator_Converter_BOM.md)
  - [Build guide: signal board](hardware/generator_converter/Signal_Board/Assembly_Guide.md)
  - [Build guide: enclosure and wiring](hardware/generator_converter/Genset_Enclosure_and_Wiring_Guide.md)
  - [Enclosure layout and openings](hardware/generator_converter/Genset_Enclosure_Layout.md)
  - [Generator signal board: circuit, trips and scaling](hardware/generator_converter/Signal_Board/README.md)
  - [Signal board EasyEDA Pro project](hardware/generator_converter/Schematic/Generator_Signal_Board/)
- [Battery galvanic isolation & DAB topology study](hardware/Battery_Isolation_Topology_Study.md)
- [Software design constraints](docs/Software_Design_Constraints.md)
- [Coordinator CAN implementation guide](docs/Coordinator_CAN_Implementation.md)
- [PC microgrid simulator requirements](docs/Microgrid_Simulator_Requirements.md)
- [Architecture](architecture/)
- [Protocol](protocol/)
- [Hardware](hardware/)
- [Firmware](firmware/)
