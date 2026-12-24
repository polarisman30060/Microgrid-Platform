# Generator Node — Version 2

Status: V2 draft (2026-12-24) for the [Version 2 generator module](../../hardware/Generator_Module_Hardware_V2.md). Version 1 ([`Generator_Node.md`](./Generator_Node.md)) is kept unchanged.

## Purpose

Convert the output of a petrol-driven permanent-magnet generator into a controlled current on the 96VDC Energy Bus. Power flows only toward the bus.

## Responsibilities

- Deliver the bus current the Coordinator requests, within engine, generator and thermal limits
- Match the bus voltage before connecting
- Permit or stop the engine, and run its cooldown
- Report engine, electrical and thermal state

## Not Responsible For

- Deciding when the generator should run
- Regulating the 96VDC bus voltage
- Cranking the engine. It has a pull cord (decided 2026-12-24), so an operator must be present for every start
- Being the only means of stopping the engine

## Interfaces

- Permanent-magnet generator and petrol engine
- 96VDC Energy Bus
- `AUX_LOGIC_24V` and `AUX_COIL_24V`
- Microgrid CAN Network

## Inputs

- Rectified generator power
- Current request, start permit and stop commands from the Coordinator
- Speed, coil temperature and hard-wired shutdown status

## Outputs

- Limited current to the 96VDC bus
- Ignition permit, fuel valve and blower commands
- Telemetry and faults

## Operating States

- OFF, STARTUP, READY, RUNNING, DEGRADED, FAULT, LOCKOUT

## Operating Modes

- STANDBY: engine stopped, fuel and ignition off
- START PERMITTED: fuel and ignition on; an operator pulls the cord
- WARMUP: running with no load
- GENERATING: `Q_ISOL` closed, following the current limit
- COOLDOWN: no load, then the engine stops; the blower runs on for 5 minutes

## Current limit

The bus current is the smallest of:

1. the Coordinator's request
2. the limit for the fitted engine at its present speed
3. the generator's limit: 5 kW at 3600 rpm, 3.5 kW at 2800, 1.8 kW at 1800, none below
4. temperature derating
5. a bus-voltage taper: full at 100.8 V, zero at 102.5 V

Current is cut at once if engine speed sags.

## Safety Responsibilities

- Stop the converter in hardware on overcurrent, overvoltage or E-Stop
- Remove ignition and fuel on a fault, without waiting for the Coordinator
- Never treat the generator side as dead while the shaft turns
- Support, but never replace, the hard-wired shutdown

## Coordinator Interaction

The Coordinator cannot start the generator by itself. When it wants generator power it asks the operator, for example on the display, and sends the start permit only after the operator confirms at the system. It can still stop the generator at any time.

Proposed use of the existing frames. [`CAN_Messages_Definitions.md`](../../protocol/CAN_Messages_Definitions.md) is unchanged, so firmware must not use these meanings until they are adopted there.

| Frame | Field | Version 2 meaning |
| :--- | :--- | :--- |
| `CMD_NODE_CONTROL` | Bytes 3–4 | Maximum generator bus current, `0.1 A/bit`, zero or positive |
| `CMD_NODE_CONTROL` | Action `0x01` | Match the bus, then close `Q_ISOL` at `ΔV ≤ 1.5 V` |
| `CMD_NODE_CONTROL` | Action `0x06` | Start permit, not crank |
| `CMD_NODE_CONTROL` | Action `0x07` | Cooldown and stop, unchanged |
| `TELEM_GENERATOR` | Bytes 2–3 | Bus current, never negative |
| `TELEM_GENERATOR` | Mode `1` | Start permitted, waiting for the engine |

If the Coordinator is lost for more than 500 ms, ramp to zero, cool down and stop.

## Fault Conditions

- Overspeed (`FLT_GEN_OVERSPEED`), underspeed or stall
- Engine not started within the permit time (`FLT_GEN_CRANK_TIMEOUT`, reused)
- Generator-side overvoltage or earth fault
- Resonant tank overcurrent
- 96VDC bus overvoltage or undervoltage
- Generator coil, heatsink or transformer overtemperature
- Speed sensors disagree, or one is lost
- Blower failure
- `Q_ISOL` or fuel valve feedback mismatch
- Coordinator timeout

`FLT_GEN_COOLANT_OT` does not apply to an air-cooled engine.

## Open Questions

- Start-permit time limit
- Fault codes for the new conditions above
