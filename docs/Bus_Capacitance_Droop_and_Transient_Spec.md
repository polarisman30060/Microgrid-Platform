# DC Bus Capacitance, Soft-Start Pre-Charge & Autonomous Droop Specification

Status: Approved Architectural Baseline (Rev 1.0, 2026-11-22) — Defines bulk capacitor bank sizing, zero-dump-load `96 VDC` transient absorption, Battery DAB soft-start pre-charge, and autonomous `DEGRADED_AUTONOMOUS` voltage-droop curves across both primary DC buses.

---

## 1. Design Philosophy: High-Capacitance Stiff DC Buses

Both primary DC buses (`96 VDC` Energy Bus and `400 VDC` / `±200 VDC` Split Inverter Bus) are intentionally sized as **ultra-stiff bulk capacitor banks** so that:
1. **Very Slow Outer Voltage Loops (`3–15 Hz`)** remain unconditionally stable with high phase margin through hard `10 kW` load steps and sudden load dumps.
2. **Stage Impedance Decoupling:** Parallel converters (Solar MPPTs, Battery DABs, Boost FB-LLCs, Inverters) see low-impedance voltage buses, eliminating negative-incremental-impedance oscillations.
3. **Zero Dump-Load Resistors Needed:** Because PV panels are bounded current sources with fast local `< 2–5 ms` overvoltage curtailment (no spinning mechanical inertia), sizing `C_96` generously absorbs worst-case BMS cutoff load dumps cleanly below the `108.0 V` trip threshold without dump-load choppers.
4. **Soft-Start Cold Bring-Up (No Hot-Swap):** Because no high-power module is hot-swapped, cold bus pre-charge is performed softly and losslessly by the **Battery DAB** (`96 VDC` bus) and **Boost FB-LLC `PSM` soft-start** (`400 VDC` split bus) rather than burning kilojoules in chassis pre-charge resistors.

---

## 2. Bulk Capacitor Bank Baseline Specifications

### 2.1 `400 VDC` (`±200 VDC` Split-Rail) Inverter Bus Bank — Tier B Ultra-Stiff Centralized Bank

- **Topology:** Symmetrical split bank (`C_top` across `HV+` to `HV_MID`; `C_bot` across `HV_MID` to `HV-`) with `HV_MID` single-point bonded to Earth (`PE`) and AC Neutral (`N`).
- **Baseline Capacitance:** **`C_top = 60 mF` (`60,000 µF`)** + **`C_bot = 60 mF` (`60,000 µF`)** (`250 VDC` minimum rated; `350 VDC` preferred for long-life margin) → **`C_eff,400 = 30.0 mF`** effective series capacitance across `400 VDC`.
- **Hardware Realization:** `28× 2,200 µF / 250 V` snap-in electrolytics per half-rail (Nichicon `LLG2E222MELC50`, `56` total, `61.6 mF`/rail) on a busbar carrier board, per the cost-driven change in `hardware/boost_converter/Boost_Converter_BOM.md` §5 (the original `6× 10,000 µF / 250 V` screw cans cost `~$3,070`); verify the combined `120 Hz` ripple rating (`~90–120 A RMS` per rail needed) on laminated `HV+ / HV_MID / HV-` busbars, closely bypassed with polypropylene film capacitors (`≥ 20 µF / 400 V` per rail) at converter/inverter taps.
- **Transient & Ripple Performance:**
  - **Stored Energy @ `400 V` (`±200 V`):** `2,400 J` (`1,200 J` per half-rail).
  - **Hard `10 kW` Step with Ultra-Slow `3–5 Hz` Outer Loop (`t_ramp = 50 ms`, `ΔE = 250 J`):** `ΔV_400 = ±20.8 V` (`±10.4 V` per rail — stays cleanly inside `360–435 V` trip bounds; for `t_ramp = 20 ms` / `100 J`, `ΔV_400 = ±8.3 V`, staying effortlessly inside the `380–415 V` normal band!).
  - **`120 Hz` Full-Load (`10 kW`) AC Ripple:** `1.1 V pp` (`0.28%` peak-to-peak); `17.7 A RMS` balanced (`~34 A RMS` worst-case asymmetric `120 VAC`).
- **Fail-Safe Discharge:** dual-gated `NC` relays + `25 Ω` per rail, backup bleeders and HV-Present LEDs — specified in [`System_Safety_and_Protection_Architecture.md`](./System_Safety_and_Protection_Architecture.md) §3.2.

### 2.2 `96 VDC` Primary Energy Bus Bank — Zero-Dump-Load Ultra-Stiff Bank

- **Baseline Capacitance:** **`C_96 = 330 mF` (`330,000 µF`, `160 VDC` rated)** (`220 mF` minimum for `≤ 10 kW` PV arrays; `330 mF` baseline covers up to `15 kW` PV arrays with zero dump-load resistor!).
- **Hardware Realization:** `33× 10,000 µF / 160 V` screw-terminal cans (Nichicon `LNT2C103MSE`, per `hardware/boost_converter/Boost_Converter_BOM.md` §5; `68× 4,700 µF / 160 V` snap-ins or `15× 22,000 µF / 160 V` cans are equivalent alternatives; `~250 A RMS` combined ripple needed) on M4/M6 laminated `LV_BUS+ / LV_BUS-` copper busbars, bypassed by `≥ 40 µF / 250 V` polypropylene film capacitors distributed at converter ports.
- **Transient & Zero-Dump-Load Performance:**
  - **Stored Energy @ `96.0 V`:** `1,520 J`.
  - **Hard `10 kW` Load Step with Slow Outer Loop (`t_ramp = 20 ms`, `ΔE = 100 J`):** `ΔV_96 = ±3.16 V` (stays comfortably inside `91.2–100.8 V` `±5%` normal band! Even at `t_ramp = 30 ms` / `150 J`, `ΔV_96 = ±4.7 V`, still inside `±5%`!).
  - **Worst-Case Solar Load-Dump (Sudden BMS Charge-FET Cutoff at `V_96 = 100.8 V`):**
    - Every per-panel Solar MPPT executes autonomous local hardware/fast-ISR overvoltage curtailment starting at `101.0 V` (`0%` duty within `< 2–5 ms`, zero CAN dependency).
    - Even under a conservative `15 kW` array × `5 ms` curtailment tail (`75 J`): `ΔV = +2.25 V` → peaks at **`103.05 V`** (`5.0 V` below `108.0 V` OV trip!).
    - Even under an extreme `15 kW` × `10 ms` delayed tail (`150 J`): `ΔV = +4.5 V` → peaks at **`105.3 V`** (`2.7 V` below `108.0 V` trip!). **No `96 V` dump-load resistor is required.**
    - *(Future mechanical-inertia exception: if a wind or hydro turbine is ever added to the `96 VDC` bus, that turbine controller must include its own local diversion/dump load.)*
- **Fail-Safe Discharge:** dual-gated `NC` relay + `8.2 Ω`, backup bleeder and LED — specified in [`System_Safety_and_Protection_Architecture.md`](./System_Safety_and_Protection_Architecture.md) §3.2.

---

## 3. Soft-Start Energy Budget (No Pre-Charge Resistors)

Because no high-power module is hot-swapped, both buses are charged losslessly by converters instead of pre-charge resistors. The order of operations is in [`System_State_MAchine.md`](../architecture/System_State_MAchine.md) §3; this section holds the sizing numbers.

- **`96 VDC` bus (Battery DAB soft-start):** the startup Battery DAB closes `Q_ISOL` on the dead bus and ramps under a `10–15 A` total current limit, charging `330 mF` from `0 V` to `96.0 V` in `~2.1–3.2 s` with no resistor heat.
- **`400 VDC` bus (Boost `PSM` soft-start):** the Primary Boost ramps `±200 V` (`60 mF` per rail) using phase-shift soft-start (`~140–160 kHz`, `φ: 160° → 0°`, resonant current limited); e.g. `5 A` DC output charges `30 mF` effective to `400 V` in `~2.4 s`. Secondary Boosts cannot back-feed a live `400 V` bus through their SiC rectifiers.
- **Joining the `96 V` bus:**
  - Additional Battery DABs regulate their own `96 V` port to match the bus (`ΔV ≤ 1.5 V`) before closing `Q_ISOL`; no resistor is needed.
  - Boosts never join a live bus: they close only on a cold bus and ride up ([`Boost_Converter_Architecture.md`](../hardware/boost_converter/Boost_Converter_Architecture.md) §8.1).
  - Generator and Utility-Tie modules (not yet revisited): small local input banks (`~2–5 mF`, `< 25 J`) pre-charged through a `22–50 Ω / 50 W` resistor in `< 0.5 s`.

---

## 4. `96 VDC` & `400 VDC` Autonomous Voltage-Droop Curves (`DEGRADED_AUTONOMOUS` Mode)

When `COORD_HEARTBEAT` (`0x100`) is absent for `> 500 ms`, active modules seamlessly hold bus stability using deterministic local V-I droop curves with zero communication:

### 4.1 `96 VDC` Energy Bus Droop Map (`91.2 V – 100.8 V` Normal Band)

| `96 VDC` Bus Voltage Band | Autonomous Subsystem Behavior |
| :--- | :--- |
| **`> 108.0 V`** | **Hardware OV Trip (`FLT_COM_BUS96_OV`)** — All sources/converters gate off & open `Q_ISOL`. |
| **`101.0 V – 104.0 V`** | **Solar MPPT Autonomous CV Curtailment:** Linearly derates PV injection from `100%` at `101.0 V` to `0%` by `102.5 V` (`< 2–5 ms` local fast loop); prevents OV on full batteries or BMS cutoff. |
| **`97.0 V – 100.8 V`** | **Battery Fleet Autonomous `CHARGING` Zone:** Battery DABs absorb surplus solar power proportionally (`0%` charge at `97.0 V` → `100%` max charge limit at `100.0 V`), respecting local DALY BMS cell-max derating. |
| **`95.0 V – 97.0 V`** | **Battery Fleet Deadband (`IDLE`):** Prevents battery-to-battery circulating charge/discharge hunting when generation matches load (`96.0 V` center). |
| **`91.2 V – 95.0 V`** | **Battery Fleet Autonomous `DISCHARGING` Zone:** Battery DABs supply deficits proportionally (`0%` discharge at `95.0 V` → `100%` max discharge limit at `92.0 V`), naturally sharing load across parallel batteries by matching droop slope (`~3 V` full-scale droop). |
| **`84.0 V – 91.2 V`** | **Low-Bus Warning / Critical Load-Shed Band:** Batteries at full allowed discharge; non-critical loads shed if configured. |
| **`< 84.0 V`** | **Hardware UV Trip (`FLT_COM_BUS96_UV`)** — Converters isolate cleanly; `AUX_LOGIC_24V` stays alive. |

*(Note: Generator and Grid Interface Nodes do not participate in `DEGRADED_AUTONOMOUS` droop; per [`System_State_MAchine.md`](../architecture/System_State_MAchine.md), they execute controlled ramp-down/cooldown and isolate safely on Coordinator loss.)*

### 4.2 `400 VDC` (`±200 VDC`) Inverter Bus Autonomous Behavior
- **Primary Boost Node:** Holds `400.0 VDC` (`±200.0 V`) with mild `~5 V` full-load droop (`402.5 V` no-load → `397.5 V` at `10 kW`, well inside `380–415 V`).
- **Secondary Boost Nodes:** Enter `Standby` (gates off, `Q_ISOL` stays closed so they can resume when the Coordinator returns) upon Coordinator timeout (`> 500 ms`) so parallel Boost modules never fight over voltage regulation without the Coordinator's current-sharing tokens.
