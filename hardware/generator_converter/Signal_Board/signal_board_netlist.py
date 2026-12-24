"""Generator converter signal board: the whole circuit as data, with checks.

This file is the source for the schematic. It lists every part and which net each pin joins, then checks:
  1. every pin of every IC is connected or marked NC, and no net has only one pin
  2. control-card signals sit on the header pins given in STM32_Control_Card_Pinout.md
  3. the isolated circuits touch each other only through the isolators
  4. scaling, trip levels, trip delay and power with part tolerances
Run (about 1 s, standard library only):
  python hardware/generator_converter/Signal_Board/signal_board_netlist.py [--write]
--write saves signal_board_netlist.json for drawing the schematic.
"""
import json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PINOUT = os.path.join(HERE, '..', '..', 'STM32_control_card', 'STM32_Control_Card_Pinout.md')
P = {}      # ref -> dict(value, block, pins{pin: net})
NC = 'NC'
G, V3, V5, V24 = 'GND_CTRL', '3V3_HOST', '5V_HOST', '24V_LOGIC'
block = ''

def part(ref, value, pins):
    assert ref not in P, ref
    P[ref] = dict(value=value, block=block, pins={str(k): v for k, v in pins.items()})
def two(ref, value, a, b): part(ref, value, {1: a, 2: b})
_n = {}
def auto(k): _n[k] = _n.get(k, 0) + 1; return f'{k}{_n[k]}'
def R(v, a, b): two(auto('R'), v, a, b)
def C(v, a, b): two(auto('C'), v, a, b)
def D(v, anode, cathode): part(auto('D'), v, {'A': anode, 'K': cathode})
def J(ref, v, *nets): part(ref, v, dict(enumerate(nets, 1)))

# ---------------------------------------------------------------- 1. control card headers
block = '1 Control card headers'
def headers():
    t = open(PINOUT, encoding='utf-8').read(); out = {}
    for sec in re.split(r'\n##+ ', t):
        m = re.match(r'(?:\d\. )?`(J_\w+)` \(', sec)
        if m: out[m[1]] = {int(a): b for a, b in re.findall(r'\*\*(\d+)\*\* \| `?([\w+]+)`?', sec)}
    return out
CARD = headers()
USED = set('''PWM_A1 PWM_A2 PWM_B1 PWM_B2 FLT1_TRIP FLT3_AUX GATE_EN FAULT_LATCH_RST ENG_RPM_CAP ENG_CAP2 ENG_IGN_EN ENG_PWM1
 CONT_CMD1 CONT_CMD2 CONT_CMD3 CONT_FB1 CONT_FB2 CONT_FB3 FAN_PWM FAN_TACH'''.split()) | {f'AIN_{i:02d}' for i in range(1, 12)}
RENAME = {'+24V_IN': V24, 'GND_CTRL': G}
# The card's plugs are on its underside, so a socket's own numbering is their mirror image: socket contact 1 meets
# card pin 2, contact 2 meets card pin 1, and so on. The pin numbers below are the SOCKET's.
MATE = lambda n: n + 1 if n % 2 else n - 1
for ref, pins in CARD.items():
    part(ref, '2x10 2.54 mm socket', {n: RENAME.get(pins[MATE(n)], pins[MATE(n)] if pins[MATE(n)] in USED else NC) for n in sorted(pins)})

# ---------------------------------------------------------------- 2. power
block = '2 Power'
J('J_AUX', '24 V logic in, 2-way 5.08 mm', '24V_RAW', G)
two('F1', '3 A fuse, holder', '24V_RAW', V24)
D('SMBJ28A', G, V24)
C('22uF 50V', V24, G); C('100nF 50V', V24, G)
part('U1', 'Traco TSR 1-2450', {'VIN': V24, 'GND': G, 'VOUT': V5})
C('22uF 10V', V5, G); C('100nF', V5, G)
part('U2', 'TI TLV76133 3.3 V LDO', {'IN': V5, 'GND': G, 'OUT': V3})
C('10uF 10V', V3, G); C('100nF', V3, G)
D('LED green', V3, 'LED_PWR'); R('1k', 'LED_PWR', G)

# ---------------------------------------------------------------- 3. gate drives
block = '3 Gate drives'
def gate(n, pwm, other):
    K, S, d = f'KS{n}', f'Q{n}_', V24
    pos, neg, g = S + 'P15', S + 'N5', S + 'GATE'
    part(f'PS{n}', 'Murata MGJ2D241505SC', {'+VIN': d, '-VIN': G, '+VOUT': pos, '0V': K, '-VOUT': neg})
    C('4.7uF 50V', V24, G)
    R('47', pwm, S + 'IN'); R('10k', S + 'IN', G); C('100pF', S + 'IN', G)
    R('47', other, S + 'INB'); C('100pF', S + 'INB', G); R('10k', S + 'INB', G)
    part(f'U_GD{n}', 'TI UCC21750DW', {1: K, 2: S + 'DESAT', 3: K, 4: S + 'OUTH', 5: pos, 6: S + 'OUTL', 7: g, 8: neg,
         9: G, 10: S + 'IN', 11: S + 'INB', 12: 'FAULT_N', 13: 'DRV_FLT_N', 14: 'GATE_OK', 15: V3, 16: NC})
    C('1uF', V3, G); C('100nF', V3, G)
    for a in (pos, neg): C('10uF 35V', a, K); C('100nF 50V', a, K)
    for _ in (1, 2): R('10 2512', S + 'OUTH', g); R('4.7 2512', S + 'OUTL', g)
    R('10k', g, K); D('SMBJ18CA (bidirectional)', K, g)
    C('47pF C0G', S + 'DESAT', K); D('BAT54', K, S + 'DESAT')
    R('1k', S + 'DESAT', S + 'DS1'); D('MMSZ4684 3.3 V zener, reversed', S + 'DS2', S + 'DS1'); D('STTH112U 1200 V', S + 'DS2', S + 'DRAIN')
    J(f'J_G{n}', 'Gate, 3-way 7.62 mm 500 V (G, KS, D)', g, K, S + 'DRAIN')
gate(1, 'PWM_A1', 'PWM_A2'); gate(2, 'PWM_A2', 'PWM_A1')
gate(3, 'PWM_B1', 'PWM_B2'); gate(4, 'PWM_B2', 'PWM_B1')

# ---------------------------------------------------------------- 4. trip logic
block = '4 Trip logic'
R('10k', V3, 'FAULT_N')
R('4.7k', V3, 'DRV_FLT_N'); R('470', 'DRV_FLT_N', 'DRV_FLT_DLY'); C('1.5nF C0G', 'DRV_FLT_DLY', G)
# One-shot: the driver clears FLT only when it is enabled again, so FLT must not hold the latch set for ever.
C('100nF', 'DRV_FLT_DLY', 'DRV_FLT_PLS'); R('47k', V3, 'DRV_FLT_PLS'); D('BAT54', 'DRV_FLT_PLS', V3); D('BAT54', 'FAULT_N', 'DRV_FLT_PLS')
part('U_LATCH', 'TI SN74LVC1G74DCU', {1: 'LATCH_CLK', 2: G, 3: 'TRIP_OK', 4: G, 5: NC, 6: V3, 7: 'FAULT_N', 8: V3})
C('100nF', V3, G); R('1k', 'FAULT_LATCH_RST', 'LATCH_CLK'); R('10k', 'FAULT_LATCH_RST', G)
R('100', 'TRIP_OK', 'FLT1_TRIP'); R('10k', 'FLT1_TRIP', G)
D('LED red', V3, 'LED_TRIP'); R('1k', 'LED_TRIP', 'TRIP_OK')
part('U_AND', 'TI SN74LVC1G11DBV', {1: 'GATE_EN', 2: G, 3: 'TRIP_OK', 4: 'GATE_OK_R', 5: V3, 6: 'FLT3_AUX'})
C('100nF', V3, G); R('10k', 'GATE_EN', G); R('47', 'GATE_OK_R', 'GATE_OK'); R('10k', 'GATE_OK', G)

# ---------------------------------------------------------------- 5. isolated sensing
block = '5 Isolated sensing'
def amp(ch, hg, inp, diag):
    A = f'{ch}_'
    part(f'U_{ch}', 'TI AMC3311DWE', {1: A + 'DCDC', 2: hg, 3: A + 'DCDC', 4: hg, 5: A + 'HLDO', 6: inp, 7: hg, 8: hg, 9: G,
         10: A + 'OUTN', 11: A + 'OUTP', 12: V5, 13: A + 'LDO', 14: diag, 15: G, 16: A + 'LDO'})
    C('1nF', A + 'DCDC', hg); C('1uF', A + 'DCDC', hg); C('1nF', A + 'HLDO', hg); C('100nF', A + 'HLDO', hg)
    C('100nF', A + 'LDO', G); C('1nF', V5, G); C('1uF', V5, G)
def diffamp(ch, u, half, out, net):
    pins = {'A': (3, 2, 1), 'B': (5, 6, 7)}[half]; A = f'{ch}_'
    P[u]['pins'].update({str(pins[0]): A + 'IP', str(pins[1]): A + 'IM', str(pins[2]): net})
    R('10.0k 0.1%', A + 'OUTP', A + 'IP'); R('15.0k 0.1%', A + 'IP', G); C('100pF C0G', A + 'IP', G)
    R('10.0k 0.1%', A + 'OUTN', A + 'IM'); R('15.0k 0.1%', A + 'IM', net); C('100pF C0G', A + 'IM', net)
    R('100', net, out); C('10nF C0G', out, G)
for u in ('U_OA1', 'U_OA2', 'U_OA3', 'U_OA4'): part(u, 'TI OPA2376AID', {4: G, 8: V3}); C('100nF', V3, G)
def divider(ch, hot, ret, n, r, tol='1%'):
    a = hot
    for i in range(1, n + 1):
        b = f'{ch}_IN' if i == n else f'{ch}_D{i}'
        R(f'{r} {tol} 1206', a, b); a = b
    R('1.00k 0.1%', a, ret); C('10nF C0G', a, ret)
amp('VIN', 'HVN', 'VIN_IN', 'FAULT_N'); divider('VIN', 'HVP', 'HVN', 4, '49.9k'); J('J_VIN', 'Input V sense, 2-way 7.62 mm 500 V', 'HVP', 'HVN')
amp('VMOD', 'LVN', 'VMOD_IN', 'FAULT_N'); divider('VMOD', 'LVP_MOD', 'LVN', 2, '29.4k', '0.1%')
amp('VBUS', 'LVN', 'VBUS_IN', 'FAULT_N'); divider('VBUS', 'LVP_BUS', 'LVN', 2, '29.4k', '0.1%')
J('J_V96', '96 V sense, 3-way: module +, bus +, common -', 'LVP_MOD', 'LVP_BUS', 'LVN')
diffamp('VIN', 'U_OA1', 'A', 'AIN_01', 'VIN_SE'); diffamp('VMOD', 'U_OA1', 'B', 'AIN_02', 'VMOD_SE'); diffamp('VBUS', 'U_OA2', 'A', 'AIN_03', 'VBUS_SE')
for i, (ph, u, h) in enumerate((('A', 'U_OA2', 'B'), ('B', 'U_OA3', 'A'), ('C', 'U_OA3', 'B'))):
    ch, hg = f'T{ph}', f'COIL_{ph}'
    amp(ch, hg, f'{ch}_IN', NC)
    R('560', f'{ch}_HLDO', f'{ch}_REF'); part(auto('D'), 'LM4040A25 2.5 V 0.1%', {'K': f'{ch}_REF', 'A': hg}); C('100nF', f'{ch}_REF', hg)
    R('2.49k 0.1%', f'{ch}_REF', f'{ch}_PT'); R('1k', f'{ch}_PT', f'{ch}_IN'); C('10nF C0G', f'{ch}_IN', hg)
    J(f'J_{ch}', 'PT1000, 2-way', f'{ch}_PT', hg); diffamp(ch, u, h, f'AIN_{9+i:02d}', f'{ch}_SE')

# ---------------------------------------------------------------- 6. currents, temperatures, comparators
block = '6 Currents and comparators'
def hall(ref, v, out):
    s = ref[2:]
    J(ref, f'LEM {v} (+Uc, 0V, Uout, Uref, OCD)', V5, G, s + '_RAW', NC, NC); C('100nF', V5, G)
    R('10.0k 0.1%', s + '_RAW', out); R('15.0k 0.1%', out, G); C('10nF C0G', out, G)
hall('J_IBUS', 'HO 100-S-0100', 'AIN_04'); hall('J_IIN', 'HO 50-S-0100', 'AIN_05')
R('10.0k 0.1%', V3, 'MID_DIV'); R('10.0k 0.1%', 'MID_DIV', G); C('1uF', 'MID_DIV', G)
P['U_OA4']['pins'].update({'3': 'MID_DIV', '2': 'MID_FB', '1': 'MID_OA', '5': G, '6': 'OA_SPARE', '7': 'OA_SPARE'})
R('10', 'MID_OA', 'VMID'); C('10uF 10V', 'VMID', G); R('10k', 'VMID', 'MID_FB'); C('10nF', 'MID_OA', 'MID_FB')
J('J_CT', 'Tank transformer 1:200, 2-way', 'CT_S', 'VMID')
for _ in range(3): R('10.0 1% 1206', 'CT_S', 'VMID')
R('1k', 'CT_S', 'TANK_F'); C('100pF C0G', 'TANK_F', G); part(auto('D'), 'BAT54S', {1: G, 2: V3, 3: 'TANK_F'})
R('100', 'TANK_F', 'AIN_06'); C('100pF C0G', 'AIN_06', G)
def th(net, top, bot): R(top + ' 0.1%', V3, net); R(bot + ' 0.1%', net, G); C('10nF', net, G)
th('TH_TANK_HI', '1.50k', '8.45k'); th('TH_TANK_LO', '8.45k', '1.50k'); th('TH_VIN', '3.83k', '10.0k'); th('TH_VMOD', '2.15k', '10.0k')
# TLV3502 D-8: 1 +INA 2 -INA 3 +INB 4 -INB 5 V- 6 OUTB 7 OUTA 8 V+. A low output means trip.
part('U_CMP1', 'TI TLV3502AID', {1: 'TH_TANK_HI', 2: 'TANK_F', 3: 'TANK_F', 4: 'TH_TANK_LO', 5: G, 6: 'TANK_LO_N', 7: 'TANK_HI_N', 8: V3})
part('U_CMP2', 'TI TLV3502AID', {1: 'TH_VIN', 2: 'VIN_SE', 3: 'TH_VMOD', 4: 'VMOD_SE', 5: G, 6: 'VMOD_OV_N', 7: 'VIN_OV_N', 8: V3})
C('100nF', V3, G); C('100nF', V3, G)
part(auto('D'), 'BAT54A', {1: 'TANK_HI_N', 2: 'TANK_LO_N', 3: 'FAULT_N'}); part(auto('D'), 'BAT54A', {1: 'VIN_OV_N', 2: 'VMOD_OV_N', 3: 'FAULT_N'})
for ref, out in (('J_NTC_HS', 'AIN_07'), ('J_NTC_T1', 'AIN_08')):
    s = ref[2:]; J(ref, 'NTC 10k B3950, 2-way', s, G); R('10.0k 0.1%', V3, s); R('1k', s, out); C('100nF', out, G)

# ---------------------------------------------------------------- 7. safety chain, coils, engine
block = '7 Coils, safety chain, engine'
CO = '24V_COIL'
J('J_COIL_IN', '24 V coil supply (E-Stop switched), 2-way', '24V_COIL_RAW', G); two('F2', '5 A fuse, holder', '24V_COIL_RAW', CO)
D('SMBJ28A', G, CO); C('100uF 50V', CO, G)
J('J_THERM', 'Thermal discs in series, 2-way', CO, 'CHAIN_1'); J('J_IMD', 'Insulation monitor contact (link if absent), 2-way', 'CHAIN_1', 'CHAIN_2')
def opto(ref, a, k, c, e): part(ref, 'Vishay SFH615A-3', {1: a, 2: k, 3: e, 4: c})
R('4.3k 1206', 'CHAIN_2', 'EST_A'); opto('U_EST', 'EST_A', G, V3, 'FLT3_AUX'); R('10k', 'FLT3_AUX', G); C('10nF', 'FLT3_AUX', G)
part('U_BUF', 'TI SN74AHCT125', {1: G, 2: 'CONT_CMD1', 3: 'GD_1', 4: G, 5: 'CONT_CMD2', 6: 'GD_2', 7: G, 8: 'GD_3', 9: 'CONT_CMD3',
     10: G, 11: 'GD_4', 12: 'ENG_IGN_EN', 13: G, 14: V5}); C('100nF', V5, G)
for n, cmd, what in ((1, 'CONT_CMD1', 'Generator blower contactor'), (2, 'CONT_CMD2', 'Q_ISOL coil'), (3, 'CONT_CMD3', 'Fuel valve'), (4, 'ENG_IGN_EN', 'Ignition relay')):
    R('10k', cmd, G); R('100', f'GD_{n}', f'GQ_{n}'); R('10k', f'GQ_{n}', G)
    part(f'Q_C{n}', 'onsemi NTD5C688NL (N-channel, 60 V)', {'G': f'GQ_{n}', 'D': f'COIL{n}_LOW', 'S': G})
    D('SMBJ33A', G, f'COIL{n}_LOW'); J(f'J_COIL{n}', f'{what}, 2-way', CO, f'COIL{n}_LOW')
for n, what in ((1, 'Blower proof'), (2, 'Q_ISOL mirror'), (3, 'Fuel valve feedback')):
    s = f'FB{n}_W'; J(f'J_FB{n}', f'{what} contact, 2-way', s, G); R('4.7k 1206', V24, s); R('4.7k 1206', V24, s); C('1uF 50V', s, G)
    R('100k', s, f'CONT_FB{n}'); R('13k', f'CONT_FB{n}', G); C('10nF', f'CONT_FB{n}', G)
for n, sig in ((1, 'ENG_RPM_CAP'), (2, 'ENG_CAP2')):
    s = f'SPD{n}'; J(f'J_{s}', 'Speed sensor NPN, 3-way: +24 V, signal, 0 V', V24, s + '_SIG', G)
    R('4.7k 1206', V24, s + '_A'); opto(f'U_{s}', s + '_A', s + '_SIG', sig, G); R('4.7k', V3, sig); C('1nF', sig, G); D('1N4148W', s + '_SIG', s + '_A')
J('J_FAN', 'Heatsink fan, 4-way: 0 V, +24 V, tach, PWM', G, V24, 'TACH_IN', 'FAN_PWM_OD')
part('Q_FAN', '2N7002', {'G': 'FAN_PWM', 'D': 'FAN_PWM_OD', 'S': G}); R('10k', 'FAN_PWM', G)
R('10k', V3, 'TACH_IN'); R('1k', 'TACH_IN', 'FAN_TACH'); C('10nF', 'FAN_TACH', G)
J('J_THR', 'Throttle servo (optional), 3-way: 0 V, 5 V, signal', G, V5, 'THR_SIG'); R('100', 'ENG_PWM1', 'THR_SIG'); R('10k', 'ENG_PWM1', G)

# ================================================================ checks
bad = []
def ok(c, msg):
    if not c: bad.append(msg)
NEED = {'TI UCC21750DW': 16, 'TI AMC3311DWE': 16, 'TI SN74LVC1G74DCU': 8, 'TI SN74LVC1G11DBV': 6, 'TI OPA2376AID': 8, 'TI TLV3502AID': 8, 'TI SN74AHCT125': 14, 'Vishay SFH615A-3': 4}
nets = {}
for r, p in P.items():
    if p['value'] in NEED: ok(set(p['pins']) == {str(i) for i in range(1, NEED[p['value']] + 1)}, f'{r}: pins missing')
    for k, n in p['pins'].items():
        if n != NC: nets.setdefault(n, []).append((r, k))
for n, l in nets.items(): ok(len({r for r, _ in l}) > 1 or n == 'OA_SPARE', f'net {n} has one part: {l}')
HOST = json.load(open(os.path.join(os.path.dirname(PINOUT), 'host_interface', 'host_interface.json'), encoding='utf-8'))
for c in HOST['connectors']:
    if c['ref'] not in P: continue
    x0, y0 = c['pin1_mm']      # socket turned 90 degrees: odd contacts in the right column, rows upwards
    at = {(round(x0 + (2.54 if n % 2 else 0), 2), round(y0 + 2.54 * ((n - 1) // 2), 2)): P[c['ref']]['pins'][str(n)] for n in range(1, 21)}
    for q in c['pins']:
        got = at.get((q['x_mm'], q['y_mm'])); want = RENAME.get(q['net'], q['net'])
        ok(got == want or (got == NC and want not in USED | {V24, G}), f"{c['ref']} card pin {q['pin']} ({want}) meets a contact wired to {got}")
for s in USED: ok(s in nets and any(r in CARD for r, _ in nets[s]), f'{s} not on a card header')
# every command from the card is held off without the card
for s in ('PWM_A1', 'PWM_A2', 'PWM_B1', 'PWM_B2', 'GATE_EN', 'FAULT_LATCH_RST', 'CONT_CMD1', 'CONT_CMD2', 'CONT_CMD3', 'ENG_IGN_EN', 'ENG_PWM1', 'FAN_PWM'):
    near = {s} | {n for p in P.values() if p['value'] == '47' and s in p['pins'].values() for n in p['pins'].values()}
    ok(any(p['value'] == '10k' and G in p['pins'].values() and near & set(p['pins'].values()) for p in P.values()), f'{s}: no pull-down')
# isolation: join nets through every part, but split the isolators into their two sides
par = {}
def find(x):
    par.setdefault(x, x)
    while par[x] != x: x = par[x]
    return x
def sides(p):
    v, q = p['value'], p['pins']
    if v.startswith('Murata MGJ2'): return [['+VIN', '-VIN'], ['+VOUT', '0V', '-VOUT']]
    if v in ('TI UCC21750DW', 'TI AMC3311DWE'): return [[str(i) for i in range(1, 9)], [str(i) for i in range(9, 17)]]
    if 'SFH615A' in v: return [['1', '2'], ['3', '4']]
    return [list(q)]
for p in P.values():
    for side in sides(p):
        l = [p['pins'][k] for k in side if p['pins'][k] != NC]
        for a in l[1:]: par[find(a)] = find(l[0])
dom = {}
for n in nets: dom.setdefault(find(n), set()).add(n)
want = [{G}, {'KS1'}, {'KS2'}, {'KS3'}, {'KS4'}, {'HVN'}, {'LVN'}, {'COIL_A'}, {'COIL_B'}, {'COIL_C'}]
ok(len(dom) == len(want), f'{len(dom)} isolated circuits, expected {len(want)}: ' + str([sorted(d)[:3] for d in dom.values()]))
for w in want: ok(sum(w <= d for d in dom.values()) == 1 and all(len(d & {next(iter(x)) for x in want}) == 1 for d in dom.values()), f'domain {w}')

# ---- numbers
def rng(f, *tol):
    import itertools
    v = [f(*[1 + s * t for s, t in zip(c, tol)]) for c in itertools.product((-1, 1), repeat=len(tol))]; return min(v), f(*[1] * len(tol)), max(v)
rows = []
def show(name, r, u, lo=None, hi=None):
    if not isinstance(r, tuple): r = (r, r, r)
    good = (lo is None or r[0] >= lo) and (hi is None or r[2] <= hi); ok(good, f'{name} {r} outside {lo}..{hi}')
    rows.append((name, *r, u, lo, hi, good))
rail = .015; amp_t = .006      # LDO 1.5 %; amplifier, divider and difference amplifier together 0.6 % (plus the top resistors)
kin, k96 = 1.5 / (4 * 49.9 + 1), 1.5 / (2 * 29.4 + 1)
show('Input voltage full scale (3.0 V at ADC)', 3.0 / kin, 'V', 342)
show('96 V full scale (3.0 V at ADC)', 3.0 / k96, 'V', 108)
show('Input overvoltage trip', rng(lambda a, b, c: 3.3 * a * 10 / 13.83 / (kin * b * c), rail, amp_t, .01), 'V', 300, 342)
show('Output overvoltage trip', rng(lambda a, b, c: 3.3 * a * 10 / 12.15 / (k96 * b * c), rail, amp_t, .001), 'V', 104.8, 115)
burd = 10 / 3
show('Tank trip, positive', rng(lambda a, b: 3.3 * a * (8.45 / 9.95 - .5) * 200 / (burd * b), rail, .012), 'A pk', 60, 76)
show('Tank ADC range', 1.65 * 200 / burd, 'A pk', 77)
show('Tank burden power at 33 A RMS', (33 / 200) ** 2 * burd, 'W', None, .375)
vd = lambda t, i, d: t - .5 * i * 1.0 - 3.3 * d - .8      # volts left across the switch at trip
des = (vd(8.5, 1.14, 1.05), vd(9.15, 1, 1), vd(9.8, .86, .95))
show('Shorted-switch trip, hot (37 mOhm)', tuple(v / .037 for v in des), 'A', 80)
show('Shorted-switch trip, cold (17 mOhm)', tuple(v / .017 for v in des), 'A', None, 350)
show('Shorted-switch detection after turn-on', tuple(.2 + 47e-6 * t / i * 1e3 + f for t, i, f in ((8.5, .57, .05), (9.15, .5, .14), (9.8, .43, .23))), 'us', None, 2.0)
show('Fast trip: signal to gate-off command', (.1 * .7 + .005 + .006 + .005 + .028 + .06, .1 * .7 + .008 + .006 + .005 + .04 + .09, .1 * 1.2 + .012 + .006 + .006 + .8 + .13), 'us', None, 1.1)
def one_shot(tc, vd, dt=1e-9):
    """Driver FLT falls at 0 and stays low. Returns when FAULT_N crosses the latch level, its lowest value, and when it lets go."""
    C1, Cc, Cp = 1.5e-9 * tc, 100e-9 * tc, 30e-12; det = (C1 + Cc) * (Cc + Cp) - Cc * Cc
    dly = pls = flt = 3.3; first = gone = None; low = 9
    for k in range(700000):
        src = (.05 - dly) / 470; i1 = max(0, (flt - pls - vd) / 200); ip = (3.3 - pls) / 47e3 + i1
        dly += ((Cc + Cp) * src + Cc * ip) / det * dt; pls += (Cc * src + (C1 + Cc) * ip) / det * dt; flt += ((3.3 - flt) / 10e3 - i1) / 50e-12 * dt
        low = min(low, flt)
        if first is None and flt < .8: first = k * dt * 1e6
        if first is not None and flt > .8 and k * dt * 1e6 > first + 1: gone = k * dt * 1e6; break
    return first or 99, low, gone or 9999
sim = sorted(one_shot(tc, vd) for tc, vd in ((.93, .2), (1, .25), (1.07, .35)))
show('Driver fault: delay before the latch', tuple(x[0] for x in sim), 'us', 355e-9 * 1.5 / .4 * 1e6, 2.5)
show('Driver fault: lowest latch input (limit 0.8 V)', tuple(sorted(x[1] for x in sim)), 'V', None, .7)
show('Driver fault: latch input released after', tuple(sorted(x[2] for x in sim)), 'us', 5, 1000)
qg = 355e-9 * 2.0      # -5 to +15 V, scaled from the 10 V figure
show('Gate supply load at 100 kHz', qg * 20 * 1e5 + .006 * 20, 'W', None, 1.8)
show('Each 10 ohm turn-on resistor at 100 kHz', qg * 20 * 1e5 / 2 * .8 / 2, 'W', None, .5)
pt = lambda t: 1000 * (1 + 3.9083e-3 * t - 5.775e-7 * t * t)
vt = lambda t: 1.5 * 2.5 * pt(t) / (pt(t) + 2490)
show('Coil sensor at 0 C', vt(0), 'V', .5); show('Coil sensor at 180 C', vt(180), 'V', None, 2.5)
show('Coil sensor error at 150 C', (.0015 * 1.5 + vt(150) * .004) / (vt(151) - vt(150)), 'C', None, 5)
show('Coil reference current from the amplifier', tuple((h - 2.5) / 560 * 1e3 for h in (3.0, 3.2, 3.4)), 'mA', 2.5 / 3490 * 1e3 + .06, 4.0)
show('Bus current scale', .6 * 8, 'mV/A'); show('Bus current range', 1.2 / .0048, 'A', 100)
show('Input current scale', .6 * 16, 'mV/A'); show('Input current range', 1.2 / .0096, 'A', 32)
show('Feedback input, contact open', tuple(v * 13 / (113 + 2.35) for v in (21.6, 24, 28)), 'V', 2.31, 3.3)
show('Feedback contact current', 24 / 2.35, 'mA', 5)
show('Each feedback resistor, contact closed at 28 V', 28 ** 2 / 4700, 'W', None, .2)
show('Q_ISOL driver loss during 3.8 A pull-in', 3.8 ** 2 * .040 * 1.8, 'W', None, 1.5)
i5 = 6 * 41 + 25 * 2 + 5 + 60
show('5 V rail load', i5, 'mA', None, 700)
show('24 V logic load incl. card 0.5 A and fan 0.6 A', i5 * 5 / 24 / .9 / 1e3 + 4 * 1.55 / 24 / .75 + .5 + .6 + .05, 'A', None, 2.25)

if __name__ == '__main__':
    print(f'{len(P)} parts, {len(nets)} nets, {len(dom)} isolated circuits')
    for n, a, b, c, u, lo, hi, g in rows:
        print(f"{'ok ' if g else 'BAD'} {n}: {b:.4g} {u}" + (f' ({a:.4g} to {c:.4g})' if a != c else '') + (f'  limit {"" if lo is None else f">= {lo:.4g} "}{"" if hi is None else f"<= {hi:.4g}"}' if (lo, hi) != (None, None) else ''))
    if '--write' in sys.argv:
        json.dump(dict(parts=P, nets={n: [f'{r}.{k}' for r, k in l] for n, l in sorted(nets.items())}), open(os.path.join(HERE, 'signal_board_netlist.json'), 'w', newline='\n'), indent=1); print('wrote signal_board_netlist.json')
    print('FAILED:\n ' + '\n '.join(bad) if bad else 'all checks pass'); sys.exit(bool(bad))
