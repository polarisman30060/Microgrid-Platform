# Microgrid Communications Specification

Version: 1.2
Status: Architecture-level rules for the microgrid CAN network. All wire-level detail (physical layer, ID allocation, node registry, frame layouts, cadences, watchdogs) is in [`CAN_Messages_Definitions.md`](./CAN_Messages_Definitions.md), which is the single source for those values. Solar gateway payloads, local emergency reporting and discovery/provisioning details remain draft; no profile is a production approval.

## 1. Network Summary

- One main Classical CAN 2.0B bus (500 kbps, 11-bit IDs, isolated transceivers on every node), shared by the Coordinator and all main-bus nodes.
- Solar MPPT children live on physically isolated gateway-local segments. A Solar gateway aggregates and filters upstream; it is not a transparent repeater, so Solar-local IDs may overlap main-bus IDs.
- IDs are allocated by priority and function so hardware faults and supervisory commands always win arbitration over routine telemetry ([`CAN_Messages_Definitions.md`](./CAN_Messages_Definitions.md) §2).

## 2. CAN Is Supervisory Only

Fast cycle-by-cycle current loops and hardware fault protection remain local to each power module and never depend on CAN timing or availability. Bulk bus capacitance does not replace local control or protection. The Coordinator never executes PWM regulation or primary overcurrent protection.

## 3. Coordinator Loss

When a node's Coordinator watchdog expires, it enters `DEGRADED_AUTONOMOUS` behavior using its last valid limits:

- Per-node degraded behavior: [`System_State_MAchine.md`](../architecture/System_State_MAchine.md) §2 (local state `DEGRADED`).
- Autonomous droop curves for both buses: [`Bus_Capacitance_Droop_and_Transient_Spec.md`](../docs/Bus_Capacitance_Droop_and_Transient_Spec.md) §4.
- Watchdog and timeout values: [`CAN_Messages_Definitions.md`](./CAN_Messages_Definitions.md) §4.

## 4. Load Sharing Over CAN

Parallel Boost and Inverter modules share load through Coordinator commands (`CMD_NODE_CONTROL`). The Boost sharing token's meaning, rate and timeout are defined in [`CAN_Messages_Definitions.md`](./CAN_Messages_Definitions.md) §3.3 and §4; the Inverter sharing profile is still open there.
