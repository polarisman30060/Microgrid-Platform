"""Works out the inverter's hand-wound parts, checks that they fit, and writes windings.json.

Calculated only; nothing has been wound. Fit uses the coating's worst-case ring size from the Magnetics 78908A7 datasheet
(revision 6/15/2023) and treats each layer as sitting fully on the one below, with no nesting.
Run (instant, standard library only): python hardware/inverter/Magnetics/winding_check.py
"""
import json, math, os
OD, ID, HT, AL, LE, AE, CORE_G = 78.94, 48.21, 17.02, 37e-9, .196, 221e-6, 294      # coated limits in mm; per ring
RHO = 1.72e-8 * 1.35      # copper, hot
sat = lambda oe: 1 / (1 + (oe / 380) ** 2.43)      # fit to the datasheet: 80 % at 215 Oe minimum, 50 % at 380
bad = []

def ring(ref, name, qty, stack, d, d_max, area, turns, layers, wrap, tape, gap, tails, make_up, amps, target, ldc):
    n = sum(layers); assert n == turns
    def room(dia):
        r, out = ID / 2 - wrap, []
        for _ in layers:
            c = r - dia / 2; out.append((int((360 - gap) / math.degrees(2 * math.asin(dia / 2 / c))), 2 * math.pi * c)); r = c - dia / 2 - tape
        return out, 2 * (r + tape)
    fit, hole = room(d); worst, _ = room(d_max)
    if any(k < w for (k, _), w in zip(fit, layers)) or sum(k for k, _ in worst) < turns: bad.append(f'{ref} does not fit')
    a, b = (OD - ID) / 2 + 2 * wrap, stack * HT + 2 * wrap
    mlt = [2 * (a + b) + math.pi * d + 2 * math.pi * (d + tape) * i for i in range(len(layers))]
    wound = sum(t * m for t, m in zip(layers, mlt)) / 1e3
    cut = math.ceil((wound * 1.10 + 2 * tails / 1e3) * 10) / 10      # 5 % twist take-up, 5 % spare
    L0 = AL * stack * n * n; oe = lambda i: n * i / LE / 79.58; res = RHO * (wound + 2 * tails / 1e3) / (area * 1e-6)
    print(f"{ref}: {turns} turns, layers {layers} against room for {[k for k, _ in fit]} at {d} mm and {[k for k, _ in worst]} at {d_max} mm; hole left {hole:.0f} mm")
    print(f"  turn length {[round(m) for m in mlt]} mm, wound {wound:.1f} m, cut {cut} m; {L0*1e6:.0f} uH at zero, " + ', '.join(f'{L0*sat(oe(i))*1e6:.0f} at {i} A' for i in ldc)
          + f"; {res*1e3:.0f} mohm hot, {amps**2*res:.1f} W at {amps} A rms, {amps/area:.1f} A/mm2")
    return dict(ref=ref, name=name, qty=qty, core=dict(part='Magnetics 78908A7 (XFlux, 26 u)', shape='ring', stack=stack,
        bare_mm=dict(OD=77.80, ID=49.23, HT=15.88), coated_limit_mm=dict(OD_max=OD, ID_min=ID, HT_max=HT), stack_height_max_mm=round(stack * HT, 2),
        gap_mm=0, source='Magnetics 0078908A7 datasheet, revision 6/15/2023, https://www.mag-inc.com/Media/Magnetics/Datasheets/0078908A7.pdf'),
        core_wrap_mm=wrap, wire=make_up, wire_od_mm=d, wire_od_reject_above_mm=d_max, turns=turns, winding_direction='same way round the ring for both layers',
        layers=[dict(layer=i + 1, turns=layers[i], room_for=fit[i][0], margin_turns=fit[i][0] - layers[i], angular_pitch_deg=round((360 - gap) / layers[i], 2),
                     wire_centre_radius_in_hole_mm=round(fit[i][1] / 2 / math.pi, 2), turn_length_mm=round(mlt[i])) for i in range(len(layers))],
        tape_between_layers_mm=tape, open_gap_deg=gap, hole_left_mm=round(hole, 1),
        fit=f'{turns} turns against room for {sum(k for k, _ in fit)}: {100*(sum(k for k, _ in fit)/turns-1):.0f} % spare. At {d_max} mm wire there is room for {sum(k for k, _ in worst)}',
        leads=dict(start=f'0 deg, one edge of the {gap} deg gap, leaving outward from the outside face at the top', finish=f'{360-gap} deg, the other edge of the gap, leaving outward from the outside face at the top, over layer 2',
                   crossover=f'layer 1 ends at {360-gap} deg, crosses the gap on the outside face and starts layer 2 at 0 deg', tail_mm=tails),
        wound_length_m=round(wound, 1), cut_length_m=cut, wound_size_mm=dict(OD=round(OD + 2 * wrap + 4 * d + 2 * tape), HT=round(b + 4 * d + 2 * tape)),
        weight_kg=round((CORE_G * stack + area * wound * 8.96) / 1e3, 1), inductance=target, resistance_mohm_20C=round(res / 1.35 * 1e3, 1), status='calculated only, not reviewed, not wound')

d36 = round(1.57 * .452 * 36 ** .5, 1)      # rope size factor 1.57 is the one the generator guide's ropes use; 0.452 mm = 26 AWG heavy build
L1 = ring('L1', 'Output inductor (Variant B also winds an identical L2)', dict(variant_A=1, variant_B=2), 3, d36, 4.5, 36 * .1288, 48, [28, 20], .3, .15, 24, 250,
    dict(type='hand-twisted rope', strand='26 AWG heavy build, 200 C (MW35-C), 0.405 mm bare, 0.452 mm over enamel', strands=36, make_up='3 ropes of 12 strands, twisted together the opposite way', copper_mm2=4.64),
    20, dict(target_uH=256, tolerance_pct=8, accept_uH=[235, 276], condition='LCR meter, 10 kHz, 1 V or less, no DC, 20 C, wound and wrapped', calculated_uH_at=dict(A28=249, A85=182)), (28.3, 60, 85))
LB = ring('L_BAL', 'Rail balancer inductor', dict(variant_A=1, variant_B=1), 1, 1.38, 1.45, 1.309, 164, [90, 74], .3, .15, 24, 250,
    dict(type='single solid wire', strand='16 AWG heavy build, 200 C (MW35-C), 1.291 mm bare, 1.384 mm over enamel', strands=1, make_up='none', copper_mm2=1.309),
    3, dict(target_uH=995, tolerance_pct=8, accept_uH=[915, 1075], condition='LCR meter, 10 kHz, 1 V or less, no DC, 20 C, wound and wrapped', calculated_uH_at=dict(A3=995, A10=953)), (3, 10))
LB['leads']['note'] = 'Cut the finish tail 1.1 m longer: it carries straight on as W_IBAL'
LB['cut_length_m'] = round(LB['cut_length_m'] + 1.1, 1)
WS = dict(ref='W_IBAL', name='Balancer current-sensor winding: 10 turns through a bought sensor', qty=dict(variant_A=1, variant_B=1),
    core=dict(part='LEM HO 50-S-0100, complete sensor, not a bare core', shape='rectangular window', stack=1, window_mm=dict(width=15, height=8), gap_mm=0, source='LEM HO-S series datasheet, aperture 15 x 8 mm'),
    core_wrap_mm=0, wire=dict(type='single solid wire in sleeving', strand='16 AWG heavy build, the finish tail of L_BAL', strands=1, make_up='PTFE sleeving, 600 V or better, at most 2.5 mm outside', copper_mm2=1.309),
    wire_od_mm=2.5, turns=10, layers=[dict(layer=1, turns=5, room_for=6, margin_turns=1), dict(layer=2, turns=5, room_for=6, margin_turns=1)],
    fit='two rows of 5 need 12.5 x 5.0 mm of the 15 x 8 mm window: 2.5 mm spare in width, 3.0 mm in height',
    leads=dict(start='from L_BAL finish, entering on the arrow side', finish='leaving on the opposite side, to HV_MID', tail_mm=250), cut_length_m=1.1,
    inductance=None, test='1.0 A DC through the winding must move the sensor output 160 mV, and AIN_14 96 mV', status='calculated only, not reviewed, not wound')

pp = 400 * .25 / (AL * 3 * 48 ** 2 * 5e4); B = 200 * 10e-6 / 2 / (164 * AE); rb = 2 / math.sqrt(12)
core1 = 850 * (AL * 3 * 48 ** 2 * pp / 2 / (48 * 3 * AE) / .1) ** 2 * 43.4 * 3 / 1e3; coreb = 850 * (B / .1) ** 2 * 43.4 / 1e3
print(f'L1: ripple {pp:.1f} A p-p, core at most {core1:.0f} W. L_BAL: ripple 2.0 A p-p, {B*1e3:.0f} mT, core at most {coreb:.1f} W')
def rise(w, o, h): return (w * 1e3 / ((math.pi * o * h + math.pi / 2 * (o * o - 30 * 30)) / 100)) ** .833
print(f"rough rise in still air: L1 {rise(core1+16.5, 97, 69):.0f} C, L_BAL {rise(coreb+3, 85, 23):.0f} C")
json.dump(dict(module='inverter', status='Calculated only. Not reviewed, not wound.', transformers=0, windings=[L1, LB, WS]), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'windings.json'), 'w', newline='\n'), indent=1)
print('FAILED: ' + '; '.join(bad) if bad else 'all windings fit'); raise SystemExit(bool(bad))
