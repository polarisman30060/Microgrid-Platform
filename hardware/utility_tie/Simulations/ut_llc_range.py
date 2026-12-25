"""Compares three ways to build the utility-tie second stage (400 V link to the 96 V bus), using the generator
converter's own tank solver (gen_fbllc_verify.py), so both modules rest on the same equations.

A: one 10 kW full bridge.  B: two 5 kW half bridges, each the generator's transformer and tank unchanged (a half bridge
on a 400 V link drives the tank with +/-200 V).  C: two 5 kW full bridges with a new 24-turn primary and tank.

Run (about 30 s, needs numpy): python hardware/utility_tie/Simulations/ut_llc_range.py
"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../generator_converter/Simulations"))
from gen_fbllc_verify import solve
AE = 840e-6                                       # U93/76/30
# name: drive per volt of link, Lr, Lm, Cr, turns ratio, secondary turns, watts at full load, switches
OPT = {"A one 10 kW full bridge": (1, 13.0e-6, 78e-6, .78e-6, 4., 4, 10150, 4),
       "B two half bridges, generator tank": (.5, 14.3e-6, 50e-6, .748e-6, 2., 6, 5075, 2),
       "C two full bridges, new tank": (1, 57.2e-6, 200e-6, .187e-6, 4., 6, 5075, 4)}
if __name__ == "__main__":
    J = []
    for nm, (d, Lr, Lm, Cr, n, ns, P, q) in OPT.items():
        # link 385 V is the ripple valley with margin; 412 V the crest. Bus 91.2-102.5 V, plus the 84 V fault bound
        for vl, vo, fr in ((400, 96, 1), (385, 100.8, 1), (385, 102.5, 1), (412, 91.2, 1), (412, 84, .85), (400, 96, .25), (400, 96, .05)):
            J.append((f"{nm} | link {vl} V, bus {vo} V, {fr*100:.0f}%", vl*d, P*fr, vo, Lr, Lm, Cr, n, nm))
    nm = "B two half bridges, generator tank"; d, Lr, Lm, Cr, n, ns, P, q = OPT[nm]
    for tag, a, b, c in (("loose", 1.15, .85, 1.05), ("tight", .85, 1.15, .95)):
        for vl, vo in ((385, 102.5), (412, 91.2)):
            J.append((f"B {tag} windings | link {vl} V, bus {vo} V, 100%", vl*d, P, vo, Lr*a, Lm*b, Cr*c, n, nm))
    with ProcessPoolExecutor(4) as e:
        for tag, nm, vo, r, mx, fp in e.map(solve, J):
            if r is None or r == "burst": print(nm, "|", "NOT ENOUGH GAIN" if r is None else "burst mode needed", f"| most {mx/1e3:.1f} kW"); continue
            f, g = r; o = OPT[tag]
            print(f"{nm} | {f/1e3:.1f} kHz (peak gain at {fp/1e3:.1f}) | tank {g['Irms']:.1f} A rms, {g['Ipk']:.0f} A peak, turn-off {g['Isw']:.0f} A | "
                  f"switch {g['Irms']/2**.5:.1f} A rms | Cr swing {g['Vcp']:.0f} V peak | core {(vo+1.5)/(4*f*o[5]*AE)*1e3:.0f} mT | most {mx/1e3:.1f} kW")
