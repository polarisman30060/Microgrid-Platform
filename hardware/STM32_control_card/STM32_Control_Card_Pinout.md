# STM32 Control Card Master Pinout and Peripheral Mapping

Status: Rev 2.1 (2026-12-24), matches the EasyEDA schematic and board in [`Schematic/STM32_Control_Card/`](./Schematic/STM32_Control_Card/). The header tables below are generated from the board netlist. **Not yet proven on hardware:** bench bring-up, ADC sampling schedules and HRTIM timing are still to be validated, and the pin functions should get an independent check against [stm32g474qe.pdf](../../docs/datasheet/stm32g474qe.pdf) (DS12288 Rev 6, Tables 12 and 13) before ordering.

Rev 2.1 moved the decoupling capacitors closer to the MCU and made the CAN connector a plug-in type; no pin changed. Rev 2.0 replaced the 128-pin `STM32G474QET6` with the 100-pin `STM32G474VET6`, and the two 2x20 host connectors `J1`/`J2` with four 2x10 headers named after what they carry. Documents or host designs that still say `J1:n` or `J2:n` describe the old card.

![Finished board, top view](./STM32_Control_Card_Board.png)

## Overview

- **MCU:** STMicroelectronics `STM32G474VET6`, LQFP100, 14 x 14 mm, 0.5 mm pitch. Every I/O pin is used.
- **Card-fixed functions (not on the host headers):** power, reset, boot, both crystals, status LED, `SWD` (`J5`, 2x5), isolated `FDCAN1`, and the Waveshare 1.3-inch LCD HAT (`J4`, 2x20).
- **Host headers (2x10, 2.54 mm, bottom side):**
  - **`J_ANALOG`** (left): 16 ADC inputs, 4 grounds.
  - **`J_GPIO`** (left): engine I/O, auxiliary fault trip, fault-latch reset, 4 grounds.
  - **`J_PWM`** (right): 12 HRTIM PWM outputs, `FLT1_TRIP`, `GATE_EN`, sync in/out, 4 grounds.
  - **`J_POWER_COMMS`** (right): 24 V input, 3.3 V reference, fan, contactors, BMS RS-485, host UART/SPI, 3 grounds.
- **`J3`** (2x12, bottom side): the 6 spare GPIOs, all ADC-capable, and grounds.

## 1. Power, Clocks, Reset, Boot and Card-Fixed Functions

| LQFP100 pin(s) | STM32 pin | Net | Peripheral | Notes |
| --- | --- | --- | --- | --- |
| 24, 49, 64, 75, 100 | `VDD` | `3V3_DIG` | Supply | `100 nF` near each pin + `4.7 µF` bulk |
| 23, 48, 63, 74, 99 | `VSS` | `GND_CTRL` | Ground | Solid ground plane under the MCU |
| 37 | `VDDA` | `3V3_ANA` | Analog supply | Ferrite bead `L1` + `10 nF` + `1 µF` |
| 36 | `VREF+` | `3V3_ANA` | ADC/DAC reference | Shares `3V3_ANA`; own `100 nF` (`C38`). Keep internal `VREFBUF` off in firmware |
| 35 | `VSSA` | `GND_CTRL` | Analog ground | |
| 6 | `VBAT` | `3V3_DIG` | Backup supply | Tied to `VDD` |
| 14 | `PG10` | `NRST` | Reset | `SW1` + `100 nF`; `J5` pin 10 |
| 95 | `PB8` | `BOOT0` | Boot mode | `10 kΩ` pull-down + 2-pin jumper to `3V3_DIG` |
| 12 | `PF0` | `PF0-OSC_IN` | `OSC_IN` | 24 MHz crystal + `10 pF` |
| 13 | `PF1` | `PF1-OSC_OUT` | `OSC_OUT` | 24 MHz crystal + `10 pF` |
| 8 | `PC14` | `PC14-OSC32_IN` | `OSC32_IN` | 32.768 kHz crystal + `6.8 pF` |
| 9 | `PC15` | `PC15-OSC32_OUT` | `OSC32_OUT` | 32.768 kHz crystal + `6.8 pF` |
| 76 | `PA13` | `SWDIO` | `SWDIO` (AF0) | `J5` pin 2 |
| 77 | `PA14` | `SWCLK` | `SWCLK` (AF0) | `J5` pin 4 |
| 90 | `PB3` | `SWO` | `TRACESWO` (AF0) | `J5` pin 6 |
| 82 | `PD0` | `CAN1_RX` | `FDCAN1_RX` (AF9) | From `ISO1042DWV` `RXD` |
| 83 | `PD1` | `CAN1_TX` | `FDCAN1_TX` (AF9) | To `ISO1042DWV` `TXD`, `10 kΩ` pull-up |
| 30 | `PC4` | `CARD_LED` | GPIO output | Status LED `LED2` through `1 kΩ` |

### Debug header `J5` (2x5 keyed, Arm Cortex 10-pin order at 2.54 mm)

1 `3V3_DIG`, 2 `SWDIO`, 3 `GND_CTRL`, 4 `SWCLK`, 5 `GND_CTRL`, 6 `SWO`, 7 and 8 NC, 9 `GND_CTRL`, 10 `NRST`. Pin 1 is a voltage reference; do not power the card from the debugger.

### Waveshare 1.3-inch LCD HAT (`J4`, 2x20)

| Signal | HAT pin (`J4`) | RPi BCM | LQFP100 pin | STM32 pin | Peripheral | Card conditioning |
| --- | ---: | --- | ---: | --- | --- | --- |
| `3.3 V` | 1, 17 | `3V3` | — | — | `3V3_DIG` | |
| `GND` | 6, 9, 14, 20, 25, 30, 34, 39 | `GND` | — | — | `GND_CTRL` | |
| `LCD_SCK` | 23 | `BCM11` | 1 | `PE2` | `SPI4_SCK` (AF5) | `33 Ω` series damping resistor |
| `LCD_MOSI` | 19 | `BCM10` | 5 | `PE6` | `SPI4_MOSI` (AF5) | `33 Ω` series damping resistor |
| `LCD_CS` | 24 | `BCM8` | 78 | `PA15` | GPIO output | `10 kΩ` pull-up (deselected on reset) |
| `LCD_DC` | 22 | `BCM25` | 91 | `PB4` | GPIO output | Direct 3.3 V CMOS |
| `LCD_RST` | 13 | `BCM27` | 98 | `PE1` | GPIO output | `10 kΩ` pull resistor |
| `LCD_BL` | 18 | `BCM24` | 94 | `PB7` | GPIO output | HAT has `10 kΩ` pull-down; defaults OFF |
| `KEY1` | 40 | `BCM21` | 58 | `PD11` | GPIO input | `10 kΩ` pull-up + `100 nF` debounce |
| `KEY2` | 38 | `BCM20` | 61 | `PD14` | GPIO input | `10 kΩ` pull-up + `100 nF` debounce |
| `KEY3` | 36 | `BCM16` | 89 | `PD7` | GPIO input | `10 kΩ` pull-up + `100 nF` debounce |
| `JOY_UP` | 31 | `BCM6` | 84 | `PD2` | GPIO input | `10 kΩ` pull-up + `100 nF` debounce |
| `JOY_DOWN` | 35 | `BCM19` | 96 | `PB9` | GPIO input | `10 kΩ` pull-up + `100 nF` debounce |
| `JOY_LEFT` | 29 | `BCM5` | 85 | `PD3` | GPIO input | `10 kΩ` pull-up + `100 nF` debounce |
| `JOY_RIGHT` | 37 | `BCM26` | 92 | `PB5` | GPIO input | `10 kΩ` pull-up + `100 nF` debounce |
| `JOY_PRESS` | 33 | `BCM13` | 97 | `PE0` | GPIO input | `10 kΩ` pull-up + `100 nF` debounce |

All other `J4` pins are not connected, including the 5 V pins 2 and 4.

## 2. `J_ANALOG` (left, bottom side)

| Pin | Signal | LQFP100 pin | STM32 pin | Function | Pin | Signal | LQFP100 pin | STM32 pin | Function |
| ---: | --- | ---: | --- | --- | ---: | --- | ---: | --- | --- |
| **1** | `AIN_16` | 56 | `PD9` | `ADC4_IN13` / `ADC5_IN13` | **2** | `AIN_15` | 55 | `PD8` | `ADC4_IN12` / `ADC5_IN12` |
| **3** | `AIN_14` | 45 | `PE14` | `ADC4_IN1` | **4** | `AIN_13` | 32 | `PB0` | `ADC3_IN12` / `ADC1_IN15` |
| **5** | `GND_CTRL` | — | — | Control ground | **6** | `GND_CTRL` | — | — | Control ground |
| **7** | `AIN_08` | 29 | `PA7` | `ADC2_IN4` | **8** | `AIN_07` | 28 | `PA6` | `ADC2_IN3` |
| **9** | `AIN_06` | 27 | `PA5` | `ADC2_IN13` | **10** | `AIN_05` | 26 | `PA4` | `ADC2_IN17` |
| **11** | `AIN_04` | 25 | `PA3` | `ADC1_IN4` | **12** | `AIN_03` | 22 | `PA2` | `ADC1_IN3` |
| **13** | `AIN_02` | 21 | `PA1` | `ADC12_IN2` | **14** | `AIN_01` | 20 | `PA0` | `ADC12_IN1` |
| **15** | `GND_CTRL` | — | — | Control ground | **16** | `GND_CTRL` | — | — | Control ground |
| **17** | `AIN_12` | 18 | `PC3` | `ADC12_IN9` | **18** | `AIN_11` | 17 | `PC2` | `ADC12_IN8` |
| **19** | `AIN_10` | 16 | `PC1` | `ADC12_IN7` | **20** | `AIN_09` | 15 | `PC0` | `ADC12_IN6` |

The inputs cover all five ADCs, so split-rail, tank, bridge and 3-phase signals can be sampled at the same moment from HRTIM triggers.

## 3. `J_GPIO`, `J_PWM`, `J_POWER_COMMS` and `J3` (bottom side)

### `J_GPIO` (left)

| Pin | Signal | LQFP100 pin | STM32 pin | Function | Pin | Signal | LQFP100 pin | STM32 pin | Function |
| ---: | --- | ---: | --- | --- | ---: | --- | ---: | --- | --- |
| **1** | NC | — | — | Not connected | **2** | `FLT3_AUX` | 47 | `PB10` | `HRTIM1_FLT3` (AF13), aux trip |
| **3** | `ENG_IGN_EN` | 19 | `PF2` | GPIO, ignition/fuel | **4** | `ENG_PWM2` | 11 | `PF10` | `TIM15_CH2` (AF3), aux PWM |
| **5** | `ENG_PWM1` | 10 | `PF9` | `TIM15_CH1` (AF3), throttle/choke | **6** | `ENG_CAP2` | 3 | `PE4` | `TIM3_CH3` (AF2), aux capture |
| **7** | `GND_CTRL` | — | — | Control ground | **8** | `GND_CTRL` | — | — | Control ground |
| **9** | `ENG_RPM_CAP` | 2 | `PE3` | `TIM3_CH2` (AF2), RPM capture | **10** | NC | — | — | Not connected |
| **11** | `FAULT_LATCH_RST` | 7 | `PC13` | GPIO, host fault-latch reset pulse | **12** | `ENG_STRT_EN` | 4 | `PE5` | GPIO, starter interlock |
| **13** | NC | — | — | Not connected | **14** | NC | — | — | Not connected |
| **15** | NC | — | — | Not connected | **16** | NC | — | — | Not connected |
| **17** | `GND_CTRL` | — | — | Control ground | **18** | `GND_CTRL` | — | — | Control ground |
| **19** | NC | — | — | Not connected | **20** | NC | — | — | Not connected |

`FAULT_LATCH_RST` was called `GPIO_PF4` on the old card. `ENG_RPM_CAP` and `ENG_CAP2` use the 16-bit `TIM3` (the old card used the 32-bit `TIM5`), so firmware must count timer overflows for very slow cranking.

### `J_PWM` (right)

| Pin | Signal | LQFP100 pin | STM32 pin | Function | Pin | Signal | LQFP100 pin | STM32 pin | Function |
| ---: | --- | ---: | --- | --- | ---: | --- | ---: | --- | --- |
| **1** | `SYNC_OUT` | 33 | `PB1` | `HRTIM1_SCOUT` (AF13) | **2** | `GND_CTRL` | — | — | Control ground |
| **3** | `PWM_C1` | 51 | `PB12` | `HRTIM1_CHC1` (AF13) | **4** | `PWM_C2` | 52 | `PB13` | `HRTIM1_CHC2` (AF13) |
| **5** | `PWM_D1` | 53 | `PB14` | `HRTIM1_CHD1` (AF13) | **6** | `PWM_D2` | 54 | `PB15` | `HRTIM1_CHD2` (AF13) |
| **7** | `SYNC_IN` | 93 | `PB6` | `HRTIM1_SCIN` (AF12) | **8** | `GND_CTRL` | — | — | Control ground |
| **9** | `PWM_F1_FLD` | 65 | `PC6` | `HRTIM1_CHF1` (AF13) | **10** | `PWM_F2` | 66 | `PC7` | `HRTIM1_CHF2` (AF13) |
| **11** | `PWM_E1` | 67 | `PC8` | `HRTIM1_CHE1` (AF3) | **12** | `PWM_E2` | 68 | `PC9` | `HRTIM1_CHE2` (AF3) |
| **13** | `PWM_A1` | 69 | `PA8` | `HRTIM1_CHA1` (AF13) | **14** | `PWM_A2` | 70 | `PA9` | `HRTIM1_CHA2` (AF13) |
| **15** | `PWM_B1` | 71 | `PA10` | `HRTIM1_CHB1` (AF13) | **16** | `PWM_B2` | 72 | `PA11` | `HRTIM1_CHB2` (AF13) |
| **17** | `FLT1_TRIP` | 73 | `PA12` | `HRTIM1_FLT1` (AF13), common trip | **18** | `GND_CTRL` | — | — | Control ground |
| **19** | `GATE_EN` | 62 | `PD15` | Shared gate-driver enable | **20** | `GND_CTRL` | — | — | Control ground |

### `J_POWER_COMMS` (right)

| Pin | Signal | LQFP100 pin | STM32 pin | Function | Pin | Signal | LQFP100 pin | STM32 pin | Function |
| ---: | --- | ---: | --- | --- | ---: | --- | ---: | --- | --- |
| **1** | `FAN_PWM` | 59 | `PD12` | `TIM4_CH1` (AF2) | **2** | `FAN_TACH` | 60 | `PD13` | `TIM4_CH2` (AF2) |
| **3** | `CONT_CMD3` | 44 | `PE13` | Contactor command 3 | **4** | `HOST_UART4_TX` | 79 | `PC10` | `UART4_TX` (AF5) / `SPI3_SCK` |
| **5** | `HOST_UART4_RX` | 80 | `PC11` | `UART4_RX` (AF5) / `SPI3_MISO` | **6** | `HOST_SPI3_MOSI` | 81 | `PC12` | `SPI3_MOSI` (AF6) / `UART5_TX` |
| **7** | `CONT_CMD1` | 50 | `PB11` | Contactor command 1 | **8** | `BMS_DE` | 86 | `PD4` | `USART2_RTS_DE` (AF7) |
| **9** | `BMS_TX` | 87 | `PD5` | `USART2_TX` (AF7) | **10** | `BMS_RX` | 88 | `PD6` | `USART2_RX` (AF7) |
| **11** | `CONT_CMD2` | 43 | `PE12` | Contactor command 2 | **12** | `CONT_FB1` | 46 | `PE15` | Contactor feedback 1 |
| **13** | `CONT_FB2` | 57 | `PD10` | Contactor feedback 2 | **14** | `CONT_FB3` | 42 | `PE11` | Contactor feedback 3 |
| **15** | `GND_CTRL` | — | — | Control ground | **16** | `3V3_DIG` | — | — | 3.3 V logic reference from the card (100 mA budget) |
| **17** | `GND_CTRL` | — | — | Control ground | **18** | `GND_CTRL` | — | — | Control ground |
| **19** | `+24V_IN` | — | — | Isolated 24 VDC from host | **20** | `+24V_IN` | — | — | Isolated 24 VDC from host |

### `J3` spares (2x12)

| Pin | Signal | LQFP100 pin | STM32 pin | Function | Pin | Signal | LQFP100 pin | STM32 pin | Function |
| ---: | --- | ---: | --- | --- | ---: | --- | ---: | --- | --- |
| **1** | NC | — | — | Not connected | **2** | NC | — | — | Not connected |
| **3** | NC | — | — | Not connected | **4** | NC | — | — | Not connected |
| **5** | `GPIO_PC5` | 31 | `PC5` | `ADC2_IN11` | **6** | `GND_CTRL` | — | — | Control ground |
| **7** | `GPIO_PB2` | 34 | `PB2` | `ADC2_IN12` | **8** | NC | — | — | Not connected |
| **9** | `GPIO_PE7` | 38 | `PE7` | `ADC3_IN4` / `TIM1_ETR` | **10** | NC | — | — | Not connected |
| **11** | `GPIO_PE8` | 39 | `PE8` | `ADC345_IN6` / `TIM1_CH1N` | **12** | NC | — | — | Not connected |
| **13** | `GPIO_PE9` | 40 | `PE9` | `ADC3_IN2` / `TIM1_CH1` | **14** | NC | — | — | Not connected |
| **15** | `GPIO_PE10` | 41 | `PE10` | `ADC345_IN14` / `TIM1_CH2N` | **16** | NC | — | — | Not connected |
| **17** | NC | — | — | Not connected | **18** | NC | — | — | Not connected |
| **19** | `GND_CTRL` | — | — | Control ground | **20** | `GND_CTRL` | — | — | Control ground |
| **21** | NC | — | — | Not connected | **22** | NC | — | — | Not connected |
| **23** | `GND_CTRL` | — | — | Control ground | **24** | `GND_CTRL` | — | — | Control ground |

---

## 4. Cross-Module Signal Allocation Summary

| Interface Group | Boost (2-Ph FB-LLC) | Inverter (`120 V` / `240 V` Half-Br) | Generator | Battery (Isol. DAB) | Utility-Tie (PFC + Isol. DC-DC) |
| --- | --- | --- | --- | --- | --- |
| **HRTIM PWM (`J_PWM`)** | `CHA1/2, CHB1/2` (Ph1) + `CHC1/2, CHD1/2` (Ph2) (**8**) | `CHA1/2` (120 V) / `CHA1/2, CHB1/2` (240 V) (**2 / 4**, `CHC1/2` spare) | `CHA1/2, CHB1/2` (LLC bridge) (**4**) | `CHA1/2, CHB1/2` (48 V) + `CHC1/2, CHD1/2` (96 V) (**8**) | `CHA1, CHB1` (PFC) + `CHC1/2, CHD1/2` (Isol. DC-DC) (**6**) |
| **Fault Trip (`J_PWM:17 / J_GPIO:2`)** | `FLT1` (Tank OC + HV OV + drv) + `FLT3` (Mag snap-disc / E-Stop) | `FLT1` (drv + OC + GFCI) | `FLT1` (tank OC + input/output OV + drv; **low = tripped**) + `FLT3` (E-Stop + thermal discs) | `FLT1` (`I_tank`/port OC + drv) + `FLT3` (Mag snap-disc) | `FLT1` (PFC/Stg2 OC + 400V OV) + `FLT3` (Mag snap-disc) |
| **Sync (`J_PWM:1, 7`)** | Unused | `SCOUT` / `SCIN` (2) | Unused | Unused | Unused |
| **Gate Enable (`J_PWM:19`)** | `GATE_EN` (1) | `GATE_EN` (1) | `GATE_EN` (1) | `GATE_EN` (1) | `GATE_EN` (1) |
| **Analog (`J_ANALOG`)** | 9–10 (`V_96`, `V_HV+`, `V_HV-`, `I_96`, `I_400`, `2× I_res`, `T_hs`, `T_mag`, opt `I_mid`) | 6–7 (120 V) / 8–9 (240 V) (`V_HV±`, `V_ac`, `I_ac`, `I_gfci`, `T_hs`) | 11 (`V_in`, `2× V_96`, `I_96`, `I_in`, `I_tank`, `T_hs`, `T_xfmr`, `3× T_coil`) | 6–7 (`I_tank`, `I_bat`, `I_96`, `V_bat`, `V_96`, `T_hs`, opt `T_mag`) | 9–10 (`V_ac`, `I_ac`, `2× I_pfc`, `V_400`, `V_96`, `I_96`, `I_tank`, `T_hs`, opt `T_mag`) |
| **Contactors (`J_POWER_COMMS:7, 11, 3, 12, 13, 14`)** | 3 cmd + 3 fb (`Q_PRE`, `Q_ISOL`, active bleed / HV disc) | 3 cmd + 2 fb (AC line, 2-pole DC, Precharge) | 3 cmd + 3 fb (blower, `Q_ISOL`, fuel valve) | 2 cmd + 2 fb (Precharge, Main) | 3 cmd + 3 fb (AC, Precharge, Main) |
| **Fan (`J_POWER_COMMS:1, 2`)** | `FAN_PWM` + `FAN_TACH` | `FAN_PWM` + `FAN_TACH` | `FAN_PWM` + `FAN_TACH` | `FAN_PWM` + `FAN_TACH` | `FAN_PWM` + `FAN_TACH` |
| **BMS / Engine** | — | — | `ENG_RPM_CAP`, `ENG_CAP2`, `ENG_IGN_EN`, opt `ENG_PWM1` (throttle) | `USART2` (`BMS_TX/RX/DE`) | — |

The Generator column is the 5 kW axial-flux generator (Version 2). Its signal list is [`Generator_Module_IO_Requirements_V2.md`](./Generator_Module_IO_Requirements_V2.md).

---

## 5. Startup and Hardware Caveats

1. **UCPD dead-battery pull-downs (DS12288 Table 12, footnote 6):** a high level on `PA9` (`PWM_A2`) turns on a `5.1 kΩ` pull-down on `PB6` (`SYNC_IN`), and a high level on `PA10` (`PWM_B1`) does the same on `PB4` (`LCD_DC`), until firmware sets `PWR_CR3.UCPD1_DBDIS = 1`. Set it early in `SystemInit`, before enabling HRTIM outputs. Host boards must hold the PWM lines low at reset.
2. **Safe reset state:** GPIOs are high-impedance during reset. Every PWM line, `GATE_EN`, contactor command (`CONT_CMD1..3`) and engine output needs a `10 kΩ` pull-down on the host board so power stages stay off when the MCU is in reset, unpowered or unplugged.
3. **JTAG pins:** `PA15` (`LCD_CS`) and `PB4` (`LCD_DC`) are JTAG pins with pull-ups after reset. Set debug to SWD (with SWO if wanted) before using the display.
4. **`BOOT0`:** keep `PB8` for boot only.
5. **`PC13` (`FAULT_LATCH_RST`):** can only sink about 3 mA and must not source current into a load. It drives a logic input with a `10 kΩ` pull-down, nothing heavier.
