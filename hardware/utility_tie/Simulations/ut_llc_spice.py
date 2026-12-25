"""Circuit check of one 5 kW half-bridge phase of the utility-tie second stage, with ngspice.

The transformer, tank and output parts are the generator converter's; the bridge has two switches instead of four, and
the resonant capacitor is split between the link rails (6 + 5 pieces of 68 nF) so its midpoint is ready before start.
Device models are simple stand-ins, not the makers' models. Trips latch and turn the gates off 1 us later.

Run (about 1 min, needs ngspice): python hardware/utility_tie/Simulations/ut_llc_spice.py
"""
import os, re, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
TRIP_A, TRIP_V, DT, COUT = 70, 108, 300e-9, 6.56e-3

def netlist(vlink=400, vbus=96, f=49.9e3, coss=3e-9, tstop=2.4e-3, event="", t_ev=1.5e-3, lr=14.3e-6, vout0=None, sweep=None, step=25e-9):
    """event: open (bus lost), short (output shorted), q1 (upper switch shorted). sweep: (f start, f end, seconds) soft start
    into an output that is not connected to the bus."""
    vout0 = vbus if vout0 is None else vout0; t0 = tstop - 20/f
    if sweep:                                      # phase accumulator gives a swept square wave
        fa, fb, ts = sweep
        ph = f"({fa}*time + ({fb}-{fa})*(time < {ts} ? time*time/(2*{ts}) : time - {ts}/2))"
        drv = (f"Bph ph 0 V = {ph} - floor({ph})\nBga ga 0 V = (v(ph) > 0.03 && v(ph) < 0.5) ? 1 : 0\n"
               "Bgb gb 0 V = (v(ph) > 0.53) ? 1 : 0")
    else:
        w = .5/f - DT; ph = "Bph ph 0 V = 0"
        drv = f"Vga ga 0 PULSE(0 1 0 20n 20n {w} {1/f})\nVgb gb 0 PULSE(0 1 {.5/f} 20n 20n {w} {1/f})"
    if sweep: bus = "Rbus bx bus 1Meg"
    elif event == "open": bus = f"Sbus bx bus bctl 0 SWC\nVctl bctl 0 PWL(0 5 {t_ev} 5 {t_ev+1e-7} 0)"
    else: bus = "Rbus bx bus 1m"
    ex = {"short": f"Ssh out 0 sctl 0 SWC\nVsh sctl 0 PWL(0 0 {t_ev} 0 {t_ev+1e-7} 5)",
          "q1": f"Sq1 vin a qctl 0 SWS\nVq1 qctl 0 PWL(0 0 {t_ev} 0 {t_ev+1e-7} 5)"}.get(event, "")
    # with Q1 shorted, the lower driver's own shorted-switch protection stops it; modelled as a 400 A trip
    n = max(int(tstop*f) - 3, 1); ton = n/f - 5e-9
    return f"""* utility-tie second stage, one half-bridge phase
Vin vin 0 {vlink}
{drv}
Btr tr 0 V = (abs(i(Vtank)) > {TRIP_A} || v(out) > {TRIP_V} || i(Vq2) > 400) ? 1 : 0
Slat vl lat tr 0 SWT
Vl vl 0 1
Rlat lat 0 100Meg
Clat lat 0 10p IC=0
Blb latb 0 V = v(lat)
Rsd latb latc 50
Tdel latc 0 latd 0 Z0=50 TD=1u
Rdel latd 0 50
Bda da 0 V = v(ga)*(v(latd) > 0.3 ? 0 : 1)
Bdb db 0 V = v(gb)*(v(latd) > 0.3 ? 0 : 1)
S1 vin a da 0 SWF
S2 a s2 db 0 SWF
Vq2 s2 0 0
D1 a vin BODY
D2 0 a BODY
C1 vin a {coss}
C2 a 0 {coss}
{ex}
Vtank a t1 0
Lr t1 t2 {lr} IC=0
Rr t2 p 12m
Lp p m 50u
Ch vin m 0.408u IC={vlink/2}
Cl m 0 0.340u IC={vlink/2}
Ls1 sa 0 12.5u
Ls2 0 sb 12.5u
K1 Lp Ls1 0.99999
K2 Lp Ls2 0.99999
K3 Ls1 Ls2 0.99999
Rpc p m 20k
Lk1 sa da1 30n
Lk2 sb db1 30n
Rk1 sa da1 100
Rk2 sb db1 100
Rs1 da1 ra 3m
Rs2 db1 rb 3m
Dr1 ra outd SIC
Dr2 rb outd SIC
Vod outd out 0
Vcc out cx 0
Cout cx cy {COUT} IC={vout0}
Rco cy 0 25m
Cf out cg 100u IC={vout0}
Rcf cg 0 2m
Lbus out by 0.5u
Vob by bx 0
{bus}
Rdmp out by 5
Vbus bus 0 {vbus}
.model SWF SW(Ron=34m Roff=1Meg Vt=0.5 Vh=0.1)
.model SWS SW(Ron=17m Roff=1Meg Vt=2.5 Vh=0.5)
.model SWT SW(Ron=1 Roff=1G Vt=0.5 Vh=0.1)
.model SWC SW(Ron=1m Roff=1Meg Vt=2.5 Vh=0.5)
.model BODY D(Is=1e-10 N=1.5 Rs=3m)
.model SIC D(Is=1e-12 N=1.6 Rs=3m Cjo=4n Vj=1 M=0.5)
.options method=gear reltol=2e-3 abstol=1e-6 vntol=1e-4 itl4=60
.tran {step} {tstop} 0 {step} UIC
.meas tran iin AVG i(Vin) FROM={t0} TO={tstop}
.meas tran iob AVG i(Vob) FROM={t0} TO={tstop}
.meas tran itk RMS i(Vtank) FROM={t0} TO={tstop}
.meas tran ice RMS i(Vcc) FROM={t0} TO={tstop}
.meas tran ipk MAX i(Vtank) FROM=1u TO={tstop}
.meas tran ipkn MIN i(Vtank) FROM=1u TO={tstop}
.meas tran spk MAX i(Vtank) FROM={t0} TO={tstop}
.meas tran vpk MAX v(out) FROM=1u TO={tstop}
.meas tran vend FIND v(out) AT={tstop-1e-6}
.meas tran vrev MIN v(ra) FROM=1u TO={tstop}
.meas tran va FIND v(a) AT={ton}
.meas tran cmx MAX v(m) FROM=1u TO={tstop}
.meas tran iq2 MAX i(Vq2) FROM=1u TO={tstop}
.meas tran latf FIND v(lat) AT={tstop-1e-6}
.end
"""

def run(kw):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "x.cir"); open(p, "w").write(netlist(**kw))
        try: o = subprocess.run(["ngspice", "-b", p], capture_output=True, text=True, cwd=d, timeout=200)
        except subprocess.TimeoutExpired: return dict(err="timed out")
    m = {k: float(v) for k, v in re.findall(r"^(\w+)\s+=\s+([-+\d.eE]+)", o.stdout, re.M)}
    if "latf" not in m: m["err"] = (o.stdout + o.stderr)[-900:]
    return m

def at_power(kw, near, watts=5075):
    """Find the frequency that gives the wanted output, on the falling side of the gain curve."""
    lo, hi = near - 1.5e3, near + 1.5e3
    for _ in range(3):
        fs = [lo + (hi - lo)*j/7 for j in range(8)]
        with ThreadPoolExecutor(4) as ex: R = list(ex.map(lambda f: run(dict(kw, f=f)), fs))
        P = [r.get("iob", 0)*kw.get("vbus", 96) if r.get("latf", 1) < .3 else 9e9 for r in R]
        k = next((i for i in range(1, 8) if P[i] < watts), 7)
        lo, hi = fs[k-1], fs[k]
    return fs[k], R[k]

if __name__ == "__main__":
    fnom = None
    for nm, near, kw in (("link 400 V, bus 96 V", 49.9e3, dict()), ("link 385 V, bus 100.8 V", 44.6e3, dict(vlink=385, vbus=100.8)), ("link 412 V, bus 91.2 V", 54.4e3, dict(vlink=412, vbus=91.2))):
        f, m = at_power(kw, near); fnom = fnom or f
        if "err" in m: print(nm, "NO ANSWER", m["err"]); continue
        vb, vl = kw.get("vbus", 96), kw.get("vlink", 400); pi, po = -m["iin"]*vl, m["iob"]*vb
        print(f"{nm}: {f/1e3:.1f} kHz, out {po:.0f} W ({100*po/pi:.1f}%), tank {m['itk']:.1f} A rms, {m['spk']:.0f} A peak, output electrolytics {m['ice']:.1f} A rms, "
              f"diode reverse {vb-m['vrev']:.0f} V, Cr midpoint up to {m['cmx']:.0f} V, switch sees {vl-m['va']:.0f} V at turn-on, tripped={m['latf']>.3}")
    F = [("link ripple crest (405 V) with frequency not yet corrected", dict(vlink=405, f=fnom)), ("link ripple valley (395 V), same", dict(vlink=395, f=fnom)),
         ("1.5 nF switches", dict(f=fnom, coss=1.5e-9)), ("6 nF switches", dict(f=fnom, coss=6e-9)),
         ("FAULT bus lost at full power", dict(f=fnom, event="open", t_ev=1e-3, tstop=5e-3)),
         ("FAULT output shorted", dict(f=fnom, event="short", tstop=1.8e-3)),
         ("FAULT upper switch shorted", dict(f=fnom, event="q1", tstop=1.8e-3, t_ev=1.503e-3)),
         ("FAULT frequency stuck 4 kHz low", dict(f=fnom-4e3, tstop=2e-3)),
         ("soft start, 200 to 60 kHz in 15 ms, output from 0 V", dict(sweep=(200e3, 60e3, 15e-3), vout0=0, tstop=20e-3, step=50e-9))]
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(run, [k for _, k in F]))
    for (nm, k), m in zip(F, R):
        if "err" in m: print(nm, "NO ANSWER", m["err"]); continue
        print(f"{nm}: tripped={m['latf']>.3}, tank peak {max(m['ipk'], -m['ipkn']):.0f} A, output peak {m['vpk']:.1f} V, end {m['vend']:.1f} V, "
              f"power {m['iob']*k.get('vbus', 96):.0f} W")
