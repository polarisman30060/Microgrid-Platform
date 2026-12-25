"""Closed-loop check of one 5 kW half-bridge phase: can the current loop reject the link's 120 Hz ripple?

Same tank equations as the generator's gen_fbllc_verify.py. Once per switching period the loop compares the average
tank current with its target and moves the frequency; a second term reacts directly to the measured link voltage.

Run (a few seconds): python hardware/utility_tie/Simulations/ut_llc_loop.py
"""
from concurrent.futures import ProcessPoolExecutor
from math import sin, pi
LR, LM, CR, N, VF, R = 14.3e-6, 50e-6, .748e-6, 2., 1.5, .05

def run(a):
    name, vbus, ripple, kp, ki, kff, target, ev, err, floor = a
    M = 300; i = im = 0.; v = 0.; st = 0; t = 0.; f = 70e3; x = 70e3
    peak = 0.; pw = []; fs = []; tr = 0.; meas = 0.; lr, lm, cr = LR*err[0], LM*err[1], CR*err[2]
    vc0 = N*(vbus + VF); T = .045
    while t < T:
        vl = 400 + ripple/2*sin(2*pi*120*t)
        vb = vbus
        if ev == "dip" and t > .030: vl -= min((t - .030)*4.5e3, 35)   # link falling at full load with no line
        if ev == "bus" and t > .030: vb = vbus - min((t - .030)*1.0e3, 4)  # bus pulled down 4 V in 4 ms by a load step
        vc = N*(vb + VF); tr = min(target, target*t/.010)               # 10 ms ramp here; the real one is slower
        e = tr - meas; x = min(max(x - ki*e, floor), 110e3)
        f_new = min(max(x - kp*e + kff*((vl - 400) - 4.17*(vb - vbus)), floor), 110e3)
        f, f_new = f_new, f                                             # result used from the next period
        dt = 1/(f*M); s = 0.; q = 0.
        for k in range(M):
            u = (vl/2 if k < M/2 else -vl/2) - v - R*i
            off = u*lm/(lr + lm)
            if st == 0: st = 1 if off >= vc else (-1 if off <= -vc else 0)
            vm = st*vc if st else off
            i += (u - vm)/lr*dt; im += vm/lm*dt; v += i/cr*dt
            if st and (i - im)*st <= 0: im = i; st = 0
            elif not st: im = i
            s += abs(i); q += abs(i - im)
            if t > .015 and abs(i) > peak: peak = abs(i)
        meas = s/M; t += 1/f
        if t > .020: pw.append(N*q/M*vb); fs.append(f)
    return name, peak, min(pw), max(pw), sum(pw)/len(pw), min(fs), max(fs)

if __name__ == "__main__":
    n = (1, 1, 1); g = (20., 6.); F = 40.; I = 30.
    J = [("feedback only", 96., 10.4, *g, 0., I, "", n, 42e3),
         ("feedback + link feedforward", 96., 10.4, *g, F, I, "", n, 42e3),
         ("same, bus 100.8 V", 100.8, 10.4, *g, F, I, "", n, 42e3),
         ("same, bus 91.2 V", 91.2, 10.4, *g, F, I, "", n, 42e3),
         ("same, link ripple doubled (worn capacitors)", 96., 21., *g, F, I, "", n, 42e3),
         ("same, loose windings", 96., 10.4, *g, F, I, "", (1.15, .85, 1.05), 39e3),
         ("same, tight windings", 96., 10.4, *g, F, I, "", (.85, 1.15, .95), 45e3),
         ("same, line lost: link falls 35 V in 8 ms", 96., 10.4, *g, F, I, "dip", n, 42e3),
         ("same, bus pulled down 4 V in 4 ms", 96., 10.4, *g, F, I, "bus", n, 42e3),
         ("same, quarter power", 96., 3., *g, F, 14., "", n, 42e3)]
    with ProcessPoolExecutor(4) as ex:
        for nm, pk, lo, hi, av, fa, fb in ex.map(run, J):
            print(f"{nm}: tank peak {pk:.0f} A; power {av:.0f} W average, {lo:.0f}-{hi:.0f} W; {fa/1e3:.1f}-{fb/1e3:.1f} kHz")
