# Solar MPPT: Proposals for Shared Documents

These files belong to all sessions, so nothing here has been changed. The owner decides.

## Figures that do not hold

| Document | Says | Found | Proposed |
| :--- | :--- | :--- | :--- |
| `System_Safety…` §2 | Solar: 10–15 A panel current | Large 60-cell 600 W panels run at 17.3 A, 18.4 A shorted | `10–18 A`; output `≤ 6.5 A` |
| `System_Safety…` §1.2 | 0.5 A per solar gateway tap | 32 modules need about 1.3 A at 24 V | 2 A tap per full segment |
| `System_Safety…` §1.2 | 150–250 W of 24 V per battery | 500 modules need about 500 W, day and night | State a module limit, or power modules from their panels |
| `Bus_Capacitance…` §2.2 | 330 mF bank covers 15 kW of solar | 500 panels are about 220 kW, 2,300 A at 96 V | State the real solar limit, or split large arrays |
| `System_Safety…` §4.2 | Opens the module's 96 V output | The switch is on the panel side; 120 µF per module stays on the bus | Describe the result: cable under 30 V in 10 s |
| `System_Safety…` §2 | `gPV` fuse and output fuse | One panel per module needs only the output fuse | Panel fuse only where three or more panels are joined |
| `System_Architecture` §7 | All sensing isolated | Solar controller sits at `LV_BUS-`, with one barrier at the cable | Add a Solar exception, if the engineer agrees |
| `Hardware_Standards…` | `STM32G474CE`/`RE` for solar | `STM32G474CB` does the job at a fifth of the price | Add `CB` |
| `Solar_MPPT_Hardware.md` | Relay with pre-charge, isolated sensors and drivers | None needed | Point to this folder |

**Confirmed:** the 101.0–102.5 V taper works. With 15.6 kW and the batteries cut off, the bus peaked at 102.5 V in simulation.

**Punch list:** "Decide pre-charge for Solar" can close: none is needed.

## CAN protocol

1. **Card types** for `Power_Stage_Profile_ID`: `0x01` Variant A, `0x02` B, `0x03` C.
2. **`TELEM_SOLAR_MPPT`:** bit 2 should read "`Q_IN` closed", since there is no output contactor. Use bit 4 for "derating, hot", bit 5 for "keep-alive missing", bit 6 for "shutdown self-test failed". Output current is calculated, not measured.
3. **Current limit:** state that for Solar, bytes 3–4 of `CMD_NODE_CONTROL` mean the largest current into the bus.
4. **New fault codes:** `Q_IN` stuck closed (lockout), bus lost while running.
5. **Local emergency IDs** for solar children are still unassigned.
6. A command to trigger a shade sweep would be useful but is not essential.

## What the design needs from the Solar Gateway

1. **One cable per segment** with 24 V logic, keep-alive, common return, CAN H and CAN L.
2. **Its local CAN port must use the 24 V return as reference.** The barrier to the main CAN bus stays inside the gateway.
3. **24 V at 1.4 A or more** for 32 modules, plus about 110 mA of keep-alive.
4. **Voltage at the last module of at least 21.6 V.** With 22.8 V at the start and 64 m of cable, 2.5 mm² loses about 0.7 V. 1.5 mm² loses about 1.1 V, which leaves almost no margin. Feeding the middle helps.
5. **The keep-alive must be a hard-wired copy of `AUX_COIL_24V`,** never switched by gateway firmware.
6. Fuses on both 24 V lines, a surge clamp on every wire leaving the building, and 120 Ω at both ends of the segment.
7. Slot assignment by serial number, and starting modules in turn rather than all at once.
8. A plan for firmware updates over CAN.
9. **A surge arrester** at the cabinet end of the 96 V roof cable. This may belong to the cabinet rather than the gateway.
