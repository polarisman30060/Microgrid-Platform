# Solar MPPT Variant A: One Panel to the 96 V Bus

Status: Rev 0.2 draft (2026-12-25). Calculated and simulated only. Nothing is built or measured. Device models in the simulations are simple stand-ins. Needs review by a power-electronics engineer before building.

Scripts in [`Simulations/`](./Simulations/): `mppt_ratings.py` (sums), `mppt_spice.py` (circuit and faults), `mppt_shutdown.py` (rapid-shutdown switch), `mppt_control.py` (tracking). Below, **C** = calculated, **S** = simulated, **E** = estimated.

## 1. Ratings

| Item | Value | Basis |
| :--- | :--- | :--- |
| Panel | One 54-, 60- or 72-cell panel, up to 600 W | |
| Panel working voltage | 30–48 V; the tracker follows it down to 9 V when shaded | |
| Highest panel voltage, any temperature | **70 V** | A 605 W 72-cell panel (53.1 V open circuit, −0.25 %/°C, maker's datasheet) reaches 61.7 V at −40 °C. C |
| Input current used | 18 A | Large 60-cell panels run at 17.3 A |
| Panel short-circuit current | up to 25 A | The panel limits it; the module only uses 18 A |
| Output | 84–102.5 V, up to 6.5 A | Refuses to start outside 84–101 V |
| Efficiency at 600 W | 97.0–97.7 % | C; excludes about 1 W from the 24 V supply |
| Air temperature | −40 to +55 °C at full power, derating above | E |

Check a panel by its cold voltage: `Voc × (1 + 0.0025 × (25 − coldest °C))` must stay below 70 V. Panels of 78 cells or more need this check.

## 2. Circuit

```text
 PV+ --+--[Q_IN]--+-- L1a - L1b --+--|>|-- D1 --+--------+--[15 A fuse]-- LV_BUS+
       |          |   10 + 10 uH  |             |        |
     TVS 70 V   C_IN              Q1 (120 kHz)  C_OUT    2x TVS 100 V, 66 k bleeder
       |          |               |             |        |
 PV- --+----------+---[2 mOhm]----+-------------+--------+--------------- LV_BUS-
                    current sense
```

| Part | Choice | Why |
| :--- | :--- | :--- |
| `Q1` | Infineon `BSC093N15NS5`, 150 V, 9.3 mΩ | Sees about 121 V in normal running, 131 V in the worst fault with the trip working. S |
| `D1` | ST `STPS30150C`, 150 V Schottky, both halves in parallel | See below |
| `L1a`, `L1b` | Two 10 µH, 31 A saturation, flat wire, in series | **Trap: the common "33 µH, 30 A" parts saturate at 8.7–9.6 A.** The 30 A is a heating figure |
| `Q_IN` | Infineon `BSC040N10NS5`, 100 V, 4 mΩ | Rapid shutdown |
| `C_IN` | 6 × 4.7 µF 100 V ceramic | About 18 µF left at working voltage (E); 0.6 V ripple. S |
| `C_OUT` | 2 × 10 µF 250 V film, plus 100 µF 160 V electrolytic of about 0.4 Ω | Film carries 8.2 A RMS. The electrolytic damps the cable; the module still runs without it. S |
| Frequency | 120 kHz | 80 to 150 kHz changes the loss by only 1 W; this keeps the peak current at 22 A |

**Why a diode instead of a second transistor.** The transistor would save about 1.1 W of 600 W (C), but adds a driver, and a wrong pulse could draw current out of the bus. The diode blocks reverse current with no control at all.

**One isolation barrier, not many.** The controller sits at `LV_BUS-` potential and reads voltages through plain resistors and current through one shunt. Only the cable side (24 V, CAN, keep-alive) is isolated. This removes two isolated voltage amplifiers, two Hall sensors and the isolated gate drivers named in the older draft. It departs from the project's isolated-sensing rule, which is reasonable only because nobody can touch a sealed module; **the reviewing engineer must agree**.

Output current is calculated from input power and bus voltage, not measured.

## 3. Losses and heat

At 34.6 V and 17.3 A, the worst case: 17.8 W (C).

| Part | W | Part | W |
| :--- | ---: | :--- | ---: |
| `Q1` | 5.5 | `Q_IN` | 1.8 |
| `D1` | 4.8 | Shunt, fuse, bleeder | 1.0 |
| Inductors | 3.1 | Snubber 0.5, capacitors and copper 1.0 (E) | 1.5 |

A 200 × 140 × 45 mm aluminium box with no fan, no sun on it, and a thermal pad under the hot parts (E):

| Air around the box | Box | `Q1` | `D1` |
| ---: | ---: | ---: | ---: |
| 45 °C | 72 °C | 94 °C | 90 °C |
| 55 °C | 82 °C | 104 °C | 100 °C |
| 65 °C, power cut to about 80 % | 87 °C | below 110 °C | below 110 °C |

- Firmware reduces power from 85 °C case, reaching zero at 95 °C.
- **The controller chip sets the limit:** at 65 °C air it reaches about 100 °C of its 105 °C, and only because firmware has cut the power. Leave at least 30 mm of open air between box and panel.
- The heat model is the weakest estimate here. Test a box with a 19 W heater first: see the [build guide](./Solar_MPPT_Build_Guide.md).

## 4. Rapid shutdown and disconnecting

A boost converter passes panel voltage straight to its output when it stops, so stopping the gates alone would leave 35–66 V on the roof cable. `Q_IN` cuts the panel off.

- `Q_IN` conducts only while a 200 kHz pump feeds its gate. If the firmware hangs or power fails, the pump stops and `Q_IN` opens.
- The keep-alive wire enables the pump driver through an optocoupler, with no firmware involved. Losing it also stops `Q1` through the timer's fault input.
- `Q_OFF`, a small transistor, pulls the gate to 0 V at the same moment. `Q_IN` then breaks 18 A in about 3 µs (S). **Without it, turn-off took 330 µs and overstressed `Q_IN`** against the maker's chart.
- **Afterwards** the cable falls from 100 V to 30 V in 9.5 s through the module's bleeder if the cabinet breaker opens (C). If the cable stays joined to the bus, the bus bank's own discharge relay sets the time, about 3.3 s.

**Two parts could defeat it:** `Q_IN` failing shorted, or the enable pin's pull-down breaking (the driver turns on if that pin floats, so fit two resistors). The module therefore tests `Q_IN` every dusk and dawn: with the pump off, `Q_OFF` drains the input capacitors through 1 kΩ, and the voltage after `Q_IN` must fall below 5 V within 0.2 s. (Without that drain, leakage through a warm `D1` could hold the voltage up and give a false alarm.) If it does not, the module reports a fault and holds `Q1` on, which shorts the panel and keeps the output dead while 24 V lasts.

**Bus-side parts stay connected.** `Q_IN` is on the panel side, so `C_OUT` remains on the bus when the module is off. There it helps absorb surges, and `Q_IN` can be a cheap 100 V part.

## 5. Joining the live bus

No relay, contactor or pre-charge resistor. Normally the modules are already connected when the battery module raises the bus slowly.

Plugging a discharged module into a live 100.8 V bus (S):

| Cable inductance | Output peak | Current peak |
| ---: | ---: | ---: |
| 1 µH | 129 V | 453 A for microseconds |
| 20 µH | 129 V | 152 A |
| 60 µH | 134 V | 100 A |
| 20 µH, electrolytic frozen | 148 V | 98 A |

It survives on paper, but the last case has no margin and connectors arc. **Rule: open the cabinet breaker before plugging or unplugging.** The first draft, with one clamp diode and a smaller capacitor, reached 161 V.

## 6. Start and stop

1. 24 V arrives. The controller tests itself, reads the power card's ID, and checks the bus is 84–101 V and above the panel voltage.
2. Keep-alive present, and permission from the gateway or stored setting.
3. Pump on. `C_IN` charges from the panel, which limits the current by itself.
4. Current ramps from zero, then tracking starts.

**Never close `Q_IN` on a dead bus:** the panel would push its full current straight through `D1` with nothing in control.

To stop: ramp current to zero, stop `Q1`, stop the pump. If the bus drops below 84 V while running, stop both at once.

If the Coordinator is lost for more than 500 ms, the module keeps harvesting inside the bus taper, as the node document requires.

## 7. Control

- Current loop, panel-voltage loop and tracker in firmware at 40 kHz. The tracker moves 0.3 V every 20 ms, with a rest step to cancel drifting sun.
- Bus taper: full power at 101.0 V, zero at 102.5 V.
- **A sweep every 10 minutes** is needed for partly shaded panels. It costs about 0.3 s of output.

| Case | Result (S) |
| :--- | :--- |
| Full sun, 20 % sun, 8 % sun | 99.9, 99.9 and 99.7 % of available energy |
| Cloud moving 30–100–30 % at 50 % per second | 99.9 % |
| Sudden cloud, 100–25–100 % | 99.7 %; average current stays under 18.1 A |
| One third of the panel shaded, no sweep | **60.7 %** (stuck on the wrong peak) |
| Same, after a sweep | 99.9 % |
| 26 modules, 15.6 kW, batteries cut off, no load, 330 mF bank | Bus peaks at 102.5 V, well below the 108 V trip |

The model assumes good sensors: small noise, 12-bit steps and a 50 mA offset. Real tracking will be somewhat lower.

## 8. Protection

| Trip | Level | How |
| :--- | :--- | :--- |
| Inductor current | 26 A (25.1–26.9) | Highest normal peak is 23.1 A with inductors 20 % low; saturation is 31 A when cold, less when hot |
| Output voltage | 108 V (106.9–109.1) | Highest bus voltage in the battery cut-off case is 102.5 V |
| Panel voltage | 72 V | Refuses to run |
| Case and inductor temperature | Derate from 85 °C, stop at 95 °C | Firmware |

The current and voltage trips use comparators inside the controller chip, wired to the timer in hardware. Firmware measures the current sensor's zero at power-up (without this the trip could be 1.5 A off), sets the levels, then locks and checks them.

| Fault at 600 W (S) | Result |
| :--- | :--- |
| Bus cable opens | Trips. Output peaks at 111 V, `Q1` at 129 V |
| Same, and the trip fails | Clamp diodes hold 119 V; `Q1` sees 128 V. They absorb up to 600 W and will soon fail shorted |
| `Q1` stuck on | Panel shorted, bus untouched. Current peaks at 50–69 A, then settles at the panel's 18 A |
| Output shorted | Panel still gives 18–20 A through `D1` until `Q_IN` opens |
| 500 V surge through 2 Ω at the bus terminals | 142 V |
| 1,000 V surge | **181 V: over the 150 V rating.** Needs a surge arrester at the cabinet and at any roof junction box |

Not simulated:

- **`D1` shorted:** the bus drives current backwards through `Q_IN`'s own diode into the panel until the 15 A fuse opens. `Q_IN` cannot stop this. The fuse is below the panel's 25 A fuse rating.
- **Panel connected backwards:** the panel is shorted through the transistors' own diodes, about 30 W of heat. It will not feed the bus, but may damage the module.
- **`Q_IN` shorted and 24 V lost together:** the two `Q_OFF` resistors stay across the panel's gate path and run hot, up to 2.2 W each on a cold panel. Lightning on the panel side could also exceed `Q_IN`'s 100 V rating while it is open.
- **Earth faults:** the panel shares the bus negative, so the system's DC earth-fault breaker covers it. That breaker trips the whole system.

**One fuse, not two.** With one panel per module, no second source can overload the panel wiring except the bus, and the output fuse covers that. The draft's extra panel fuse is left out, subject to the engineer's and electrician's agreement.

## 9. One module per panel or per string

| | One per panel | One per string of 2–4 |
| :--- | :--- | :--- |
| Card | Variant A, simplest | Variant B, more parts: string voltage can sit above or below 96 V |
| Shade, mixed panels or directions | Each panel at its own best | One weak panel pulls down the string |
| Roof shutdown | Built in: each panel stays under 80 V | Two 72-cell panels reach 123 V when cold, over the safety document's 80 V limit, so each panel also needs a shutdown device |
| Cost | One box, two boards and one cable tap per panel | Fewer boxes, but add those devices |

The bus current is the same either way. For example 10 panels of 440 W carry 46 A at 96 V, losing about 2 % in 20 m of 16 mm² cable.

**Suggestion:** one per panel for a first system of up to about 30 panels. For more, or where all panels are alike and unshaded, study a card for two panels in parallel (Variant C) before building hundreds.

## 10. Variants B and C (outline only)

| | B: wide input | C: high current |
| :--- | :--- | :--- |
| Input | 24–200 V, short strings or thin film | 30–48 V, two panels in parallel, up to 36 A |
| Circuit | Four-switch buck-boost, one inductor | Two Variant A stages, half a cycle apart |
| Extra control pins | `PWM_A2`, `PWM_B1`, `PWM_B2` | `PWM_B1` |
| Main issue | Needs 300 V parts, so more loss and cost. Above 80 V it needs per-panel shutdown | About 35 W of heat, so a finned box. Each panel needs its own fuse once three or more are joined |

Snow melting is not provided for: `D1` blocks reverse power. A later card would need different switches.

## 11. Before building

1. Owner's panel details, then engineer's review of isolation, shutdown and fusing.
2. Buy samples of the inductor, film and input capacitors. Measure saturation at 100 °C, ripple heating, and capacitance at 45 V.
3. Repeat `mppt_spice.py` with the makers' device models.
4. Heat-test the box with a resistor.
5. Bring up from a current-limited supply at 20 V into a dummy load, never first on the real bus.
