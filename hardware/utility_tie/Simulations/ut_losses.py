"""Loss, heatsink and circuit-size estimates for the utility-tie charger (two half-bridge second stages).

Hand formulas fed with the currents from the other scripts. On-resistance when hot, switching times, core loss and
heatsink figures are ESTIMATES, not datasheet curves. Winding resistances include field loss, from Magnetics/make_windings.py. Run: python hardware/utility_tie/Simulations/ut_losses.py
"""
from math import pi, sqrt
RHOT = .037          # IXFN150N65X2: 17 mohm cold, about 2.2x hot (estimate)
N87 = lambda f, b, vol=297: 375e-3*(f/100e3)**1.4*(b/.2)**2.5*vol     # W, N87 near 100 C, vol in cm3

def losses(vac, iac, stage2=2, vbus=96):
    ip = iac*2**.5/2; m = vac*2**.5/400; pin = vac*iac*.999            # per boost phase
    isw2 = ip*ip*(.5 - 4*m/(3*pi)); iavg = pin/400/2
    L = {"filter, line contactor, wiring": iac**2*.020,
         "input bridge": 2*(.85*iac*.9 + .004*iac**2),
         "boost switches (2)": 2*(isw2*RHOT + .5*400*ip*.637*110e-9*65e3 + 8),
         "boost diodes (2)": 2*iavg*1.35,
         "boost coils (2)": 2*((iac/2)**2*.033 + 5),
         "link capacitors, bleeders": (pin/400/2**.5)**2*.015 + 32 + 4}
    p2 = pin - sum(L.values()); ph = p2/stage2*.97; io = ph/vbus; it = 1.0*sqrt((io/2*1.11)**2 + 11**2)
    L.update({f"second-stage switches ({2*stage2})": stage2*(it*it*RHOT + 2*.5*400*25*40e-9*50e3 + 4),
         f"transformers ({stage2})": stage2*(N87(50e3, .097) + it*it*.0147 + (io*pi/4)**2*2*.0067),
         f"resonant coils and capacitors ({stage2})": stage2*(it*it*.014 + 4),
         f"output diodes ({stage2} dual)": stage2*io*1.40})
    iout = ph*stage2/vbus
    L["output capacitors, contactor, fuse, bars"] = iout**2*.0008 + stage2*6
    L["fans, gate drive, control (from 24 V)"] = 30
    tot = sum(L.values()); pout = pin - (tot - 30)
    return pin, pout, pout/vbus, tot, L

if __name__ == "__main__":
    for v, i, s, t in ((240, 45, 2, "240 V, 45 A"), (240, 22.5, 1, "240 V, 22.5 A, one half bridge"), (120, 45, 1, "120 V, 45 A, one half bridge")):
        pin, po, io, tot, L = losses(v, i, s)
        print(f"\n{t}: {pin:.0f} W in, {po:.0f} W out, {io:.0f} A at 96 V, {tot:.0f} W lost, {100*po/(pin+30):.1f}% including 24 V use")
        for k, w in L.items(): print(f"   {k}: {w:.0f} W")
        s1 = L["input bridge"] + L["boost switches (2)"] + L["boost diodes (2)"]
        s2 = sum(w for k, w in L.items() if k.startswith(("second-stage", "output diodes")))
        print(f"   heatsink 1 (bridge and boost): {s1:.0f} W, {s1*.13:.0f} C rise at 0.13 C/W; heatsink 2 (second stage): {s2:.0f} W, {s2*.13:.0f} C rise; both on one sink: {(s1+s2)*.13:.0f} C")
    print("\nBranch circuit, charger limit at 80% (45 A at most), estimated output:")
    for v in (120, 240):
        for br in (15, 20, 30, 40, 50, 60):
            i = min(.8*br, 45); s = 2 if v*i > 5600 else 1
            pin, po, io, *_ = losses(v, i, s); print(f"   {v} V, {br} A breaker: {i:.0f} A, {pin/1e3:.1f} kW in, {po/1e3:.1f} kW out, {io:.0f} A onto the bus")
