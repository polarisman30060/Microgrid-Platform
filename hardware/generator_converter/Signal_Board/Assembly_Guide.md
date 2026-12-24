# Generator Signal Board: Assembly and First Test

Status: Rev 0.1 draft (2026-12-24). No board has been made yet. Circuit and limits: [README](./README.md). Parts: [`Generator_Signal_Board_BOM.csv`](./Generator_Signal_Board_BOM.csv).

> The bottom and left edges carry up to 342 V in use. Do the whole first test with **24 V only** and nothing connected to those edges.

## 1. Order the board

1. Get an engineer's review first.
2. In EasyEDA Pro, open [`Generator_Signal_Board.eprj3`](../Schematic/Generator_Signal_Board/Generator_Signal_Board.eprj3), open the PCB, run the design rule check, then export the Gerber files.
3. Order: 160 × 176 mm, 4 layers, 1.6 mm, 1 oz copper. Keep the four slots under the gate supplies: they are part of the shock protection.
4. Factory assembly is worth it: there are 417 parts, mostly 0805. Export the parts and position files from EasyEDA. Check that these are not swapped for copies:
   - `PS1`–`PS4`: genuine Murata `MGJ2D241505SC`
   - `D26`, `D27`: onsemi `BAT54ALT1G`

## 2. If you solder it yourself

Work from low parts to tall ones:

1. Chips and small parts: gate drivers, `AMC3311`, op-amps, comparators, logic, resistors and capacitors.
2. Diodes. Check each stripe against the board. The `MMSZ4684` zeners are fitted reversed on purpose, as drawn.
3. 2512 resistors, coil transistors, fuses.
4. Gate supplies `PS1`–`PS4` and 5 V supply `U1`.
5. The four card sockets. Push them onto the control card first, so they line up, then solder.
6. Terminals and plugs last.

Clean off all flux, especially between the isolated areas, and inspect every chip under magnification.

## 3. Check before power

| Measure | Expect |
| :--- | :--- |
| 24 V, 5 V and 3.3 V, each to 0 V | No short |
| Each isolated area to control 0 V | Open circuit |
| 500 V insulation test, control to each isolated area | Over 100 MΩ. Join all terminals of one area together first, and remove the control card |

## 4. First test: 24 V, no control card

Use a bench supply limited to 0.5 A.

1. Put 24 V on `J_AUX`. Expect 5.0 V, 3.3 V and the green light.
2. Measure +15 V and −5 V at each gate supply, against that gate's `KS` terminal.
3. The red fault light should be on: the board starts tripped.
4. Link `J_THERM` and `J_IMD`, then put 24 V on `J_COIL_IN`. The E-Stop signal should change. Remove it and the signal should return.

## 5. Second test: with the control card

Needs test firmware, which has not been written.

1. Fit the card on 11 mm standoffs, the nylon one nearest the CAN plug.
2. Clear the trip in the order given in the README.
3. Check each gate output with no transistor connected: +15 V on, −5 V off.
4. Prove each trip with a small test voltage or current, and confirm all four gates go off.
5. Check every coil output with a 24 V lamp, and every contact input with a link.

Write the measured values down and keep them with the board.
