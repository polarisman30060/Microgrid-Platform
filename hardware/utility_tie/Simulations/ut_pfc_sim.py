"""Time-domain check of the utility-tie first stage: two-phase interleaved boost PFC, 120/240 VAC to the 400 V link.

Every switching edge is simulated. The control runs as firmware would: one current sample per switching period, one
period of delay, and a slow voltage loop updated 120 times a second. The second stage is a constant-power load that stops
on any trip, and stops below V_LOW so the link stays above the line's crest.
The inductor falls with current (sendust roll-off, approximate). Trips act after a delay for the current sensor.
Not modelled: common-mode noise, switching edges, diode recovery, temperature, phase-locked loop (assumed perfect).

Run (about 1 min, needs numpy): python hardware/utility_tie/Simulations/ut_pfc_sim.py
"""
import numpy as np
FS, FL, SUB = 65e3, 60.0, 100              # switching, line, steps per switching period
L0, CLINK, VREF = 282e-6, 6.8e-3, 400.0    # 40 turns on two 26u 74 mm sendust rings; ten 680 uF cans
LS, LF, RD, CX, RS = 100e-6, 80e-6, 10.0, 9e-6, 0.10   # supply, filter choke, its damper, line-side film, supply + filter resistance
I_TRIP, T_TRIP, V_TRIP, V_SOFT, V_LOW = 56.0, 5.5e-6, 430.0, 418.0, 365.0   # hardware trips; V_SOFT pauses the PFC, V_LOW stops stage 2
I_LINE_MAX, VD, RB = 45.0, 1.3, 0.05       # line limit (rms), boost diode drop, inductor + switch resistance
VBR = 2.0                                  # two bridge diodes

def rolloff(i):                            # share of L0 left at current i
    H = 40*np.abs(i)/0.184/79.58
    return 1/(1 + 5.27e-5*H**1.819)

# name, line V rms, power drawn from the link W, inductor scale A, B, event
CASES = [
 ("240 V, full line current",       240, 10480, 1, 1, ""),
 ("240 V, half load",               240, 5200, 1, 1, ""),
 ("240 V, 10% load",                240, 1000, 1, 1, ""),
 ("264 V, 10.8 kW in",              264, 10480, 1, 1, ""),
 ("211 V, 45 A",                    211, 9150, 1, 1, ""),
 ("120 V, 45 A",                    120, 5030, 1, 1, ""),
 ("120 V, 16 A",                    120, 1810, 1, 1, ""),
 ("108 V, 45 A",                    108, 4480, 1, 1, ""),
 ("240 V, dirty line (5% 5th, 3% 7th)", 240, 10480, 1, 1, "dirty"),
 ("240 V, coils -25% and -10%",     240, 10480, .75, .9, ""),
 ("EVENT second stage stops at full load", 240, 10480, 1, 1, "dump"),
 ("EVENT line dips to 60% for 3 cycles, back at the crest", 240, 10480, 1, 1, "sag"),
 ("FAULT firmware hangs with phase A switch commanded on", 240, 10480, .75, 1, "hang"),
 ("FAULT voltage loop pushes full power, no load", 240, 10480, 1, 1, "runaway"),
]

def run(cases, tend=0.185, tev=0.1+0.25/FL):
    n = len(cases); ev = np.array([c[5] for c in cases])
    Vp = np.array([c[1] for c in cases])*2**.5; P = np.array([c[2] for c in cases], float)
    La, Lb = (L0*np.array([c[k] for c in cases], float) for k in (3, 4))
    z = np.zeros(n); i1, i2, ils, ilf, vcx = z.copy(), z.copy(), z.copy(), z.copy(), z.copy()
    vl = z + VREF; pint = P*1.03; pcmd = pint.copy(); acc = z.copy(); na = 0
    x1, x2 = z.copy(), z.copy(); dA, dB = z.copy(), z.copy(); dAn, dBn = z.copy(), z.copy()
    pend = np.full(n, np.inf); tripT = np.full(n, np.inf); why = [""]*n
    dt = 1/(FS*SUB); N = int(tend*FS); half = int(round(FS/(2*FL)))
    low = np.zeros(n, bool)
    rec = {k: np.zeros((N, n)) for k in ("il", "vs", "vl", "i1", "i2", "pk")}
    i_f = z.copy(); icap2 = z.copy(); ncap = 0
    for k in range(N):
        t = k/FS; th = 2*np.pi*FL*t; s = np.sin(th)
        amp = np.where((ev == "sag") & (t > tev) & (t < tev + 3/FL), .6, 1.0)*Vp
        vs = amp*s + (ev == "dirty")*Vp*(.05*np.sin(5*th) + .03*np.sin(7*th))
        low |= vl < V_LOW
        load = np.where(low | (t > tripT) | (((ev == "dump") | (ev == "runaway")) & (t > tev)), 0, P)
        acc += vl; na += 1
        if na == half:                      # voltage loop, once per half line cycle
            e = VREF - acc/na; lim = I_LINE_MAX*Vp/2**.5
            pint = np.clip(pint + 14*e, 0, lim); pcmd = np.clip(pint + 137*e, 0, lim)
            acc[:] = 0; na = 0
        pc = np.where((ev == "runaway") & (t > tev), I_LINE_MAX*Vp/2**.5, pcmd)
        dA, dB = dAn, dBn                   # one period of delay
        soft = (vl > V_SOFT) & (ev != "runaway")
        iref = np.where(soft, 0, 2*pc/Vp*abs(s)/2)
        ff = np.clip(1 - np.abs(vcx)/vl, 0, .97)
        eA, eB = iref - i1, iref - i2       # sampled at the carrier point where i equals its average
        x1 = np.clip(x1 + .0010*eA, -.25, .25)*(~soft); x2 = np.clip(x2 + .0010*eB, -.25, .25)*(~soft)
        dAn = np.where(soft, 0, np.clip(ff + .012*eA + x1, 0, .97)); dBn = np.where(soft, 0, np.clip(ff + .012*eB + x2, 0, .97))
        hung = (ev == "hang") & (t > tev)
        for j in range(SUB):
            c = j/SUB; ta = t + j*dt
            ca = abs(2*c - 1); cb = 1 - ca  # triangle carriers, half a period apart; sample is mid-off (A), mid-on (B)
            live = ta < tripT
            sa = ((1 - ca >= 1 - dA) | hung) & live
            sb = (1 - cb >= 1 - dB) & live
            av = np.abs(vcx) - VBR*(i1 + i2 > .05)
            i1n = i1 + (av - RB*i1 - np.where(sa, 0, vl + VD))/(La*rolloff(i1))*dt
            i2n = i2 + (av - RB*i2 - np.where(sb, 0, vl + VD))/(Lb*rolloff(i2))*dt
            io = np.where(sa, 0, i1) + np.where(sb, 0, i2)
            sg = np.sign(vcx)
            vcx = vcx + (ils - sg*(i1 + i2))/CX*dt
            i1, i2 = np.maximum(i1n, 0), np.maximum(i2n, 0)
            vf = np.where(True, RD*(ils - ilf), 0)          # choke in parallel with its damping resistor
            ilf = ilf + vf/LF*dt
            ils = ils + (vs - vcx - vf - RS*ils)/LS*dt
            ic = io - load/vl; vl = vl + ic/CLINK*dt
            if t > tend - 2/FL - 1e-9: icap2 += ic*ic; ncap += 1
            pk = np.maximum(i1, i2); np.maximum(rec["pk"][k], pk, out=rec["pk"][k])
            hit = ((pk > I_TRIP) | (vl > V_TRIP)) & np.isinf(pend)
            if hit.any():
                for m in np.where(hit)[0]: why[m] = f"{'current' if pk[m] > I_TRIP else 'link voltage'} trip at {ta*1e3:.2f} ms"
                pend = np.where(hit, ta, pend); tripT = np.where(hit, ta + T_TRIP, tripT)
        for nm, v in (("il", ils), ("vs", vs), ("vl", vl), ("i1", i1), ("i2", i2)): rec[nm][k] = v
    return rec, np.sqrt(icap2/max(ncap, 1)), why, tev

def report(cases, rec, icap, why, tev):
    w = int(round(2*FS/FL)); out = []
    for m, c in enumerate(cases):
        il, vs, vl, pk = (rec[k][:, m] for k in ("il", "vs", "vl", "pk"))
        r = dict(name=c[0], pk=pk[int(.05*FS):].max(), vmin=vl[int(.05*FS):].min(), vmax=vl[int(.05*FS):].max(), why=why[m])
        if not c[5] or c[5] == "dirty":
            a, b = il[-w:], vs[-w:]; irms = np.sqrt((a*a).mean()); vrms = np.sqrt((b*b).mean()); pw = (a*b).mean()
            F = np.abs(np.fft.rfft(a))/w*2; h1 = F[2]; hs = F[4:82:2]
            r.update(irms=irms, p=pw, pf=pw/(irms*vrms), thd=100*np.sqrt((hs**2).sum())/h1, h3=100*F[6]/h1, h5=100*F[10]/h1,
                     vpp=np.ptp(vl[-w:]), icap=icap[m], pk=pk[-w:].max())
        out.append(r)
    return out

def precharge(vrms, r=100.0, c=CLINK, dt=2e-5):
    """Link charging through two series resistors (r total) while the main AC contactor is open."""
    v = t = e = ipk = 0.0; vp = vrms*2**.5
    while v < .97*vp and t < 30:
        i = max(0, (abs(vp*np.sin(2*np.pi*FL*t)) - v)/r); v += i/c*dt; e += i*i*r*dt; ipk = max(ipk, i); t += dt
    return t, e, ipk, vp - v

if __name__ == "__main__":
    for u in (120, 240, 264):
        t, e, ip, dv = precharge(u)
        print(f"pre-charge at {u} V through 2 x 50 ohm: {t:.1f} s to 97%, peak {ip:.1f} A, {e/2:.0f} J in each resistor; {dv:.0f} V left when the main contactor closes, "
              f"adding at most ~{dv/((LS+LF)/CLINK)**.5:.0f} A peak")
    R = report(CASES, *run(CASES))
    for r in R:
        if "pf" in r:
            print(f"{r['name']}: {r['p']:.0f} W in, {r['irms']:.1f} A rms, PF {r['pf']:.4f}, THD {r['thd']:.1f}% (3rd {r['h3']:.1f}, 5th {r['h5']:.1f}); "
                  f"phase peak {r['pk']:.1f} A; link {r['vmin']:.0f}-{r['vmax']:.0f} V, ripple {r['vpp']:.1f} Vpp, capacitors {r['icap']:.1f} A rms {r['why']}")
        else:
            print(f"{r['name']}: phase peak {r['pk']:.1f} A; link {r['vmin']:.0f}-{r['vmax']:.0f} V; {r['why'] or 'no trip'}")
