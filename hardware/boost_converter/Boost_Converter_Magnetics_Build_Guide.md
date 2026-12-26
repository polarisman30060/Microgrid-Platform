# 10 kW 2-Phase FB-LLC Boost — DIY Transformer (`T1`/`T2`) & Resonant Inductor (`L_r`) Build Guide

Status: Rev 0.2 draft (2026-12-26). **Calculated only. Nothing has been wound or measured.** Sizes and fit checks: [`windings.json`](./Magnetics/windings.json), made by [`make_windings.py`](./Magnetics/make_windings.py).

> **Changed in Rev 0.2. Do not wind from Rev 0.1: it does not fit.** The bobbin leaves 74.8 mm to wind in, not 80 mm.
>
> | | Rev 0.1 | Rev 0.2 |
> | :--- | :--- | :--- |
> | Primary rope | 4 ropes of 30 strands (needs ~82 mm) | **3 ropes of 40**, same copper (~70 mm) |
> | Secondary rope, each half | 25 strands (~76 mm) | **22 strands** (~71 mm), about 14% more secondary copper loss |
> | Bobbin opening | 28.5 × 30.5 mm | **29.0 × 31.2 mm**; the largest cores TDK allows would have jammed |
> | `L_r` conductor | Flat transformer ribbon (needs ~39 mm) | **4 ropes of 30, stacked 2 × 2** (~21 of 33 mm) |
> | Leads | Not stated | Through slots in the flanges, so the barrier is never cut |

---

## 1. Why this shape

- Each winding fits in one layer, which keeps high-frequency copper loss low.
- 26 AWG strands are thinner than the skin depth at 45 kHz (0.311 mm).
- Expected loss is about 20 W per transformer at 5 kW: 6 W in the core, 6 W in the primary, 8 W in the secondary. This is an estimate that ignores part of the high-frequency loss.
- One 2 lb spool of 26 AWG winds both transformers and both inductors.

---

## 2. Materials & Workshop Tools Needed (For `1×` `10 kW` Module = `2×` `T1/T2` + `2×` `L_r1/L_r2`)

| Item | Qty | Specification |
| :--- | :---: | :--- |
| **Main Transformer Cores (`T1`, `T2`)** | `4` halves (`2` pairs) | **TDK/Epcos `B67345B0001X087` (`U93/76/30`, `N87` U-half!)** — leg `28 × 30 mm`, U-U window `37 × 96 mm` *(Alt: Ferroxcube `U93/76/30-3C94`)* |
| **External `L_r` Cores (`L_r1`, `L_r2`)** | `4` halves (`2` pairs) | **TDK/Epcos `B66335G0000X187` (`E55/28/21`, `N87`, `A_e = 353 mm²`)** — ungapped; gap set with shims |
| **Magnet Wire** | `2 lb` spool (~`800 m`) | **`26 AWG` Heavy-Build `200 °C` (`NEMA MW35-C`)** magnet wire (solder-strippable or chemical/abrasive strip) |
| **`L_r` Bobbins** | `2` | TDK `B66252B0000M001`, for `E55/28/21` |
| **Tank CT Cores** | `2` | TDK `B64290L0048X087` ring, plus `25 m` of `32 AWG` heavy-build wire |
| **Bobbin & Clamping Stock** | `1` sheet each | **`1.6 mm`, `3.0 mm` & `6.0 mm` `G10/FR4` fiberglass sheet** + `1.5 mm` FR4/Nomex gap shim stock |
| **Reinforced Insulation** | `1` roll each | **`0.5 mm` (`20 mil`) Nomex 410** paper + **`2 mil` (`50 µm`) Kapton tape** (`25 mm` & `50 mm` widths) + **`8 mm` Nomex margin tape** |
| **Secondary Lead Sleeving** | `2 m` | **`4 kV`-rated PTFE (Teflon) or silicone/fiberglass sleeving** (`4–5 mm` ID) for `SEC_A`, `CT`, `SEC_B` exits |
| **Terminations & Clamping** | Lot | M4/M6 heavy copper crimp ring lugs (`16 mm²` / `6 AWG` for Pri, `4 mm²` / `12 AWG` for Sec), **non-magnetic stainless M6 threaded rod** (outside core!), high-temp epoxy (`3M DP460` / `JB Weld`), `95 °C` `NC` thermal snap discs |
| **Test Tools** | — | Handheld **LCR meter** capable of `10 kHz` or `100 kHz` (e.g., `DE-5000` / `Hantek`), solder pot (or `400 °C` iron + flux) for tinning `26 AWG` bundles, cordless drill for rope twisting |

---

## 3. Transformer (`T1` and `T2`): 6 turns to 13 + 13 turns

![T1 finished](./Magnetics/T1_assembled.png)
![T1 build order](./Magnetics/T1_exploded.png)
![T1 section](./Magnetics/T1_section.png)

| Winding | Rope | Cut | Across the bobbin |
| :--- | :--- | :--- | :--- |
| Primary, 6 turns | 3 ropes of 40 strands, flat side by side | 3 × 1.5 m | ~70 of 74.8 mm |
| `SEC1`, 13 turns | 22 strands | 3.2 m | ~71 of 74.8 mm, together with `SEC2` |
| `SEC2`, 13 turns | 22 strands | 3.2 m | Shares the layer |

**Wind a short trial of each rope first.** Hand-twisted ropes vary. The primary rope should be about 3.7 mm across (reject over 3.9), the secondary about 2.7 mm (reject over 2.8).

1. **Bobbin.** Make a tube from 3 mm G10: **29.0 × 31.2 mm inside, 35.0 × 37.2 mm outside, 94 mm tall.** Test it on all four core halves; it must slide freely. Do not thin the wall: it keeps the copper away from the hot field at the core gap.
2. **Flanges.** Glue a 66 × 68 mm flange of 1.6 mm G10 on each end. In the left and right edge of each flange, cut a slot 20 mm wide from the rim to the tube. Left and right are the two faces that the core does not cover.
3. **Margins.** Wrap 8 mm margin tape against each flange, as thick as the winding. Leave gaps at the slots for the leads. This leaves **74.8 mm** to wind in.
4. **Ropes.** Twist each rope about one turn per 25–30 mm. Lay the three primary ropes flat side by side and wrap them with one layer of Kapton.
5. **Primary.** Bring the start in through the **left slot of the bottom flange**, in sleeving. Wind 6 turns side by side towards the top. Leave through the left slot of the top flange. Tape down.
6. **Barrier.** One full turn of 0.5 mm Nomex with 15 mm overlap, then three full layers of 2 mil Kapton. **Every layer reaches from flange to flange. Never cut it to let a wire through.**
7. **Secondary.** Mark the ropes `SEC1` (red) and `SEC2` (black). Build up the margins again. Wind both together, side by side, 13 turns **in the same direction**, bottom to top. All four ends use the **right** slots, in 4 kV sleeving that starts under the tape.
8. **Outer wrap.** Two layers of Kapton, one of Nomex. Fix the 95 °C disc on the outside, never on bare copper.
9. **Ends.** Tin each rope until every strand is soldered, then fit lugs. Missed strands cause extra heating.
10. **Centre tap.** Join `SEC1` **end** + `SEC2` **start** in one lug.
11. **Core.** Slide the bobbin on one leg. Put a **1.52 mm shim in both leg joints**.
12. **Clamp** with two 120 × 110 mm plates of 6 mm G10 and four M6 stainless rods **outside** the core. A bolt through the window acts as a shorted turn and overheats. Tighten gently; ferrite cracks.

| Lead | Goes to |
| :--- | :--- |
| Primary start | `L_r1` (phase 2: `L_r2`) |
| Primary end | `SW_B` (phase 2: `SW_D`) |
| `SEC1` start | `SEC_A` |
| `SEC1` end + `SEC2` start | Centre tap, `HV_MID` |
| `SEC2` end | `SEC_B` |

### Measure it

| Test | How | Expect |
| :--- | :--- | :--- |
| Magnetising inductance | LCR on the primary, secondaries open | **12.50 µH ± 2%.** Thicker shim lowers it; trim with 0.1 mm pieces |
| Turns ratio | 10 Vpp, 45 kHz on the primary | 21.7 Vpp on each half |
| Polarity | Same, `SEC_A` to `SEC_B` | 43.3 Vpp. If near 0 V, one half is reversed |
| Insulation | 1000 V tester: primary to secondary, each winding to core | Over 100 MΩ |

The insulation tester does not prove the 4 kV barrier. A test shop must do the withstand test.

---

## 4. Resonant inductor (`L_r1` and `L_r2`): 3 turns

![L_r finished](./Magnetics/L_r_assembled.png)
![L_r build order](./Magnetics/L_r_exploded.png)
![L_r section](./Magnetics/L_r_section.png)

1. Use the TDK `B66252B0000M001` bobbin and cut off its 14 pins.
2. Cut **four ropes of 30 strands, 1.0 m each**. Stack them **2 wide by 2 deep** and wrap with one layer of Kapton. The square bundle is about 6.5 mm. The transformer's flat ribbon does not fit this core.
3. Wind 3 turns, evenly spaced. Bring both ends out on the open side. Hold with two layers of Kapton.
4. Fit the core with the **same shim under all three legs**, starting at about 2.0 mm.
5. **Trim against the finished transformer.** Connect it in series with `T1` on the real bars, with `C_r` replaced by a short copper strap. Short `SEC_A`, the centre tap and `SEC_B` together. Measure at the bridge terminals.
6. Change the shims until the **whole loop reads 2.08 µH ± 1.5%** (2.05–2.11). Thicker shims lower it. Expect 1.0–3.5 mm.
7. Glue the shims, clamp with two 80 × 30 mm G10 plates and two M6 rods outside the core, and measure again. Fit a 95 °C disc.
8. Repeat for phase 2. The two loops must agree within 1.5%.
9. **Remove the straps and the short.**

`T1` and the bars alone should read about 0.8–1.3 µH. If they read more than 1.6 µH, stop: too little is left for `L_r`.

---

## 5. Tank current transformers: 200 turns

![CT finished](./Magnetics/CT_assembled.png)
![CT build order](./Magnetics/CT_exploded.png)
![CT section](./Magnetics/CT_section.png)

1. Load 11 m of 32 AWG heavy-build wire on a small shuttle.
2. Wind 200 turns in one layer round the TDK `B64290L0048X087` ring. Count in tens. Leave a 30° gap between start and end.
3. Cover with four layers of Kapton. Solder on flexible leads and mark the start.
4. Pass the primary's three ropes through the hole **once**, together, in 4 kV sleeving.

Expect about 110 mH ± 25% and 4.8 Ω ± 15%. **Never run the converter with a CT unplugged.**

TDK is withdrawing this ring: last orders are 2027-03-19. Buy spares, or choose a replacement before then.
