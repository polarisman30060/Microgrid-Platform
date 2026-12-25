# Solar MPPT Control Card

Status: Rev 0.2 (2026-12-25). Circuit defined in [`../Netlists/`](../Netlists/); no schematic drawn yet. Used by all power cards; no display, no buttons.

## Chip: STM32G474CBT6 (LQFP-48)

| Chip | Flash | Price seen, 500 pcs | |
| :--- | ---: | ---: | :--- |
| `STM32G474CET6` | 512 kB | $15.53 | Named in the draft |
| **`STM32G474CBT6`** | 128 kB | **$2.97** | **Chosen.** Same chip and pins, less flash |
| `STM32G431CBT6` | 128 kB | $2.72 | Fits the same pins. No high-resolution timer, so Variant A only |

128 kB leaves about 60 kB for each of two firmware copies, enough for this job but to be confirmed when the update method is designed. If not, the 512 kB part drops into the same pads. The 64-pin `RE` is not needed: 8 pins are spare.

## Pins

[`pin_plan.py`](./pin_plan.py) holds the full plan and checks every pin function against ST's published pin data. All 48 agree for both chips.

| Pin | Signal | Use |
| :--- | :--- | :--- |
| PA8, PA9, PB14, PB15 | `PWM_A1`, `A2`, `B1`, `B2` | Gate signals. Variant A uses `A1` only |
| PB7 | `PUMP` | 200 kHz to the `Q_IN` pump |
| PA1, PA3, PA2, PA0 | Shunt in, amplifier out, trip | Built-in amplifier and comparator |
| PB1, PA7, PA5 | `V_BUS`, `V_PV`, `V_CIN` | Panel voltage is read on both sides of `Q_IN` |
| PB2, PB11 | `NTC_CASE`, `NTC_L` | Temperatures |
| PB0, PA6, PA4 | `CARD_ID`, `V12_MON`, `AIN_SPARE` | Card type, 12 V check, output current on B and C |
| PB10 | `KA_OK` | Keep-alive present; hardware stop |
| PB12 | `QIN_INH_N` | Pulls `KA_OK` low to hold `Q_IN` off, for the self-test and standby. It can only switch off, never on |
| PA15 | `DRV_FLT_N` | Power-card fault, low = trip |
| PA11, PA12 | CAN | Classic CAN, 500 kbit/s |
| PF0, PF1 | 24 MHz crystal | CAN timing over temperature |

- **PB4 and PB6 stay unused:** ST's datasheet says a USB-C circuit can pull them down after reset.
- **PB8 is the boot-mode pin:** 10 kΩ to ground.
- Scaling against the chip's own 2.9 V reference: current 66.5 mV/A with 0.5 V at zero (range 36 A), `V_BUS` 147 V, panel voltages 101 V. The bus range is wide so that a surge cannot overdrive the pin.
- **Zero the current reading at every start:** the built-in amplifier's offset can be worth 1.5 A.
- **The programming pads sit at panel and bus potential.** Use an isolated programmer, or program with the bus and panel disconnected.

## Power and isolation

```text
 CABLE SIDE (24 V return)              |  PANEL SIDE (LV_BUS-)
 24 V -> fuse, TVS -> 5 V buck -> CAN  |
              |                 driver ||  controller
              +-> isolated 24 -> 12 V  ||  -> 12 V gate supply -> 3.3 V buck
 KEEP-ALIVE -> 10 k -> optocoupler LED ||  -> KA_OK, Q_IN enable
```

- About 1 W from 24 V, plus 3.4 mA from the keep-alive (E).
- **24 V surges:** an ordinary 28 V clamp lets through about 45 V, too much for a 30 V regulator. The cable side therefore uses a stronger 24 V clamp and a regulator rated 36 V. The isolated supply is rated 30 V for surges, so test it.
- The crystal must be an 8 pF, 105 °C type. A 20 pF part needs more drive than this chip gives.
- CAN and 24 V share one return on the cable side, so one 12 V isolated supply does the job and no separate isolated CAN supply is needed.
- CAN: Chipanalog `CA-IS3050W`, 5 kVrms, $0.72. The project's `ISO1042DWV` was $12.66 at the same shop.
- **To confirm:** the isolated supply (`F2412S-2WR3`) is tested at 3,000 VDC, below the project's 2.5 kVrms rule. Either find a higher-rated one or have the engineer accept it for this 108 V circuit. It needs 21.6–26.4 V in.
- Keep 8 mm of clear board between the two sides.

## Cable: 5-pin M12, A-coded

| Pin | Signal |
| ---: | :--- |
| 1 | Common return |
| 2 | 24 V logic (`AUX_LOGIC_24V`) |
| 3 | Keep-alive 24 V (from `AUX_COIL_24V`) |
| 4 | CAN H |
| 5 | CAN L |

Do not reuse the genset's M12 cables: its pins 2 and 3 are used differently.

## Header to the power card: 2 × 12, 2.54 mm

| Pin | Signal | Pin | Signal |
| ---: | :--- | ---: | :--- |
| 1 | `12V` | 2 | `GND` |
| 3 | `3V3` | 4 | `GND` |
| 5 | `PWM_A1` | 6 | `GND` |
| 7 | `PWM_A2` | 8 | `GND` |
| 9 | `PWM_B1` | 10 | `PWM_B2` |
| 11 | `PUMP` | 12 | `KA_OK` |
| 13 | `DRV_FLT_N` | 14 | `GND` |
| 15 | `IL_P` | 16 | `IL_N` |
| 17 | `V_PV` | 18 | `V_CIN` |
| 19 | `V_BUS` | 20 | `GND` |
| 21 | `NTC_CASE` | 22 | `NTC_L` |
| 23 | `CARD_ID` | 24 | `AIN_SPARE` |

- Every PWM line and `KA_OK` has a pull-down on the power card, so a missing control card leaves everything off. `DRV_FLT_N` has a pull-down on the control card, so a missing power card reads as a trip.
- The netlist script checks socket contacts by position: a plug on the underside mirrors the numbers.
