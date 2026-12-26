"""Checks that every hand-wound part fits its core, then writes windings.json for the drawings.

Calculated only; nothing has been wound. Core and former sizes are from the makers' datasheets (see SRC). Rope sizes are
ESTIMATES: heavy-build 26 AWG taken as 0.452 mm over enamel, a hand-twisted bundle as 61% copper-plus-enamel, which matches
the rope sizes in the Boost and generator guides. Always wind a short trial. Run: python make_windings.py [--write]
"""
import json, os, sys
from math import pi, sqrt, atan, cos
MU0, RHO100, WOD, WCU = 4e-7*pi, 2.26e-8, .452, .405        # copper at 100 C; 26 AWG over enamel / bare, mm
AW = pi/4*WCU**2
rope1 = lambda n: WOD*sqrt(n/.61)                            # one twisted bundle
rope3 = lambda n: 2.155*rope1(n)                             # three bundles twisted together
SRC = {"u93": "TDK B67345 datasheet, October 2024", "e55": "TDK B66335/B66252 datasheet, October 2024",
       "ring": "Magnetics 0077735A7 datasheet, 7 October 2021", "ct": "TDK B64290L0048 datasheet, May 2023"}
fails = []; margins = {}
def fit(ref, what, need, have, unit="mm"):
    ok = need <= have; margins.setdefault(ref, []).append(dict(check=what, needed=round(need, 2), available=round(have, 2), spare=round(have-need, 2), unit=unit, ok=ok))
    print(f"{'ok  ' if ok else 'FAIL'} {ref:4} {what}: {need:.1f} of {have:.1f} {unit}, spare {have-need:.1f}")
    if not ok: fails.append((ref, what))
def info(s): print("      " + s)
r1, r2 = lambda x: round(x, 1), lambda x: round(x, 2)
def strand_ac(n, length, bpk, f=50e3, sig=4.4e7):            # field loss in all strands; field rises from zero to bpk across the winding
    w = 2*pi*f; return n*length*pi*sig*w*w*(bpk**2/3)*(WCU*1e-3)**4/128
rolloff = lambda oe: 1/(1+(oe/205)**1.80)                    # through the datasheet's two points: 80% at 95 Oe, 50% at 205 Oe
J = []

# ---------------------------------------------------------------- T1
print("\nT1 transformer")
tid, wall, H, fl = (29.0, 31.2), 3.0, 94.0, 1.6; tod = tuple(x+2*wall for x in tid); between = H-2*fl; zone = between-16
rp = rope3(20); bar, wrap = .5+3*.07, 2*.07+.5; build = rp+bar+rp+wrap
fit("T1", "largest leg width in the tube", 28.5, tid[0]); fit("T1", "largest leg depth in the tube", 30.6, tid[1])
fit("T1", "bobbin height in the shortest window, 1.5 mm shims", H, 2*47.1+1.5)
j = lambda n, d, par=1: n*par*d/cos(atan(par*d/tod[0]))      # the rope steps sideways across the lead face, so it needs a little more
fit("T1", "primary, 12 turns, including the sideways step", j(12, rp), zone)
fit("T1", "secondary, 2 x 6 turns, including the sideways step", j(6, rp, 2), zone)
fit("T1", "winding build-up under the flange edge (window direction)", build, (68-tod[0])/2)
fit("T1", "winding build-up under the flange edge (depth direction)", build, (70-tod[1])/2)
fit("T1", "flange edge to the other core leg", .5+wall+(68-tod[0])/2, 34.6)
old = rope3(26); info(f"earlier 78-strand secondary: {12*old:.1f} mm flat, {j(6, old, 2):.1f} mm with the step, in {zone:.1f} mm: does NOT fit")
info("earlier 62 x 62 mm flange: only %.1f mm for a %.1f mm build in the depth direction" % ((62-37.2)/2, build))
mp, ms = 2*sum(tod)+2*pi*(rp/2), 2*sum(tod)+2*pi*(rp+bar+rp/2); lp, ls = 12*mp/1e3, 6*ms/1e3
it, isec, ip = 32, 41.6, 44; b = MU0*12*ip/(zone/1e3)
dcp, acp = RHO100*lp/(60*AW*1e-6)*it**2, strand_ac(60, lp, b); dcs, acs = 2*RHO100*ls/(60*AW*1e-6)*isec**2, strand_ac(120, ls, b)
core = 375e-3*(.5)**1.4*(.097/.2)**2.5*297
info(f"copper {60*AW:.1f} mm2 per rope; mean turn {mp:.0f} / {ms:.0f} mm; at 5 kW: primary {dcp:.0f}+{acp:.0f} W, secondary {dcs:.0f}+{acs:.0f} W (DC + field), core {core:.0f} W, total {dcp+acp+dcs+acs+core:.0f} W")
oac = strand_ac(156, ls, b); info(f"78-strand secondary would be {dcs*60/78:.0f}+{oac:.0f} W: no better. With 30 AWG strands and the same copper, field loss falls to about {(.255/.405)**2*100:.0f}%")
lk = MU0*144*(ms/1e3)/(zone/1e3)*((rp+rp)/3+bar)*1e-3*1e6; info(f"leakage inside the winding, about {lk:.1f} uH, plus leads and the unequal halves: expect 2-5 uH")
gap = MU0*840e-6/(50e-6/144)*1e3-354/1900; info(f"gap for 50 uH: {gap:.2f} mm total without edge spreading, so 1.5 to 1.7 mm per leg")
T1cut = (2.7, 2.1)
rope = lambda subs, n, od: dict(wire="26 AWG heavy build, 200 C (MW35-C)", bundles=subs, strands_per_bundle=n, strands_total=subs*n, copper_mm2=r2(subs*n*AW))
def wl(name, turns, rp_, od, par, width, th, st, fi, **k): return dict(kind="winding", name=name, turns=turns, rope=rp_, rope_od_mm=r2(od), parallel_ropes=par, width_used_mm=r1(width), thickness_mm=r2(th), start_lead=st, finish_lead=fi, **k)
ins = lambda name, th, w, **k: dict(kind="insulation", name=name, turns=None, width_used_mm=w, thickness_mm=th, **k)
J.append(dict(ref="T1", name="Second-stage transformer (T2 is identical, for the second stage)", qty=1, qty_both_stages=2,
  core=dict(part="TDK B67345B0001X087", shape="U93/76/30 pair, N87", pieces=2, stack=1, source=SRC["u93"],
    dims_mm=dict(half_width=93, half_height=76, depth=30, leg_width=28, window_width_min=34.6, window_height_per_half=48, window_height_pair_without_shims=96)),
  gap=dict(shim_per_joint_mm=1.5, joints=2, note="Same shim in both leg joints. Trim within about 1.5 to 1.7 mm to reach the inductance"),
  bobbin=dict(type="made from G10", on="one leg", inside_mm=list(tid), outside_mm=list(tod), wall_mm=wall, height_mm=H, flange_mm=dict(size=[68, 70], thickness=fl, position="slid over the tube, flush with each end"),
    between_flanges_mm=between, inside_axes="29.0 across the window direction, 31.2 along the 30 mm core depth", slots="Left face: one 9 mm slot in each flange. Right face: one 18 mm slot in each flange. Rim to tube"),
  margin_mm=8, winding_zone_mm=r1(zone), face_convention="Look at the bobbin from outside the core with the window behind it. Left and right are the two faces across the 30 mm core depth",
  layers=[wl("PRI", 12, rope(3, 20, rp), rp, 1, 12*rp, rp, "left, bottom", "left, top"),
    ins("Margin fill, 8 mm each end, level with PRI", r2(rp), 8, note="two strips"),
    ins("Nomex 410, one turn, 15 mm overlap on the outer face", .5, between), ins("Kapton 2 mil, three full layers", .21, between),
    wl("SEC1 (red) and SEC2 (black), wound side by side", 6, rope(3, 20, rp), rp, 2, 12*rp, rp, "right, bottom", "right, top", note="6 turns EACH; order from the bottom: SEC1, SEC2, SEC1, SEC2 ..."),
    ins("Margin fill, 8 mm each end, level with the secondary", r2(rp), 8, note="two strips"), ins("Kapton 2 mil, two layers", .14, between), ins("Nomex 410, one turn", .5, between)],
  clamp=dict(plates="two G10, 6 mm thick, 115 x 98 mm, on the outer yokes", rods="four M6 stainless, about 190 mm long, outside the core", rod_centres_mm="along the 93 mm core width, measured from the outer face of the wound leg: -10 and +85; across the depth: 41 each side of centre"),
  sense="All windings go the same way round. Dots: PRI start, SEC1 start, SEC2 start. Centre tap = SEC1 finish + SEC2 start",
  leads={"PRI start": "L_r", "PRI finish": "C_r midpoint", "SEC1 start": "D3 anode 1", "SEC1 finish + SEC2 start": "LV_BUS-", "SEC2 finish": "D3 anode 2"},
  cut_lengths_m={"PRI": T1cut[0], "SEC1": T1cut[1], "SEC2": T1cut[1]}, calculated_length_in_winding_m={"PRI": r2(lp), "SEC each": r2(ls)},
  targets=dict(magnetising_uH=50, magnetising_tolerance_pct=5, turns_ratio="12 : 6 + 6", leakage_uH="2 to 5 expected, estimate; halves within 10% of each other"), estimated_loss_W=round(dcp+acp+dcs+acs+core)))

# ---------------------------------------------------------------- LR1
print("\nLR1 resonant coil")
o = rope1(30); w, t = 2*o+.14, o+.14; former = (20.3, 23.6); jr = lambda w_: 4*w_/cos(atan(w_/former[0]))
fit("LR1", "4 turns side by side, including the sideways step", jr(w), 33.2); fit("LR1", "two layers, allowing 15% bulge", (2*t+.07)*1.15, 8.35)
ow = 3*rope1(20)+.14; info(f"generator guide's flat ribbon of three 20-strand ropes: {4*ow:.1f} mm flat, {jr(ow):.1f} mm with the step, of 33.2: too tight")
lr = (4*(2*sum(former)+2*pi*t/2)+4*(2*sum(former)+2*pi*1.55*t))/1e3
Al = lambda L: L*1e-6/64; info(f"length in winding {lr:.2f} m; total gap for 10 / 12 uH without edge spreading {MU0*354e-6/Al(10)*1e3:.1f} / {MU0*354e-6/Al(12)*1e3:.1f} mm; peak field at 69 A trip and 12 uH: {12e-6*69/(8*354e-6)*1e3:.0f} mT")
blr = MU0*8*ip/.0334; dl, al = RHO100*lr/(60*AW*1e-6)*it**2, strand_ac(60, lr, blr); info(f"copper {dl:.0f}+{al:.0f} W before gap heating")
J.append(dict(ref="LR1", name="Resonant coil (LR2 is identical, for the second stage)", qty=1, qty_both_stages=2,
  core=dict(part="TDK B66335G0000X187", shape="E55/28/21 pair, N87, ungapped", pieces=2, stack=1, source=SRC["e55"], dims_mm=dict(width=55, half_height=27.8, depth=21, centre_leg_width=17.2, window_outer_width=37.5, window_depth_per_half=18.5)),
  gap=dict(shim_per_joint_mm=1.5, joints=3, note="Starting value; same shim under all three legs. Trim, probably within 1.4 to 2.0 mm, for the total in targets"),
  bobbin=dict(type="bought former", part="TDK B66252B0000M001", inside_mm=[17.7, 21.7], outside_mm=list(former), winding_width_mm=33.4, height_mm=35.4, flange_mm=dict(size=[37, 44], thickness=1.0), winding_depth_mm=8.35, note="Pins not used", source=SRC["e55"]),
  margin_mm=0, winding_zone_mm=33.4, face_convention="Both leads leave at the same flange, on a face outside the core window",
  layers=[wl("Layer 1", 4, rope(2, 30, o), o, 2, 4*w, t, "left flange", "right flange, climbs to layer 2", ribbon_mm=[r2(w), r2(t)], note="two 30-strand ropes flat, side by side, wrapped in Kapton"),
    ins("Kapton 2 mil, one layer", .07, 33.4), wl("Layer 2", 4, rope(2, 30, o), o, 2, 4*w, t, "right flange", "left flange", ribbon_mm=[r2(w), r2(t)]), ins("Kapton 2 mil, two layers", .14, 33.4)],
  clamp=dict(plates="two G10, 6 mm thick, 80 x 30 mm", rods="two M6 stainless, about 95 mm long, outside the core", rod_centres_mm="34 each side of centre along the 55 mm width"),
  sense="Same direction in both layers. Polarity does not matter. Start goes to the CT1 side, finish to T1 PRI start", cut_lengths_m={"each of the two ropes": 2.0}, calculated_length_in_winding_m=r2(lr),
  targets=dict(coil_plus_T1_leakage_uH=14.3, tolerance_pct=3, coil_alone_uH="about 9 to 12, whatever completes the total")))

# ---------------------------------------------------------------- rings
def ring(ref, title, n1, n2, par, strands, stack=2, tape=.2):
    od, idd, ht = 75.21, 44.40-tape, 35.92*stack+tape; d = rope1(strands); arc = 330/360
    c1, c2 = pi*(idd-d)*arc, pi*(idd-3*d-.14)*arc; print(f"\n{ref} ring coil")
    fit(ref, f"inner layer, {n1*par} ropes round the hole", n1*par*d, c1); fit(ref, f"second layer, {n2*par} ropes round the hole", n2*par*d, c2); fit(ref, "rope passing through the hole that is left", par*d+4, idd-4*d-.14)
    sec = 2*((od-idd)/2+ht); L = (n1*(sec+pi*d)+n2*(sec+3*pi*d+1))/1e3; N = n1+n2; return N, d, L, c1, c2, N*N*88e-3*stack
N, d, L, c1, c2, L0 = ring("LB1", "", 26, 14, 1, 42)
info(f"one layer holds only {int(c1/d)} turns, so the design's 'one layer' of 40 does NOT fit; two layers do")
oe = lambda amp, n: amp*n/184e-3/79.577
R = RHO100*L/(42*AW*1e-6); LBL = (L, R); info(f"{L0:.0f} uH empty; {L0*rolloff(oe(33,N)):.0f} uH at 33 A; {L0*rolloff(oe(56,N)):.0f} uH at 56 A; wire {L:.1f} m, {R*1e3:.0f} mohm hot, {22.5**2*R:.0f} W at 22.5 A")
dims = dict(od=74.09, id=45.29, height=35.00, coated_od_max=75.21, coated_id_min=44.40, coated_height_max=35.92)
def rj(ref, name, qty, note, n1, n2, par, d, L, L0, cut, tg, sense, **k):
    return dict(ref=ref, name=name, qty=qty, qty_both_stages=qty, core=dict(part="Magnetics 0077735A7", shape="Kool Mu ring, 26u, 88 nH per turn squared", pieces=2, stack=2, source=SRC["ring"], dims_mm=dims), gap=None, bobbin=None, margin_mm=None,
      layers=[ins("Kapton 2 mil over both rings, half-lapped, holding them together", .1, None),
        wl("Inner layer", n1, rope(1, 42, d), d, par, n1*par*d, d, k["mid"], "both ends of this layer, either side of the 30 degree gap", turns_per_half=[n1/2, n1/2], note="width_used is measured round the hole"),
        ins("Kapton 2 mil, one half-lapped layer", .14, None), wl("Second layer", n2, rope(1, 42, d), d, par, n2*par*d, d, "either side of the gap", "winds back over the inner layer toward the middle", turns_per_half=k["h2"])],
      positions=dict(gap_centre_deg=0, gap_width_deg=30, rope_middle_deg=180, note="Angles round the ring. Wind each half from 180 degrees to the gap, then back on top"), sense=sense, cut_lengths_m=cut, calculated_length_in_winding_m=r2(L), targets=tg)
J.append(rj("LB1", "Boost coil (LB2 is identical; both are needed for one stage)", 2, "", 26, 14, 1, d, L, L0, {"rope": 8.8}, dict(inductance_uH=round(L0), tolerance_pct=8, condition="no DC current", calculated_at_33A_uH=round(L0*rolloff(oe(33, N)))),
  "Both halves must go through the hole in the same direction round the ring's core, so their fields add. The start goes to the input bridge, the finish to Q1 drain (LB1) or Q2 drain (LB2)", mid="middle of the rope at 180 degrees", h2=[7, 7]))
N, d2, L, c1, c2, L0 = ring("LDM", "", 14, 11, 2, 42); R = RHO100*L/(84*AW*1e-6)
info(f"{L0:.0f} uH empty; {L0*rolloff(oe(64,N)):.0f} uH at 64 A; wire {L:.1f} m, {R*1e3:.1f} mohm hot, {45**2*R:.0f} W at 45 A, {22.5**2*R:.0f} W at 22.5 A")
J.append(rj("LDM", "Differential line choke (provisional: the filter is only an outline)", 1, "", 14, 11, 2, d2, L, L0, {"each of the two ropes": 5.8}, dict(inductance_uH=round(L0), tolerance_pct=8, condition="no DC current", calculated_at_64A_uH=round(L0*rolloff(oe(64, N)))),
  "Both halves the same way round. Polarity does not matter", mid="middle of the rope pair at 180 degrees", h2=[5, 6]))

# ---------------------------------------------------------------- CT1
print("\nCT1 tank current transformer")
wd, idd = .241, 19.2-.2; a = 300/360; c1, c2 = pi*(idd-wd)*a, pi*(idd-3*wd-.14)*a
fit("CT1", "inner layer, 140 turns of 32 AWG round the hole", 140*wd, c1); fit("CT1", "second layer, 60 turns", 60*wd, c2); fit("CT1", "tank rope in sleeving through the hole", rp+2*1.5, idd-4*wd-.14-.4)
info(f"all 200 in one layer would need {200*wd:.1f} of {c1:.1f} mm: too tight by hand"); info(f"inductance {200**2*2.79e-3:.0f} mH nominal, 84 to 140 with the core's 25%; 69 A in the tank gives {69/200:.3f} A out")
J.append(dict(ref="CT1", name="Tank current transformer (CT2 is identical, for the second stage)", qty=1, qty_both_stages=2,
  core=dict(part="TDK B64290L0048X087", shape="R34.0/20.5/12.5 ring, N87, epoxy coated", pieces=1, stack=1, source=SRC["ct"], dims_mm=dict(od=34.0, id=20.5, height=12.5, coated_od_max=35.5, coated_id_min=19.2, coated_height_max=13.6)), gap=None, bobbin=None, margin_mm=None,
  layers=[ins("Kapton 2 mil, one half-lapped layer", .1, None), dict(kind="winding", name="Inner layer", turns=140, rope=dict(wire="32 AWG heavy build, single wire", bundles=1, strands_per_bundle=1, strands_total=1), rope_od_mm=wd, parallel_ropes=1, width_used_mm=r1(140*wd), thickness_mm=wd, start_lead="30 degrees", finish_lead="330 degrees"),
    ins("Kapton 2 mil, one half-lapped layer", .14, None), dict(kind="winding", name="Second layer", turns=60, rope=dict(wire="32 AWG heavy build, single wire", bundles=1, strands_per_bundle=1, strands_total=1), rope_od_mm=wd, parallel_ropes=1, width_used_mm=r1(60*wd), thickness_mm=wd, start_lead="330 degrees", finish_lead="about 200 degrees, brought back over the tape to 30 degrees"), ins("Kapton 2 mil, two half-lapped layers", .2, None),
    dict(kind="winding", name="Tank conductor: ONE straight pass", turns=1, rope=rope(3, 20, rp), rope_od_mm=r2(rp), parallel_ropes=1, width_used_mm=None, thickness_mm=None, start_lead="switch node (Q3/Q4)", finish_lead="LR1 start", note="in 4 kV sleeving, wall up to 1.5 mm")],
  positions=dict(gap_centre_deg=0, gap_width_deg=60, start_deg=30, finish_deg=30), sense="Second layer continues the same way through the hole. Either polarity works, because the trip acts both ways", cut_lengths_m={"32 AWG wire": 10.5}, targets=dict(inductance_mH=112, tolerance_pct=25, turns_ratio="1 : 200")))

# ---------------------------------------------------------------- wire total
print("\n26 AWG wire, metres"); need = dict(T1=60*T1cut[0]+120*T1cut[1], LR1=60*2.0, LB1_and_LB2=2*42*8.8, LDM=84*5.8); [info(f"{k}: {v:.0f}") for k, v in need.items()]
one = sum(need.values()); two = one+need["T1"]+need["LR1"]; perlb = 454/(AW*8.96*1.04)
info(f"one stage {one:.0f} m, both stages {two:.0f} m, +15% waste: {one*1.15:.0f} / {two*1.15:.0f} m; a 2 lb spool is about {2*perlb:.0f} m, so {-(-one*1.15//(2*perlb)):.0f} / {-(-two*1.15//(2*perlb)):.0f} spools")
for p in J: p["fit_checks"] = margins[p["ref"]]
print("\nALL FIT" if not fails else f"\nDOES NOT FIT: {fails}")
if "--write" in sys.argv and not fails:
    out = dict(module="Utility-tie charger", status="Calculated only. Nothing has been wound and no engineer has reviewed it", units="mm unless the name says otherwise",
      rope_size_basis="Estimate: 26 AWG taken as 0.452 mm over enamel, twisted bundles 61% full. Wind a short trial first", sources=SRC, parts=J)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "windings.json"), "w"), indent=1); print("wrote windings.json")
sys.exit(bool(fails))
