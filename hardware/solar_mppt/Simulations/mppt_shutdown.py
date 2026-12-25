"""Rapid-shutdown switch Q_IN, its charge pump and its fast turn-off, simulated with ngspice.

Q_IN sits between the panel and the input capacitors. Its gate voltage exists only while a 12 V, 200 kHz square wave keeps
pumping, and the pump runs only while the 24 V keep-alive is present. A small transistor (Q_OFF) then also pulls the gate to
0 V. Without it the pump capacitor holds the gate up while the source falls, and Q_IN leaves its safe area. Generic transistor model with BSC040N10NS5-like values.
Run (a few seconds, needs ngspice): python hardware/solar_mppt/Simulations/mppt_shutdown.py
"""
import os, re, subprocess, sys, tempfile
def net(isc, voc, load, t_off, tstop, vdrv=12, rgs='4.7k', clamp=1):
    """load: resistance across C_IN in ohm (stands for a converter that keeps drawing current)."""
    nvt = 1.7
    return f"""* Q_IN with charge pump
Iph 0 pj {isc}
Dp pj 0 DP
Rp pj pt 0.15
Lp pt pv 1u
Vd pv dr 0
Mq dr g cin QIN
Ccin cin 0 18u IC=0
Rld cin 0 {load}
Bdrv drv 0 V = {vdrv}*(v(clk) > 0.5 && time < {t_off} ? 1 : 0)
Vclk clk 0 PULSE(0 1 0 20n 20n 2.5u 5u)
Rdrv drv dx 22
Cp dx cp 4.7n
Da cin cp DS
Db cp g DS
Rgs g cin {rgs}
Dz cin g DZ
Roff g goff 1k
Soff goff 0 kn 0 SOFF
Bkn kn 0 V = (time > {t_off + 1e-6} && {clamp}) ? 5 : 0
.model SOFF SW(Ron=6 Roff=50Meg Vt=2.5 Vh=1)
Bp pq 0 V = (v(dr)-v(cin))*i(Vd)
Rpq pq 0 1k
Bv vgs 0 V = v(g)-v(cin)
Rvg vgs 0 1k
.model DP D(Is={isc/2.718281828**(voc/nvt)} N={nvt/.02586})
.model DS D(Is=1e-9 N=1.8 Rs=1 Cjo=2p)
.model DZ D(Is=1e-14 BV=15 IBV=1m)
.model QIN VDMOS(NCHAN Vto=3.2 Kp=180 Rd=1.5m Rs=0.5m Rg=1 Cgdmax=1.2n Cgdmin=45p a=0.3 Cgs=5.2n Cjo=2.5n Is=1e-11 Rb=2m)
.options method=gear reltol=2e-3
.tran 50n {tstop} 0 50n UIC
.meas tran von AVG v(vgs) FROM={t_off-1e-4} TO={t_off-1e-5}
.meas tran eon INTEG v(pq) FROM=0 TO={t_off/2}
.meas tran pon MAX v(pq) FROM=0 TO={t_off/2}
.meas tran ton WHEN v(vgs)=6 RISE=1
.meas tran eoff INTEG v(pq) FROM={t_off} TO={tstop}
.meas tran poff MAX v(pq) FROM={t_off} TO={tstop}
.meas tran toff WHEN i(Vd)=0.1 FALL=LAST
.meas tran iend FIND i(Vd) AT={tstop-1e-6}
.end
"""
def run(**k):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'x.cir'); open(p, 'w').write(net(**k)); o = subprocess.run(['ngspice', '-b', p], capture_output=True, text=True, cwd=d, timeout=100)
    return {a: float(b) for a, b in re.findall(r'^(\w+)\s+=\s+([-+\d.eE]+)', o.stdout, re.M)}, o.stdout + o.stderr
C = [('600 W panel, converter keeps drawing 18 A (worst case)', dict(isc=18.42, voc=41.7, load=2.0)), ('cold 72-cell panel at 66 V, 14 A drawn', dict(isc=14.31, voc=66, load=4.2)),
     ('cold 72-cell panel, converter already stopped (normal)', dict(isc=14.31, voc=66, load=200e3)), ('driver supply 10 V', dict(isc=18.42, voc=41.7, load=2.0, vdrv=10)),
     ('without Q_OFF, for comparison (not used)', dict(isc=14.31, voc=66, load=4.2, clamp=0))]
if __name__ == '__main__':
    bad = []
    for n, k in C:
        t = 3e-3; m, o = run(t_off=t, tstop=6e-3, **k)
        if 'von' not in m: print(n, o[-500:]); bad.append(n); continue
        off = f"off {1e6*(m['toff']-t):.0f} us after the keep-alive drops, {1e3*m['eoff']:.0f} mJ, {m['poff']:.0f} W peak" if k['load'] < 1e3 else f"no current left to break, {m['iend']*1e3:.1f} mA after"
        print(f"{n}: gate {m['von']:.1f} V; on after {1e6*m.get('ton', 0):.0f} us with {1e3*m['eon']:.0f} mJ, {m['pon']:.0f} W peak; {off}")
        # chart limit at 25 C case, read by eye: about 250 W for 100 us and 80 A at 50 V for 10 us. Halved here for a hot case.
        if k.get('clamp', 1) and (not (7 < m['von'] < 15) or m['iend'] > .1 or (k['load'] < 1e3 and (m['toff'] - t > 60e-6 or m['eoff'] > 12e-3))): bad.append(n)
    print('FAILED: ' + '; '.join(bad) if bad else 'all checks pass'); sys.exit(bool(bad))
