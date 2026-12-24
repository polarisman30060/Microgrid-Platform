# Integrated Genset: Enclosure, Wiring and First Run

Status: Rev 0.1 draft (2026-12-24). **Nothing has been built yet.** Do this after the [transformer, inductor and power stage](./Generator_Converter_Build_Guide.md) and the [signal board](./Signal_Board/Assembly_Guide.md). Connections: [`Genset_Integration.md`](./Genset_Integration.md). Parts: [BOM](./Generator_Converter_BOM.md), Section 9. Positions and hole sizes: [`Genset_Enclosure_Layout.md`](./Genset_Enclosure_Layout.md).

> **This can kill.** The generator side is live whenever the shaft turns, and the capacitors stay charged after it stops. Have an electrician do or check the wiring, and an engineer check the finished unit before its first run.

## 1. Prepare the box

1. Mark every opening from the [layout](./Genset_Enclosure_Layout.md) and the [3D model](https://claude.ai/artifact/Lmi3vuCMfAyCZ9tM7RBiBo), with the lid and panel removed. Double-check left and right: the heatsink side, the operator side (rear) and the engine side are all different.
2. Cut the heatsink opening, the floor opening for the generator leads, and the holes for glands, buttons, plugs and the isolator handle.
3. File every edge smooth. Paint cut steel, but leave bare metal under each earth stud.
4. Weld and paint the cradle, then fit it to the generator's end plates with its rubber mounts.
5. Fit the box to the mounts, empty. The finished box weighs 35–40 kg: **two people to lift**. Check that the lid opens fully and nothing touches the engine, blower or ducts.

## 2. Fit the panel on the bench

Work outside the box, where you can reach everything.

1. Fit the heatsink parts first: `Q1`–`Q4`, output diode, input bridge, heatsink sensor. Thin thermal grease, maker's torque.
2. Fit the capacitors, transformer, inductor, resonant bank, contactor, fuses and DIN rail in the positions shown in the model.
3. Fit the copper bars. Keep + and − on top of each other, with Nomex between them.
4. Check with a gauge: **at least 8 mm** from every generator-side part to the 96 V side, to control wiring and to the box.
5. Pass the current sensors over their conductors, with the arrow in the direction of normal current:
   - `HO 50-S`: generator DC, after the 32 A fuse
   - `HO 100-S`: 96 V positive, before `Q_ISOL`
   - tank transformer: one pass of the tank lead
6. Fit the signal board on its shelf, then the control card. Its gate-drive edge faces the heatsink.
7. Gate wires: twisted, under 150 mm.

## 3. Earth

Connect all of these to **one earth stud** on bare metal, then to the generator frame: lid, panel, shelf, heatsink, cradle, and the shells of both outside plugs. Measure each back to the stud: under 0.1 Ω.

The generator's star point and the 96 V negative are **not** joined to this stud.

## 4. Wire it

Do one group at a time. Mark both ends of every wire, and tick it off against [`Genset_Integration.md`](./Genset_Integration.md).

1. **Generator power:** star point, phase fuses, bridge, isolator, DC fuse, input capacitors. Leave the fuses out.
2. **96 V side:** diode, capacitors, current sensor, `Q_ISOL`, 100 A fuse, 96 V plug.
3. **24 V supplies,** from the bus side of `Q_ISOL`, each through its own fuse.
4. **Shutdown chain.**
5. **Signal board** terminals, as listed in the converter build guide.
6. **Engine and generator cables** through the glands. Leave a loose loop at the box, because the box and engine move separately.

Keep control wires away from the tank, transformer and bridge. Cross power wires at right angles.

## 5. Fit the engine controls

1. **Fuel valve:** in the hose between tank and carburettor, below the tank, away from the muffler. Arrow toward the carburettor. Check for leaks before starting.
2. **Ignition cut-off:** join to the engine's own stop wire and to bare engine metal. Leave the engine's own switch working.
3. **Speed sensors:** about 2 mm from the coupling's jaws.
4. **Throttle servo:** bracket on the engine, link to the **governor's spring arm**. Leave the governor's link to the carburettor alone. With power off, the return spring must pull it to idle.
5. **Blower** and air-outlet switches.

## 6. Tests with the engine stopped

Unplug the spark plug first. Do not go on until each line passes.

| Test | Pass |
| :--- | :--- |
| 500 V insulation: generator leads to earth, electronics unplugged | Over 100 MΩ |
| Bench 24 V on `PS_CTRL`'s output, that supply's own fuse out | Signal board and card start; no smoke or heat |
| Shutdown chain: press each E-Stop, open the lid, pull each sensor and thermostat wire, unplug CAN, unplug the 96 V interlock | **Each one alone** drops ignition, fuel and `Q_ISOL`, and none comes back without the reset button |
| The same with the control card removed | Same result |
| Servo: full travel, then remove its power | Moves freely; returns to idle |
| Bench supply at 96 V, limited to 2 A, on the bus side | Both 24 V supplies start |

## 7. First run

**The converter's control firmware does not exist yet.** You can run the engine and generator without it, with the isolator open and locked, but not the converter.

1. Outdoors, everyone clear of the line of the rotor. Fire extinguisher at hand.
2. Isolator open. Start, hold low speed, and press each E-Stop in turn. The engine must stop each time.
3. Check the generator voltage at the isolator with a rated meter, and compare with the design.
4. Prove the overspeed trip with the relay set to a **lower** speed, for example 2000 rpm. Then set it to 4000 rpm and seal it.
5. When firmware exists, follow the converter's own power-up steps, then load it at 0.5 kW, and log temperatures inside the box for 30 minutes.
6. Go up to the 6.5 HP engine's 2 kW limit in 0.5 kW steps.

## 8. Before you open the box, every time

1. Stop the engine. Wait until the shaft stops.
2. Open and lock the isolator.
3. Switch off the breaker at the microgrid end, then unplug 96 V.
4. Wait two minutes.
5. **Measure** the input capacitors, output capacitors and 96 V plug side. Below 5 V before you touch anything.
