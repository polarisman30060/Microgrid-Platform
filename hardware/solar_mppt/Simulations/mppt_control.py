"""Tracking and bus-voltage behaviour of the Solar MPPT Variant A, with the controller in the loop.

Averaged converter model (no switching ripple): real panel curve, input capacitor, inductor, bus bank. The controller
runs at 40 kHz with noisy, 12-bit readings, as firmware would: current loop, panel-voltage loop, tracker, and the
101.0-102.5 V bus taper. Switching-level faults are in mppt_spice.py.

Run (under 1 min, standard library only): python hardware/solar_mppt/Simulations/mppt_control.py
"""
import math, random, sys
from concurrent.futures import ProcessPoolExecutor
DT, TS = 2.5e-6, 25e-6
CIN, L, R = 18e-6, 20e-6, .035          # R stands for all conduction losses

class Panel:
    """Large 60-cell panel (600 W at 34.6 V, 17.34 A), as three 20-cell groups with bypass diodes. sun = 1.0 is 1000 W/m2."""
    def __init__(s, isc=18.42, voc=41.7, rs=.145, groups=3):
        s.isc, s.n, s.rs = isc, groups, rs / groups; s.nvt = 60 * 1.05 * .02569 / groups; s.i0 = isc * math.exp(-voc/groups/s.nvt)
    def v(s, i, sun):
        t = 0
        for g in sun:
            x = (g*s.isc - i) / s.i0 + 1
            t += max(s.nvt*math.log(x) - i*s.rs, -.5) if x > 1e-9 else -.5
        return t
    def i(s, v, sun, guess):
        lo, hi = -5.0, max(sun)*s.isc + 1e-6         # voltage falls as current rises, so bisect near the last answer
        a, b = guess - .05, guess + .05
        if s.v(a, sun) > v: lo = a
        else: hi = a
        if b < hi:
            if s.v(b, sun) < v: hi = b
            else: lo = max(lo, b)
        for _ in range(14):
            m = (lo + hi)/2
            if s.v(m, sun) > v: lo = m
            else: hi = m
            if hi - lo < 2e-3: break
        return (lo + hi)/2
    def best(s, sun): return max(s.v(k*.02, sun)*k*.02 for k in range(int(max(sun)*s.isc/.02)))

def simulate(name, tend, sun, bank=None, load=None, n=1, sweep_at=(), window=(0, 1e9), seed=1):
    """sun(t) -> three group levels. bank: bus capacitance in F with load(t) in A, shared by n equal modules; None = stiff 96 V."""
    rnd = random.Random(seed); P = Panel(); t = 0.0; vb = 96.0
    vin = P.v(0.0, sun(0)); il = ip = 0.0; d = 1 - vin/vb
    ii = iv = 0.0; vref = vin*.85; step = .3; vf = vb; tick = 0
    phase = 0; acc = [0, 0]; pw = [0, 0, 0]; e_got = e_max = 0; vbmax = 0; ilmax = 0; best = {}; sw = None; hist = []; settle = None; vmin = 99
    ns = int(TS/DT); k = 0; nst = int(tend/DT); half = int(10e-3/TS)
    lsb_v, lsb_i, lsb_b = 101/4096, 43.6/4096, 147/4096
    while k < nst:
        s = sun(t)
        if k % ns == 0:
            q = lambda x, l, sd: round((x + rnd.gauss(0, sd))/l)*l
            mv, mi, mb = q(vin, lsb_v, .04), q(il, lsb_i, .08) + .05, q(vb, lsb_b, .05)
            vf += .15*(mb - vf)
            lim = min(18.0, 610/max(mv, 5)) * min(1, max(0, (102.5 - vf)/1.5))
            e = mv - vref; iv = min(max(iv + 1200*e*TS, 0), lim); iref = min(max(iv + .15*e, 0), lim)
            ei = iref - mi; ii = min(max(ii + 600*ei*TS, -8), 8)
            d = min(max(1 - (mv - .35*ei - ii)/mb, 0), .9)
            tick += 1; acc[0] += mv*mi; acc[1] += 1
            if tick % half == 0:
                p = acc[0]/acc[1]; acc = [0, 0]
                if sw is not None:                       # sweep: step the voltage down, remember the best point
                    if p > sw[0]: sw = (p, vref)
                    vref -= 1.0
                    if vref < 9: vref = sw[1]; sw = None; phase = 0
                elif any(abs(t - x) < 10e-3 for x in sweep_at): sw = (0, mv); vref = min(mv + 4, 41)
                elif lim < 17.9 and lim < 610/max(mv, 5)*.98 and iref >= lim*.98: vref = mv; phase = 0     # curtailed: hold
                else:                                     # perturb, then hold once to cancel the drift of the sun
                    pw = [pw[1], pw[2], p]; phase += 1
                    if phase >= 3 and phase % 2 == 1:
                        if (pw[1] - pw[0]) - (pw[2] - pw[1]) < 0: step = -step
                    if phase % 2 == 1: vref = min(max(vref + step, 8), 60)
        ip = P.i(vin, s, ip)
        vin += (ip - il)/CIN*DT
        dl = (vin - il*R - (1-d)*(vb + .7))/L*DT; il = max(il + dl, 0)
        if bank: vb += (n*il*(1-d) - load(t))/bank*DT
        if k % 200 == 0:
            key = tuple(round(x, 2) for x in s)
            if key not in best: best[key] = P.best(key)
            if window[0] <= t < window[1]: e_got += vin*ip; e_max += best[key]
        vbmax = max(vbmax, vb); ilmax = max(ilmax, il); vmin = min(vmin, vin)
        k += 1; t = k*DT
    return dict(name=name, eff=100*e_got/max(e_max, 1e-9), vb=vbmax, il=ilmax, vin=vin, p=vin*ip, best=best[tuple(round(x, 2) for x in sun(t))], vbend=vb, vmin=vmin)

full = lambda t: (1, 1, 1)
def level(x):
    def f(t): return (x, x, x)
    return f
def ramp(t):       # EN 50530 style: 0.3 to 1.0 and back at 0.5 per second
    x = .3 + .5*min(max(t - .4, 0), 1.4) - .5*min(max(t - 2.2, 0), 1.4); return (x, x, x)
def edge(t): return (1, 1, 1) if t < .5 or t > .8 else (.25, .25, .25)
def shade(t): return (1, 1, 1) if t < .4 else (1, 1, .35)
def dump_load(t): return 26*600/96*.96 if t < .15 else 0.0
def brown_load(t): return 20 if t < .15 else 0.0
CASES = {
 'full sun, from start': lambda: simulate('full sun, from start', 1.0, full, window=(.6, 1)),
 '20 % sun': lambda: simulate('20 % sun', 1.2, level(.2), window=(.8, 1.2)),
 '8 % sun': lambda: simulate('8 % sun', 1.6, level(.08), window=(1.2, 1.6)),
 'moving cloud, 30-100-30 % at 50 %/s': lambda: simulate('moving cloud, 30-100-30 % at 50 %/s', 4.0, ramp, window=(.4, 4)),
 'sudden cloud, 100-25-100 % in one step': lambda: simulate('sudden cloud, 100-25-100 % in one step', 1.2, edge, window=(.4, 1.2)),
 'one third shaded, no sweep': lambda: simulate('one third shaded, no sweep', 1.6, shade, window=(1.4, 1.6)),
 'one third shaded, after a sweep': lambda: simulate('one third shaded, after a sweep', 2.0, shade, sweep_at=(.8,), window=(1.8, 2)),
 'batteries cut off: 15.6 kW into 330 mF, no load left': lambda: simulate('batteries cut off: 15.6 kW into 330 mF, no load left', .5, full, bank=.33, load=dump_load, n=26),
}
def go(k): return CASES[k]()

if __name__ == '__main__':
    with ProcessPoolExecutor() as ex: R = {r['name']: r for r in ex.map(go, CASES)}
    bad = []
    def ok(c, m): c or bad.append(m)
    for n, r in R.items():
        print(f"{n}: tracked {r['eff']:.1f}% of the available energy; ends at {r['vin']:.1f} V, {r['p']:.0f} W of {r['best']:.0f} W; inductor average up to {r['il']:.1f} A; bus peak {r['vb']:.2f} V")
        ok(r['il'] < 23.5, n + ': average current too high')
    ok(R['full sun, from start']['eff'] > 99, 'full sun'); ok(R['20 % sun']['eff'] > 98, '20 %'); ok(R['moving cloud, 30-100-30 % at 50 %/s']['eff'] > 97, 'ramp')
    ok(R['one third shaded, after a sweep']['eff'] > 97, 'sweep'); ok(R['batteries cut off: 15.6 kW into 330 mF, no load left']['vb'] < 106.4, 'bus peak')
    print('FAILED: ' + '; '.join(bad) if bad else 'all checks pass'); sys.exit(bool(bad))
