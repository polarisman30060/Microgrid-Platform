# 10 kW 2-Phase FB-LLC Boost Module — Hardware Package Index

The Boost module isolates and steps the `96 VDC` Energy Bus up to the `400 VDC` (`±200 VDC` split-rail) Inverter Bus: two `5 kW` full-bridge LLC stages, `90°` interleaved, with centre-tapped SiC rectifiers, built from SOT-227 parts on copper busbars. This page only says where each part of the design is specified; it holds no values of its own.

| Topic | Where it is specified |
| :--- | :--- |
| Ratings, topology, resonant tank, magnetics summary, gate drive, digital control, bus connection & fault policy (no pre-charge, cold-bus close, local input-bank discharge) | [`Boost_Converter_Architecture.md`](./Boost_Converter_Architecture.md) |
| Building and testing the module, step by step | [`Boost_Converter_Build_Guide.md`](./Boost_Converter_Build_Guide.md) |
| Tank verification script and SPICE model | [`Simulations/`](./Simulations/) |
| Transformer and resonant-inductor winding and LCR calibration | [`Boost_Converter_Magnetics_Build_Guide.md`](./Boost_Converter_Magnetics_Build_Guide.md) |
| Heatsink, busbars, mechanical layout, thermal budget | [`Boost_Converter_Mechanical_and_Power.md`](./Boost_Converter_Mechanical_and_Power.md) |
| Signal & gate-drive host PCB circuits and control-card netlist | [`Signal_Board`](./Signal_Board/README.md) |
| Parts and prices (module and system bulk banks) | [`Boost_Converter_BOM.md`](./Boost_Converter_BOM.md) |
| Control-card I/O allocation | [`../STM32_control_card/Boost_Module_IO_Requirements.md`](../STM32_control_card/Boost_Module_IO_Requirements.md) |
| Node role, states, faults, Coordinator interaction | [`../../architecture/nodes/Boost_Node.md`](../../architecture/nodes/Boost_Node.md) |
| CAN frames (`TELEM_BOOST_FAST` / `SLOW`, commands, sharing token) | [`../../protocol/CAN_Messages_Definitions.md`](../../protocol/CAN_Messages_Definitions.md) §3.3, §3.6 |
| `±200 V` and `96 V` bulk banks, droop, soft-start energy | [`../../docs/Bus_Capacitance_Droop_and_Transient_Spec.md`](../../docs/Bus_Capacitance_Droop_and_Transient_Spec.md) |
| Fusing, discharge relays, E-Stop behaviour | [`../../docs/System_Safety_and_Protection_Architecture.md`](../../docs/System_Safety_and_Protection_Architecture.md) |
