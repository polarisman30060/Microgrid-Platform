# Inverter Signal Board: EasyEDA Pro Project

Open `Inverter_Signal_Board.eprj3` in EasyEDA Pro. The schematic has 18 pages. The PCB layout is finished (Rev 0.1 prototype, 2026-12-25): 0 errors and 0 open connections in EasyEDA. Do not order it yet: it still needs an [engineer's review](../../Signal_Board/Engineer_Review.md) and is not bench tested.

- **Circuit, trips and netlist:** [`../../Signal_Board`](../../Signal_Board/README.md). Change the circuit there first, then the drawing.
- **Parts to order:** [`Inverter_Signal_Board_BOM.csv`](../../Signal_Board/Inverter_Signal_Board_BOM.csv)
- **Whole inverter's parts list:** [`Inverter_BOM.md`](../../Inverter_BOM.md)
- **Control card pins:** [`STM32_Control_Card_Pinout.md`](../../../STM32_control_card/STM32_Control_Card_Pinout.md)

**One PCB, two variants.** All 595 parts are drawn. Leave off the 123 parts that have 0 in the parts list's `Qty A` column when building Variant A; the schematic marks them "VARIANT B ONLY".

The gate drives, voltage sensing, control card sockets and board size (254 × 176 mm) come from the Utility-Tie signal board. The rest is new.

`R45`'s printed label sits 2.3 mm from its part because there is no closer space.
