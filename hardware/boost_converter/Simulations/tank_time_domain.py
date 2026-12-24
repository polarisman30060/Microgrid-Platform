"""Time-domain check of one 5 kW boost phase: finds the frequency that delivers each load, and the real tank current.

fbllc_verify.py uses the sine-wave approximation for gain. This steps the switched circuit instead, to set the trip levels.
Ideal switches, fixed output voltage, 12 mohm primary path, 1.4 V diode drop. Run (about 10 s):
  python hardware/boost_converter/Simulations/tank_time_domain.py
"""
import math
from concurrent.futures import ProcessPoolExecutor
LR, CR, LM, N = 2.08e-6, 6e-6, 12.5e-6, 13 / 6      # N: one secondary half to primary

def run(vin, rail, f, scale=(1, 1, 1), cycles=70, keep=12, dt=12e-9, r=.012, vd=1.4):
    """Returns (output W, tank RMS A, tank peak A, current at switch-off A)."""
    L, C, M = LR * scale[0], CR * scale[1], LM * scale[2]
    n = int(1 / f / dt); vo = (rail + vd) / N; i = im = v = q = sq = pk = off = 0.
    for c in range(cycles):
        for k in range(n):
            e = (vin if k < n / 2 else -vin) - v - r * i; rec = i - im
            if abs(rec) < .3 and abs(e * M / (L + M)) < vo: i += e / (L + M) * dt; im = i      # rectifier off
            else:
                s = (1 if e > 0 else -1) if abs(rec) < .3 else (1 if rec > 0 else -1)
                i += (e - s * vo) / L * dt; im += s * vo / M * dt
                if rec * s > 0 and (i - im) * s < 0: im = i
            v += i / C * dt
            if c >= cycles - keep: q += abs(i - im) * dt; sq += i * i * dt; pk = max(pk, abs(i))
        if c >= cycles - keep: off -= i / keep
    t = keep * n * dt
    return q / t / N * rail, math.sqrt(sq / t), pk, off      # both rails share one reflected current

def solve(case):
    name, vin, rail, power, scale = case
    lo = max(range(24000, 46000, 3000), key=lambda f: run(vin, rail, f, scale)[0]); hi = 110e3
    if run(vin, rail, lo, scale)[0] < power: return name, None, None
    for _ in range(10):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if run(vin, rail, m, scale)[0] > power else (lo, m)
    return name, lo, run(vin, rail, lo, scale)

NOM = (1, 1, 1)
CASES = [('96.0 V, 400 V, 5.0 kW', 96, 200, 5000, NOM), ('91.2 V, 400 V, 5.0 kW', 91.2, 200, 5000, NOM), ('91.2 V, 415 V, 5.0 kW', 91.2, 207.5, 5000, NOM),
         ('100.8 V, 380 V, 5.0 kW', 100.8, 190, 5000, NOM), ('84.0 V, 400 V, 5.0 kW', 84, 200, 5000, NOM), ('96.0 V, 400 V, 7.5 kW surge', 96, 200, 7500, NOM),
         ('91.2 V, 400 V, 7.5 kW surge', 91.2, 200, 7500, NOM), ('  same, loose winding', 91.2, 200, 7500, (1.15, 1.05, .85)), ('  same, tight winding', 91.2, 200, 7500, (.85, .95, 1.15))]
if __name__ == '__main__':
    worst = 0
    with ProcessPoolExecutor(4) as ex:
        for name, f, r in ex.map(solve, CASES):
            if not f: print(f'{name:30} CANNOT DELIVER'); worst = 999; continue
            worst = max(worst, r[2]); print(f'{name:30} {f / 1e3:5.1f} kHz  {r[0]:5.0f} W  {r[1]:5.1f} A RMS  {r[2]:5.1f} A peak  {r[3]:5.1f} A at switch-off')
    print(f'worst peak {worst:.0f} A; trip minimum 170 A:', 'ok' if worst * 1.1 <= 170.3 else 'TOO CLOSE'); raise SystemExit(worst * 1.1 > 170.3)
