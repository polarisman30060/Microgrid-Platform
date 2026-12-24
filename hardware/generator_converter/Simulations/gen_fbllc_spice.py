"""Circuit-level check of the 5 kW generator converter with ngspice.

Adds what gen_fbllc_verify.py leaves out: dead time, switch capacitance, diode drops, winding resistance,
leakage on each secondary, the output capacitors and the trip delay. Device models are simple stand-ins, not
the makers' models. Fault cases use a comparator and latch with a 1 us total delay.

Run (about 10 s, needs ngspice): python hardware/generator_converter/Simulations/gen_fbllc_spice.py
Write the nominal netlist for viewing:  ... gen_fbllc_spice.py --netlist > nominal.cir
"""
import re, subprocess, sys, tempfile, os
from concurrent.futures import ThreadPoolExecutor

TRIP_A, TRIP_V, T_DEAD = 70, 108, 300e-9

def netlist(vin=231, vbus=96, f=58.5e3, coss=3e-9, tstop=2.4e-3, event="", t_ev=1.5e-3, dt=T_DEAD, cout=6.56e-3, cin=False):
    """event: '' normal, 'open' bus lost, 'short' output shorted, 'q2' main switch Q2 shorted.
    cin: model the generator's inductance and the input capacitors instead of a stiff input."""
    T = 1/f; w = T/2 - dt
    # turn-on instants near the end, to read the voltage across the switch just before it closes
    n = int(tstop*f) - 3; ton = n*T - 5e-9
    t0 = tstop - 20*T
    bus = f"Sbus bx bus bctl 0 SWC\nVctl bctl 0 PWL(0 5 {t_ev} 5 {t_ev+1e-7} 0)" if event == "open" else "Rbus bx bus 1m"
    short = f"Ssh out 0 sctl 0 SWC\nVsh sctl 0 PWL(0 0 {t_ev} 0 {t_ev+1e-7} 5)" if event == "short" else ""
    src = f"Vin vin 0 {vin}"
    if cin:
        idc = 23.4
        src = (f"Vin vg 0 {vin + 0.2*idc}\nLg vg vgr 200u IC={idc}\nRg vgr vin 0.2\nCie vin ce 1360u IC={vin}\nRie ce cem 60m\nVcie cem 0 0\n"
               f"Cif vin cf 200u IC={vin}\nRif cf cfm 2m\nVcif cfm 0 0\n"
               f".meas tran rie RMS i(Vcie) FROM={t0} TO={tstop}\n.meas tran rif RMS i(Vcif) FROM={t0} TO={tstop}")
    q2 = f"Sq2 a 0 qctl 0 SWC\nVq2 qctl 0 PWL(0 0 {t_ev} 0 {t_ev+1e-7} 5)" if event == "q2" else ""
    return f"""* 5 kW generator converter, full-bridge LLC
{src}
{q2}
Vga ga 0 PULSE(0 1 0 20n 20n {w} {T})
Vgb gb 0 PULSE(0 1 {T/2} 20n 20n {w} {T})
* trip: tank current or output voltage, latched, gates off 1 us later
Btr tr 0 V = (abs(i(Vtank)) > {TRIP_A} || v(out) > {TRIP_V}) ? 1 : 0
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
S2 a 0 db 0 SWF
S3 vin b db 0 SWF
S4 b 0 da 0 SWF
D1 a vin BODY
D2 0 a BODY
D3 b vin BODY
D4 0 b BODY
C1 vin a {coss}
C2 a 0 {coss}
C3 vin b {coss}
C4 b 0 {coss}
Vtank a t1 0
Cr t1 t2 0.748u IC=0
Rr t2 t3 12m
Lr t3 p 14.3u IC=0
* 12:6:6, Lm 50 uH; 30 nH of extra leakage in each half secondary
Lp p b 50u
Ls1 sa 0 12.5u
Ls2 0 sb 12.5u
K1 Lp Ls1 0.99999
K2 Lp Ls2 0.99999
K3 Ls1 Ls2 0.99999
Rpc p b 20k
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
Cout cx cy {cout} IC={vbus}
Rco cy 0 25m
Cf out cg 100u IC={vbus}
Rcf cg cgg 2m
Vcf cgg 0 0
{short}
Lbus out by 0.5u
Vob by bx 0
{bus}
Rdmp out by 5
Vbus bus 0 {vbus}
.model SWF SW(Ron=34m Roff=1Meg Vt=0.5 Vh=0.1)
.model SWT SW(Ron=1 Roff=1G Vt=0.5 Vh=0.1)
.model SWC SW(Ron=1m Roff=1Meg Vt=2.5 Vh=0.5)
.model BODY D(Is=1e-10 N=1.5 Rs=3m)
.model SIC D(Is=1e-12 N=1.6 Rs=3m Cjo=4n Vj=1 M=0.5)
.options method=gear reltol=2e-3 abstol=1e-6 vntol=1e-4 itl4=60
.tran 25n {tstop} 0 25n UIC
.meas tran iin AVG i(Vin) FROM={t0} TO={tstop}
.meas tran iob AVG i(Vob) FROM={t0} TO={tstop}
.meas tran itk RMS i(Vtank) FROM={t0} TO={tstop}
.meas tran ice RMS i(Vcc) FROM={t0} TO={tstop}
.meas tran icf RMS i(Vcf) FROM={t0} TO={tstop}
.meas tran iod RMS i(Vod) FROM={t0} TO={tstop}
.meas tran ipk MAX i(Vtank) FROM=0.2m TO={tstop}
.meas tran ipkn MIN i(Vtank) FROM=0.2m TO={tstop}
.meas tran vpk MAX v(out) FROM=0.2m TO={tstop}
.meas tran voff MIN v(out) FROM=0.2m TO={tstop}
.meas tran vrev MIN v(ra) FROM={t0} TO={tstop}
.meas tran va FIND v(a) AT={ton}
.meas tran latf FIND v(lat) AT={tstop-1e-6}
.meas tran iend MAX i(Vtank) FROM={tstop-1e-4} TO={tstop}
.end
"""

def run(kw):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "x.cir"); open(p, "w").write(netlist(**kw))
        o = subprocess.run(["ngspice", "-b", p], capture_output=True, text=True, cwd=d, timeout=150)
    m = {k: float(v) for k, v in re.findall(r"^(\w+)\s+=\s+([-+\d.eE]+)", o.stdout, re.M)}
    if "iin" not in m: m["err"] = (o.stdout + o.stderr)[-600:]
    return m

if __name__ == "__main__":
    if "--netlist" in sys.argv: print(netlist()); sys.exit()
    N = [("3600 rpm, ~5 kW", dict(vin=231, f=58.5e3)), ("3600 rpm, ~5 kW, 1.5 nF switches", dict(vin=231, f=58.5e3, coss=1.5e-9)),
         ("3600 rpm, ~5 kW, 6 nF switches", dict(vin=231, f=58.5e3, coss=6e-9)), ("3600 rpm, ~2 kW", dict(vin=238, f=67.4e3)),
         ("3600 rpm, light, 6 nF switches", dict(vin=256, f=98e3, vbus=100.8, coss=6e-9)),
         ("2800 rpm, ~3.5 kW", dict(vin=179.3, f=43.0e3)), ("1800 rpm, ~1.8 kW", dict(vin=114.4, f=31.0e3)),
         ("1800 rpm, 0.5 nF switches", dict(vin=114.4, f=31.0e3, coss=.5e-9)),
         ("1800 rpm, 6 nF switches", dict(vin=114.4, f=31.0e3, coss=6e-9))]
    F = [("bus lost at 5 kW", dict(event="open", t_ev=1.0e-3, tstop=3.0e-3)), ("output shorted at 5 kW", dict(event="short", tstop=1.7e-3)),
         ("frequency stuck at 47 kHz, 231 V", dict(f=47e3, tstop=2e-3)),
         ("bus lost at 1800 rpm", dict(vin=114.4, f=31e3, event="open", t_ev=1.0e-3, tstop=5e-3)),
         ("main switch Q2 shorted at 5 kW", dict(event="q2", tstop=1.8e-3))]
    m = run(dict(cin=True, tstop=4e-3))
    print(f"input capacitors at 5 kW: electrolytic {m['rie']:.1f} A rms, film {m['rif']:.1f} A rms")
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(run, [k for _, k in N+F]))
    for (nm, k), m in zip(N+F, R):
        if "err" in m: print(nm, "NO ANSWER", m["err"]); continue
        if (nm, k) in F:
            print(f"FAULT {nm}: tripped={m['latf']>.3} tank peak {max(m['ipk'],-m['ipkn']):.0f} A, output {m['voff']:.1f} to {m['vpk']:.1f} V; tank {m['iend']:.1f} A at the end")
        else:
            pi, po = -m["iin"]*k["vin"], m["iob"]*k.get("vbus", 96)
            print(f"{nm}: in {pi:.0f} W out {po:.0f} W ({100*po/pi:.1f}%) tank {m['itk']:.1f} A rms, peak {max(m['ipk'],-m['ipkn']):.0f} (start-up included); "
                  f"C_OUT electrolytic {m['ice']:.1f} A, film {m['icf']:.1f} A rms; diode reverse {k.get('vbus',96)-m['vrev']:.0f} V; switch sees {k['vin']-m['va']:.0f} V at turn-on; tripped={m['latf']>.3}")
