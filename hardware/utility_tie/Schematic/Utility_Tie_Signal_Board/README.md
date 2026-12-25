# Utility-Tie Signal Board: EasyEDA Pro Project

Open `Utility_Tie_Signal_Board.eprj3` in EasyEDA Pro. The schematic has 14 pages. The PCB layout is finished (Rev 0.1 prototype, 2026-12-25): 0 errors and 0 open connections in EasyEDA. Do not order it yet: it still needs an [engineer's review](../../Signal_Board/Engineer_Review.md) and is not bench tested.

- **Circuit, trips and netlist:** [`../../Signal_Board`](../../Signal_Board/README.md). Change the circuit there first, then the drawing.
- **Parts to order:** [`Utility_Tie_Signal_Board_BOM.csv`](../../Signal_Board/Utility_Tie_Signal_Board_BOM.csv)
- **Whole charger's parts list:** [`Utility_Tie_BOM.md`](../../Utility_Tie_BOM.md)
- **Control card pins:** [`STM32_Control_Card_Pinout.md`](../../../STM32_control_card/STM32_Control_Card_Pinout.md)

The layout started from the Boost signal board (branch `claude/boost-converter`): same board size, design rules and gate-drive blocks. Two of its eight gate-drive positions are empty here.
