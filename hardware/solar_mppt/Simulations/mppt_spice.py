"""Circuit simulation of the Solar MPPT Variant A power stage, normal running and faults, with ngspice.

The panel is a real current-limited source, the bus is a stiff bank behind a cable, and parasitic inductance and
capacitance are included. Device models are simple stand-ins, not the makers' models. The duty is fixed: the tracking
controller is in mppt_control.py. Trips act 2 us after the limit is crossed and stay latched.

Run (under 1 min, needs ngspice): python hardware/solar_mppt/Simulations/mppt_spice.py
Nominal netlist for viewing:       ... mppt_spice.py --netlist > nominal.cir
"""
import math, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
PANEL = {'600 W large 60-cell': (18.42, 41.7, 34.6, 17.34, 60), '605 W 72-cell': (14.31, 53.11, 44.23, 13.68, 72)}
F = 120e3

def panel(name, cold=1.0):
    isc, voc, vm, im, n = PANEL[name]; voc *= cold; vm *= cold; nvt = n * 1.05 * .02569
    rs = max(.02, (voc + nvt*math.log(1 - im/isc) - vm) / im)
    return isc, isc*math.exp(-voc/nvt), nvt/.02586, rs, vm, im

def netlist(pan='600 W large 60-cell', vbus=96, event='', t_ev=1.0e-3, tstop=1.6e-3, lcab=20e-6, rcab=.05, esr=.4, cout=20e-6,
            trip_v=109.6, trip_a=27.3, notrip=False, lb=20e-6, surge=0, cold=1.0, off=False, tstep=20e-9, precharged=True, cel=100e-6):
    """event: '' run, 'open' bus cable opens, 'short' output shorted at the terminals, 'stuck' Q1 stuck on,
    'rsd' keep-alive lost and the cable opened at the cabinet, 'join' an idle, discharged module is plugged on to a live bus, 'surge'."""
    isc, i0, nn, rs, vm, im = panel(pan, cold); T = 1/F; on = T*(1 - (vm - .02*im)/(vbus + .75)) * (0 if off or event == 'join' else 1)
    v0 = 0 if event == 'join' else vbus; vin0 = 0 if (off or event == 'join') else vm; il0 = 0 if (off or event == 'join') else im
    stuck = f'(time>{t_ev} ? 1 : 0)' if event == 'stuck' else '0'
    qin = '0' if (off or event == 'join') else (f'(time>{t_ev} ? 0 : 1)' if event == 'rsd' else '1')
    kill = f'(time>{t_ev} ? 0 : 1)' if event == 'rsd' else '1'
    bus_on = {'open': f'(time>{t_ev} ? 0 : 1)', 'rsd': f'(time>{t_ev} ? 0 : 1)', 'join': f'(time>{t_ev} ? 1 : 0)'}.get(event, '1')
    sg = (f'Bsg sgi 0 V = (time>{t_ev} ? {surge}*1.04*(exp(-(time-{t_ev})/68e-6)-exp(-(time-{t_ev})/0.4e-6)) : 0)\nRsg sgi sga 2\nCsg sga term 18u IC={-v0}' if surge else '')
    sh = f'Ssh term 0 shc 0 SW1\nBsh shc 0 V = (time>{t_ev} ? 5 : 0)' if event == 'short' else ''
    return f"""* Solar MPPT Variant A power stage
Iph 0 pvj {isc}
Dpv pvj 0 DPV
Rpv pvj pvt {rs}
Vpvm pvt pvu 0
Lpv pvu pv 1u IC={il0}
Dtvi 0 pv TVSI
Sqin pv cin qc 0 SWIN
Dqin cin pv DBODY
Rqd qa qc 1k
Cqd qc 0 24n IC={5 if vin0 else 0}
Bqa qa 0 V = 5*{qin}
Ccin cin cinr 18u IC={vin0}
Rcin cinr 0 3m
L1 cin sw0 {lb} IC={il0}
Rl sw0 lx 7m
Vlx lx sw 0
Sq1 sw s1 g 0 SWM
Lq1 s1 0 5n
Rq1 s1 0 5
Dq1 0 sw DBODY
Cq1 sw 0 1.0n
Rsn sw snb 5
Csn snb 0 470p
Lloop sw da 5n
Rloop sw da 10
Dd1 da vo DSCH
Cf vo cfm {cout} IC={v0}
Vccfm cfm cfr 0
Rcf cfr 0 4m
Cel vo cel {cel} IC={v0}
Vcel cel celr 0
Rel celr 0 {esr}
Rbl vo 0 66k
Dtvo 0 vo TVSO
Rfuse vo termi 7m
Vfu termi term 0
{sh}
{sg}
Vcab term cabx 0
Lcab cabx busx {lcab} IC={0 if event == 'join' or off else vm*im/vbus}
Rcab busx busy {rcab}
Sbus busy busz bon 0 SW1
Bbon bon 0 V = 5*{bus_on}
Vbus busz 0 {vbus}
Vpwm pwm 0 PULSE(0 1 0 12n 8n {max(on,1e-9)} {T})
Btr tr 0 V = {'0' if notrip else f'(v(vo) > {trip_v} || i(Vlx) > {trip_a}) ? 1 : 0'}
Slat vl lat tr 0 SWT
Vl vl 0 1
Rlat lat 0 100Meg
Clat lat 0 10p IC=0
Blb latb 0 V = v(lat)
Rsd latb latc 50
Tdel latc 0 latd 0 Z0=50 TD=2u
Rdel latd 0 50
Bg g 0 V = max(v(pwm)*{0 if off or event == 'join' else 1}, {stuck})*{kill}*(v(latd) > 0.3 ? 0 : 1)
.model DPV D(Is={i0} N={nn})
.model SWM SW(Ron=14m Roff=5Meg Vt=0.5 Vh=0.3)
.model SWIN SW(Ron=6m Roff=5Meg Vt=2.5 Vh=1)
.model SW1 SW(Ron=2m Roff=50Meg Vt=2.5 Vh=0.5)
.model SWT SW(Ron=1 Roff=1G Vt=0.5 Vh=0.1)
.model DBODY D(Is=1e-10 N=1.4 Rs=3m)
.model DSCH D(Is=2e-6 N=1.35 Rs=5m Cjo=1.6n Vj=0.7 M=0.5)
.model TVSO D(Is=1e-12 N=1 Rs=.73 BV=117 IBV=1m)
.model TVSI D(Is=1e-12 N=1 Rs=0.6 BV=78 IBV=1m)
.options method=gear reltol=2e-3 abstol=1e-6 vntol=1e-4 itl4=80
.tran {tstep} {tstop} 0 {tstep} UIC
.meas tran pin AVG par('v(pvt)*i(Vpvm)') FROM={t_ev-2e-4} TO={t_ev-1e-5}
.meas tran pout AVG par('v(vo)*i(Vcab)') FROM={t_ev-2e-4} TO={t_ev-1e-5}
.meas tran ilpk MAX i(Vlx) FROM={t_ev-2e-4} TO={t_ev-1e-5}
.meas tran vinr PP v(cin) FROM={t_ev-2e-4} TO={t_ev-1e-5}
.meas tran icf RMS i(Vccfm) FROM={t_ev-2e-4} TO={t_ev-1e-5}
.meas tran icel RMS i(Vcel) FROM={t_ev-2e-4} TO={t_ev-1e-5}
.meas tran vsw0 MAX v(sw) FROM={t_ev-2e-4} TO={t_ev-1e-5}
.meas tran ilev MAX i(Vlx) FROM={t_ev} TO={tstop}
.meas tran vomax MAX v(vo) FROM={t_ev} TO={tstop}
.meas tran vsw MAX v(sw) FROM={t_ev} TO={tstop}
.meas tran vpv MAX v(pv) FROM={t_ev} TO={tstop}
.meas tran voend FIND v(vo) AT={tstop-1e-6}
.meas tran ilend FIND i(Vlx) AT={tstop-1e-6}
.meas tran icmx MAX i(Vcab) FROM={t_ev} TO={tstop}
.meas tran icmn MIN i(Vcab) FROM={t_ev} TO={tstop}
.meas tran ifmx MAX i(Vfu) FROM={t_ev} TO={tstop}
.meas tran latf FIND v(lat) AT={tstop-1e-6}
.meas tran ifint INTEG par('i(Vfu)*i(Vfu)') FROM={t_ev} TO={tstop}
.end
"""

def run(kw):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'x.cir'); open(p, 'w').write(netlist(**kw))
        o = subprocess.run(['ngspice', '-b', p], capture_output=True, text=True, cwd=d, timeout=150)
    m = {k: float(v) for k, v in re.findall(r'^(\w+)\s+=\s+([-+\d.eE]+)', o.stdout, re.M)}
    if 'vomax' not in m: m['err'] = (re.search(r'(?i)error.*(\n.*)?', o.stdout + o.stderr) or [''])[0]
    return m

RUN = [('600 W large 60-cell', {}), ('605 W 72-cell', dict(pan='605 W 72-cell')), ('605 W 72-cell, panel at -20 C', dict(pan='605 W 72-cell', cold=1.11)),
       ('600 W, old or frozen electrolytic (10 ohm)', dict(esr=10))]
FAULT = [('bus cable opens at 600 W', dict(event='open')), ('bus opens, film caps 20 % low, electrolytic frozen', dict(event='open', cout=16e-6, esr=10)),
         ('bus opens AND the trip fails', dict(event='open', notrip=True, tstop=2.2e-3)),
         ('Q1 stuck on (trip cannot stop it)', dict(event='stuck', notrip=True)), ('the same, inductors saturated to 8 uH', dict(event='stuck', notrip=True, lb=8e-6)), ('Q1 driven on, trip works', dict(event='stuck')),
         ('output shorted at the terminals', dict(event='short', tstop=1.4e-3, tstep=10e-9)),
         ('keep-alive lost at 600 W, cable open', dict(event='rsd', tstop=4e-3))]
JOIN = [(f'plugged on to a live 100.8 V bus, {l*1e6:g} uH cable', dict(event='join', vbus=100.8, t_ev=1e-5, tstop=8e-4, lcab=l, rcab=r)) for l, r in ((1e-6, .02), (5e-6, .03), (20e-6, .05), (60e-6, .1))]
JOIN += [('the same, 20 uH, frozen electrolytic (10 ohm)', dict(event='join', vbus=100.8, t_ev=1e-5, tstop=8e-4, lcab=20e-6, esr=10))]
SURGE = [(f'{v} V surge (2 ohm, 18 uF) at the bus terminals, module idle', dict(event='surge', surge=v, off=True, t_ev=1e-5, tstop=4e-4)) for v in (500, 1000)]

EXPECTED = {SURGE[1][0]}

if __name__ == '__main__':
    if '--netlist' in sys.argv: print(netlist()); sys.exit()
    with ThreadPoolExecutor(os.cpu_count() or 4) as ex: R = list(ex.map(run, [k for _, k in RUN + FAULT + JOIN + SURGE]))
    bad = []
    for (n, k), m in zip(RUN + FAULT + JOIN + SURGE, R):
        if 'err' in m: print(n, 'NO ANSWER', m['err']); bad.append(n); continue
        if (n, k) in RUN:
            print(f"RUN   {n}: panel {m['pin']:.0f} W, bus {m['pout']:.0f} W ({100*m['pout']/m['pin']:.1f}% before inductor core, gate and copper losses), inductor peak {m['ilpk']:.1f} A, "
                  f"panel ripple {m['vinr']:.2f} V p-p, film caps {m['icf']:.1f} A rms, electrolytic {m['icel']:.2f} A, Q1 peak {m['vsw0']:.0f} V, tripped={m['latf']>.3}")
            if m['latf'] > .3 or m['vsw0'] > 130: bad.append(n)
        else:
            print(f"FAULT {n}: tripped={m['latf']>.3}, bus terminals peak {m['vomax']:.0f} V, Q1 peak {m['vsw']:.0f} V, inductor peak {m['ilev']:.0f} A and {m['ilend']:.0f} A at the end, "
                  f"panel side peak {m['vpv']:.0f} V, cable {m['icmn']:.0f} to {m['icmx']:.0f} A, module fuse I2t {m['ifint']:.2f} A2s, output {m['voend']:.0f} V at the end")
            if max(m['vomax'], m['vsw']) > 150:
                if n in EXPECTED: print('      ^ over the 150 V rating, as expected: this level needs the surge arrester outside the module')
                else: bad.append(n)
    print('OVER THE 150 V RATING OR FAILED: ' + '; '.join(bad) if bad else 'everything else stayed within ratings'); sys.exit(bool(bad))
