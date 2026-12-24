# Integrated Genset: Connections, Control Power and Shutdown

Status: Rev 0.1 draft (2026-12-24). Design only; nothing is built or tested. The shutdown and 96 V wiring need review by an electrician and someone qualified in machine safety.

The engine, generator and converter are one unit with **two outside connections: CAN and the 96 V bus** (decided by the owner, 2026-12-24). All converter electronics sit in one enclosure on top of the generator. Engine and generator wires leave it separately and stay on the machine.

Related: [converter design](./Generator_Converter_Architecture.md) · [signal board](./Signal_Board/README.md) · [parts](./Generator_Converter_BOM.md) · [build guide](./Genset_Enclosure_and_Wiring_Guide.md)

## 1. Outside connections

### CAN plug: M12, A-coded, 5-pin

| Pin | Use | Goes to |
| :--- | :--- | :--- |
| 1 | CAN 0 V | Control card `J_CAN:3` |
| 2 | System E-Stop permit, + | Coil of permit relay `K_PERMIT` |
| 3 | System E-Stop permit, − | Coil of `K_PERMIT` |
| 4 | CAN H | `J_CAN:1` |
| 5 | CAN L | `J_CAN:2` |
| Shell | Cable shield | Enclosure |

**Why the permit wires are there:** a system E-Stop must stop the engine by wire, not by a CAN message. Pins 2 and 3 carry the system's `AUX_COIL_24V`, which drops when any system E-Stop is pressed. They only operate a small relay (under 50 mA). They do not power the genset. Unplugging the cable also stops the engine.

### 96 V plug: 2-pole, 100 A, with interlock pins

- The interlock pins part before the power pins and open the shutdown chain, so `Q_ISOL` opens and the engine stops. This is a backup. **Never unplug it under load.**
- Fit a **two-pole DC breaker at the microgrid end** (starting point 70 A, at least 125 V DC, to be sized by the electrician). The fuse inside the genset does not protect the cable from the bus. Switch this breaker off before plugging or unplugging.
- Cable: 16 mm² copper, two cores, plus a separate earth cable sized by the electrician.

## 2. Control power

The genset makes its own 24 V from the 96 V bus. The feed comes from the **bus side of `Q_ISOL`**, so it is live before the engine starts.

| Supply | Part | Feeds | Estimated load |
| :--- | :--- | :--- | ---: |
| `PS_CTRL` | Mean Well `RSD-150D-24`, 24 V 6.3 A | Signal board, control card, relays, coils, servo supply | ~2.8 A |
| `PS_COOL` | Mean Well `RSD-150D-24` | Blower, two heatsink fans, stirring fan | ~3.9 A |
| `PS_SERVO` | Pololu `D36V50F6`, 6 V 5.5 A, from `PS_CTRL` | Throttle servo only | in the above |

- **Below 67 V on the bus the supplies stop**, and the engine stops or cannot start. The genset therefore cannot start a completely dead microgrid. A battery module must bring the bus up first, which is already the system's start order.
- The signal board's 5 V supply is rated 1 A and must **not** power the servo. Leave its 5 V pin open.
- The supplies' insulation keeps 24 V control ground separate from `LV_BUS-`. Confirm the rating in Mean Well's datasheet.
- After a stop, the blower runs on for 5 minutes. If the bus is lost, it cannot.

## 3. Shutdown chain

This works with the control card dead or removed. It must be reset by hand.

```text
 PS_CTRL 24 V -> [K_PERMIT] -> [96 V plug interlock] -> [lid switch] -> [speed relay K_SPEED]
    -> [coil thermostats A, B, C] -> [air-outlet switches 1, 2] -> supply of safety relay K_SAFE
 E-Stop 1 and E-Stop 2 (two contacts each) -> both input channels of K_SAFE
 Reset button -> K_SAFE start input
 K_SAFE contacts -> 24V_COIL -> signal board J_COIL_IN
```

| When the chain opens | Result |
| :--- | :--- |
| Ignition relay `K_IGN` drops | Its normally-closed contact grounds the magneto |
| Fuel valve loses power | Closes by spring |
| `Q_ISOL` loses power | Opens |
| Signal board sees `24V_COIL` missing | Gates off in hardware |

- **Speed relay:** trips at 400 Hz (4000 rpm) from the coupling's six teeth. Losing a sensor must also trip it.
- **Coil thermostats:** normally closed, 100 °C, insulated motor-winding type. One is cast into a coil of each phase beside the PT1000. The PT1000s feed firmware; these act without it.
- **Still live after a stop:** the generator side stays at up to 275 V until the shaft stops, and `C_IN` needs about a minute to bleed down.
- **Transformer and inductor thermal discs** are wired to the signal board instead. They stop the converter, not the engine.

## 4. Engine and generator wiring

Six glands at the engine edge of the enclosure, plus the insulated lead duct below it.

| Cable | From | To | Wires |
| :--- | :--- | :--- | :--- |
| Generator leads | Stator, through the duct | Star point and phase fuses | 6 × 4 mm² |
| Coil sensors | Stator, through the duct | `J_TA`, `J_TB`, `J_TC` | 3 pairs, 600 V insulation |
| Coil thermostats | Stator, through the duct | Shutdown chain | 3 pairs, 600 V insulation |
| Throttle servo | Gland 1 | Governor arm | Signal from `J_THR:3`; 6 V and 0 V from `PS_SERVO` |
| Fuel valve | Gland 2 | Valve in the fuel line | `J_COIL3`, `J_FB3` |
| Ignition cut-off | Gland 3 | Magneto kill wire and engine ground | `K_IGN` contact |
| Speed sensors 1, 2 | Glands 4, 5 | Coupling guard | `K_SPEED` and `J_SPD1`, `J_SPD2` |
| Blower and air-outlet switches | Gland 6 | Blower; both air outlets | `PS_COOL` through the blower relay; shutdown chain |

Keep the generator leads and engine wires apart, away from the muffler, and in 105 °C or better insulation.

## 5. Throttle: a servo, working through the governor

- **Servo, not a stepper** (confirmed 2026-12-24). It needs no driver and no homing, and the signal board already has its output.
- The servo moves the **governor's spring arm**, which sets the target speed. It does not hold the carburettor throttle. The engine's own governor stays connected and holds speed.
- A return spring must pull the arm to idle if the servo loses power.
- A servo fault cannot be trusted to be safe. Overspeed is stopped by `K_SPEED`, ignition and fuel.

## 6. Open items

1. Confirm the speed relay accepts the same NPN sensors as the signal board, reads 400 Hz, and trips on a lost sensor. Otherwise fit two more sensors.
2. Confirm the ignition relay contact suits the engine's magneto voltage.
3. Measure the blower's current. The 2.5 A used here is an estimate.
4. Standby power is drawn from the bus whenever the genset is plugged in. Measure it.
5. Choose the insulation monitor for the generator side. Until then `J_IMD` has a link, and one earth fault there trips nothing.
6. Choose the servo for torque, heat and vibration once the governor arm is measured.
