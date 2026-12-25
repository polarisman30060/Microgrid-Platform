"""Circuit-level check of the 2.5 kW battery converter (dual active bridge) with ngspice.

Adds what dab_verify.py leaves out: dead time, switch capacitance, body diodes, port capacitors, battery cable, timing
errors, trips and faults. Device models are simple stand-ins, not the maker's models, and stray inductance around the
switches is left out, so voltage overshoot is NOT shown. Trip: comparator and latch, gates off 1 us later.

Run (about a minute, needs ngspice and numpy): python hardware/battery_converter/Simulations/dab_spice.py
Write the nominal netlist for viewing: ... dab_spice.py --netlist > nominal.cir
"""
import re, subprocess, sys, tempfile, os
from concurrent.futures import ThreadPoolExecutor
from dab_verify import solve, DT
T = 1 / 75e3
TRIP_A, TRIP_PACK, TRIP_BUS, TRIP_SW = 175, 66, 108, 640      # tank peak, pack volts, bus volts, shorted switch
MT_PER_A = 4.3                                               # transformer DC flux per amp in the pack winding

def gates(setting, tstop, err=(0,) * 4):
    """Gate signals as point lists. setting(k) -> D1, D2, phase/180 for cycle k. err: extra delay of A fall, B rise, C fall, D rise."""
    out = {g: [(0, 0)] for g in ('ah', 'al', 'bh', 'bl', 'ch', 'cl', 'dh', 'dl')}
    legs = {k: [] for k in 'abcd'}; h = T / 2
    for k in range(int(tstop / T) + 2):
        d1, d2, p = setting(k); t = (k + 1) * T
        for leg, c in (('a', .5 - d1/2), ('b', .5 + d1/2), ('c', .5 - d2/2 + p), ('d', .5 + d2/2 + p)): legs[leg].append((t + c*h, t + c*h + h))
    e = dict(a=(0, err[0]), b=(err[1], 0), c=(0, err[2]), d=(err[3], 0))
    for l, ed in legs.items():
        for j, (r, f) in enumerate(ed):
            r += e[l][0]; f += e[l][1]; nx = ed[j + 1][0] + e[l][0] if j + 1 < len(ed) else f + h
            for g, on, off in ((l + 'h', r + DT, f), (l + 'l', f + DT, nx)):
                if on < tstop and off > on + 20e-9: out[g] += [(on, 0), (on + 1e-8, 1), (off, 1), (off + 1e-8, 0)]
    return out, legs

def netlist(vp=48, vb=96, s=(1, 1, .12), setting=None, diode=False, tstop=1.5e-3, event='', tev=.8e-3, l=2.6e-6, err=(0,) * 4, coss=5e-9, vb0=None, arm=.3e-3):
    g, legs = gates(setting or (lambda k: s), tstop, err); t0 = tstop - 15 * T; vb0 = vb if vb0 is None else vb0
    pwl = '\n'.join(f"V{n} {n} 0 PWL({' '.join(f'{a:.9g} {b}' for a, b in q)})" + (f"\nB{n} g{n} 0 V = {'0' if diode and n[0] in 'cd' else f'v({n})'}*(v(latd) > 0.3 ? 0 : 1)") for n, q in g.items())
    br = ''.join(f"S{x}h {rail} {x} g{x}h 0 SWF\nS{x}l {x} {ret} g{x}l 0 SWF\nD{x}h {x} {rail} BODY\nD{x}l {ret} {x} BODY\nC{x}h {rail} {x} {coss}\nC{x}l {x} {ret} {coss}\n"
                 for x, rail, ret in (('a', 'pb', '0'), ('b', 'pb', '0'), ('c', 'ob', '0'), ('d', 'ob', '0')))
    ev = lambda a, b: f"PWL(0 {a} {tev} {a} {tev + 1e-7} {b})"
    x = {'short': f"Ssh out 0 sc 0 SWC\nVsc sc 0 {ev(0, 5)}", 'pack switch': f"Ssq a 0 sc 0 SWC\nVsc sc 0 {ev(0, 5)}", 'bus switch': f"Ssq c 0 sc 0 SWC\nVsc sc 0 {ev(0, 5)}"}.get(event, '')
    n = int(tstop / T) - 5; zv = ''
    for i, (leg, rail) in enumerate((('a', 'pb'), ('b', 'pb'), ('c', 'ob'), ('d', 'ob'))):
        r, f = legs[leg][n]; zv += f".meas tran zh{leg} FIND v({leg}) AT={r + DT - 5e-9:.9g}\n.meas tran zr{leg} FIND v({rail}) AT={r + DT - 5e-9:.9g}\n.meas tran zl{leg} FIND v({leg}) AT={f + DT - 5e-9:.9g}\n"
    w = f"FROM={t0} TO={t0 + 14*T:.9g}"
    return f"""* 2.5 kW battery converter, dual active bridge (one ground is shared here only for the simulation)
Vbat bat 0 {vp}
Rbat bat b1 15m
Lbat b1 b2 1.5u
Sbms b2 pk bc 0 SWC
Vbc bc 0 {ev(5, 0) if event == 'bms opens' else 'DC 5'}
Cpe pk p1 4m IC={vp}
Rpe p1 pe0 10m
Vpe pe0 0 0
Cpf pk p2 400u IC={vp}
Rpf p2 pf0 1.5m
Vpf pf0 0 0
Vsp pk pb 0
{pwl}
{br}
Vtank a t1 0
Rt1 t1 t2 3m
Lp t2 b 15.5u IC=0
Ls s1 s2 62u IC=0
K1 Lp Ls 0.99999
Lk s1 s3 {l} IC=0
Rk s3 s4 9m
Vsec s4 c 0
Rsd s2 d 0.1m
Rpc t2 b 3k
Vsb ob out 0
Coe out o1 3.28m IC={vb0}
Roe o1 oe0 25m
Voe oe0 0 0
Cof out o2 200u IC={vb0}
Rof o2 of0 2m
Vof of0 0 0
{x}
Lbus out by 0.5u
Rbus by bz 2m
Sq bz bus qc 0 SWC
Vqc qc 0 {ev(5, 0) if event == 'bus lost' else 'DC 5'}
Vbus bus 0 {vb}
Btr tr 0 V = (time > {arm}) && ((abs(i(Vtank)) > {TRIP_A}) || (v(pk) > {TRIP_PACK}) || (v(out) > {TRIP_BUS}) || (v(sw) > {TRIP_SW})) ? 1 : 0
* shorted-switch detection, blind to anything much shorter than 1 us, as a real driver is
Bsw swx 0 V = max(abs(i(Vsp)), abs(i(Vsb)))
Rsw swx sw 1k
Csw sw 0 1n
Vl vl 0 1
Slat vl lat tr 0 SWT
Rlat lat 0 100Meg
Clat lat 0 10p IC=0
Blb latb 0 V = v(lat)
Rsx latb latc 50
Tdel latc 0 latd 0 Z0=50 TD=1u
Rdel latd 0 50
.model SWF SW(Ron=5.3m Roff=1Meg Vt=0.5 Vh=0.1)
.model SWT SW(Ron=1 Roff=1G Vt=0.5 Vh=0.1)
.model SWC SW(Ron=0.5m Roff=1Meg Vt=2.5 Vh=0.5)
.model BODY D(Is=1e-9 N=1.4 Rs=2m)
.options method=gear reltol=2e-3 abstol=1e-6 vntol=1e-4 itl4=80
.tran 20n {tstop} 0 20n UIC
.meas tran ibat AVG i(Vbat) {w}
.meas tran ibus AVG i(Vbus) {w}
.meas tran itk RMS i(Vtank) {w}
.meas tran idc AVG i(Vtank) {w}
.meas tran isd AVG i(Vsec) {w}
.meas tran pkp MAX i(Vtank) {w}
.meas tran pkn MIN i(Vtank) {w}
.meas tran allp MAX i(Vtank) FROM={arm} TO={tstop}
.meas tran alln MIN i(Vtank) FROM={arm} TO={tstop}
.meas tran ipe RMS i(Vpe) {w}
.meas tran ipf RMS i(Vpf) {w}
.meas tran ioe RMS i(Voe) {w}
.meas tran iof RMS i(Vof) {w}
.meas tran vpx MAX v(pk) FROM={arm} TO={tstop}
.meas tran vox MAX v(out) FROM={arm} TO={tstop}
.meas tran von MIN v(out) FROM={arm} TO={tstop}
.meas tran latf FIND v(lat) AT={tstop - 1e-6}
.meas tran iend MAX i(Vtank) FROM={tstop - 5e-5} TO={tstop}
{zv}.end
"""
def run(kw):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'x.cir'); open(p, 'w').write(netlist(**kw))
        o = subprocess.run(['ngspice', '-b', p], capture_output=True, text=True, cwd=d, timeout=200)
    m = {k: float(v) for k, v in re.findall(r'^(\w+)\s+=\s+([-+\d.eE]+)', o.stdout, re.M)}
    if 'iend' not in m: m['err'] = (o.stdout + o.stderr)[-500:]
    return m
def tab(vp, vb, P): r = solve(vp, vb, P); return r['d1'], r['d2'], r['phi'] / 180

if __name__ == '__main__':
    if '--netlist' in sys.argv: print(netlist(s=tab(48, 96, 2600))); sys.exit()
    A = [(f'pack {v} V, bus {b} V, {"discharge" if P > 0 else "charge"} ~{abs(P)} W', dict(vp=v, vb=b, s=tab(v, b, P))) for v, b, P in
         ((40., 96., 2600), (48., 96., 2600), (51.2, 96., 2600), (58.4, 91.2, 2600), (40., 100.8, -2600), (51.2, 96., -2600), (58.4, 91.2, -2600), (51.2, 96., 500), (58.4, 91.2, 500), (40., 100.8, 500))]
    n58 = tab(58.4, 100.8, 2600); n51 = tab(51.2, 96., 2600); c58 = tab(58.4, 96., -2600)
    A += [('same as 51.2 V discharge, 10 nF switches', dict(vp=51.2, s=n51, coss=10e-9))]
    S = [(f'dead bus, pack {v} V, {100*d:.0f}% pulses, bus switches off', dict(vp=v, vb=b, s=(d, 1, 0), diode=True, tstop=1e-3)) for v, d, b in ((40., .12, .01), (58.4, .08, .01), (58.4, .10, 10.), (58.4, .14, 20.))]
    S += [(f'bus {b:.0f} V, pack {v} V, both bridges switching', dict(vp=v, vb=b, s=tab(v, b, 12. * b), tstop=1e-3)) for v, b in ((58.4, 30.), (58.4, 48.), (40., 70.), (40., 96.))]
    S += [('the draft way: full pulses on a dead bus, phase 0, trip live from the start', dict(vp=48, vb=.01, s=(1, 1, 0), tstop=2e-4, arm=0))]
    rev = lambda a, b, k0, m: (lambda k: tuple(x + (y - x) * min(1, max(0, (k - k0) / m)) for x, y in zip(a, b)))
    a51, b51 = tab(51.2, 96., 2600), tab(51.2, 96., -2600)
    Fz = [('output shorted at 2.5 kW, pack 58.4 V', dict(vp=58.4, vb=100.8, s=n58, event='short', tstop=1e-3)),
          ('bus lost (Q_ISOL or fuse opens) while discharging 2.5 kW', dict(vp=51.2, s=n51, event='bus lost', tstop=3.5e-3)),
          ('BMS opens while charging 2.5 kW at 58.4 V', dict(vp=58.4, s=c58, event='bms opens', tstop=2.5e-3)),
          ('pack-side switch shorted at 2.5 kW', dict(vp=51.2, s=n51, event='pack switch', tstop=1e-3)),
          ('bus-side switch shorted at 2.5 kW', dict(vp=51.2, s=n51, event='bus switch', tstop=1e-3)),
          ('phase runs away to 90 deg, pack 40 V', dict(vp=40., setting=lambda k: tab40 if k < 60 else (1, 1, .5), tstop=1.2e-3)),
          ('full discharge to full charge in ONE cycle', dict(vp=51.2, setting=rev(a51, b51, 60, 1), tstop=1.4e-3)),
          ('full discharge to full charge over 10 cycles (0.13 ms)', dict(vp=51.2, setting=rev(a51, b51, 60, 10), tstop=1.4e-3))]
    tab40 = tab(40., 96., 2600)
    e = 40e-9
    M = [(f'timing error 40 ns per leg, {w}, pack {v:.1f} V', dict(vp=v, s=s, err=q, tstop=2e-3)) for v, s in ((51.2, n51), (51.2, tab(51.2, 96., 200))) for w, q in (('pack bridge', (e, e, 0, 0)), ('bus bridge', (0, 0, e, e)), ('both, adding', (e, e, e, e)))]
    ALL = A + S + Fz + M
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(run, [k for _, k in ALL]))
    head = {0: 'NORMAL RUNNING', len(A): 'SOFT-START', len(A + S): 'FAULTS AND STEPS', len(A + S + Fz): 'TIMING ERROR (no DC-blocking capacitor)'}
    for i, ((nm, k), m) in enumerate(zip(ALL, R)):
        if i in head: print('\n' + head[i])
        if 'err' in m: print('  ', nm, 'NO ANSWER', m['err']); continue
        vp, vb = k.get('vp', 48), k.get('vb', 96); ib = -m['ibat']; pi, po = ib * vp - ib * ib * .015, m['ibus'] * vb;   # at the converter's terminals, cable loss excluded
        pk = max(m['pkp'], -m['pkn']); al = max(m['allp'], -m['alln'])
        if i < len(A):
            e_ = 100 * (po / pi if po > 0 else pi / po); z = [q for l in 'abcd' for q in (m['zr' + l] - m['zh' + l], m['zl' + l])]
            print(f"   {nm}: pack {pi:.0f} W, bus {po:.0f} W ({e_:.1f}% before core, switching, gate and fan loss); tank {m['itk']:.0f} A rms {pk:.0f} peak; left on switch at turn-on: pack {max(z[:4]):.0f} V, bus {max(z[4:]):.0f} V; "
                  f"caps rms pack film {m['ipf']:.0f} electrolytic {m['ipe']:.0f}, bus film {m['iof']:.0f} electrolytic {m['ioe']:.0f} A")
        elif i < len(A + S): print(f"   {nm}: bus current {m['ibus']:.1f} A, tank peak {al if 'draft' in nm else pk:.0f} A, tripped={m['latf'] > .3}")
        elif i < len(A + S + Fz): print(f"   {nm}: tripped={m['latf'] > .3}, tank peak {al:.0f} A, at the end {m['iend']:.0f} A; pack max {m['vpx']:.1f} V; output {m['von']:.1f} to {m['vox']:.1f} V")
        else:
            im = m['idc'] - 2 * m['isd']; print(f"   {nm}: DC in pack winding {m['idc']:.1f} A, bus winding {m['isd']:.1f} A -> {abs(im)*MT_PER_A:.0f} mT DC flux; tank peak {pk:.0f} A")
