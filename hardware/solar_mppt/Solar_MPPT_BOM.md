# Solar MPPT Variant A: Parts and Cost

Status: Rev 0.1 draft (2026-12-25). Main parts only; the full list comes with the netlists. **Do not order yet.**

Prices and stock are from JLCPCB's public parts search on 2026-12-25, unit price at 500 pieces, before shipping, duty and assembly. They change daily. DigiKey and Mouser could not be reached. **Unchecked** means no price was found, and none is guessed.

## Power card

| Part | Type | LCSC | Qty | USD each | USD | Stock |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: |
| `Q1` | Infineon `BSC093N15NS5` | C454270 | 1 | 0.97 | 0.97 | 8,807 |
| `Q_IN` | Infineon `BSC040N10NS5` | C534334 | 1 | 0.47 | 0.47 | 47,072 |
| `D1` | ST `STPS30150CG-TR` | C74219 | 1 | 1.44 | 1.44 | **0** |
| `L1a`, `L1b` | `FC-SE2918-100M-28A`, 10 µH, 32 A sat. | C3037600 | 2 | 1.27 | 2.55 | 2,214 |
| `C_IN` | TDK `C3225X7S2A475KT000N`, 4.7 µF 100 V | C342614 | 6 | 0.29 | 1.76 | 1,497 |
| `C_OUT` film | Faratronic `C222E106K90C000`, 10 µF 250 V | C328801 | 2 | 0.64 | 1.27 | 476 |
| `C_OUT` electrolytic | Aishi `EGW2CM101W20OT`, 100 µF 160 V | C106374 | 1 | 0.12 | 0.12 | 38,430 |
| Fast bypass | Yageo `CC1210KKX7RYBB224`, 220 nF 250 V | C326671 | 4 | 0.13 | 0.53 | 852 |
| Output clamps | `5.0SMDJ100A` | C2990383 | 2 | 0.21 | 0.43 | 2,077 |
| Input clamp | `SMDJ70A` | C4154738 | 1 | 0.15 | 0.15 | 1,624 |
| Shunt | 2 mΩ, 3 W, 2512 | C2994640 | 1 | 0.05 | 0.05 | 110,994 |
| Fuse | Littelfuse `0505015.MXP`, 15 A 500 V | C3165450 | 1 | 1.64 | 1.64 | **32** |
| Gate driver | TI `UCC27524ADR` | C185857 | 1 | 0.14 | 0.14 | 71,427 |
| Temperature sensors | Murata `NCP18XH103F03RB` | C13564 | 2 | 0.03 | 0.05 | 617,670 |
| Header socket | 2 × 12 | C53202169 | 1 | 0.14 | 0.14 | 1,283 |
| **Subtotal** | | | | | **11.71** | |

## Control card

| Part | Type | LCSC | Qty | USD each | USD | Stock |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: |
| Controller | ST `STM32G474CBT6` | C730123 | 1 | 2.97 | 2.97 | 410 |
| Isolated CAN | Chipanalog `CA-IS3050W` | C970940 | 1 | 0.72 | 0.72 | 3,315 |
| Isolated supply | `F2412S-2WR3` (EVISUN) | C22395030 | 1 | 1.07 | 1.07 | **80** |
| 5 V and 3.3 V bucks | TI `TPS54202DDCR` | C191884 | 2 | 0.10 | 0.20 | 82,130 |
| Optocoupler | Toshiba `TLP293(GB-TPL,E` | C77656 | 1 | 0.09 | 0.09 | 35,609 |
| Crystal | 24 MHz, −40 to +85 °C | C5160135 | 1 | 0.09 | 0.09 | 2,023 |
| CAN surge clamp | Littelfuse `SM24CANB-02HTG` | C151237 | 1 | 0.15 | 0.15 | 11,842 |
| CAN filter | TDK `ACT45B-510-2P-TL003` | C76584 | 1 | 0.29 | 0.29 | 52,225 |
| 24 V clamp | Littelfuse `SMBJ28A` | C178227 | 1 | 0.06 | 0.06 | 26,339 |
| **Subtotal** | | | | | **5.64** | |

## Not priced (unchecked)

Small resistors, capacitors, diodes and buck inductors · header plug · two circuit boards · assembly and test · sealed aluminium box, seals, vent, thermal pad · panel connectors · 96 V connector · M12 connectors · mounting hardware.

## Cost per panel

- **Main electronic parts: about $17.35 per module** at 500 pieces, from the prices above.
- **Everything unpriced will probably cost more than the electronics,** mostly the box, connectors and assembly.
- **Planning assumption only, not a quote:** $45–65 complete at 500, clearly more for the first few. Get quotes for the box and assembly before relying on it.
- Not included: gateway, one roof cable tap per panel, certification.

## Where the money goes

- Using the `CB` instead of the `CE` controller saves $12.56, and the CAN chip about $11.94 against the project's usual part.
- Combining both boards into one would save a board and a connector, but ends the swappable power card.

## Check before ordering

1. `D1` had no stock. `STPS20150CG-TR` (C222195, $1.53, 98 in stock) fits the same pads with about 0.2 W more loss.
2. The fuse's interrupting rating in DC at 108 V, and its current rating at 90 °C.
3. Film capacitors: at least 4.2 A RMS each at 120 kHz and 95 °C. The listed part is polyester; polypropylene runs cooler.
4. The inductor maker's saturation curve at 100 °C.
5. Buy Infineon transistors from an authorised seller: copies are sold under the same number.
