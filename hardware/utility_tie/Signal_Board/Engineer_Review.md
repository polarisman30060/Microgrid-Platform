# Utility-Tie Signal Board: Engineer's Review List

For a power-electronics engineer. Rev 0.1 prototype, 2026-12-25. Nothing here is decided, and the board must not be ordered until it is.

EasyEDA's schematic, board and open-connection checks all pass, but they do not judge isolation or trip levels.

## 1. Isolation spacing

Smallest gap on any copper layer, measured on the finished layout from pads, tracks, vias and the outlines of the copper areas. The project's target for reinforced isolation is at least 8 mm ([punchlist](../../../docs/Project_Punchlist.md)). **The line, link and gate-drive circuits are all live to the utility.**

| Between | Gap | Question |
| :--- | :--- | :--- |
| `GND_CTRL` and each gate drive's −5 V output, at the gate supply bricks `PS1`–`PS6` | 6.1 mm | The part's own pins set this gap. Is it enough with the slot under each brick, on a circuit live to the utility? |
| Neighbouring gate-drive grounds `KS3`–`KS4`, `KS4`–`KS5`, `KS5`–`KS6` | 5.0 mm | Enough for the ~430 V between switches? |
| Link sense (`LINKN`) and 96 V sense (`LVN`) | 8.0 mm | Enough between the utility side and the 96 V bus? |
| Line sense (`ACN`) and link sense (`LINKN`) | 8.0 mm | Both are live; functional spacing only |
| Line, link or 96 V sense and `GND_CTRL` | 8.0 mm | Confirm |
| Drain sense pin and its neighbour, at the DESAT diodes (`D6`, `D10`, `D14`, `D18`, `D22`, `D26`) | 2.6 mm | Same circuit, up to about 450 V apart. The diode's own pads are 2.7 mm apart |
| Resistors in the line and link sense chains | At least 0.6 mm | Same circuit, up to 146 V apart |

- The boost switches' drives, `KS1` and `KS2`, sit 35 mm from any other gate drive.
- Confirm the insulation class, overvoltage category, pollution degree and altitude to design for. A device wired to the utility needs its own category.
- Check that the isolated parts are rated for this use: `AMC3311`, `AMC3330`, `UCC21750` and `MGJ2D241505SC`.
- The line sense connector, `J_VAC`, stays live until the breaker is off. Should it have a cover or a lockout?

## 2. Trip levels

| Trip | Level (range) | Question |
| :--- | :--- | :--- |
| Boost coil current, each | 56 A peak (50–62) | Largest normal value is 43 A in simulation. A 25 mV sensor zero error is assumed |
| Tank current, each | 69 A peak (67–71) | 53 A running, 60 A in a 15 ms soft start |
| Link overvoltage | 429 V (419–438) | Firmware pauses at 418 V; the capacitors are rated 450 V |
| 96 V output overvoltage | 108 V (106–111) | Highest normal value is 102.5 V |
| Shorted switch | About 268 A cold, 123 A hot | Hot on-resistance is an estimate. Set by a double-pulse test |

The 100 pF coil-current filter capacitors are at the control card end of the wiring. Is the noise margin enough at 0.6 µs?

The 24 V coil supply changes layers through 5 parallel vias and the 24 V fan supply through 4. Coils draw up to 3.8 A at pull-in. Confirm the vias and track widths.

## 3. Safety

- **A loose link-sense wire is dangerous.** The sensor reads zero, the control raises the link, and the trip does not act. Is a second, independent trip needed?
- **Nothing in hardware stops `K_AC` closing onto an empty link.** Firmware must check the link voltage first.
- **Sense-wire fuses:** the parts list proposes 1 A, at least 500 V, at the line and link taps. Confirm.
- **Dead time:** 300 ns, from firmware only. The board stops both switches of a half bridge being on together but adds no dead time.
- **Temperature sensors:** they must be insulated from the live parts they touch.

## 4. Parts to confirm

- `RT0805BRD076K19L` (6.19 kΩ, 0.1%), one piece, sets the coil trip. EasyEDA's library lists 6.19 kΩ in this size only at 1%. Order it elsewhere, or approve another 0.1% part.
- `MGJ2D241505SC`: one distributor lists it as not recommended for new designs. Ask Murata.
- LCSC numbers for `AMC3330DWER`, 110 kΩ, 41.2 kΩ and 2.74 kΩ came from EasyEDA's library. Stock and prices are unchecked.
