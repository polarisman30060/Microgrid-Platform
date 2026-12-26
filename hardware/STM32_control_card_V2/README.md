# STM32 Control Card V2

Status: **Rev 3.0 proposal, 2026-12-26.** Circuit, parts list and placement are done and pass the checks in `control_card_v2_netlist.py`. The schematic and tracks are not drawn and nothing has been built or tested. Rev 2.1 in [`../STM32_control_card`](../STM32_control_card) stays the current card.

It plugs into the same module boards as Rev 2.1 and uses the same Waveshare 1.3 inch display with joystick. Rev 2.1 firmware needs the changes listed under [Firmware](#firmware) before it runs here.

![Card with the display lifted off](Control_Card_V2_Open.png)

## What stays the same

- 100 x 100 mm outline, all holes, all five host headers, the display header, the SWD header and the CAN connector.
- Every host signal: same header pin and same STM32 pin. The script compares all 104 header pins with Rev 2.1's `host_interface.json`.
- STM32G474VET6, 24 V input, parts on the top side only.

## What is different, and why

| Area | Rev 2.1 | V2 | Why |
| --- | --- | --- | --- |
| Gate enable | An STM32 pin drives `GATE_EN` directly | `GATE_EN` = STM32 request AND watchdog AND host 3.3 V good | If firmware hangs, the PWM timers can keep running on the last setting. V2 switches the gates off about 1 ms later (0.9 to 1.2 ms) without any firmware |
| Contactor, engine and RS-485 enable outputs | Held off only by the module board | Also held off on the card | Off during reset, whichever board is fitted |
| Host signals | Direct to the STM32 | One series resistor each: 33 ohm on PWM, 100 ohm on other digital, 220 ohm on analog | Less ringing, and limits the current if a signal goes slightly out of range. It does not protect against 24 V on a signal pin |
| ADC reference | The 3.3 V supply, about 1.5 % | Separate 3.300 V reference, 0.05 %, with its own analog supply | Voltage readings stop following the 3.3 V supply |
| Host 3.3 V (pin 16) | Same net as the STM32 supply | Limited to 232 to 306 mA | A short on a module board no longer resets the STM32; the gates go off and firmware can report it |
| Memory | None | 32 KB FRAM | Settings, calibration, fault log and energy counters. FRAM does not wear out like flash |
| Keys and joystick | 8 STM32 pins, 16 parts | 1 chip on I2C | Frees STM32 pins for the watchdog, supply sensing and fault inputs. `J3` keeps all its spares |
| 24 V to 5 V | TO-220 regulator at 52 kHz, 330 uH coil, 1000 uF | SOT-23 regulator at 400 kHz, 33 uH coil, ceramic capacitors | Much smaller; leaves the top of the card free for heat-spreading copper |
| Isolated CAN | Two chips, `ISO1042` and `ADuM6020` | One chip, `ISOW1044B`, with a common-mode choke | Fewer parts and up to 5 Mbit/s |
| CAN end resistor | One jumper | Two-way switch | Nothing to lose; disconnects both ends of the resistor |
| Supply sensing | None | STM32 measures 24 V and 5 V | Firmware can save data and shut down when 24 V falls |
| 32.768 kHz crystal | Fitted | Removed | There is no backup battery, so it served no purpose |

### Limits to know about

- **CAN insulation:** `ISOW1044B` is the *basic* insulation version; Rev 2.1 uses a *reinforced* CAN chip. Both sides should be low voltage here. Fit `ISOW1044DFMR` (same pins, reinforced) if the engineer's review asks for it.
- **No filter capacitors on the analog inputs.** This is deliberate. The module boards run their fast overcurrent trips from the same wires, and a capacitor on the card would slow those trips.
- **Temperature readings** on the module boards use the host 3.3 V supply, not the new reference, so they do not get more accurate.
- **The watchdog also stops the gates when a debugger pauses the STM32.** That is the safe result, but expect it on the bench.
- **Soldering is harder.** Resistor arrays, a 0.65 mm pitch chip pair and two 0402 capacitors next to the CAN chip need hot air or JLCPCB assembly.

## Placement

![Placement](Control_Card_V2_Placement.png)

- Use 4 layers first: signals, ground, 3.3 V and 5 V, signals. Rev 2.1 has 6. Routing has not been tried, so go back to 6 if the area around the STM32 does not route cleanly.
- Keep the 8 mm CAN gap free of copper on every layer. Use a nylon standoff and screw in the corner hole at (96, 96), as on Rev 2.1.
- Put the two 10 nF capacitors within 1 mm of `U3` pins 9 and 12 (TI layout rule).
- Keep the `L1`, `U8`, `C16`, `C17` loop short and over solid ground.
- Tie `U11` pins 5 and 6 together at the STM32 `VREF+` pin.

## STM32 pins that changed

Host signals did not move. These are the pins used on the card itself.

| STM32 pin | Rev 2.1 | V2 |
| --- | --- | --- |
| PA15 | `LCD_CS` | `I2C_SCL` (I2C1) |
| PB9 | `JOY_DOWN` | `I2C_SDA` (I2C1) |
| PE0 | `JOY_PRESS` | `LCD_CS` |
| PB5 | `JOY_RIGHT` | `KEY_INT_N`, low when a key changes |
| PD3 | `JOY_LEFT` | `WD_KICK` |
| PD2 | `JOY_UP` | `GATE_EN_RB`, reads the real `GATE_EN` level |
| PD7 | `KEY3` | `CAN_STB`, low = normal |
| PD11 | `KEY1` | `SENSE_24V`, divided by 11 (ADC345_IN8) |
| PD14 | `KEY2` | `SENSE_5V`, divided by 2 (ADC345_IN11) |
| PC14 | 32 kHz crystal | `HOST_3V3_FLT_N`, low = host 3.3 V overloaded |
| PC15 | 32 kHz crystal | `CAN_PWR_FLT_N`, low = CAN supply fault |

## Firmware

1. **Kick the watchdog from the control loop.** Toggle `WD_KICK` (PD3) so a rising edge comes every 20 to 500 us. Do not use a timer output: that would keep kicking after the code hangs.
2. Kick first, then raise `GATE_EN`, then check `GATE_EN_RB` is high. If it drops later, treat it as a fault, set the request low and do not restart by itself.
3. Read keys over I2C: `U6` at address 0x20, low = pressed. P0 to P7 are KEY1, KEY2, KEY3, UP, DOWN, LEFT, RIGHT, PRESS. The FRAM `U7` is at 0x50.
4. Keep the internal VREFBUF off, as on Rev 2.1. The ADC full scale is 3.300 V.
5. Set `UCPD1_DBDIS` in `PWR_CR3` at start, so the USB-C pull-downs do not act on PB4 and PB6.
6. Mark which card it is in the build settings. The two cards need different pin tables for the display and keys.

## Cost

About **$57 per card** in parts, including the $13.99 display, without the circuit board. Rev 2.1 lists $75.50. The two are not a like-for-like comparison: V2 uses mostly LCSC prices and Rev 2.1 DigiKey prices. Shipping and assembly are extra. The CAN chip was not in stock at LCSC; the price is from a DigiKey listing and needs checking. See [`Control_Card_V2_BOM.csv`](Control_Card_V2_BOM.csv).

## Check before ordering

- [ ] Draw the schematic from `control_card_v2_netlist.json` and compare its netlist with the file.
- [ ] Check every footprint against the maker's drawing. Part sizes in the script are for placement only.
- [ ] Route the board, then run the design rules, including the 8 mm gap.
- [ ] Bench test without a module board: supplies, reference, reset, display and keys.
- [ ] Stop the firmware on purpose and time how fast `GATE_EN` falls. It should be below 1.3 ms.
- [ ] Short host 3.3 V to ground: the STM32 must keep running and `GATE_EN` must be low.
- [ ] Repeat each module's trip tests with V2 fitted before applying high voltage.

## Files

| File | What it is |
| --- | --- |
| `control_card_v2_netlist.py` | The circuit, placement and all checks |
| `control_card_v2_netlist.json` | Parts, pins, nets and positions for drawing it |
| `Control_Card_V2_BOM.csv` | Parts list |
| `Control_Card_V2_*.png` | Pictures drawn from the same data |
