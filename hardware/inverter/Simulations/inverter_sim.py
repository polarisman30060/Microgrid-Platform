"""Time-domain check of the half-bridge inverter (+/-200 V split bus to 120 V or 120/240 V, 60 Hz).

Every PWM edge is followed. The digital control runs once per PWM period with one period of delay, as on the real card.
Modelled: inductor saturation, dead-time voltage loss, both 60 mF rails, a Boost that can only charge them (diodes,
slow voltage loop, 15 kW limit), the current limits and the hardware trip.
Not modelled: switching edges and ringing, temperature, sensor noise, core loss, wiring between the bus and module.
Motors are simple equivalent circuits, so motor results are estimates.

Run (about 15 s on 4 cores, standard library only): python hardware/inverter/Simulations/inverter_sim.py [case ...]
"""
import cmath, math, sys
from concurrent.futures import ProcessPoolExecutor
PI = math.pi
FSW, C_F, R_L, DEAD = 50e3, 10e-6, 0.03, 150e-9    # PWM rate, filter C, inductor+switch ohms, dead time
L0, I50, KSAT = 255e-6, 123.5, 2.43                # 48 turns on 3x 78908A7: 80% left at 70 A, 50% at 123 A
C_BANK = 60e-3                                     # each rail, shared bank
I_SOFT, I_TRIP = 60.0, 85.0                        # firmware clamp, latched hardware trip (A peak)
T_TRIP = 4.5e-6                                    # LEM HO sensor 3.5 us max, then logic and driver
W = 2 * PI * 60
def Lof(i): return L0 / (1 + (abs(i) / I50) ** KSAT)

class Leg:
    def __init__(s, phase=0., vref=120., rv=0., soft=I_SOFT, trip=I_TRIP):
        s.ph, s.vr, s.rv, s.soft, s.trip = phase, vref * math.sqrt(2), rv, soft, trip
        s.i = s.v = s.io = 0.; s.d = s.dn = .5; s.z = [0j] * 4; s.off = s.stuck = s.frozen = False
        s.t_over = s.pk = 0.; s.t_trip = None
    def control(s, t, vt, vb):
        if s.frozen: return
        T = 1 / FSW; s.d = s.dn
        ramp = min(1., t / .02)
        ref = ramp * s.vr * math.sin(W * t + s.ph) - s.rv * s.io
        e = ref - s.v; r = 0.
        for k, h in enumerate((1, 3, 5, 7)):
            g = (60., 25., 20., 15.)[k]
            s.z[k] = s.z[k] * cmath.exp(1j * W * h * T) + g * T * e
            r += (s.z[k] * cmath.exp(1j * W * h * 1.5 * T)).real
        icap = ramp * s.vr * W * C_F * math.cos(W * t + s.ph)
        iref = .09 * e + r + icap + s.io
        if abs(iref) > s.soft:
            iref = math.copysign(s.soft, iref); s.z = [z * .97 for z in s.z]     # stop wind-up while limiting
        u = s.v + 6.0 * (iref - s.i)
        s.dn = min(1., max(0., (u + vb) / (vt + vb)))
    def step(s, k, N, dt, t, vt, vb):
        """one time step; returns charge drawn from top and bottom rails"""
        a, b = N * (1 - s.d) / 2, N * (1 + s.d) / 2
        on = max(0., min(b, k + 1) - max(a, k))
        i = s.i
        if s.stuck: on = 1.
        elif s.off:
            if abs(i) < .2: s.i = 0.; s.v += -s.io / C_F * dt; return 0., 0.
            on = 0. if i > 0 else 1.                                              # body diodes send energy back
        else:
            if abs(i) > s.trip: s.t_over += dt
            else: s.t_over = 0.
            if s.t_over >= T_TRIP: s.off = True; s.t_trip = t
        vsw = on * vt - (1 - on) * vb
        if not s.off and not s.stuck: vsw -= (vt + vb) * DEAD * FSW * max(-1., min(1., i / 4))
        s.i += (vsw - s.v - R_L * i) / Lof(i) * dt
        s.v += (s.i - s.io) / C_F * dt
        if abs(s.i) > s.pk: s.pk = abs(s.i)
        return on * i, -(1 - on) * i

class Boost:
    """Diode-fed rails: it can charge either rail, never discharge one. Slow (about 4 Hz) loop on the total."""
    def __init__(s, vset): s.x = 0.; s.vset = vset
    def step(s, vt, vb, T):
        e = s.vset - vt - vb; s.x = min(37.5, max(0., s.x + 40. * e * T))
        i = min(37.5, max(0., s.x + 1.5 * e))
        # equal secondary windings feed the lower rail first (0.1 ohm steering)
        d = (vt - vb) / .2; return max(0., min(2 * i, i - d)), max(0., min(2 * i, i + d))

def stats(rec, vref):
    n = len(rec); f1 = sum(v * cmath.exp(-2j * PI * k * 1 / n * CYC) for k, v in enumerate(rec)) * 2 / n
    har = 0.
    for h in range(2, 41):
        har += abs(sum(v * cmath.exp(-2j * PI * k * h / n * CYC) for k, v in enumerate(rec)) * 2 / n) ** 2
    return math.sqrt(sum(v * v for v in rec) / n), 100 * math.sqrt(har) / abs(f1)
CYC = 3

class RL:
    def __init__(s, R, L=20e-6, t_on=0.): s.R, s.L, s.t, s.i = R, L, t_on, 0.
    def step(s, v, dt, t):
        if t >= s.t: s.i = (s.i + v * dt / s.L) / (1 + s.R * dt / s.L)
        return s.i
class HalfWave(RL):
    """A hair dryer on its low setting: a diode in series with the heater."""
    def step(s, v, dt, t): s.i = v / s.R if v > 0 and t >= s.t else 0.; return s.i
class Rect:
    """Capacitor-input power supplies."""
    def __init__(s, P, C, Rs=.3, L=50e-6, t_on=0.): s.P, s.C, s.Rs, s.L, s.t = P, C, Rs, L, t_on; s.i = 0.; s.vc = 0.
    def step(s, v, dt, t):
        if t < s.t: return 0.
        if s.i == 0. and abs(v) <= s.vc + 1.5: i = 0.
        else:
            sg = math.copysign(1, s.i if s.i else v)
            i = s.i + (v - sg * (s.vc + 1.5) - s.Rs * s.i) / s.L * dt
            if i * sg < 0: i = 0.
        s.i = i; s.vc += (abs(i) - (s.P / s.vc if s.vc > 50 else 0.)) / s.C * dt; return i
class Motor:
    """Induction motor, one equivalent circuit: stator R+L, magnetising L in parallel with rotor R/slip."""
    def __init__(s, V, lra, inertia, tload=.35, t_on=.05):
        Z = V / lra; s.V = V; s.R1 = .33 * Z; s.Ll = .75 * Z / W; s.R2 = .33 * Z; s.Lm = 9 * Z / W
        s.t, s.H, s.TL = t_on, inertia, tload; s.i = s.im = 0.; s.w = 0.; s.p0 = (V / Z) ** 2 * s.R2; s.t_run = None
    def step(s, v, dt, t):
        if t < s.t: return 0.
        sl = max(.02, 1 - s.w); Rr = s.R2 / sl; vm = Rr * (s.i - s.im)
        # implicit in the fast rotor branch
        s.i = (s.i + dt / s.Ll * (v + Rr * s.im)) / (1 + dt / s.Ll * (s.R1 + Rr)); vm = Rr * (s.i - s.im)
        s.im += vm / s.Lm * dt
        tq = vm * vm / Rr / s.p0                       # torque, 1 = locked rotor at full voltage
        s.w = max(0., s.w + (tq - (s.TL if s.w > 0 or tq > s.TL else tq)) / s.H * dt)
        if s.w > .9 and s.t_run is None: s.t_run = t - s.t
        return s.i

def run(legs, loads, T_end, N=40, balancer=False, event=None, dump=None, vbus=400.):
    """loads: list of (function giving voltage from legs, load, list of (leg, sign))"""
    vt = vb = vbus / 2; b = Boost(vbus); dt = 1 / FSW / N; rec = [[] for _ in legs]; m = dict(vtmax=0., vbmax=0., vmin=999.)
    n = int(round(T_end * FSW)); keep = n - int(round(CYC / 60 * FSW))
    for c in range(n):
        t0 = c / FSW; it, ib = b.step(vt, vb, 1 / FSW)
        if balancer: ibal = max(-3., min(3., (vt - vb) * 2.)); it -= ibal; ib += ibal
        for g in legs: g.control(t0, vt, vb)
        if event: event(t0, legs)
        for k in range(N):
            t = t0 + k * dt; qt = -it; qb = -ib
            for g in legs: g.io = 0.
            for vf, ld, conn in loads:
                i = ld.step(vf(legs), dt, t)
                for j, sg in conn: legs[j].io += sg * i
            for g in legs:
                x, y = g.step(k, N, dt, t, vt, vb); qt += x; qb += y
            vt -= qt / C_BANK * dt; vb -= qb / C_BANK * dt
        m['vtmax'] = max(m['vtmax'], vt); m['vbmax'] = max(m['vbmax'], vb); m['vmin'] = min(m['vmin'], vt, vb)
        if c >= keep:
            for j, g in enumerate(legs): rec[j].append(g.v)
        if max(vt, vb) > 218 and 't218' not in m: m['t218'] = t0
        if dump is not None and c % 5 == 0: dump.append((t0, [g.v for g in legs], [g.i for g in legs], vt, vb))
    m['v'] = [stats(r, 120) if any(r) else (0., 0.) for r in rec]; m['end'] = (vt, vb); return m
A = lambda L: L[0].v
def fmt(m, legs): return '  '.join(f'L{j+1} {v:5.1f} V rms, THD {h:.1f}%, inductor peak {g.pk:.0f} A' for j, ((v, h), g) in enumerate(zip(m['v'], legs))) \
    + f" | rails {m['vmin']:.0f}-{max(m['vtmax'], m['vbmax']):.0f} V"

def c_wave(name, ld, vbus=400.):
    g = [Leg()]; return f'{name}: ' + fmt(run(g, [(A, ld, [(0, 1)])], .2, vbus=vbus), g)
def c_unbal():
    g = [Leg(), Leg(PI)]; m = run(g, [(A, RL(6.), [(0, 1)])], .3); return 'Variant B, 20 A on L1 only: ' + fmt(m, g)
def c_bal():
    g = [Leg(), Leg(PI)]; m = run(g, [(lambda L: L[0].v - L[1].v, RL(12.), [(0, 1), (1, -1)])], .3); return 'Variant B, 20 A at 240 V: ' + fmt(m, g)
def c_half(bal):
    g = [Leg()]; m = run(g, [(A, HalfWave(9.6), [(0, 1)])], 1.5, N=20, balancer=bal)
    return f"Half-wave load 1500 W heater on low, balancer {'ON ' if bal else 'OFF'}: rails end +{m['end'][0]:.0f}/-{m['end'][1]:.0f} V, 218 V trip " + (f"reached after {m['t218']:.2f} s" if 't218' in m else 'not reached')
def c_motor(name, V, lra, H, soft, nm=1, two=False, tl=.35):
    k = nm                                         # nm identical modules in parallel act as one module nm times larger
    mot = Motor(V, lra / k, H, tl); d = []; legs = [Leg(soft=soft, trip=soft + 25)] + ([Leg(PI, soft=soft, trip=soft + 25)] if two else [])
    ld = [((lambda L: L[0].v - L[1].v) if two else A, mot, [(0, 1)] + ([(1, -1)] if two else []))]
    run(legs, ld, 1.6, N=20, dump=d); n = 167                    # dump holds 10 points per ms
    v = [x[1][0] for x in d if x[0] >= .067]; dip = min(math.sqrt(sum(y * y for y in v[j:j + n]) / n) for j in range(0, len(v) - n, 40))
    r = f'running after {mot.t_run:.2f} s' if mot.t_run else f'DID NOT START (reached {100*mot.w:.0f}% speed)'
    return f'{name}, load torque {100*tl:.0f}%, {nm} module(s) limited to {soft:.0f} A peak: {r}; ' + ('TRIPPED ' if any(g.off for g in legs) else 'no trip; ') + f"inductor peak {max(g.pk for g in legs):.0f} A, 120 V side dips to {dip:.0f} V"
def c_short(frozen, phase, R=.02):
    g = [Leg()]; t = .1 + phase / 360 / 60; io = []
    class S(RL):
        def step(s, v, dt, tt): i = RL.step(s, v, dt, tt); io.append(abs(i)); return i
    def ev(tt, L):
        if frozen and tt >= t: L[0].frozen = True
    run(g, [(A, RL(6.), [(0, 1)]), (A, S(R, 3e-6, t), [(0, 1)])], .115, N=160, event=ev)
    q = f'hardware latched off {1e6*(g[0].t_trip-t):.0f} us after the short' if g[0].off else 'current held at the 60 A clamp, no hardware trip'
    return f"Dead short at {phase} deg, firmware {'FROZEN' if frozen else 'working'}: switch and inductor peak {g[0].pk:.0f} A, filter capacitor dumps {max(io):.0f} A into the short; {q}"
def c_stuck():
    g = [Leg()]; d = []; hit = []
    def ev(t, L):
        if t >= .1125 and not L[0].stuck: L[0].stuck = True
        if t >= .1125: hit.append(L[0].v)
    m = run(g, [(A, RL(120.), [(0, 1)])], .13, event=ev, dump=d); v = [x[1][0] for x in d if x[0] >= .1125]
    return f'Upper switch fails shorted at the negative peak, 1 A load, no surge arrester: output rings to {max(v):.0f} V, then sits at {v[-1]:.0f} V DC until a contactor opens'
def c_par(deg, rv, fail=False):
    # each module reaches one shared 30 A load through 1.5 m of cable (15 mohm); cable inductance is a 0.1 ms lag
    a, b_ = Leg(rv=rv), Leg(phase=math.radians(deg), rv=rv); legs = [a, b_]
    class Load:
        def __init__(s, j): s.j = j
        def step(s, v, dt, t):
            r = .015; Rl = 4.0; on = [not (fail and t >= .1), True]
            if fail and t >= .1: legs[0].off = True
            G_ = 1 / Rl + sum(o / r for o in on); vb = sum(o * g.v / r for o, g in zip(on, legs)) / G_
            i = (legs[s.j].v - vb) / r if on[s.j] else 0.; tgt[s.j] += (i - tgt[s.j]) * dt / 1e-4; mx.append(abs(tgt[1])) if s.j else None
            sq[s.j][0] += tgt[s.j] ** 2 * (t > .05) * dt; circ[0] += ((tgt[0] - tgt[1]) / 2) ** 2 * (t > .05) * dt * s.j; return tgt[s.j]
    tgt = [0., 0.]; sq = [[0.], [0.]]; mx = []; circ = [0.]
    m = run(legs, [(lambda L: 0, Load(0), [(0, 1)]), (lambda L: 0, Load(1), [(1, 1)])], .15, N=20)
    rms = [math.sqrt(x[0] / .1) for x in sq]
    if fail: return f'Two modules sharing 30 A, first one drops out: second peaks at {max(mx):.0f} A, output then {m["v"][1][0]:.1f} V rms, ' + ('TRIPPED' if b_.off else 'no trip')
    return f'Two modules sharing 30 A, {deg} deg phase error, {rv} ohm virtual resistance: {rms[0]:.1f} A and {rms[1]:.1f} A, of which {math.sqrt(circ[0] / .1):.1f} A only circulates'

CASES = {
 'none': (c_wave, 'No load', RL(1e5, 1e-3)), 'res': (c_wave, 'Variant A, 20 A resistive', RL(6.)),
 'pf': (c_wave, '20 A at 0.7 power factor', RL(4.2, 4.28 / W)), 'rect': (c_wave, 'Capacitor-input electronics, 900 W', Rect(900, 1.5e-3)),
 'surge40': (c_wave, '40 A rms resistive', RL(3.)), 'surgelow': (c_wave, '40 A rms resistive, bus sagging to 380 V', RL(3.), 380.), 'inrush': (c_wave, '2200 uF power supply plugged in at the peak', Rect(200, 2.2e-3, .15, 20e-6, .1042)),
 'bal': (c_bal,), 'unbal': (c_unbal,), 'half0': (c_half, False), 'half1': (c_half, True),
 'short1': (c_short, False, 90), 'short2': (c_short, False, 0), 'short3': (c_short, True, 90), 'stuck': (c_stuck,),
 'm1a': (c_motor, 'Fridge (15 A rms locked)', 120, 15, .25, 40), 'm1b': (c_motor, 'Fridge (15 A rms locked)', 120, 15, .25, 60),
 'm2a': (c_motor, '1/2 HP pump (45 A rms locked)', 120, 45, .25, 40), 'm2b': (c_motor, '1/2 HP pump (45 A rms locked)', 120, 45, .25, 60),
 'm2d': (c_motor, '1/2 HP pump (45 A rms locked)', 120, 45, .25, 40, 1, False, .5), 'm2e': (c_motor, '1/2 HP pump (45 A rms locked)', 120, 45, .25, 60, 1, False, .5),
 'm2c': (c_motor, '1/2 HP pump (45 A rms locked)', 120, 45, .25, 40, 2),
 'm3a': (c_motor, '3 ton air conditioner, 240 V (75 A rms locked)', 240, 75, .2, 60, 1, True),
 'm3b': (c_motor, '3 ton air conditioner, 240 V (75 A rms locked)', 240, 75, .2, 60, 2, True),
 'par0': (c_par, 0., .25), 'par1': (c_par, 1., .25), 'par2': (c_par, 1., 0.05), 'parf': (c_par, 0., .25, True),
}
def go(k): f, *a = CASES[k]; return f(*a)
if __name__ == '__main__':
    ks = sys.argv[1:] or list(CASES)
    with ProcessPoolExecutor(4) as e:
        for k, r in zip(ks, e.map(go, ks)): print(f'[{k}] {r}', flush=True)
