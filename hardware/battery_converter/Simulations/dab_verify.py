"""Operating-range check of the 2.5 kW battery converter (dual active bridge, 40.0-58.4 V pack to the 96 V bus).

Solves the steady 75 kHz waveforms exactly (straight-line current segments) for any pulse width of either bridge and
any phase shift, then picks the setting with the least estimated loss. All currents are on the PACK side of the 4:8
transformer unless a name says bus. Loss figures use estimated device data, marked below; nothing is measured.
Not modelled here: dead time, switch capacitance, faults and timing errors. Those are in dab_spice.py.

Run (under a minute, needs numpy): python hardware/battery_converter/Simulations/dab_verify.py
"""
import numpy as np, sys
from concurrent.futures import ProcessPoolExecutor
F, N, L, LM = 75e3, 2.0, 0.65e-6, 16e-6          # Hz, turns ratio, total series inductance, magnetising inductance
T = 1 / F
R1, R2 = 13.5e-3, 5.0e-3                         # ohm: pack loop (2 switches hot 5.3 m each + copper), bus loop / 4
COSS, QRR, TOFF = 5e-9, 0.7e-6, 25e-9            # ESTIMATES per switch: charge-equivalent capacitance, recovery, fall time
FIXED = 18.0                                     # ESTIMATE, W: control card, eight gate drives, fan
CORE = 14.0                                      # ESTIMATE, W: cores 5, eddy loss in the litz windings 9 (section 6)
DT = 200e-9                                      # dead time
IZ1, IZ2 = 3.0, 4.0                              # A (pack side) wanted at each edge until the dead time ends

def wave(V1, Vb, D1, D2, ph, L=L, Lm=LM, f=F):
    """D1, D2: pulse width / half period. ph: phase of the bus bridge / half period, positive = pack to bus."""
    D1, D2, ph = [a.astype(float) for a in np.broadcast_arrays(D1, D2, ph)]
    V2, h = Vb / N, .5 / f
    e = np.stack([.5 - D1/2, .5 + D1/2, .5 - D2/2 + ph, .5 + D2/2 + ph])          # the four edges
    x = np.sort(np.concatenate([np.zeros((1,) + D1.shape), e % 1, np.ones((1,) + D1.shape)]), 0)
    m = (x[1:] + x[:-1]) / 2; w = (x[1:] - x[:-1]) * h
    pulse = lambda y, D: np.where(abs(y % 1 - .5) < D/2, 1., 0.) * np.where(np.floor(y) % 2 == 0, 1, -1)
    v1, v2 = V1 * pulse(m, D1), V2 * pulse(m - ph, D2)
    def integ(v):
        i = np.concatenate([np.zeros((1,) + D1.shape), np.cumsum(v * w, 0)]); return i - i[-1] / 2
    i2 = integ(v1 - v2) / L; im = integ(v1) / Lm; i1 = i2 + im
    ms = lambda i, g=1: ((i[1:]**2 + i[1:]*i[:-1] + i[:-1]**2) / 3 * g * w).sum(0) / h
    av = lambda i, g: ((i[1:] + i[:-1]) / 2 * g * w).sum(0) / h
    def at(i, y):                                 # current at time y, using half-wave symmetry
        k = np.floor(y); y = y - k; j = np.clip((x[1:-1] < y - 1e-9).sum(0), 0, 4)
        a, b = np.take_along_axis(x, j[None], 0)[0], np.take_along_axis(x, j[None] + 1, 0)[0]
        p, q = np.take_along_axis(i, j[None], 0)[0], np.take_along_axis(i, j[None] + 1, 0)[0]
        return (p + (q - p) * (y - a) / np.maximum(b - a, 1e-12)) * np.where(k % 2 == 0, 1, -1)
    s1, s2 = v1 / V1, v2 / max(V2, 1e-9)
    P = av(i1, v1); I1, I2 = np.sqrt(ms(i1)), np.sqrt(ms(i2))
    # current that is available to swing each leg softly (negative = hard switched)
    z = [-at(i1, e[0]), at(i1, e[1]), at(i2, e[2]), -at(i2, e[3])]
    # ... and still flowing the right way when the dead time ends; otherwise the leg swings back and closes hard
    k = 2 * DT * f; za = [-at(i1, e[0] + k), at(i1, e[1] + k), at(i2, e[2] + k), -at(i2, e[3] + k)]
    zs = [np.minimum(a, b) for a, b in zip(z, za)]
    r = dict(P=P, I1=I1, I2=I2, pk=abs(i1).max(0), pk2=abs(i2).max(0), z1=np.minimum(zs[0], zs[1]), z2=np.minimum(zs[2], zs[3]),
             cap1=np.sqrt(np.maximum(ms(i1, abs(s1)) - av(i1, s1)**2, 0)), cap2=np.sqrt(np.maximum(ms(i2, abs(s2)) - av(i2, s2)**2, 0)) / N)
    r['didt'] = np.sqrt(((v1 - v2)**2 / L**2 * w).sum(0) / h)
    cond = I1**2 * R1 + I2**2 * R2; sw = 0
    for zz, zq, V, iz, q in ((z[0], zs[0], V1, IZ1, 1), (z[1], zs[1], V1, IZ1, 1), (z[2], zs[2], Vb, IZ2, N), (z[3], zs[3], Vb, IZ2, N)):
        off = np.maximum(zz, 0) / q; short = np.clip(1 - zq / iz, 0, 1)
        sw = sw + f * 2 * (.5 * V * off * TOFF + 3 * short * COSS * V * V + np.where(zz < 0, QRR * V * np.minimum(-zz / 20, 1), 0))
    r['cond'], r['sw'], r['loss'] = cond, sw, cond + sw + FIXED + CORE
    return r

def solve(V1, Vb, P, L=L, Lm=LM, sps=False, soft=True):
    """Least-loss setting that moves P watts (P > 0: discharging). Returns None if it cannot."""
    g = np.array([1.]) if sps else np.linspace(.04, 1, 49)
    d1, d2 = [a.ravel() for a in np.meshgrid(g, g, indexing='ij')]
    ph = np.linspace(0, .5, 26)[:, None] * np.sign(P); lo = None
    p = wave(V1, Vb, d1[None], d2[None], ph, L, Lm)['P'] * np.sign(P)
    j = np.argmax(p >= abs(P), 0); good = (p.max(0) >= abs(P)) & (j > 0)
    if not good.any(): return None
    d1, d2, j = d1[good], d2[good], j[good]; a, b = np.abs(ph[j - 1, 0]), np.abs(ph[j, 0])
    for _ in range(16):
        c = (a + b) / 2; hi = wave(V1, Vb, d1, d2, c * np.sign(P), L, Lm)['P'] * np.sign(P) >= abs(P); b = np.where(hi, c, b); a = np.where(hi, a, c)
    r = wave(V1, Vb, d1, d2, b * np.sign(P), L, Lm); k = int(np.argmin(r['loss']))
    o = {n: float(v[k]) for n, v in r.items()}; o.update(d1=d1[k], d2=d2[k], phi=180 * b[k] * np.sign(P)); return o

def rectify(V1, Vb, D1, vf=.9, cyc=40, n=1000):
    """Soft-start, first part: pack bridge at pulse width D1, bus bridge used only as a diode bridge. Returns bus amps, peak."""
    D1 = np.asarray(D1, float); i = np.zeros_like(D1); im = i.copy(); q = i.copy(); pk = i.copy(); dt = T / n; V2 = (Vb + 2 * vf) / N
    for c in range(cyc):
        for k in range(n):
            y = (2 * k + 1) / n; s = 1 if y < 1 else -1; v = np.where(abs(y % 1 - .5) < D1 / 2, V1 * s, 0.)
            drive = v - i * (R1 + R2); sg = np.sign(i); new = i + (drive - np.where(i != 0, sg, np.sign(drive)) * V2) / L * dt
            new = np.where((i == 0) & (abs(drive) <= V2), 0, np.where((i != 0) & (new * sg < 0), 0, new)); i = new; im += v / LM * dt
            if c == cyc - 1: q += abs(i) * dt; pk = np.maximum(pk, abs(i + im - 0))
    return q / T / N, pk

def job(a): return a, solve(*a[1], **a[2])

if __name__ == '__main__':
    V1s, Vbs = (40., 48., 51.2, 58.4), (91.2, 96., 100.8)
    print('1. DRAFT INDUCTOR: most power at 48 V / 96 V, V1*V2/(8*f*L):')
    for l in (2.2e-6, 2.8e-6, L): print(f'   {l*1e6:.2f} uH on the pack side: {48*48/(8*F*l)/1e3:.2f} kW at best')
    print('   Draft series capacitor with this inductor resonates at ' + ', '.join(f'{c*1e6:.0f} uF {1/(2*np.pi*np.sqrt(L*c))/1e3:.0f} kHz' for c in (10e-6, 20e-6)) + ' (switching is 75 kHz)')
    J = []
    for P in (2500, -2500, 3000, -3000, 1250, -1250, 500, 200):
        for v in V1s:
            for b in Vbs: J.append((('map', P), (v, b, P), {}))
    for v in V1s:
        for b in (91.2, 100.8): J.append((('sps', 2500), (v, b, 2500), dict(sps=True)))
    for l in (.85, 1.15):                          # winding error, fault-edge bus voltages, 3 kW, with and without the pulse-width table
        for v in (40., 58.4):
            for b in (84., 91.2, 100.8, 104.):
                for P in (3000, -3000):
                    for s in (True, False): J.append((('worst', l, s), (v, b, P), dict(L=L * l, sps=s)))
    for b in (20., 30., 48., 70., 85., 96.):       # second part of soft-start, both bridges switching, 12 A into the bus
        for v in V1s: J.append((('start',), (v, b, 12. * b), {}))
    with ProcessPoolExecutor(4) as ex: Z = list(ex.map(job, J, chunksize=2))
    get = lambda t: [(a[1], r) for a, r in Z if a[0] == t]
    print('\n2. LEAST-LOSS SETTING, power through the tank. Summary over pack 40-58.4 V, bus 91.2-100.8 V')
    for P in (3000, -3000, 2500, -2500, 1250, -1250, 500, 200):
        l = [r for _, r in get(('map', P))]; w = lambda n: max(r[n] for r in l)
        print(f"   {'discharge' if P > 0 else 'charge   '} {abs(P)} W: rms up to pack {w('I1'):.0f} bus {w('I2')/N:.0f} A, peak {w('pk'):.0f} A, phase up to {max(abs(r['phi']) for r in l):.0f} deg, loss {min(r['loss'] for r in l):.0f}-{w('loss'):.0f} W, "
              f"port capacitor ripple pack {w('cap1'):.0f} bus {w('cap2'):.0f} A rms, soft switching at {sum(min(r['z1'], r['z2']) > 1 for r in l)} of {len(l)} points")
    for P in (2500, -2500):
        print(f"   --- {'discharge' if P > 0 else 'charge'} 2500 W in detail")
        for (v, b, _), r in get(('map', P)):
            print(f"   pack {v:4.1f} bus {b:5.1f}: D1 {r['d1']:.2f} D2 {r['d2']:.2f} phase {r['phi']:6.1f} deg | rms pack {r['I1']:4.1f} bus {r['I2']/N:4.1f} A, peak {r['pk']:5.1f} A | least edge current pack {r['z1']:5.1f} bus {r['z2']/N:5.1f} A | loss {r['loss']:4.0f} W, {100*(1-r['loss']/abs(P)):.1f}%")
    print('\n3. FULL-WIDTH PULSES ONLY (simple phase shift), 2500 W discharge')
    for (v, b, _), r in get(('sps', 2500)): print(f"   pack {v:4.1f} bus {b:5.1f}: rms {r['I1']:.0f} peak {r['pk']:.0f} A, edge current pack {r['z1']:.0f} bus {r['z2']/N:.0f} A, loss {r['loss']:.0f} W")
    W = [(a, r) for a, r in Z if a[0][0] == 'worst']; print('\n4. WORST PEAK at 3 kW, bus 84-104 V, inductance +-15 %')
    for s in (True, False):
        l = [(r['pk'], a) for a, r in W if a[0][2] == s and r]; m = max(l, key=lambda q: q[0]); print(f"   {'full-width pulses' if s else 'with pulse-width table'}: {m[0]:.0f} A at pack {m[1][1][0]} V, bus {m[1][1][1]} V, {m[1][1][2]} W, L x{m[1][0][1]}")
    print('   settings that cannot reach 3 kW:', [(a[1], a[0][1]) for a, r in W if r is None] or 'none')
    print('\n5. SOFT-START OF THE COLD BUS')
    for l in (.01, 5., 10.):
        i, pk = rectify(51.2, l, np.array([.04, .06, .08, .10, .12, .16, .2])); print(f"   diode mode, bus {l:4.0f} V: pulse width 4,6,8,10,12,16,20 % -> bus A " + ' '.join(f'{x:.0f}' for x in i) + ' | tank peak A ' + ' '.join(f'{x:.0f}' for x in pk))
    for v in (40., 58.4):
        i, pk = rectify(v, .01, np.linspace(.01, .3, 59)); k = int(np.argmax(i >= 12)); print(f"   dead bus, pack {v}: 12 A needs {100*np.linspace(.01,.3,59)[k]:.1f} % pulse width, tank peak {pk[k]:.0f} A")
        w = wave(v, .01, np.array([1.]), np.array([1.]), np.array([0.0])); print(f"     full-width pulses instead, as the draft sequence implies: tank peak {w['pk'][0]:.0f} A at ANY phase shift")
    print('   12 A into the bus with both bridges switching:')
    for (v, b, _), r in get(('start',)): print(f"     bus {b:3.0f} pack {v:4.1f}: D1 {r['d1']:.2f} D2 {r['d2']:.2f} phase {r['phi']:.0f} peak {r['pk']:.0f} A rms {r['I1']:.0f} A loss {r['loss']:.0f} W")
    for c in (330e-3, 430e-3): print(f'   {c*1e3:.0f} mF to 96 V at 12 A: {c*96/12:.1f} s, {.5*c*96**2:.0f} J')
    print('\n6. TRANSFORMER, 4:8 turns on one U93/76/30 pair (840 mm2), 1.0 mm total gap')
    mu = 4e-7 * np.pi; lg = 1.0e-3 + .354 / 2000
    print(f"   Lm {mu*16*840e-6*1.08/lg*1e6:.1f} uH, flux {58.4*T/(4*4*840e-6)*1e3:.0f} mT peak at 58.4 V, {108*T/(4*8*840e-6)*1e3:.0f} mT at 108 V bus, plus {mu*4/lg*1e3:.1f} mT per amp of DC in the pack winding")
    for n, hw in ((4, .055), (4, .075), (6, .075)): print(f"   leakage estimate, {n}:{2*n} turns spread over {hw*1e3:.0f} mm: {mu*n*n*.175/hw*(1.2e-3+11e-3/3)*1e6:.2f} uH on the pack side before leads (total allowed {L*1e6:.2f} uH)")
    # Eddy loss of round strands in the leakage field: d^2 <(dB/dt)^2> / (16 rho) per volume, field rising linearly through each winding
    dd = max(r['didt'] for t in (2500, -2500) for _, r in get(('map', t))); vol = 20e-6 * 4 * .175 + 10e-6 * 8 * .19
    for name, d in (('26 AWG (Boost and generator wire)', .405e-3), ('32 AWG', .202e-3), ('38 AWG litz', .101e-3)):
        print(f"   winding eddy loss at 2.5 kW, strands of {name}: about {d*d*(mu*4*dd/.075)**2/3/(16*2.2e-8)*vol:.0f} W on top of {70**2*2.2e-8*.7/20e-6 + 35**2*2.2e-8*1.52/10e-6:.0f} W of plain resistance loss")
    for i in (151 / 2, 175 / 2, 258 / 2): print(f"   external inductor, 1.4 uH, 3 turns on E55/28/21 (353 mm2): {1.4e-6*i/(3*353e-6)*1e3:.0f} mT at {i:.0f} A")
