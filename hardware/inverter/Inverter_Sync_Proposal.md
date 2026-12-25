# Inverter 60 Hz Sync: Proposal

Status: proposal (2026-12-25), for the open punchlist item. Calculated, partly simulated, not tested.

## Summary

Every inverter keeps its own 60 Hz clock and only *corrects* it from a shared pulse. If pulses stop, output continues while another module takes over.

| Item | Proposal |
| :--- | :--- |
| Wire | One twisted pair to all modules in a group, 120 Ω at both ends |
| Transceiver | Isolated CAN type, `ISO1042DWV`, on the signal board. **Pulses only, no CAN messages** |
| Pulse | One per 60 Hz cycle. Its leading edge marks L1's rising zero crossing |
| Width | 100 µs + 20 µs × sender's rank (0–7) |
| Phase error allowed | **0.1° (4.6 µs) target, 0.25° (12 µs) limit** in normal running |
| Group size | Up to 5 modules for a 100 A panel; format allows 8 |

## Why not the timer's own sync pulse

The `HRTIM1_SCOUT` pulse is about 94 ns. That is too short to send reliably between cabinets and carries no identity. The same two pins have ordinary timer functions, so the card does not change:

| Pin | Use | Source |
| :--- | :--- | :--- |
| `PB1` `SYNC_OUT` | `TIM3_CH4`, any width | STM32G474 datasheet, alternate-function table |
| `PB6` `SYNC_IN` | `TIM8_CH1`, captures both edges | Same |

Firmware must set `UCPD1_DBDIS` early, or `PB6` gets a pull-down (see the card pinout). PWM carriers need not be aligned.

**Why a CAN transceiver:** several can share one pair without damage if two send at once; an unplugged one stays silent; and it releases the line by itself if held on for 1.2–3.8 ms. Its delay is roughly 0.2 µs, small against 4.6 µs.

## Allowed phase error

Paralleled modules need a firmware "virtual resistance" of 0.25 Ω each to share load.

| Phase error | Current circulating between two modules |
| ---: | ---: |
| 0.1° | 0.4 A [calculated] |
| 0.25° | 1.0 A [calculated] |
| 1° | 3.9 A [simulated] |
| 1°, with only 0.05 Ω | 16 A [simulated] |

- Voltage sensors that differ by 0.5% add about 1.1 A, so calibrate them.
- The virtual resistance lowers the output by 5 V at 20 A. A slow CAN trim restores it.
- This sharing needs no fast messages, so the undefined 20 ms CAN sharing command can go.

## Receiving

- Accept a pulse only if its width matches a valid rank within ±8 µs. Once locked, also require it within ±200 µs of the expected time.
- Correct phase by at most 0.1° per cycle. Never jump.
- `Sync_Locked` = 10 good pulses in a row within 0.25°.
- The sender listens to its own pulse to prove the wire works.

## If the master fails

Rank is set at commissioning; the lowest running rank is master.

1. Pulses stop. Every module carries on from its own clock.
2. Rank *r* takes over after 6 + 3*r* silent cycles: rank 1 after 150 ms, rank 4 after 300 ms.
3. Clocks 40 ppm apart drift only 0.26° in 300 ms [calculated].
4. The new master sends from the phase it already has, so nothing jumps.
5. A repaired module rejoins as a follower. It does not take the role back while running.

In simulation, one of two modules sharing 30 A dropped out. The other took the full load at 40 A peak without tripping, and the output settled at 113 V before any trim. The remaining modules must have room for the load, or the Coordinator must shed some.

## Other failures

| Failure | Response |
| :--- | :--- |
| Two masters at once | The higher rank stops sending and follows the lower |
| **Sync wire broken** | Both halves could elect a master while still joined at the output. Each master announces itself on CAN (`TELEM_AC_OUTPUT_FAST` byte 7, bit 5). A module that sees another master on CAN but hears no pulse from it, and has the higher rank, opens `K_AC` |
| Sync wire broken **and** no CAN | **Not solved.** The halves drift apart by up to 0.86° per second. Modules must notice the growing circulating current, and the higher rank must open first. The detection method needs design and bench proof |
| Line stuck on | Transceiver releases it; treated as lost pulses |
| Phase error above 1° for 3 cycles | Open `K_AC`, report `FLT_INV_SYNC_LOSS` |

## Two 120 V modules as 120/240 V

A second Variant A can run at 180° from the same pulse. Both must then switch off together, or 240 V appliances will feed the dead line. That needs a shared trip wire, which Variant B avoids.

## To prove on the bench

Two modules at reduced voltage: measure edge-to-edge error, then pull the master's power, cut the wire, and short the pair, in that order.
