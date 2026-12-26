"""Hand-wound parts of the 2.5 kW battery converter: sizes, fit checks and the data file for the pictures.

Every length is in mm unless a name says otherwise. Core and bobbin sizes are from the maker's drawings (sources in the
output). Rope diameter, leakage and gaps are CALCULATED or ESTIMATED; nothing has been wound or measured.
Run (instant, standard library only):  python hardware/battery_converter/Magnetics/windings_check.py [--write]
--write saves windings.json.
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MU = 4e-7 * math.pi; bad = []; rows = []
def fit(name, used, avail, need=0):
    m = avail - used; g = m >= need - 1e-9; rows.append((name, used, avail, m, g))
    if not g: bad.append(name)
    return dict(check=name, used_mm=round(used, 1), available_mm=round(avail, 1), margin_mm=round(m, 1), ok=g)

# ---- rope. 1250 x 0.1 mm = 9.8 mm2. Outside diameter is an estimate: 1.28 * sqrt(strands) * enamelled strand 0.11-0.125.
STR, SD = 1250, .1; CU = STR * math.pi / 4 * SD ** 2
ROPE, RMAX = 5.5, 5.8                    # design size; largest size accepted on delivery
LITZ = dict(make_up='1250 strands of 0.1 mm (38 AWG) enamelled copper, litz-twisted, nylon or silk served', strands=STR, strand_diameter_mm=SD,
            copper_mm2=round(CU, 1), outside_diameter_mm=ROPE, outside_diameter_max_mm=RMAX, outside_diameter_basis='estimate; measure the wire you receive')
KAP, NOM, LEAD = .05, .5, 350            # one layer of 2 mil Kapton, Nomex 410, tail left on each end

# ---- T1. TDK drawing: leg 28+-0.5 x 30+-0.6, window 34.6 min wide, 48+-0.9 deep per half, 93+-1.8 x 76+-0.5
leg, dep, win, hw = 28., 30., 34.6, 48.; GAP = .5
idx, idy, wall, tall, fl = 29., 31.2, 3., 94., 1.6; flx, fly, marg = 72., 74., 8.
odx, ody = idx + 2 * wall, idy + 2 * wall; inner = tall - 2 * fl; zone = inner - 2 * marg
pp, ps = 7.4, 8.3                        # centre-to-centre spacing of neighbouring ropes
span = lambda passes, p, d: (passes - 1) * p + d
P_pack, P_bus = (4 + 1) * 2, 8 + 1       # rope passes side by side where the leads leave: one turn more than the turns count
w_pack, w_bus = span(P_pack, pp, ROPE), span(P_bus, ps, ROPE)
barrier = 2 * KAP + NOM + 3 * KAP        # two holding layers on the pack winding, Nomex, three Kapton
wrap = 2 * KAP + NOM
build = (idx - leg) / 2 + wall + ROPE + barrier + ROPE + wrap
buildmax = (idx - leg) / 2 + wall + RMAX + 2 * KAP + NOM + 6 * KAP + RMAX + wrap      # barrier tape counted double for overlaps
T1fit = [fit('T1: core leg inside bobbin, width (largest leg)', leg + .5, idx), fit('T1: core leg inside bobbin, depth (largest leg)', dep + .6, idy),
         fit('T1: bobbin height in window (shallowest core, with shims)', tall, 2 * (hw - .9) + 2 * GAP),
         fit('T1: pack winding across bobbin', w_pack, zone), fit('T1: pack winding, thickest rope packed tight', P_pack * RMAX, zone),
         fit('T1: bus winding across bobbin', w_bus, zone), fit('T1: bus winding, thickest rope packed tight', P_bus * RMAX, zone),
         fit('T1: windings out from the leg, against the other leg (thickest rope)', buildmax, win, 8),
         fit('T1: windings stay inside the flange edge (thickest rope)', buildmax, (flx - leg) / 2, 3), fit('T1: flange against the other leg', (flx - leg) / 2, win, 8)]
per = 2 * (odx + ody); mlt_p = per + 2 * math.pi * ROPE / 2; mlt_s = per + 2 * math.pi * (ROPE + barrier + ROPE / 2)
cut = lambda n, mlt: math.ceil((n * mlt + 2 * LEAD) * 1.05 / 100) * 100
cp, cs = cut(4, mlt_p), cut(8, mlt_s)
Ae = 840e-6; g = 2 * GAP * 1e-3; fr = 1 + GAP / math.sqrt(840) * math.log(2 * 2 * hw / GAP); Lm = MU * 16 * Ae * fr / (g + .354 / 1900)
b = (w_pack + w_bus) / 2e3; rad = (barrier + 2 * ROPE / 3) * 1e-3; k = 1 - (barrier + 2 * ROPE) * 1e-3 / (math.pi * b)
lk = MU * 16 * (mlt_p + mlt_s) / 2e3 / b * k * rad      # pack-side leakage of the wound part only

# ---- L_EXT. TDK drawings: core centre leg 17.2-0.5 x 21-0.6, window 18.5+0.8 deep, 37.5+1.2 outer; former B66252B0000M001
fw, fin, fout, fflange = 33.4, (17.7, 21.7), (20.3, 23.6), 37.
Lt = 2.6e-6; loop = .1e-6 * 4            # target total on the bus side; ESTIMATE of bars, leads and switches (0.1 uH pack side)
Lx = Lt - 4 * lk - loop
shim = lambda L: (2 * L * 1e9 / 9 / 496) ** (-1 / .764)     # TDK: AL = 496 * gap^-0.764 for one gap; two equal gaps in series
w_l = span(3 + 1, 8., ROPE); mlt_l = 2 * sum(fout) + 2 * math.pi * ROPE / 2; cl = cut(3, mlt_l)
LXfit = [fit('L_EXT: core leg inside former, width', 17.2, fin[0] - .2), fit('L_EXT: core leg inside former, depth', 21., fin[1] - .2),
         fit('L_EXT: former length in window (no shims)', 35.4 + .2, 2 * 18.5), fit('L_EXT: winding across former', w_l, fw), fit('L_EXT: winding, thickest rope packed tight', 4 * RMAX, fw),
         fit('L_EXT: winding out from former tube (thickest rope and tape)', RMAX + 4 * KAP, (fflange - fout[0]) / 2),
         fit('L_EXT: former flange against outer leg', fflange + .2, 37.5)]

# ---- CT. TDK: coated ring 35.5 max outside, 19.2 min inside, 13.6 max high
WD = .249; ci, co, ch = 19.2, 35.5, 13.6    # 32 AWG heavy build, largest diameter (NEMA MW1000, from memory)
hole = ci - 2 * WD - 2 * 4 * KAP; sleeve = RMAX + 2 * .8
CTfit = [fit('CT: 200 turns in one layer around the inside', 200 * WD, math.pi * (ci - WD), 5), fit('CT: both sleeved pack ropes through the hole', 2 * sleeve, hole, 2)]
lct = 200 * ((co - ci) + 2 * ch + 4 * WD); cc = math.ceil((lct + 1000) * 1.08 / 1000) * 1000; rct = lct / 1e3 * .538
need = 2 * cp + cs + cl

W = lambda name, turns, par, width, side, s, f, p, **kw: dict(kind='winding', name=name, turns=turns, parallel_ropes=par, rope=LITZ, rope_pitch_mm=p, width_used_mm=round(width, 1),
        thickness_mm=ROPE, layers=1, start_lead_side=side, finish_lead_side=side, start_goes_to=s, finish_goes_to=f, direction='anticlockwise seen from the top flange, bottom flange to top flange', **kw)
I = lambda name, mat, width, thick, **kw: dict(kind='insulation', name=name, material=mat, width_mm=width, thickness_mm=round(thick, 3), **kw)
out = dict(status='Prototype design, Rev 0.1 (2026-12-26). Calculated only: nothing wound, measured or reviewed by an engineer.', units='mm unless a name says otherwise', made_by='windings_check.py',
  parts=[
  dict(ref='T1', name='Isolation transformer, 4:8 turns', qty=1,
    core=dict(part_number='TDK B67345B0001X087', type='U 93/76/30, N87 ferrite', halves=2, arrangement='two U halves, legs facing; both windings on leg 1, leg 2 bare',
      half=dict(width=93, width_tol=1.8, height=76, height_tol=.5, depth=30, depth_tol=.6, leg_width=28, leg_width_tol=.5, window_width_min=34.6, window_width_nominal=37, window_depth=48, window_depth_tol=.9),
      Ae_mm2=840, source='TDK data sheet B67345, October 2024'),
    gap=dict(shim_per_joint_mm=GAP, joints=2, where='under both legs, between the halves', total_mm=2 * GAP, shim_size='28 x 30', material='G10/FR4 or Nomex'),
    bobbin=dict(kind='made from G10/FR4', inside=[idx, idy], outside=[odx, round(ody, 1)], wall=wall, height=tall, flange=dict(size=[flx, fly], thickness=fl, centred_on='leg 1'),
      inside_flanges_height=round(inner, 1), winding_zone=round(zone, 1), lead_notches='bottom flange (starts) and top flange (finishes): pack on the front face, bus on the back face, about 20 wide x 10 deep from the tube, clear of the core'),
    margin_width_mm=marg,
    layers=[I('Margin strips, both ends', 'Nomex margin tape, built level with the pack winding', marg, ROPE, where='against each flange, beside the pack winding'),
      W('Pack winding', 4, 2, w_pack, 'front', 'CT hole, then leg A (Q1/Q2)', 'leg B (Q3/Q4)', pp, note='two ropes side by side, joined only at the lugs'),
      I('Holding tape', 'Kapton 2 mil, 2 layers', round(inner, 1), 2 * KAP), I('Barrier paper', 'Nomex 410, 1 turn, 15 mm overlap on the front or back face', round(inner, 1), NOM),
      I('Barrier tape', 'Kapton 2 mil, 3 layers', round(inner, 1), 3 * KAP),
      I('Margin strips, both ends', 'Nomex margin tape, built level with the bus winding', marg, ROPE, where='against each flange, beside the bus winding'),
      W('Bus winding', 8, 1, w_bus, 'back', 'L_EXT, then leg C (Q5/Q6)', 'leg D (Q7/Q8)', ps),
      I('Outer tape', 'Kapton 2 mil, 2 layers', round(inner, 1), 2 * KAP), I('Outer paper', 'Nomex 410, 1 turn', round(inner, 1), NOM)],
    build_out_from_leg_mm=round(build, 1), dots='The start of each winding is its dot. Both are wound in the same direction from the bottom flange.',
    clamp=dict(plates='2 off G10/FR4, 120 x 110 x 6, above and below the core', rods='4 off M6 stainless, 190 long, outside the core',
      rod_centres_from_core_centre=[[-55, -44], [-55, 44], [42, -44], [42, 44]], note='x along the 93 mm width, leg 1 at x = -32.5. No metal through the window.'),
    cut_lengths=[dict(winding='Pack winding', ropes=2, length_each_mm=cp), dict(winding='Bus winding', ropes=1, length_each_mm=cs)],
    mean_turn_mm=dict(pack=round(mlt_p), bus=round(mlt_s)),
    targets=dict(magnetising_uH=dict(value=round(Lm * 1e6, 1), measured_on='pack winding, bus open', tolerance_percent=10), leakage_uH=dict(expected=round(4 * lk * 1e6, 2), accept=[.6, 1.5], measured_on='bus winding, pack ropes shorted at the lugs', basis='estimate'),
      whole_loop_uH=dict(value=2.6, tolerance_percent=3, measured_on='bus side, with L_EXT and all bars, pack bridge end shorted')),
    fit=T1fit),
  dict(ref='L_EXT', name='Series inductor, 96 V side of T1', qty=1,
    core=dict(part_number='TDK B66335G0000X187', type='E 55/28/21, N87 ferrite, ungapped', halves=2, arrangement='two E halves, legs facing',
      half=dict(width=55, width_tol='+1.2/-0.9', height=27.8, height_tol='-0.6', depth=21, depth_tol='-0.6', centre_leg_width=17.2, centre_leg_tol='-0.5', window_outer_width=37.5, window_outer_tol='+1.2', window_depth=18.5, window_depth_tol='+0.8'),
      Ae_mm2=354, source='TDK data sheet B66335/B66252, October 2024'),
    gap=dict(shim_per_joint_mm=round(shim(Lx), 1), joints=3, where='same shim under all three legs', trim_range_mm=[1.0, 3.5], material='G10/FR4 or Nomex', basis='starting point, calculated; trim by measurement'),
    bobbin=dict(kind='bought', part_number='TDK B66252B0000M001', inside=list(fin), outside=list(fout), height=35.4, winding_zone=fw, flange=dict(size=[37, 44], thickness=1.0), note='cut off the 14 pins'),
    margin_width_mm=0,
    layers=[W('Inductor winding', 3, 1, w_l, 'front (open side of the former), one at each flange', 'leg C (Q5/Q6)', 'T1 bus winding start', 8.), I('Outer tape', 'Kapton 2 mil, 4 layers', fw, 4 * KAP)],
    dots='No polarity: either end may go to leg C.', clamp=dict(plates='2 off G10/FR4, 84 x 30 x 6', rods='2 off M6 stainless, 95 long, outside the core', rod_centres_from_core_centre=[[-34, 0], [34, 0]]),
    cut_lengths=[dict(winding='Inductor winding', ropes=1, length_each_mm=cl)], mean_turn_mm=round(mlt_l),
    targets=dict(inductance_uH=dict(expected=round(Lx * 1e6, 2), range=[.9, 1.6], note='set by trimming the whole loop to 2.6 uH +-3 %, not on its own')), fit=LXfit),
  dict(ref='CT', name='Tank current transformer, 1:200', qty=1,
    core=dict(part_number='TDK B64290L0048X087', type='ring R 34.0 x 20.5 x 12.5, N87, epoxy coated', halves=1, ring=dict(outside=34.0, inside=20.5, height=12.5, coated_outside_max=co, coated_inside_min=ci, coated_height_max=ch), Ae_mm2=82.6,
      source='TDK data sheet R 34.0 x 20.5 x 12.5, May 2023', warning='TDK is withdrawing this ring: last orders 2027-03-19'),
    gap=None, bobbin=None, margin_width_mm=0,
    layers=[dict(kind='winding', name='Secondary', turns=200, parallel_ropes=1, rope=dict(make_up='32 AWG heavy-build enamelled wire', strands=1, strand_diameter_mm=.202, outside_diameter_mm=.24, outside_diameter_max_mm=WD), layers=1, thickness_mm=WD,
        width_used_mm=round(200 * WD, 1), width_note='measured around the inside of the ring; leave the rest as a gap between start and finish', start_lead_side='same face', finish_lead_side='same face', start_goes_to='J_CT pin 1', finish_goes_to='J_CT pin 2'),
      I('Outer tape', 'Kapton 2 mil, 4 layers', ch, 4 * KAP), dict(kind='winding', name='Primary: the two T1 pack start ropes, passed through once', turns=1, parallel_ropes=2, rope=LITZ, sleeve_outside_diameter_mm=round(sleeve, 1), start_goes_to='leg A (Q1/Q2)', finish_goes_to='T1 pack start')],
    dots='Trip works in both directions. Mark start and primary direction so firmware can set the sign.', cut_lengths=[dict(winding='Secondary', ropes=1, length_each_mm=cc)],
    targets=dict(secondary_inductance_mH=dict(value=round(2790e-9 * 4e4 * 1e3), tolerance_percent=25), secondary_resistance_ohm=dict(value=round(rct, 1), tolerance_percent=15)), fit=CTfit)],
  litz_total=dict(needed_m=round(need / 1e3, 1), buy_m=10, note='the spare covers a trial and one ruined winding'))

if __name__ == '__main__':
    for n, u, a, m, ok in rows: print(f"{'ok ' if ok else 'BAD'} {n}: {u:.1f} of {a:.1f}, {m:.1f} to spare")
    print(f'T1: mean turn {mlt_p:.0f}/{mlt_s:.0f} mm, magnetising {Lm*1e6:.1f} uH, leakage {lk*1e6:.3f} uH pack side = {4*lk*1e6:.2f} uH bus side')
    print(f'L_EXT: {Lx*1e6:.2f} uH, shim {shim(Lx):.2f} mm per joint; shim for 0.9/1.6 uH {shim(.9e-6):.2f}/{shim(1.6e-6):.2f}; flux at trip {Lx*87.5/3/354e-6*1e3:.0f} mT, output short {Lx*129/3/354e-6*1e3:.0f} mT')
    print(f'cut: pack 2 x {cp}, bus {cs}, L_EXT {cl}, CT {cc} mm; litz {need/1e3:.1f} m; CT resistance {rct:.1f} ohm')
    print(f'copper {CU:.1f} mm2; T1+L_EXT copper loss at 70/35 A: {70**2*2.2e-8*.001*(4*mlt_p+400)/(2*CU*1e-6) + 35**2*2.2e-8*.001*(8*mlt_s+3*mlt_l+800)/(CU*1e-6):.1f} W')
    if '--write' in sys.argv: json.dump(out, open(os.path.join(HERE, 'windings.json'), 'w', newline='\n'), indent=1); print('wrote windings.json')
    print('FAILED: ' + ', '.join(bad) if bad else 'everything fits'); sys.exit(bool(bad))
