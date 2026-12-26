# Boost Signal Board: Engineer's Review List

For a power-electronics engineer. Rev 0.1 prototype, 2026-12-25. Nothing here is decided, and the board must not be ordered until it is.

EasyEDA's schematic, board and open-connection checks all pass, but they do not judge isolation or trip levels.

## 1. Isolation spacing

Pad gaps and drawn outlines were measured on the finished PCB; the filled-copper figures come from an earlier offline check. The project's target for reinforced isolation is at least 8 mm ([punchlist](../../../docs/Project_Punchlist.md)).

| Where | Between | Gap | Question |
| :--- | :--- | :--- | :--- |
| Gate supply bricks `PS1`–`PS8`, pad to pad | `GND_CTRL` and each gate drive's −5 V output | 6.1 mm | The part's own pins set this gap. Is it enough with the slot under each brick? |
| Inner layer 1, copper areas | `HV_MID` (±200 V rails) and `LVN` (96 V) | 6.2 mm filled copper (6.0 mm drawn outlines) | Enough between these two circuits? |
| Inner layer 1, copper areas | Neighbouring gate-drive grounds, `KS1`–`KS8` | 5.2 mm filled copper (5.0 mm drawn outlines) | Enough for the voltage between switches? |
| Inner layer 1, copper areas | `HV_MID` and `HV_NEG`, 200 V apart | 2.2 mm between drawn outlines | Joined through the divider, so not an isolation barrier. Is the spacing enough? |
| DESAT diodes (`D6`, `D10`, … `D34`), top layer | Drain sense and its neighbour, up to about 450 V apart | 2.6 mm | Same circuit. The diode's own pads are 2.7 mm apart. Is the spacing enough? |

The other gaps measured between isolated circuits are 7.8 mm or more. Confirm the insulation class, pollution degree and altitude to design for.

The 24 V coil supply changes layers through 5 parallel vias. Coils draw up to 3.8 A at pull-in. Confirm the vias and the 2.5 mm track.

## 2. Trip levels

| Trip | Level (range) | Question |
| :--- | :--- | :--- |
| Tank current, each phase | 175 A peak (170–180) | The 15 kW surge reaches 144–150 A in simulation. Is the margin right for the switches? |
| Either 200 V rail too high | 218 V (214–223) | The bank capacitors are rated 250 V |
| 96 V input current | 208 A (194–223) | Surge input is about 171 A |
| Shorted switch | About 640 A cold, 360 A hot | Hot on-resistance is an estimate. Set by a double-pulse test |

## 3. Safety

- **Discharge resistor:** if `Q_ISOL` welds shut and its 24 V is lost, the local 10 Ω resistor stays across the 96 V bus at about 920 W. Firmware cannot stop it. A thermal cut-off or fuse in series is proposed; the engineer should choose and rate it.
- **Dead time:** 300 ns, from firmware only. The board stops both switches of a leg being on together but adds no dead time.
- **Contact feedback:** the `EV200` mirror contact is listed with a 100 mA minimum; the board gives 10 mA plus a capacitor pulse.
- **Temperature sensors:** they must be insulated from the 96 V and 200 V parts they touch.

## 4. Parts to confirm

- `MGJ2D241505SC`: one distributor lists it as not recommended for new designs. Ask Murata.
- Fans: choose a 4-wire 24 V type. `AFB1224VH` has two wires only, so no speed control or speed output.
