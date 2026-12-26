# 10 kW 2-Phase FB-LLC Boost Module — Bill of Materials (DigiKey Preferred)

Status: Rev 0.4 Verified-MPN & Priced Draft BOM (2026-11-22; pre-charge contactor removed and 4x-faster relay-switched discharge adopted 2026-12-09) — **Provisional engineering BOM; verify real-time DigiKey stock, exact quantity breaks, and tariffs/shipping in cart before purchasing.** Matches the `45.0 kHz` 100% SOT-227 + M4 Copper Busbar + `TDK U93/76/30` baseline ([`Boost_Converter_Architecture.md`](./Boost_Converter_Architecture.md)).

*Repository BOM Standard:* Every BOM prioritizes **DigiKey** (`digikey.com`) active, stocked manufacturer part numbers (MPNs), explicit DigiKey SKUs/links, dated availability notes, and **both Qty 1 and Qty 10 USD pricing** (`Ext. @ Qty 1` = `Qty × Qty 1 Price`; `Ext. @ Qty 10` = `Qty × Qty 10 Price`, showing per-module cost at volume tier breaks). Where a specific Qty 10 break was not exposed in live search, `Check cart` is explicitly marked rather than estimated.

---

## 1. Power Semiconductors, Contactors, Fusing & Cooling (Zero PCB High Power)

| Function | Manufacturer | MPN | DigiKey SKU / Link | Package | Qty | Qty 1 (USD) | Qty 10 (USD) | Ext. @ Qty 1 | Ext. @ Qty 10 | Availability / Notes (Checked 2026-11-22) |
| :--- | :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **Primary MOSFETs (`Q1–Q8`) — Preferred** | IXYS / Littelfuse | `IXFN300N20X3` | `IXFN300N20X3-ND` ([DigiKey](https://www.digikey.com/en/products/result?keywords=IXFN300N20X3)) | SOT-227B | 8 | $54.98 | $41.64 | $439.84 | $333.12 | **In stock (~606)**. `200 V`, `300 A`, `~3.5 mΩ`, Kelvin Source. **TIP: Buying 10 pcs ($416.39) is $23.45 cheaper than buying 8 pcs ($439.84) — 2 free spares!** |
| *Primary MOSFET Alt (High Stock / Lower Cost)* | IXYS / Littelfuse | `IXFN230N20T` | `238-IXFN230N20T-ND` ([DigiKey](https://www.digikey.com/en/products/result?keywords=IXFN230N20T)) | SOT-227B | *(Alt 8)* | *$45.39* | *$33.99* | *$363.12* | *$271.92* | **In stock (~1,786)**. `200 V`, `220 A`, `7.5 mΩ`. Again, 10 pcs ($339.90) is cheaper than 8 pcs ($363.12). |
| **Secondary Dual SiC Diodes (`D1–D8`)** | SemiQ | `GHXS100B065S-D3` | [DigiKey](https://www.digikey.com/en/products/result?keywords=GHXS100B065S-D3) | SOT-227-4 | 4 | $40.08 | $29.77 | $160.32 | $119.08 | Active (`650 V`, dual `100 A` SiC Schottky). *Silicon FRED fallback:* Microchip `APT2X101D60J` ($28.99 @ Qty 1). |
| **Main `96 V` DC Contactor (`Q_ISOL`)** | TE / Kilovac | `EV200AAANA` | `A101161-ND` ([DigiKey](https://www.digikey.com/en/products/result?keywords=EV200AAANA)) | Chassis | 1 | $176.03 | $156.74 | $176.03 | $156.74 | **In stock**. `500 A`, `9–36 VDC` economizer coil. *(Check `EV200HAANA` if integral `1 Form A` mirror aux contact is desired.)* |
| **Forced-Air Cooling Fans (`120 mm`, `24 VDC`)** | Choose | **4-wire: PWM speed control and speed signal** | — | `120×25 mm` | 2 | Check cart | Check cart | *$41.24 held* | *$33.24 held* | Changed 2026-12-26. **Do not order `AFB1224VH`:** Delta's drawing shows two wires only, so it has no speed control or speed signal. Need `24 VDC`, `~80 CFM` or more, high static pressure. |
| **`96 V` Input Class-T Fuse (`200 A`)** | Bussmann / Littelfuse | `JJN-200` / `JLLN200` | [DigiKey](https://www.digikey.com/en/products/result?keywords=JJN-200) | Class-T | 1 | *$204.34 (DK)* | *Check alt* | *(Buy ext.)* | *(Buy ext.)* | **COST CATCH:** Non-stock & overpriced on DigiKey ($204). Source `Blue Sea 5117` / `Littelfuse JLLN200` + holder at solar/marine distributors (`~$35–$45`). |
| **`±200 V` Output Semiconductor Fuses (`HV+`, `HV-`)** | Eaton / Bussmann | `FWP-50A14FA` | [DigiKey](https://www.digikey.com/en/products/result?keywords=FWP-50A14FA) | `14×51 mm` | 2 | Check cart | Check cart | Check cart | Check cart | Active, stocked on DigiKey (`50 A`, `700 VAC / 800 VDC` aR) + `14×51` fuse holders. Eaton's data sheet lists `FWP-50A14F`; confirm the `FA` ending before ordering. *(Avoid Mersen `A70P50-4` — non-DigiKey & `~$150` ea.)* **Never fuse `HV_MID`.** |
| **Section 1 Verified Subtotal (excl. 3 fuses)** | | | | | | | | **$817.43** | **$642.18** | *(Or **$793.98** @ Qty 1 by ordering `10×` `IXFN300N20X3`!)* `LEV100A5ANG` pre-charge contactor removed 2026-12-09 (no pre-charge; see Architecture §8.1). |

---

## 2. Magnetics & High-Current Busbar Capacitors

| Function | Manufacturer | MPN | DigiKey SKU / Link | Package | Qty | Qty 1 (USD) | Qty 10 (USD) | Ext. @ Qty 1 | Ext. @ Qty 10 | Availability / Notes (Checked 2026-11-22) |
| :--- | :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **Main Transformer Cores (`T1`, `T2`)** | TDK / Epcos | `B67345B0001X087` | [DigiKey](https://www.digikey.com/en/products/result?keywords=B67345B0001X087) | `U93/76/30` (`N87`) | 4 | $28.43 | Check cart | $113.72 | $113.72* | **4 halves = 2 closed U-U pairs.** *(Do NOT order `B67345B0002X087`, which is the `I`-bar!)* Alt: Ferroxcube `U93/76/30-3C90` ($48.01 ea). |
| **External `L_r` Cores (`L_r1`, `L_r2`)** | TDK / Epcos | `B66335G0000X187` | [DigiKey](https://www.digikey.com/en/products/result?keywords=B66335G0000X187) | `E55/28/21` (`N87`) | 4 | $5.44 | $3.70 | $21.76 | $14.82 | **In stock**. **4 halves = 2 E-E pairs** (`A_e = 353 mm²`, `3 T` `< 160 mT` @ `140 A` pk). |
| **`L_r` Bobbins** | TDK / Epcos | `B66252B0000M001` | [DigiKey](https://www.digikey.com/en/products/result?keywords=B66252B0000M001) | For `E55/28/21` | 2 | Check cart | Check cart | Check cart | Check cart | Added 2026-12-26. Cut off the 14 pins. |
| **Local `96 V` Input Electrolytics** | Nichicon | `LNT2C103MSE` | [DigiKey](https://www.digikey.com/en/products/result?keywords=LNT2C103MSE) | Screw Can | 2 | $40.70 | Check cart | $81.40 | $81.40* | `10,000 µF`, `160 VDC`, screw terminals (replaces non-stock `CDE 500X103M160CD2B`). Bolts onto `96 V+ / 96 V-` bars. |
| **Pass-Through Tank CT Cores (`1:200`, `150 A` pk)** | TDK / Epcos | `B64290L0048X087` | [DigiKey (`3910123`)](https://www.digikey.com/en/products/detail/tdk-corporation/B64290L0048X087/3910123) | Toroid `35.5 mm` OD | 2 | $6.52 | $4.43 | $13.04 | $8.86 | **In stock**. Hand-wind `200 T` of `32 AWG` (`25 m` for both). **TDK is withdrawing it: last orders 2027-03-19.** Buy spares. |
| **Resonant Film Caps (`C_r1`, `C_r2`, `6.0 µF`/ph)** | Vishay | `MKP386M515200YT4` | `BC2794-ND` ([DigiKey](https://www.digikey.com/en/products/detail/vishay-beyschlag-draloric-bc-components/MKP386M515200YT4/11624128)) | Screw-Mount Box | 8 | Check cart | Check cart | Check cart | Check cart | Active (`1.5 µF ±5%`, `2000 VDC / 700 VAC`, heavy screw lugs, `4×`/phase). Verify live cart price (`~$10–$15` ea est.). |
| **Local `96 V` Bank Discharge Relay** | TBD | TBD | — | Chassis / PCB | 1 | Check cart | Check cart | Check cart | Check cart | Added 2026-12-09. Spring-closed `NC`, `24 VDC` coil, contact DC-rated to **make** `10 A` at `100 VDC`, with a mirror (aux) contact for `CONT_FB1`. Never asked to break current (firmware opens it only at `≤ 5 V`). |
| **Local `96 V` Bank Discharge Resistor** | TE / CGS (or equiv.) | `10 Ω`, `50 W` aluminum-housed wirewound | — | Chassis | 1 | Check cart | Check cart | Check cart | Check cart | `9.6 A` / `0.92 kW` initial peak, `92 J` per dump, `< 1 s` to `< 5 V`. Confirm the short-time overload covers `≥ 2 s` at `0.92 kW` (stuck-closed case before `Q_ISOL` opens). MPN to choose. |
| **Thermal Cut-Off for That Resistor** | TBD | TBD | — | Chassis | 1 | Check cart | Check cart | Check cart | Check cart | Added 2026-12-24. In series with the resistor, DC-rated for `10 A` at `100 VDC`. Meant to stop a welded `Q_ISOL` from overheating it. |
| **Per-Leg DC-Link Snubbers (`Q1–Q8`)** | Vishay | `MKP386M522100JT3` | [DigiKey](https://www.digikey.com/en/products/result?keywords=MKP386M522100JT3) | Screw-Mount Box | 4 | Check cart | Check cart | Check cart | Check cart | `2.2 µF`, `1000 VDC` screw MKP. *(Check live stock; `1.25 kV` variant `MKP386M522125JT3` is `~$20.92` @ Qty 1.)* |
| **Section 2 Verified Subtotal (excl. 12× MKP386)** | | | | | | | | **$229.92** | **$218.80*** | *\*Uses Qty 1 where Qty 10 break requires live cart check.* |

---

## 3. Signal & Gate-Drive Host PCB (Active ICs & Sensors)

| Function | Manufacturer | MPN | DigiKey SKU / Link | Package | Qty | Qty 1 (USD) | Qty 10 (USD) | Ext. @ Qty 1 | Ext. @ Qty 10 | Availability / Notes (Checked 2026-11-22) |
| :--- | :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **Isolated Gate Drivers (`U_GD1–8`)** | Texas Instruments | `UCC21750DWR` | [DigiKey](https://www.digikey.com/en/products/result?keywords=UCC21750DWR) | 16-SOIC Wide | 8 | $4.55 | $3.46 | $36.40 | $27.66 | Checked 2026-12-24, in stock. `5.7 kVrms`, `10 A`, shorted-switch detection. Replaces `4× UCC21520DWR`. |
| **Isolated `+15/−5 V` Gate Supplies** | Murata Power | `MGJ2D241505SC` | [DigiKey](https://www.digikey.com/en/products/result?keywords=MGJ2D241505SC) | SIP | 8 | $10.12 | $10.12 | $80.96 | $80.96 | Checked 2026-12-24 on an aggregator. **Buy genuine Murata only.** Confirm it is still in production. |
| **Isolated Voltage Amps (`V_96` ×2, `V_HV+`, `V_HV-`)** | Texas Instruments | `AMC3311DWER` | [DigiKey](https://www.digikey.com/en/products/result?keywords=AMC3311DWER) | 16-SOIC Wide | 4 | $7.03 | $7.03 | $28.12 | $28.12 | LCSC price, checked 2026-12-24. Isolated supply built in, so no bias bricks. |
| **Diff-to-SE Op-Amps (`G = 1.50`)** | Texas Instruments | `OPA2376AIDR` | [DigiKey](https://www.digikey.com/en/products/result?keywords=OPA2376AIDR) | SOIC-8 | 3 | $2.76 | $2.06 | $8.28 | $6.18 | **In stock**. Four voltage channels and the `1.65 V` reference. |
| **Fast OC / OV Comparators** | Texas Instruments | `TLV3502AIDR` | [DigiKey](https://www.digikey.com/en/products/result?keywords=TLV3502AIDR) | SOIC-8 | 4 | $5.15 | $3.93 | $20.60 | $15.72 | **In stock**. Tank `175 A` ×2, rail `218 V`, input `208 A`. |
| **Hardware Fault SR Latch (`< 300 ns`)** | Texas Instruments | `SN74LVC1G74DCUR` | [DigiKey](https://www.digikey.com/en/products/result?keywords=SN74LVC1G74DCUR) | 8-VSSOP | 1 | $0.63 | $0.45 | $0.63 | $0.45 | **In stock**. Drives `HRTIM1_FLT1` (`J_PWM:17`) and stops all eight gates in hardware. |
| **Busbar Hall Sensor (`I_96`, `150 A`)** | LEM USA | `HO 150-S` | [DigiKey](https://www.digikey.com/en/products/result?keywords=HO+150-S) | Panel Pass-Thru | 1 | $20.12 | $17.64 | $20.12 | $17.64 | **In stock** (`5 V` supply; add `10 kΩ / 15 kΩ` `0.1%` divider to `3.3 V` ADC). Avoids special-order `/SP33` lead time! |
| **Busbar Hall Sensor (`I_400`, `50 A`)** | LEM USA | `HO 50-S` | [DigiKey](https://www.digikey.com/en/products/result?keywords=HO+50-S) | Panel Pass-Thru | 1 | $19.99 | Check cart | $19.99 | $19.99* | **In stock** (`5 V` supply + `10 kΩ / 15 kΩ` divider). Standard stocked alternative to special-order `HO 50-S/SP33`. |
| **Coil Low-Side FETs (`Q_ISOL`, local discharge, `±200 V` discharge)** | onsemi | `NTD5C688NLT4G` | [DigiKey](https://www.digikey.com/en/products/result?keywords=NTD5C688NLT4G) | DPAK | 3 | Check cart | Check cart | Check cart | Check cart | N-channel. Replaces `NVD5117PLT4G`, which is P-channel and cannot work here. |
| **Control Card Mating Sockets (the four host headers)** | Sullins | `PPTC102LFBN-RC` (candidate) | Check cart | 2×10 Female | 4 | Check cart | Check cart | $3.46 | $3.46* | Replaces the two 2×20 sockets of the Rev 1 card; the old $3.46 is held in the subtotal until priced. Confirm mating height. |
| **E-Stop Optocoupler & Aux TVS** | Vishay / Littelfuse | `SFH615A-3` + `SMBJ28A` | [DigiKey](https://www.digikey.com/en/products/result?keywords=SFH615A-3) | DIP-4 / SMB | 1 + 1 | $0.83 + $0.35 | Check cart | $1.18 | $1.18* | **In stock** (`SMBJ28A` `~$0.20–$0.50` across vendors). |
| **Section 3 Verified Subtotal (excl. FETs and small parts)** | | | | | | | | **$219.74** | **$201.36*** | *Every part on the board, with maker numbers: [`Boost_Signal_Board_BOM.csv`](./Signal_Board/Boost_Signal_Board_BOM.csv).* |

---

## 4. Per-Module Cost Rollup (10 kW Boost Module)

| Cost Category | Verified @ Qty 1 | Verified @ Qty 10 Tier | Notes |
| :--- | ---: | ---: | :--- |
| **Section 1** — Power Silicon, Contactor & Fans (excl. 3 fuses) | $817.43 | $642.18 | **Single-module hack:** Ordering `10×` `IXFN300N20X3` drops Sec. 1 to **$793.98** (with 2 free spares). `IXFN230N20T` alt saves another `$76`. |
| **Section 2** — Ferrite Cores, Local `96 V` Caps & CT Cores (excl. 12× MKP386) | $229.92 | $218.80* | Check live DigiKey cart for `8× MKP386M515200YT4` + `4× MKP386M522100JT3` (`~$160–$200` est.). |
| **Section 3** — Signal & Gate-Drive PCB Active ICs & Sensors | $219.74 | $201.36* | Plus `~$30` passives/PCB fab + `1×` common STM32 Control Card (`~$35–$45` est.). |
| **Total Verified DigiKey Active/Core Parts (Per 10 kW Module)** | **$1,267.09** | **$1,062.34*** | **Excludes:** `12×` MKP386 film caps (`~$180` est.), `3×` fuses (`~$80` est.), local discharge relay + `10 Ω` resistor (`~$30–$50` est., parts TBD), raw copper/heatsink/wire (`~$150–$200` est.). |
| **Realistic All-In Estimated Build Cost (Per 10 kW Module)** | **~$1,650–$1,750** | **~$1,400–$1,500** | `~$0.14–$0.17 / W` for a 100% SOT-227 + busbar isolated `10 kW` (`15 kW` pk) converter. |

---

## 5. Centralized Bulk Capacitor Bank Reference (System-Wide — Major Cost Catch!)

> [!WARNING]
> **$2,200+ Bulk Cap Cost Catch (2026-11-22):** Original screw-can candidate `CDE CGH103T250X4L` (`10,000 µF / 250 V`) is **$255.82 EACH** on DigiKey (`12×` = **$3,070**!). Switching to stocked `2,200 µF / 250 V` snap-in cans on a simple busbar carrier board drops the entire `±200 V` `60 mF/rail` bank to **~$866** — saving over **$2,200** while lowering total ESR and improving cooling!

| System-Wide Bank | Manufacturer | MPN | DigiKey Link | Qty (System) | Qty 1 (USD) | Qty 10 (USD) | Est. System Total | Availability / Notes (Checked 2026-11-22) |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| **`±200 V` Split Bank (`61.6 mF`/rail) — Recommended** | Nichicon | `LLG2E222MELC50` | [DigiKey](https://www.digikey.com/en/products/result?keywords=LLG2E222MELC50) | 56 (`28`/rail) | $15.47 | Check cart | **~$866** *(less w/ 50-pc break)* | **In stock (~177+)**. `2,200 µF`, `250 VDC`, snap-in (`35×50 mm`). Replaces `$255.82` ea `CGH103T250X4L`! |
| **`96 VDC` Zero-Dump Bank (`330 mF`)** | Nichicon | `LNT2C103MSE` | [DigiKey](https://www.digikey.com/en/products/result?keywords=LNT2C103MSE) | 33 | $40.70 | Check cart | **~$1,343** *(less w/ 25-pc break)* | `10,000 µF`, `160 VDC`, screw-terminal can (or `68×` stocked `4,700 µF / 160 V` snap-ins to cut cost further). |
| **Fail-Safe Discharge Resistors (`±200 V` `25 Ω` ×2)** | TE / CGS (or equiv.) | `HSC250` series, `25 Ω` (MPN to confirm) | [DigiKey](https://www.digikey.com/en/products/result?keywords=HSC250) | 2 | Check cart | Check cart | Check cart | Changed 2026-12-09 from `100 Ω` to `25 Ω` (4x faster, `~2.1 s` to `< 48 V`): `8.0 A` / `1.6 kW` initial peak, `1,200 J` per dump. Confirm the housed resistor's short-time overload covers `1.6 kW` for `≥ 2 s`. |
| **Fail-Safe Discharge Resistor (`96 V` bank, `8.2 Ω`)** | TE / CGS (or equiv.) | `HSC250` series, `8.2 Ω` (MPN to confirm) | [DigiKey](https://www.digikey.com/en/products/result?keywords=HSC250) | 1 | Check cart | Check cart | Check cart | `12.2 A` / `1.2 kW` initial peak at `100 V`, `≤ 1,650 J`, `~2.0 s` to `< 48 V`. |
| **`NC` Discharge Relays (`±200 V` ×2, `96 V` ×1)** | TBD | TBD | — | 3 | Check cart | Check cart | Check cart | Spring-closed `NC`, `24 VDC` coil, contacts DC-rated to **make** `8 A` at `200 VDC` (rail relays) / `12.2 A` at `100 VDC` (`96 V` relay), with mirror contacts. Never asked to break current: firmware opens them only below `48 VDC`. |

---

## 6. Non-DigiKey Mechanical & Winding Raw Materials
- **Copper Busbar Stock (`C110`):** `1/8" × 1.00"` (`96 V` laminated bars), `1/8" × 3/4"` (`SW`/`C_r` straps), `1/8" × 1/2"` (`±200 V` output bars) — McMaster-Carr / OnlineMetals (`~$55–$80`/module).
- **Magnet Wire:** `2 lb` spool **`26 AWG` `MW35-C` `200 °C`** heavy-build enameled copper wire — Remington Industries / Temco (`~$35–$45`).
- **Insulation & Clamping:** `0.5 mm` (`20 mil`) Nomex 410 sheet, `8 mm` Nomex margin tape, `1.6 mm` / `3.0 mm` / `6.0 mm` `G10/FR4` sheet, `2 mil` Kapton tape (`25 mm` & `50 mm`), `4 kV` PTFE/silicone sleeving, stainless M4/M6 hardware & Belleville lock washers — McMaster-Carr (`~$30–$45`).
- **32 AWG heavy-build wire:** `25 m`, for the two tank CTs. **Thermal discs:** `4×` `95 °C` normally closed, insulated. **NTC:** `2×` `10 kΩ` B3950.
- **Heatsink:** `~250 × 300 × 45 mm` extruded aluminum heatsink (`≤ 0.13 °C/W` forced-air) — HeatsinkUSA / Wakefield-Vette (`~$65–$90`).

---

## 7. Before ordering

1. **Safe to buy now:** cores, `L_r` bobbins, CT rings and winding materials. They let you wind and measure the magnetics.
2. **After an engineer has reviewed the design:** the signal board, its parts and the power stage.
3. **Still to choose:** fans, local discharge relay, its 10 Ω resistor and thermal cut-off.
4. Steps: [build guide](./Boost_Converter_Build_Guide.md).
