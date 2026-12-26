# Solar MPPT Variant A: Complete Parts List, per Module

Status: Rev 0.3 draft (2026-12-26). Prototype, calculated only, not reviewed, never built. **Do not order in quantity yet.** Assembly: [build guide](./Solar_MPPT_Build_Guide.md).

- **Board parts** (sections 1 and 2) are generated from the circuit by `Netlists/make_bom.py`. For ordering, use [`power_card_bom.csv`](./Netlists/power_card_bom.csv) and [`control_card_bom.csv`](./Netlists/control_card_bom.csv).
- **Prices** are from JLCPCB's public parts search on 2026-12-25 and 26, each at 500 pieces, before shipping, duty and assembly. Small quantities cost more.
- **Not chosen** means no part is selected. **Unchecked** means a part is named but no price or stock was found. Nothing is guessed.
- **You wind nothing.** All four inductors and the CAN filter are bought ready-made.

## 1. Power card

<!-- power start -->
| Qty | Value | Part | LCSC | Package | USD each | USD | Where | Note |
| ---: | :--- | :--- | :--- | :--- | ---: | ---: | :--- | :--- |
| 2 | 10uH 31A sat | Fangcheng FC-SE2918-100M-28A | C3037600 | 2918 | 1.2732 | 2.546 | L1A, L1B | bought ready-made; confirm saturation at 100 C |
| 6 | 4.7uF 100V X7S 1210 | TDK C3225X7S2A475KT000N | C342614 | 1210 | 0.2926 | 1.756 | C2, C3, C4, C5, C6, C7 |  |
| 1 | 15A 500V fuse | Littelfuse 0505015.MXP | C3165450 | 6.3 x 32 mm | 1.6442 | 1.644 | F1 | only 32 in stock; confirm DC breaking rating; holder not chosen |
| 1 | STPS30150CG | ST STPS30150CG-TR | C74219 | D2PAK | 1.4383 | 1.438 | D1 | NO STOCK when checked; STPS20150CG-TR C222195 fits, 0.2 W hotter |
| 2 | 10uF 250V film | Faratronic C222E106K90C000 | C328801 | through-hole | 0.6358 | 1.272 | C14, C15 | confirm 4.2 A RMS at 120 kHz |
| 1 | BSC093N15NS5 | Infineon BSC093N15NS5 | C454270 | TDSON-8 | 0.9692 | 0.969 | Q1 |  |
| 5 | 220nF 250V X7R | YAGEO CC1210KKX7RYBB224 | C326671 | 1210 | 0.1315 | 0.657 | C1, C10, C11, C12, C13 |  |
| 1 | BSC040N10NS5 | Infineon BSC040N10NS5 | C534334 | TDSON-8 | 0.4740 | 0.474 | Q_IN |  |
| 2 | 5.0SMDJ100A | Liown 5.0SMDJ100A | C2990383 | SMC | 0.2125 | 0.425 | CR4, CR5 |  |
| 4 | 169k 0.1% 1206 | YAGEO RT1206BRD07169KL | C870447 | 1206 | 0.0658 | 0.263 | R19, R20, R22, R23 |  |
| 1 | SMDJ70A | TWGMC SMDJ70A | C4154738 | SMC | 0.1522 | 0.152 | CR1 |  |
| 1 | UCC27524ADR | TI UCC27524ADR | C185857 | SOIC-8 | 0.1417 | 0.142 | U_DRV |  |
| 1 | 2x12 2.54 mm socket | LXWCONN 254PM-2x12P-V | C53202169 | 2x12, 2.54 mm | 0.1409 | 0.141 | J_HDR |  |
| 2 | 249k 0.1% 1206 | YAGEO RT1206BRD07249KL | C870574 | 1206 | 0.0605 | 0.121 | R25, R26 |  |
| 1 | 100uF 160V | Aishi EGW2CM101W20OT | C106374 | through-hole | 0.1166 | 0.117 | C16 |  |
| 1 | 10uF 50V | Samsung CL31B106KBHNNNE | C89632 | 1206 | 0.0644 | 0.064 | C19 |  |
| 3 | 10.0k 0.1% | YAGEO RT0603BRD0710KL | C95204 | 0603 | 0.0203 | 0.061 | R21, R24, R27 |  |
| 2 | 2k 2W 2512 | Ever Ohms CRH2512J2K00E04Z | C175463 | 2512 | 0.0287 | 0.057 | R4, R5 |  |
| 2 | NTC 10k | Murata NCP18XH103F03RB | C13564 | 0603 | 0.0259 | 0.052 | RT_CASE, RT_L |  |
| 1 | 5.1 2W 2512 | Ever Ohms CRH2512F5R10E04Z | C175234 | 2512 | 0.0515 | 0.051 | R12 |  |
| 1 | 2.00m 1% 3W 2512 | Milliohm HoLLR2512-3W-2mR-1% | C2994640 | 2512 | 0.0476 | 0.048 | R1 |  |
| 1 | BSS123 | LRC LBSS123LT1G | C8491 | SOT-23 | 0.0218 | 0.022 | Q_OFF |  |
| 1 | B5819W | Changjing B5819W SL | C8598 | SOD-123 | 0.0177 | 0.018 | CR3 |  |
| 1 | BZT52C15 | Changjing BZT52C15 | C2104 | SOD-123 | 0.0157 | 0.016 | CR2 |  |
| 1 | 4.7nF 250V | YAGEO CC0805KRX7RYBB472 | C107168 | 0805 | 0.0128 | 0.013 | C8 |  |
| 2 | 33k 1206 | UNI-ROYAL 1206W4F3302T5E | C18004 | 1206 | 0.0045 | 0.009 | R13, R14 |  |
| 1 | 470pF 250V C0G | YAGEO CC0805JRNPOYBN471 | C277525 | 0805 | 0.0088 | 0.009 | C9 |  |
| 6 | 10k | UNI-ROYAL 0603WAF1002T5E | C25804 | 0603 | 0.0014 | 0.008 | R6, R7, R8, R11, R15, R16 |  |
| 1 | BAV99 | Nexperia BAV99,215 | C2500 | SOT-23 | 0.0080 | 0.008 | D_PUMP |  |
| 1 | MMBT3904 | Changjing MMBT3904 | C20526 | SOT-23 | 0.0079 | 0.008 | Q_INV |  |
| 2 | 1nF C0G | YAGEO CC0603JRNPO9BN102 | C106246 | 0603 | 0.0039 | 0.008 | C20, C21 |  |
| 1 | 1 0805 | UNI-ROYAL 0805W8F100KT5E | C25271 | 0805 | 0.0060 | 0.006 | R10 |  |
| 1 | 1uF 25V | Samsung CL10B105KA8NNNC | C29936 | 0603 | 0.0053 | 0.005 | C17 |  |
| 1 | 4.7 0805 | UNI-ROYAL 0805W8F470KT5E | C17675 | 0805 | 0.0052 | 0.005 | R9 |  |
| 1 | 100nF | YAGEO CC0603KRX7R9BB104 | C14663 | 0603 | 0.0042 | 0.004 | C18 |  |
| 1 | 100pF C0G | YAGEO CC0603JRNPO9BN101 | C14665 | 0603 | 0.0039 | 0.004 | C22 |  |
| 2 | 6.8k | UNI-ROYAL 0603WAF6801T5E | C23212 | 0603 | 0.0016 | 0.003 | R17, R18 |  |
| 1 | 2.20k 1% | UNI-ROYAL 0603WAF2201T5E | C4190 | 0603 | 0.0015 | 0.002 | R28 |  |
| 1 | 1k | UNI-ROYAL 0603WAF1001T5E | C21190 | 0603 | 0.0015 | 0.002 | R29 |  |
| 1 | 22 | UNI-ROYAL 0603WAF220JT5E | C23345 | 0603 | 0.0014 | 0.001 | R2 |  |
| 1 | 4.7k | UNI-ROYAL 0603WAF4701T5E | C23162 | 0603 | 0.0014 | 0.001 | R3 |  |
| 1 | Panel + lead | **not chosen** |  |  | unchecked |  | J_PVP | NOT CHOSEN: 30 A terminal or solder pad |
| 1 | Panel - lead | **not chosen** |  |  | unchecked |  | J_PVN | NOT CHOSEN: 30 A terminal or solder pad |
| 1 | LV_BUS+ (96 V) | **not chosen** |  |  | unchecked |  | J_BUSP | NOT CHOSEN: 10 A terminal or solder pad |
| 1 | LV_BUS- | **not chosen** |  |  | unchecked |  | J_BUSN | NOT CHOSEN: 10 A terminal or solder pad |

**73 parts, 45 lines, $12.60 in priced parts.**
<!-- power end -->

## 2. Control card

<!-- control start -->
| Qty | Value | Part | LCSC | Package | USD each | USD | Where | Note |
| ---: | :--- | :--- | :--- | :--- | ---: | ---: | :--- | :--- |
| 1 | STM32G474CBT6 | ST STM32G474CBT6 | C730123 | LQFP-48 | 2.9697 | 2.970 | U1 |  |
| 1 | F2412S-2WR3 | EVISUN F2412S-2WR3 | C22395030 | SIP, 19.7 x 7 mm | 1.0689 | 1.069 | U_ISO | only 80 in stock; isolation rating needs the engineer |
| 1 | CA-IS3050W | Chipanalog CA-IS3050W | C970940 | SOIC-16 wide | 0.7208 | 0.721 | U_CAN |  |
| 1 | TPS560430XFDBV | TI TPS560430XFDBVR | C523980 | SOT-23-6 | 0.5165 | 0.516 | U_5V |  |
| 1 | ACT45B-510-2P | TDK ACT45B-510-2P-TL003 | C76584 | 4.5 x 3.2 mm | 0.2893 | 0.289 | L_CAN |  |
| 1 | 5.0SMDJ24A | Brightking 5.0SMDJ24A/TR13 | C522681 | SMC | 0.2763 | 0.276 | CR1 |  |
| 3 | 10uF 50V | Samsung CL31B106KBHNNNE | C89632 | 1206 | 0.0644 | 0.193 | C1, C2, C10 |  |
| 1 | SM24CANB | Littelfuse SM24CANB-02HTG | C151237 | SOT-23 | 0.1476 | 0.148 | D_CAN |  |
| 1 | 22uF 25V 1210 | CCTC TCC1210X7R226K250MT | C49118556 | 1210 | 0.1094 | 0.109 | C5 |  |
| 1 | TPS54202DDC | TI TPS54202DDCR | C191884 | SOT-23-6 | 0.0981 | 0.098 | U_3V3 |  |
| 1 | TLP293(GB) | Toshiba TLP293(GB-TPL,E | C77656 | SO-4 | 0.0893 | 0.089 | U_KA |  |
| 2 | 22uF 10V | CCTC TCC0805X7R226M100FT | C53133025 | 0805 | 0.0380 | 0.076 | C13, C14 |  |
| 4 | 499 0.1% | Fenghua TD03G4990BT | C666886 | 0603 | 0.0190 | 0.076 | R10, R11, R12, R13 |  |
| 17 | 100nF 50V | YAGEO CC0603KRX7R9BB104 | C14663 | 0603 | 0.0042 | 0.071 | C3, C4, C6, C7, C8, C11, C12, C17, C18, C19, C20, C21, C23, C26, C29, C30, C31 |  |
| 1 | SMBJ28A | Littelfuse SMBJ28A | C178227 | SMB | 0.0641 | 0.064 | CR2 |  |
| 1 | 2x12 2.54 mm plug, underside | HanElectricity 2541WV-2x12P | C5383110 | 2x12, 2.54 mm | 0.0543 | 0.054 | J_HDR | fit on the UNDERSIDE |
| 1 | 24 MHz 8 pF 105 C 3225 | SCTF SX3B24.000F0810G30 | C7302029 | 3225 | 0.0538 | 0.054 | Y1 |  |
| 1 | 18uH 1.1A | Sunlord SWPA4030S180MT | C96895 | 4 x 4 mm | 0.0440 | 0.044 | L_5V | bought ready-made |
| 1 | 10uH 1.5A | Sunlord SWPA4030S100MT | C38117 | 4 x 4 mm | 0.0336 | 0.034 | L_3V3 | bought ready-made |
| 1 | 1A 63V 1206 | JDT JFC1206-1100FS | C136343 | 1206 | 0.0316 | 0.032 | F1 |  |
| 1 | 191k 0.1% | YAGEO RT0603BRD07191KL | C861179 | 0603 | 0.0254 | 0.025 | R14 |  |
| 1 | 33.2k 0.1% | YAGEO RT0603BRD0733K2L | C705767 | 0603 | 0.0237 | 0.024 | R16 |  |
| 1 | 40.2k 0.1% | Fenghua TD03G4022BT | C667101 | 0603 | 0.0179 | 0.018 | R15 |  |
| 10 | 10k | UNI-ROYAL 0603WAF1002T5E | C25804 | 0603 | 0.0014 | 0.014 | R3, R8, R18, R19, R20, R21, R22, R25, R26, R27 |  |
| 1 | Ferrite 600R | Murata BLM18KG601SN1D | C85833 | 0603 | 0.0135 | 0.013 | FB1 |  |
| 1 | 2.2uF 25V | YAGEO CC0805KKX7R8BB225 | C277470 | 0805 | 0.0119 | 0.012 | C9 |  |
| 2 | 1uF | Samsung CL10B105KA8NNNC | C29936 | 0603 | 0.0053 | 0.011 | C16, C22 |  |
| 1 | LED red | Kento KT-0603R | C2286 | 0603 | 0.0077 | 0.008 | CR4 | rated to 85 C; may fade in a hot box |
| 1 | 1N4148W | Changjing 1N4148W | C2099 | SOD-123 | 0.0076 | 0.008 | CR3 |  |
| 2 | 10pF C0G | YAGEO CC0603JRNPO9BN100 | C106245 | 0603 | 0.0030 | 0.006 | C24, C25 |  |
| 1 | 6.8k 1206 | UNI-ROYAL 1206W4F6801T5E | C26034 | 1206 | 0.0046 | 0.005 | R4 |  |
| 1 | 1nF C0G | YAGEO CC0603JRNPO9BN102 | C106246 | 0603 | 0.0039 | 0.004 | C27 |  |
| 1 | 56pF C0G | YAGEO CC0603JRNPO9BN560 | C107053 | 0603 | 0.0038 | 0.004 | C15 |  |
| 1 | 47k | UNI-ROYAL 0603WAF4702T5E | C25819 | 0603 | 0.0033 | 0.003 | R17 |  |
| 1 | 10nF | YAGEO CC0603KRX7R9BB103 | C100042 | 0603 | 0.0033 | 0.003 | C28 |  |
| 2 | 22.1k 1% | UNI-ROYAL 0603WAF2212T5E | C25961 | 0603 | 0.0016 | 0.003 | R2, R7 |  |
| 2 | 100k 1% | UNI-ROYAL 0603WAF1003T5E | C25803 | 0603 | 0.0015 | 0.003 | R6, R23 |  |
| 1 | 470 | UNI-ROYAL 0603WAF4700T5E | C23179 | 0603 | 0.0018 | 0.002 | R5 |  |
| 1 | 88.7k 1% | UNI-ROYAL 0603WAF8872T5E | C23258 | 0603 | 0.0017 | 0.002 | R1 |  |
| 1 | 1.5k | UNI-ROYAL 0603WAF1501T5E | C22843 | 0603 | 0.0015 | 0.002 | R9 |  |
| 1 | 22 | UNI-ROYAL 0603WAF220JT5E | C23345 | 0603 | 0.0014 | 0.001 | R24 |  |
| 1 | M12 5-pin A-coded | see box and wiring list |  | 5 wire pads | unchecked |  | J_CABLE | the M12 connector sits in the box wall |
| 1 | 1x7 test pads (LIVE at panel potential) | no part: bare pads |  | 1x7 pads | 0.0000 | 0.000 | J_SWD | LIVE at panel potential |

**78 parts, 43 lines, $7.15 in priced parts.**
<!-- control end -->

## 3. Box, connectors and wire

| Qty | Item | Part | Status |
| ---: | :--- | :--- | :--- |
| 1 | Sealed aluminium box, IP66 | Candidate: Hammond `1590Z150`, 221 × 120.5 × 80 mm outside | **Not chosen:** the boards are not drawn, so the fit is unknown. Price unchecked |
| 1 | Lid gasket | Supplied with the candidate box | Material differs between listings: check |
| 1 | Pressure vent, screw-in, IP67 | | **Not chosen** |
| 1 set | Panel connectors, box-mounted, 6 mm² / 10 AWG | Candidate: Stäubli `PV-ADBP4-S2/6-UR` (`32.0078P0001-UR`) and `PV-ADSP4-S2/6-UR` (`32.0079P0001-UR`) | Numbers from catalogue copies: confirm. **Must match the maker of your panel's plugs.** Price unchecked |
| 1 | 96 V connector or cable glands, 2 wires | | **Not chosen. Must not mate with the panel connectors** |
| 1 | M12 connector, 5-pin male, A-coded, with 0.5 m wires | Candidate: Phoenix Contact `1671111` (`SACC-E-M12MS-5CON-PG9/0,5`) | IP rating and price unchecked |
| 1 | M12 cap, for transport and storage | | **Not chosen** |
| 1 | Fuse holder or clips, 6.3 × 32 mm, 15 A, 500 V, for the power card | | **Not chosen** |
| 1 | Electrically insulating thermal pad, under the power card | | **Not chosen:** thickness and size depend on the board layout |
| 4+ | Stainless screws, lock washers and spacers for the power card | | Sizes depend on the board layout |
| 2+ | Insulating spacers between the boards | | Height depends on the header and the tallest part |
| 1 | Earth stud, stainless, with lug and star washer | | Size to suit the earth wire |
| 1 set | Stainless mounting bracket, at least 30 mm air gap to the panel | | **Not chosen; depends on the panel frame** |
| ~0.5 m | Panel wire inside the box, 6 mm² / 10 AWG, PV-rated | | Length depends on the box. Price unchecked |
| ~0.5 m | 96 V wire inside the box, 2.5 mm² / 14 AWG, 105 °C or better | | Same |
| 1 | Label: "Do not open or unplug while the panel is lit or the 96 V breaker is closed" | | Make |
| 1 | Conformal coating, small amount | | **Not chosen.** Keep off connectors and thermal areas |

## 4. Shared by the whole roof cable, not per module

| Item | Status |
| :--- | :--- |
| DC surge arrester at the cabinet, and at any roof junction box | **Not chosen: engineer's choice.** It must accept 125 V DC or more continuously. The 12, 24, 48 and 75 V types found are too low |
| DC breaker for the cable, rated for DC at 125 V or more | **Not chosen:** size depends on the number of modules |
| 24 V, keep-alive and CAN cable, 120 Ω plug for each end | Wire size: 2.5 mm² for the 24 V pair with 32 modules over 64 m |
| 96 V roof cable and taps | Electrician's choice; size depends on the number of modules and length |

## 5. Cost

- **Board parts: about $19.75 per module** at 500 pieces.
- **Not known:** two circuit boards, assembly, everything in sections 3 and 4.
- **Planning assumption only, not a quote:** $45–65 complete at 500, clearly more for the first few.

## 6. Check before ordering

1. `D1` had no stock. `STPS20150CG-TR` (C222195, $1.53, 98 in stock) fits the same pads with about 0.2 W more loss.
2. The fuse: distributors list 500 V DC, but disagree on its breaking rating. Read the maker's datasheet.
3. Film capacitors: at least 4.2 A RMS each at 120 kHz and 95 °C. The listed part is polyester; polypropylene runs cooler.
4. The inductor maker's saturation curve at 100 °C.
5. Buy Infineon transistors from an authorised seller: copies are sold under the same number.
6. **Panel model:** the parts fit one panel up to 600 W and below 70 V in the coldest weather. The owner has not named the panel yet.
