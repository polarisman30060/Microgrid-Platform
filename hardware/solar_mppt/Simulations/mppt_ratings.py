"""Solar MPPT Variant A: ratings, losses, temperature, trip levels and system-level sums.

Hand calculation in code form. Datasheet figures are marked; the rest are estimates. Nothing here is measured.
Run (under 1 s, standard library only): python hardware/solar_mppt/Simulations/mppt_ratings.py
"""
from math import sqrt
VBUS, FSW, L = 96.0, 120e3, 20e-6          # L is two 10 uH parts in series
# (name, Vmp, Imp, Voc, Isc, Voc %/C)   first row: Jinko JKM605N-72HL4-(V) datasheet; others typical of the class
PANELS = [('72-cell 605 W', 44.23, 13.68, 53.11, 14.31, .25), ('60-cell large 600 W', 34.6, 17.34, 41.7, 18.42, .25),
          ('54-cell 430 W', 32.3, 13.32, 38.7, 14.0, .26), ('older 60-cell 300 W', 32.6, 9.21, 39.9, 9.77, .30),
          ('78-cell 640 W (over 600 W)', 47.5, 13.5, 57.6, 14.3, .25)]

def losses(vin, iin, f=FSW, l=L, sync=False):
    """Loss in watts by part, components at about 110 C."""
    d = 1 - vin / VBUS; rip = vin * d / (l * f); iq = iin**2 + rip**2 / 12; pk, val = iin + rip/2, max(iin - rip/2, 0)
    r = {}
    r['Q1 conduction'] = iq * d * 9.3e-3 * 1.6                       # BSC093N15NS5: 9.3 mOhm max; x1.6 hot
    ton, toff = 13.4e-9 / ((12 - 5.7) / 7), 13.4e-9 / (5.7 / 3.5)      # Qsw 13.4 nC, plateau 5.7 V; 7 / 3.5 ohm gate loop
    r['Q1 switching'] = .5 * VBUS * (val * ton + pk * toff) * f
    r['Q1 output charge'] = .4 * 100e-9 * VBUS * f                     # Qoss 91 nC at 75 V
    if sync: r['Rectifier'] = iq * (1-d) * 9.3e-3 * 1.6 + 2*40e-9*f*.85*iin + 100e-9*VBUS*f + .6*100e-9*VBUS*f + 33e-9*12*f
    else: r['Rectifier'] = .64 * iin * (1-d) + 2 * .0073 * iq/4 * (1-d) + .6 * 60e-9 * VBUS * f    # STPS30150C equation, two halves
    b = rip / 31 * .35 / 2                                              # peak flux swing from the 31 A saturation rating
    r['Inductors'] = iq * 2 * 2.5e-3 * 1.35 + 2 * 5e-6 * 60e3 * (b/.05)**2.5 * (f/120e3)**1.5 + .4   # .4 W AC winding: estimate
    r['Q_IN'] = iin**2 * 4e-3 * 1.5                                    # BSC040N10NS5: 4 mOhm max
    r['Shunt'] = iq * 2e-3
    r['Fuse'] = (vin*iin/VBUS)**2 * 6e-3
    r['Snubber'] = 470e-12 * VBUS**2 * f                               # 5 ohm + 470 pF
    r['Capacitors, copper'] = 1.0 * iin / 17.3                         # estimate
    r['Bleeder'] = VBUS**2 / 66e3
    return r

if __name__ == '__main__':
    bad = []
    def ok(c, m): print(('ok  ' if c else 'BAD ') + m); c or bad.append(m)
    print('1. Panels: cold open-circuit voltage')
    for n, vm, im, vo, isc, tc in PANELS:
        cold = vo * (1 + tc/100 * 65)
        print(f'   {n}: Voc {vo} V, {cold:.1f} V at -40 C, {vo*1.25:.1f} V with a flat 1.25 factor; Isc {isc} A, x1.25 = {isc*1.25:.1f} A; duty {1-vm/VBUS:.2f}')
    ok(all(p[3]*(1+p[5]/100*65) < 70 for p in PANELS), 'every panel stays under the 70 V input limit at -40 C')
    ok(max(p[3] for p in PANELS[:4]) * 1.25 < 80, 'and under the 80 V array limit used in the safety document')
    print('2. Losses at 600 W, 96 V bus')
    for n, vm, im, *_ in PANELS[:3]:
        r = losses(vm, im); p = vm*im; t = sum(r.values()); s = losses(vm, im, sync=True)
        d = 1 - vm/VBUS; rip = vm*d/(L*FSW)
        print(f'   {n}: {t:.1f} W lost, {100*(1-t/p):.1f}% ; inductor ripple {rip:.1f} A p-p, peak {im+rip/2:.1f} A; output capacitor {p/VBUS*sqrt(d/(1-d)):.1f} A rms')
        print('      ' + ', '.join(f'{k} {v:.2f}' for k, v in r.items()))
        print(f'      a second transistor instead of the diode would save {r["Rectifier"]-s["Rectifier"]:.1f} W')
    for f in (80e3, 100e3, 120e3, 150e3): print(f'   {f/1e3:.0f} kHz: {sum(losses(34.6, 17.34, f).values()):.1f} W, peak {17.34 + 34.6*(1-34.6/96)/(L*f)/2:.1f} A')
    w = [(.04, .05), (.05, .10), (.12, .20), (.21, .30), (.53, .50), (.05, 1.0)]     # CEC weighting
    v, i = 34.6, 17.34; print(f'   weighted (CEC) efficiency: {100*sum(k*(1 - sum(losses(v, i*x).values())/(v*i*x)) for k, x in w):.1f}% , not counting ~1 W taken from the 24 V supply')
    print('3. Temperature: 200 x 140 x 45 mm aluminium box, no fan')
    A = 2*.2*.14 + 2*.34*.045; h = 8.0; worst = sum(losses(34.6, 17.34).values()) + 1.0
    q1 = sum(v for k, v in losses(34.6, 17.34).items() if k.startswith('Q1')); d1 = losses(34.6, 17.34)['Rectifier']
    for amb in (45, 55, 65):
        c = amb + worst / (A*h); print(f'   air {amb} C: box {c:.0f} C, Q1 {c+q1*3.9:.0f} C, D1 {c+d1*3.7:.0f} C, inside air ~{c+5:.0f} C')
    # firmware cuts power in a straight line from 85 C case to zero at 95 C; loss taken as proportional to power
    k = (worst - 1) / (A*h) / 10
    for amb in (55, 65):
        c = min(amb + worst/(A*h), (amb + 1/(A*h) + 95*k) / (1 + k)) if amb + worst/(A*h) > 85 else amb + worst/(A*h)
        ok(c + 5 + 8 < 105, f'air {amb} C with power reduction: case {c:.0f} C, power {100*min(1, max(0, (95-c)/10)):.0f} %, STM32 junction about {c+13:.0f} C (limit 105)')
    print('4. Trips')
    pk = 17.34 + 34.6*(1-34.6/96)/(L*.8*FSW)/2; print(f'   highest normal inductor peak, inductance 20% low: {pk:.1f} A')
    lo, hi = 26*.95, 26*1.05; ok(pk*1.05 < lo and hi < 31, f'overcurrent trip 26 A ({lo:.1f}-{hi:.1f}) sits between {pk:.1f} A and the 31 A saturation rating (25 C figure; lower when hot)')
    lo, hi = 108*.985, 108*1.015; ok(lo > 104 and hi < 111, f'overvoltage trip 108 V ({lo:.1f}-{hi:.1f})')
    ok(120e-6*66e3*1.204*1.2 < 30, f'66 k bleeder: a disconnected cable falls from 100 V to 30 V in {120e-6*66e3*1.204:.1f} s (limit 30 s)')
    print('5. System-level checks')
    print(f'   24 V: ~1 W each = {1.0*32/24:.2f} A per 32-module segment (documents allow 0.5 A per solar tap); 500 modules = {1.0*500:.0f} W (each battery supply is 150-250 W)')
    for n in (10, 32, 500): print(f'   {n} panels of 440 W: {n*.44:.1f} kW, {n*440/96:.0f} A at 96 V')
    print(f'   96 V capacitor bank is specified for 15 kW of solar: {15/.44:.0f} panels of 440 W')
    print('FAILED: ' + '; '.join(bad) if bad else 'all checks pass'); raise SystemExit(bool(bad))
