# STM32 Control Card Power, Isolation, Connectors, and Mechanical Design

Status: Rev 2.1 (2026-12-24), matches the 100-pin, four-header, 6-layer board in EasyEDA. Physical fit checks, isolation review and bench thermal/transient testing are still required before ordering in quantity.

## 1. Power Tree and Input Protection

The host power board supplies regulated, isolated **24.0 VDC** (`AUX_LOGIC_24V` / `GND_CTRL`) on `J_POWER_COMMS` (`+24V_IN` pins 19–20, `GND_CTRL` pins 15, 17, 18). The control card regulates `5.0 V` and `3.3 V` locally and creates a galvanically isolated, regulated `5.0 V` domain for the CAN bus transceiver.

**Design Target (Resolved 2026-11-22):** At the card input, nominal voltage is `24.0 VDC` (`21.6–28.0 V` normal diode-OR'd operating window, `30.0 V` upper steady ceiling, positive surge clamped `≤ 48.4 V` by `SMBJ30A`). Pairing **`SMBJ30A`** (`V_RWM = 30.0 V`, `V_C max = 48.4 V`) with the **`60 V`-rated `LM2576HVT-5.0/NOPB`** (`63 V` abs max), `60 V` `B360A-13-F` diodes, and `63 V` `EEU-FC1J101` input capacitor establishes a **`≥ 11.6 V` guaranteed voltage margin** across worst-case TVS clamping.

```text
J_POWER_COMMS 19, 20 (+24V_IN / AUX_LOGIC_24V)
  |
  +--> [MF-R050] 0.5 A PTC Fuse (60 V)
  |
  +--> [B360A-13-F] Reverse-Polarity Schottky (60 V, 3 A) + [SMBJ30A] TVS (V_C <= 48.4 V) to GND_CTRL
  |
  v
[LM2576HVT-5.0/NOPB] 60 V, 3 A Buck (TO-220-5, 52 kHz, 330 uH SRR1280-331K) --> +5V_CTRL
  |
  +---> [TLV76133DCYR] 1 A Low-Noise LDO (SOT-223) ---> +3V3_DIG (MCU, LCD HAT, ISO1042 VCC1)
  |        |
  |        +---> Ferrite Bead (BLM21AG601SN1D) + 10 nF + 1 uF -> +3V3_ANA (VDDA, VREF+)
  |
  +---> [ADuM6020-5BRIZ] 5 kVrms Regulated Isolated DC/DC (16-SOICW) -> +5V_CAN_ISO / GND_CAN_ISO
                                                                              |
                                                                              v
                                                                      [ISO1042DWVR] CAN Bus Side (VCC2)
```

### Design Rationale & Hand-Solderability

- **Input Protection (`MF-R050` + `B360A-13-F` + `SMBJ30A`):** `SMBJ30A` stays non-conducting across the full `21.6–30.0 V` operating range (`V_BR min = 33.3 V`) and clamps surges to `≤ 48.4 V`, leaving `11.6 V` of margin below the `60 V` `LM2576HV` operating ceiling, `60 V` `B360A-13-F` reverse-polarity/catch diodes, and `63 V` `EEU-FC1J101` input electrolytic.
- **24 V → 5.0 V Buck (`LM2576HVT-5.0/NOPB`):** Selected in **through-hole `TO-220-5`** (stocked on DigiKey, effortless hand-soldering, fixed `5.0 V` output with zero feedback resistors, `60 V` max operating input / `63 V` abs max). Pair with stocked **`Bourns SRR1280-331K`** (`330 µH`, `1.1 A` RMS / `1.4 A` sat, exceeding `1.13 A` peak at `1 A` load), `B360A-13-F` catch diode, `100 µF / 63 V` low-ESR input cap (`EEU-FC1J101`) + `100 nF`, and `1,000 µF / 25 V` low-ESR output cap (`EEU-FC1E102`).
- **5.0 V → 3.3 V LDO (`TLV76133DCYR`):** Selected in **SOT-223** (large leaded pads, easy to hand solder), `1 A` rating, `60 dB` PSRR at `1 kHz`, and **stable with standard `1 µF` ceramic capacitors** ([TI_TLV761.pdf](../../docs/datasheet/TI_TLV761.pdf)). Filter `3V3_DIG` into `VDDA`/`VREF+` through Murata `BLM21AG601SN1D` (`600 Ω @ 100 MHz`, `0805`). Estimated `3.3 V` load is ~120–150 mA (`~0.25 W` LDO dissipation at `5.0 V → 3.3 V`, well within SOT-223 thermal limits).
- **Load Budget:** Recalculate and bench-verify thermal rise under worst-case `1 A` load, startup, and ambient cabinet temperature during board bring-up.

### Working Supply Design Targets

Design the `5V_CTRL` buck for **1 A continuous** across `21.6–30.0 V` input and survive `48.4 V` TVS-clamped transients.

| 5 V load allocation | Allowance |
| --- | ---: |
| 3.3 V LDO input, including MCU, display, logic-side CAN and host reference loads | 400 mA |
| Isolated CAN converter (`ADuM6020-5BRIZ`) input (~`180–220 mA` at full `ISO1042` dominant load) | 250 mA |
| Reserve for uncertainty and future card loads | 350 mA |
| **Total buck design load** | **1 A** |

Within the 400 mA 3.3 V allowance, reserve up to **100 mA for host circuitry** on `3V3_DIG` (`J_POWER_COMMS` pin 16); the other 300 mA is for the control card and display. At 400 mA, the LDO dissipates `(5.0 - 3.3) × 0.4 = 0.68 W` at nominal voltages; provide generous SOT-223 copper pour on `L1`/`L3` for heatsinking.

**Buck Inductor Verification (`Bourns SRR1280-331K`):** Per TI's `LM2576HV` `5 V` selection chart (`H330` region for `1 A` and `40–48 V` max input), `330 µH` at `52 kHz` yields `ΔI_pp ≈ 0.255 A` and `I_pk ≈ 1.13 A` at `1 A` continuous load. Stocked DigiKey **`Bourns SRR1280-331K`** (`330 µH ±10%`, shielded `12.5×12.5×8 mm` SMD) is rated **`1.1 A` continuous / `1.4 A` saturation** (`24%` headroom above `1.13 A` peak). Verify temperature rise and startup/short-circuit behavior on the prototype bench.

---

## 2. Isolated CAN Bus Interface

- **Transceiver:** **TI `ISO1042DWVR`** (or `ISO1042DWV` / `ISO1042BDWVR`, `8-SOIC` wide-body, `1.27 mm` pin pitch—very easy to hand solder). Rated for **`5.0 kVrms`** withstand isolation, `1060 Vrms` working voltage, `±70 V` bus fault protection, and `8 mm` minimum creepage/clearance ([TI_ISO1042.pdf](../../docs/datasheet/TI_ISO1042.pdf)).
- **Regulated Isolated Supply (Resolved 2026-11-22):** **Analog Devices `ADuM6020-5BRIZ`** (`505-ADUM6020-5BRIZ-ND`, **in stock on DigiKey**, wide-body `16-SOIC` `1.27 mm` pitch — effortless to hand-solder compared to `0.65 mm` DHA packages!).
  - Rated **`5.0 kVrms` for 1 minute (UL 1577)** with **`8.3 mm` minimum creepage and clearance** matching `ISO1042DWVR`.
  - **Fully regulated `5.0 V ±5%` (`4.75–5.25 V`) down to `0 mA` no-load**, completely resolving the `MEJ1S0505SC` light-load overvoltage failure mode at `ISO1042`'s `2.8–4.1 mA` recessive idle current.
  - Rated **`500 mW` (`100 mA @ 5.0 V`)** output, providing ample margin over `ISO1042`'s `73.4 mA` max dominant current.
  - Bypass both `VDDP` and `VISO` immediately at the pins with **`10 µF` (`CC0805KKX7R7BB106`) + `100 nF` (`CC0805KRX7R9BB104`)** ceramic capacitors per the ADI datasheet, and stitch a clean `≥ 8.0 mm` copper moat across all 6 layers.
  - *(Note: TI `UCC33421DHAR` and `UCC12050DVER` were checked on 2026-11-22 and found non-stock / out-of-stock on DigiKey; `ADuM5020-5BRWZ` is a stocked `3 kVrms` lower-cost fallback if `5 kVrms` is not required.)*
- **CAN Protection & Split Termination:**
  - **ESD / Surge:** `onsemi NUP2105LT1G` (`SOT-23`) placed directly at the CAN connector between `CANH`/`CANL` and `GND_CAN_ISO`.
  - **Selectable End Termination:** Two `60.4 Ω` (`1%`, `0805`) resistors in series across `CANH`–`CANL` with a `4.7 nF / 100 V` midpoint capacitor to `GND_CAN_ISO`, enabled **only** when a 2-pin `2.54 mm` jumper shunt (`J_TERM`, `PRPC002SAAN-RC`) is installed at physical bus ends.
  - **CAN Connector (`J_CAN`):** plug-in, **Phoenix Contact `1757255`** (`MSTBA 2,5/ 3-G-5,08`, 3-position `5.08 mm` right-angle header) on the card. Pin 1 `CANH`, pin 2 `CANL`, pin 3 `GND_CAN_ISO`. Its front face sits 1 mm past the right board edge; leave room beyond it for the plug and cables.
  - **CAN Plug:** **Phoenix Contact `1853023`** (`TMSTBP 2,5/ 3-ST-5,08`), two screw terminals per position. Land the cable from the previous card on one screw and the cable to the next card on the other. The two are joined inside the plug, so unplugging one card does not break the bus. The end termination is on the card: unplugging a card at an end of the bus removes its `120 Ω`.
- **PCB Isolation Barrier Rules:**
  - Keep the control and CAN-side domains separated on all layers. Determine the actual clearance, creepage, component geometry and PCB keep-outs from the complete isolation requirements and applicable standards; an arbitrary `8.0 mm` copper gap alone does not establish compliance. Never route `GND_CTRL` planes under the CAN connector or termination components.

---

## 3. MCU Support Hardware (Nucleo-G474RE Style)

- **Oscillators:**
  - **HSE:** `24.000 MHz` `5.0 × 3.2 mm` 4-SMD crystal (`ECS-240-8-30B-CKM`, `8 pF` load, `30 Ω` ESR; `gm_crit ≈ 0.33 mA/V` vs `1.5 mA/V` max in DS12288 Table 41) with two `10 pF` `0805` NP0 load capacitors (`CC0805JRNPO9BN100`) placed immediately next to `PF0`/`PF1`.
  - **LSE:** `32.768 kHz` wide-lead `4-SOJ` crystal (`ECS-.327-6-17X-TR`, `6 pF` load, `50 kΩ` ESR; `gm_crit ≈ 0.54 µA/V`) with two `6.8 pF` `0805` NP0 load capacitors (`CC0805CRNPO9BN6R8`) on `PC14`/`PC15`.
- **Decoupling (Per DS12288 Rev 6 Figure 16):**
  - `8× 100 nF` (5 `VDD` pins, `VBAT` and spares) (`CC0805KRX7R9BB104`, `0805` X7R) — at least one near each `VDD`/`VSS` pin pair (plus LCD, CAN, keypad debounce, and NRST)
  - `1× 4.7 µF` (`CC0805KKX7R7BB475`, `0805` X7R) bulk cap near `VDD`
  - `1× 10 nF` (`CC0805KRX7R9BB103`) + `1× 1 µF` (`CC0805KKX7R9BB105`) on `VDDA`/`VSSA`
  - `1× 100 nF` (`C38`) on `VREF+` (pin 36); it shares `3V3_ANA` and its `1 µF` with `VDDA` (pin 37)
  - `1× 100 nF` on `VBAT` (pin 6)
- **Debug (`J5` SWD header):** 2×5 keyed `2.54 mm` box header (`SBH11-PBPC-D05-ST-BK`) in Arm Cortex 10-pin order: 1 `3V3_DIG` (reference only), 2 `SWDIO`, 3 `GND`, 4 `SWCLK`, 5 `GND`, 6 `SWO`, 7–8 NC, 9 `GND`, 10 `NRST`.
- **Passives Package Standard:** Use **`0805` (2012 metric)** resistors, capacitors, and LEDs everywhere possible (minimum `0603` only where pin density around the MCU requires it) so the entire card can be comfortably hand-soldered with standard tweezers and a chisel/bevel iron tip.

---

## 4. Standard 2.54 mm Host Headers & Mechanical Layout

Because the card will be largely hand-soldered and plugged onto multiple host power boards, all board-to-board connections use **standard `2.54 mm` (`0.100"`) pitch headers**:

- **Host headers:** four `2×10` `2.54 mm` male headers on the **bottom side**, facing the host board. They are not keyed. The left and right columns sit at different heights and the four M3 corner holes fix the card's orientation; check it before applying power.

  | Header | Pin 1 position (mm, from the bottom-left corner, seen from the top) | Side |
  | --- | --- | --- |
  | `J_ANALOG` | 6.35, 9.00 | Left |
  | `J_GPIO` | 6.35, 39.48 | Left |
  | `J_PWM` | 87.63, 3.92 | Right |
  | `J_POWER_COMMS` | 87.63, 31.86 | Right |

- **`J3` spares:** one `2×12` `2.54 mm` header (`PRPC012DAAN-RC`) on the bottom side, pin 1 at (34.29, 6.46) mm, with 6 spare GPIOs and grounds.
- Exact pin positions for a host board: [`host_interface/HOST_INTERFACE.md`](./host_interface/HOST_INTERFACE.md).
- **Waveshare 1.3-inch LCD HAT Mounting (`J4`):**
  - Mounted on the **top side** of the control card via one **`2×20` (`40-pin`) `2.54 mm` unshrouded male pin header** (**Sullins `PRPC020DAAN-RC`**) plugging directly into the HAT's underside 40-pin Raspberry Pi socket.
  - **Mechanical Support:** Include **4× M2.5 mounting holes** aligned to the Waveshare HAT (`65.0 × 30.2 mm` outline; verify exact hole pitch — nominally `58.0 × 23.0 mm` RPi Zero pattern — with physical calipers on the HAT before Gerber release). Secure the HAT with **4× `11 mm` M2.5 hex standoffs** (**Würth `970110151`**) and **8× `M2.5 × 6 mm` pan-head nylon screws** (**Essentra `50M025045P006`**) so button/joystick presses never flex the solder joints.
- **Decoupling distances (Rev 2.1):** every `VDD` pin and `VBAT` has a `100 nF` capacitor 2.7 mm away (pin to pad, centre to centre). `VREF+` (`C38`) and `VDDA` (`C11`, `10 nF`) have theirs at 2.9 mm. The supply pad of each faces the MCU. About 1.2 mm is left between capacitor and MCU pads: solder the MCU first.
- **PCB stackup and outline (as built in EasyEDA):**
  - **6-layer FR-4**, `100 × 100 mm`: signal, solid `GND_CTRL`, signal, signal, solid `GND_CTRL`, signal. No copper crosses the CAN isolation gap on any layer, and a 1.5 mm milled slot runs through it under both isolators. The closest copper across the barrier is `7.0 mm`, at the `ADuM6020`; check that against the insulation standard you need.
  - HAT holes (`2.75 mm`, M2.5): (18, 52), (76, 52), (18, 29), (76, 29) mm.
  - Corner holes (`3.2 mm`, M3): 4 mm in from each corner. The one at (96, 96) is on the isolated CAN side: use insulating hardware there.

---

## 5. Hand-Soldering Assembly Order Recommendation

1. Solder `STM32G474VET6` (`LQFP100`, `0.5 mm` pitch) first using tack-and-drag with plenty of no-clean gel flux and solder wick. Inspect all 100 pins under magnification for bridges before installing tall parts.
2. Solder SMD power, CAN, and clock ICs (`TLV76133DCYR`, `ISO1042DWVR`, `ADuM6020-5BRIZ`, `B360A-13-F`, `SMBJ30A`, `NUP2105LT1G`, `SRR1280-331K`, `ECS-240-8-30B-CKM`, `ECS-.327-6-17X-TR`, `BLM21AG601SN1D`) and `0805` passives/LEDs.
3. Solder through-hole power & interface parts (`MF-R050`, `LM2576HVT-5.0/NOPB`, `EEU-FC1J101`, `EEU-FC1E102`, `1757255` CAN header, `B3F-1000` reset button, `J5` SWD header, `J_TERM` / `BOOT0` jumpers).
4. **Power-On Smoke Test (Before mounting LCD HAT or plugging onto Host):** Apply bench `24 VDC` (current-limited to `100 mA`) to `J_POWER_COMMS` pin 19 (+) and pin 17 (−), verify `+5V_CTRL = 5.0 V`, `+3V3_DIG = 3.3 V`, `+5V_CAN_ISO = 5.0 V`, and flash a blink/CAN test over `SWD`.
5. Solder bottom-side host headers (using a mating host socket or jig to keep pins perpendicular) and top-side `J4` LCD header, then bolt the Waveshare HAT onto the M2.5 standoffs.
