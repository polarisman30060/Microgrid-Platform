"""Utility-tie charger signal board: the whole circuit as data, with checks.

This file is the source for the schematic. It lists every part and which net each pin joins, then checks:
  1. every pin of every IC is connected or marked NC, and no net has only one pin
  2. control-card signals sit on the header pins given in STM32_Control_Card_Pinout.md
  3. the isolated circuits touch each other only through the isolators
  4. scaling, trip levels, trip delay and power with part tolerances
Run (about 1 s, standard library only):
  python hardware/utility_tie/Signal_Board/signal_board_netlist.py [--write]
--write saves signal_board_netlist.json for drawing the schematic, and the parts list Utility_Tie_Signal_Board_BOM.csv.
The gate drives, trip logic, sensing, coil drivers and contact inputs are the Boost and generator signal boards' circuits.
"""
import csv, json, math, os, re, sys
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
USED = set('''PWM_A1 PWM_B1 PWM_C1 PWM_C2 PWM_D1 PWM_D2 FLT1_TRIP FLT3_AUX GATE_EN FAULT_LATCH_RST ENG_RPM_CAP ENG_CAP2 ENG_PWM1
 CONT_CMD1 CONT_CMD2 CONT_CMD3 CONT_FB1 CONT_FB2 CONT_FB3 FAN_PWM FAN_TACH'''.split()) | {f'AIN_{i:02d}' for i in range(1, 14) if i != 2}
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
    if other: R('47', other, S + 'INB'); C('100pF', S + 'INB', G); R('10k', S + 'INB', G)
    part(f'U_GD{n}', 'TI UCC21750DW', {1: K, 2: S + 'DESAT', 3: K, 4: S + 'OUTH', 5: pos, 6: S + 'OUTL', 7: g, 8: neg,
         9: G, 10: S + 'IN', 11: S + 'INB' if other else G, 12: 'FAULT_N', 13: 'DRV_FLT_N', 14: 'GATE_OK', 15: V3, 16: NC})
    C('1uF', V3, G); C('100nF', V3, G)
    for a in (pos, neg): C('10uF 35V', a, K); C('100nF 50V', a, K)
    for _ in (1, 2): R('10 2512', S + 'OUTH', g); R('4.7 2512', S + 'OUTL', g)
    R('10k', g, K); D('SMBJ18CA (bidirectional)', K, g)
    C('47pF C0G', S + 'DESAT', K); D('BAT54', K, S + 'DESAT')
    R('1k', S + 'DESAT', S + 'DS1'); D('MMSZ4684 3.3 V zener, reversed', S + 'DS2', S + 'DS1'); D('STTH112U 1200 V', S + 'DS2', S + 'DRAIN')
    J(f'J_G{n}', 'Gate, 3-way 7.62 mm 500 V (G, KS, D)', g, K, S + 'DRAIN')
gate(1, 'PWM_A1', None); gate(2, 'PWM_B1', None)          # boost switches; no partner, so no cross-lock
gate(3, 'PWM_C1', 'PWM_C2'); gate(4, 'PWM_C2', 'PWM_C1')  # half bridge 1, upper then lower
gate(5, 'PWM_D1', 'PWM_D2'); gate(6, 'PWM_D2', 'PWM_D1')  # half bridge 2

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
def amp_ac(ch, hg, inp, diag):      # AMC3330: +/-1 V input, gain 2. Same pins as the AMC3311 except 7 = inverting input
    amp(ch, hg, inp, diag); P[f'U_{ch}']['value'] = 'TI AMC3330DWE'
def diffamp(ch, u, half, out, net, ref=G):
    pins = {'A': (3, 2, 1), 'B': (5, 6, 7)}[half]; A = f'{ch}_'
    P[u]['pins'].update({str(pins[0]): A + 'IP', str(pins[1]): A + 'IM', str(pins[2]): net})
    R('10.0k 0.1%', A + 'OUTP', A + 'IP'); R('15.0k 0.1%', A + 'IP', ref); C('100pF C0G', A + 'IP', G)
    R('10.0k 0.1%', A + 'OUTN', A + 'IM'); R('15.0k 0.1%', A + 'IM', net); C('100pF C0G', A + 'IM', net)
    R('100', net, out); C('10nF C0G', out, G)
for u in ('U_OA1', 'U_OA2', 'U_OA3'): part(u, 'TI OPA2376AID', {4: G, 8: V3}); C('100nF', V3, G)
def divider(ch, hot, ret, n, r, tol='1%'):
    a = hot
    for i in range(1, n + 1):
        b = f'{ch}_IN' if i == n else f'{ch}_D{i}'
        R(f'{r} {tol} 1206', a, b); a = b
    R('1.00k 0.1%', a, ret); C('10nF C0G', a, ret)
amp('VMOD', 'LVN', 'VMOD_IN', 'FAULT_N'); divider('VMOD', 'LVP_MOD', 'LVN', 2, '29.4k', '0.1%')
amp('VBUS', 'LVN', 'VBUS_IN', 'FAULT_N'); divider('VBUS', 'LVP_BUS', 'LVN', 2, '29.4k', '0.1%')
J('J_V96', '96 V sense, 3-way: module +, bus +, common -', 'LVP_MOD', 'LVP_BUS', 'LVN')
amp('VLINK', 'LINKN', 'VLINK_IN', 'FAULT_N'); divider('VLINK', 'LINKP', 'LINKN', 6, '41.2k', '0.1%')
J('J_LINK', 'Link V sense, 2-way 7.62 mm 500 V', 'LINKP', 'LINKN')
# Tapped on the breaker side of K_AC, so the line can be checked before the contactor closes.
amp_ac('VAC', 'ACN', 'VAC_IN', 'FAULT_N'); divider('VAC', 'ACL', 'ACN', 4, '110k', '0.1%')
J('J_VAC', 'Line V sense, 2-way 7.62 mm 500 V: L1, L2 or N', 'ACL', 'ACN')
diffamp('VAC', 'U_OA1', 'A', 'AIN_01', 'VAC_SE', 'VMID'); diffamp('VLINK', 'U_OA1', 'B', 'AIN_05', 'VLINK_SE')
diffamp('VMOD', 'U_OA2', 'A', 'AIN_06', 'VMOD_SE'); diffamp('VBUS', 'U_OA2', 'B', 'AIN_11', 'VBUS_SE')

# ---------------------------------------------------------------- 6. currents, temperatures, comparators
block = '6 Currents and comparators'
def hall(ref, v, out, cf='10nF C0G'):
    s = ref[2:]
    J(ref, f'LEM {v} (+Uc, 0V, Uout, Uref, OCD)', V5, G, s + '_RAW', NC, NC); C('100nF', V5, G)
    R('10.0k 0.1%', s + '_RAW', out); R('15.0k 0.1%', out, G); C(cf, out, G)
hall('J_I96', 'HO 150-S-0100', 'AIN_07')
# Boost coil currents feed a 65 kHz loop and the coil trip: 100 pF gives 0.6 us. The usual 10 nF would give 60 us.
hall('J_ICA', 'HO 50-S-0100', 'AIN_03', '100pF C0G'); hall('J_ICB', 'HO 50-S-0100', 'AIN_04', '100pF C0G')
R('10.0k 0.1%', V3, 'MID_DIV'); R('10.0k 0.1%', 'MID_DIV', G); C('1uF', 'MID_DIV', G)
P['U_OA3']['pins'].update({'3': 'MID_DIV', '2': 'MID_FB', '1': 'MID_OA', '5': G, '6': 'OA_SPARE', '7': 'OA_SPARE'})
R('10', 'MID_OA', 'VMID'); C('10uF 10V', 'VMID', G); R('10k', 'VMID', 'MID_FB'); C('10nF', 'MID_OA', 'MID_FB')
for n, ain in ((1, 'AIN_08'), (2, 'AIN_12')):
    s, f = f'CT{n}_S', f'TANK{n}_F'
    J(f'J_CT{n}', f'Half bridge {n} tank transformer 1:200, 2-way', s, 'VMID')
    for _ in range(3): R('10.0 1% 1206', s, 'VMID')
    R('1k', s, f); C('100pF C0G', f, G); part(auto('D'), 'BAT54S', {1: G, 2: V3, 3: f})
    R('100', f, ain); C('100pF C0G', ain, G)
def th(net, top, bot): R(top + ' 0.1%', V3, net); R(bot + ' 0.1%', net, G); C('10nF', net, G)
th('TH_TANK_HI', '1.50k', '8.45k'); th('TH_TANK_LO', '8.45k', '1.50k'); th('TH_COIL', '6.19k', '10.0k'); th('TH_LINK', '2.74k', '10.0k'); th('TH_VMOD', '2.15k', '10.0k')
# TLV3502 D-8: 1 +INA 2 -INA 3 +INB 4 -INB 5 V- 6 OUTB 7 OUTA 8 V+. A low output means trip.
for n in (1, 2):
    part(f'U_CMP{n}', 'TI TLV3502AID', {1: 'TH_TANK_HI', 2: f'TANK{n}_F', 3: f'TANK{n}_F', 4: 'TH_TANK_LO', 5: G, 6: f'TANK{n}_LO_N', 7: f'TANK{n}_HI_N', 8: V3})
part('U_CMP3', 'TI TLV3502AID', {1: 'TH_COIL', 2: 'AIN_03', 3: 'TH_COIL', 4: 'AIN_04', 5: G, 6: 'COILB_OC_N', 7: 'COILA_OC_N', 8: V3})
part('U_CMP4', 'TI TLV3502AID', {1: 'TH_LINK', 2: 'VLINK_SE', 3: 'TH_VMOD', 4: 'VMOD_SE', 5: G, 6: 'VMOD_OV_N', 7: 'VLINK_OV_N', 8: V3})
for _ in range(4): C('100nF', V3, G)
for a, b in (('TANK1_HI_N', 'TANK1_LO_N'), ('TANK2_HI_N', 'TANK2_LO_N'), ('COILA_OC_N', 'COILB_OC_N'), ('VLINK_OV_N', 'VMOD_OV_N')):
    part(auto('D'), 'BAT54A', {1: a, 2: b, 3: 'FAULT_N'})
for ref, out in (('J_NTC_HS1', 'AIN_09'), ('J_NTC_HS2', 'AIN_13'), ('J_NTC_MAG', 'AIN_10')):
    s = ref[2:]; J(ref, 'NTC 10k B3950, 2-way', s, G); R('10.0k 0.1%', V3, s); R('1k', s, out); C('100nF', out, G)

# ---------------------------------------------------------------- 7. safety chain, coils, fans
block = '7 Coils, safety chain, fans'
CO = '24V_COIL'
J('J_COIL_IN', '24 V coil supply (E-Stop switched), 2-way', '24V_COIL_RAW', G); two('F2', '5 A fuse, holder', '24V_COIL_RAW', CO)
D('SMBJ28A', G, CO); C('100uF 50V', CO, G)
J('J_THERM', 'Thermal discs of both boost coils, T1, T2, Lr1, Lr2 in series, 2-way', CO, 'CHAIN_2')
def opto(ref, a, k, c, e): part(ref, 'Vishay SFH615A-3', {1: a, 2: k, 3: e, 4: c})
R('4.3k 1206', 'CHAIN_2', 'EST_A'); opto('U_EST', 'EST_A', G, V3, 'FLT3_AUX'); R('10k', 'FLT3_AUX', G); C('10nF', 'FLT3_AUX', G)
part('U_BUF', 'TI SN74AHCT125', {1: G, 2: 'CONT_CMD1', 3: 'GD_1', 4: G, 5: 'CONT_CMD2', 6: 'GD_2', 7: G, 8: 'GD_3', 9: 'CONT_CMD3',
     10: G, 11: NC, 12: G, 13: G, 14: V5}); C('100nF', V5, G)
for n, cmd, what in ((1, 'CONT_CMD1', 'K_PRE coil (link charging)'), (2, 'CONT_CMD2', 'Q_ISOL coil'), (3, 'CONT_CMD3', 'K_AC coil (line contactor)')):
    R('10k', cmd, G); R('100', f'GD_{n}', f'GQ_{n}'); R('10k', f'GQ_{n}', G)
    part(f'Q_C{n}', 'onsemi NTD5C688NL (N-channel, 60 V)', {'G': f'GQ_{n}', 'D': f'COIL{n}_LOW', 'S': G})
    D('SMBJ33A', G, f'COIL{n}_LOW'); J(f'J_COIL{n}', f'{what}, 2-way', CO, f'COIL{n}_LOW')
for n, what in ((1, 'K_PRE'), (2, 'Q_ISOL mirror'), (3, 'K_AC mirror')):
    s = f'FB{n}_W'; J(f'J_FB{n}', f'{what} contact, 2-way', s, G); R('4.7k 1206', V24, s); R('4.7k 1206', V24, s); C('1uF 50V', s, G)
    R('100k', s, f'CONT_FB{n}'); R('13k', f'CONT_FB{n}', G); C('10nF', f'CONT_FB{n}', G)
# Four fans take up to 2.4 A, so they have their own 24 V feed and fuse.
J('J_FAN_IN', '24 V fan supply, 2-way', '24V_FAN_RAW', G); two('F3', '5 A fuse, holder', '24V_FAN_RAW', '24V_FAN')
D('SMBJ28A', G, '24V_FAN'); C('100uF 50V', '24V_FAN', G)
for n, sig in ((1, 'FAN_TACH'), (2, 'ENG_RPM_CAP'), (3, 'ENG_CAP2'), (4, 'ENG_PWM1')):   # all four are timer-capture pins
    J(f'J_FAN{n}', 'Heatsink fan, 4-way: 0 V, +24 V, tach, PWM', G, '24V_FAN', f'TACH{n}_IN', 'FAN_PWM_OD')
    R('10k', V3, f'TACH{n}_IN'); R('1k', f'TACH{n}_IN', sig); C('10nF', sig, G)
part('Q_FAN', '2N7002', {'G': 'FAN_PWM', 'D': 'FAN_PWM_OD', 'S': G}); R('10k', 'FAN_PWM', G)

# ================================================================ checks
bad = []
def ok(c, msg):
    if not c: bad.append(msg)
NEED = {'TI UCC21750DW': 16, 'TI AMC3311DWE': 16, 'TI AMC3330DWE': 16, 'TI SN74LVC1G74DCU': 8, 'TI SN74LVC1G11DBV': 6, 'TI OPA2376AID': 8, 'TI TLV3502AID': 8, 'TI SN74AHCT125': 14, 'Vishay SFH615A-3': 4}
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
for s in ('PWM_A1', 'PWM_B1', 'PWM_C1', 'PWM_C2', 'PWM_D1', 'PWM_D2', 'GATE_EN', 'FAULT_LATCH_RST', 'CONT_CMD1', 'CONT_CMD2', 'CONT_CMD3', 'FAN_PWM'):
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
    if v in ('TI UCC21750DW', 'TI AMC3311DWE', 'TI AMC3330DWE'): return [[str(i) for i in range(1, 9)], [str(i) for i in range(9, 17)]]
    if 'SFH615A' in v: return [['1', '2'], ['3', '4']]
    return [list(q)]
for p in P.values():
    for side in sides(p):
        l = [p['pins'][k] for k in side if p['pins'][k] != NC]
        for a in l[1:]: par[find(a)] = find(l[0])
dom = {}
for n in nets: dom.setdefault(find(n), set()).add(n)
want = [{G}, {'LVN'}, {'LINKN'}, {'ACN'}] + [{f'KS{i}'} for i in range(1, 7)]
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
k96, klk, kac = 1.5 / (2 * 29.4 + 1), 1.5 / (6 * 41.2 + 1), 1.2 / (4 * 110 + 1)
show('96 V full scale (3.0 V at ADC)', 3.0 / k96, 'V', 108)
show('Link full scale (3.0 V at ADC)', 3.0 / klk, 'V', 450)
show('Line voltage at the amplifier limit of 1 V (264 V is 373 V peak)', 441, 'V pk', 373 * 1.1)
show('Line voltage swing at the ADC at that limit', (1.65 - 1.2, 1.65, 1.65 + 1.2), 'V', .1, 3.2)
show('Line divider, each resistor at 264 V', 264 ** 2 / 441e3 / 4, 'W', None, .125)
show('Link divider, each resistor at 430 V', 430 ** 2 / 248.2e3 / 6, 'W', None, .15)
# floor: 418 V firmware pause and the highest simulated value; ceiling: 450 V capacitors
show('Link overvoltage trip', rng(lambda a, b, c: 3.3 * a * 10 / 12.74 / (klk * b * c), rail, amp_t, .001), 'V', 418, 445)
show('Output overvoltage trip', rng(lambda a, b, c: 3.3 * a * 10 / 12.15 / (k96 * b * c), rail, amp_t, .001), 'V', 104.8, 115)
burd = 10 / 3
# 53 A = worst running peak in Simulations/ut_llc_loop.py; the resonant coil is sized for about 80 A
show('Tank trip', rng(lambda a, b: 3.3 * a * (8.45 / 9.95 - .5) * 200 / (burd * b), rail, .012), 'A pk', 53 * 1.2, 76)
show('Tank ADC range', 1.65 * 200 / burd, 'A pk', 77)
show('Each tank burden resistor at 37 A RMS', (37 / 200) ** 2 * burd / 3, 'W', None, .125)
# 43 A = worst coil peak without a fault in Simulations/ut_pfc_sim.py. Sensor zero error allowed: 25 mV (estimate)
show('Boost coil trip', tuple((3.3 * (1 + x * rail) * 10 / 16.19 - 1.5 - y * .015) / (.0096 * (1 - x * .02)) for x, y in ((-1, 1), (0, 0), (1, -1))), 'A pk', 43 * 1.1, 65)
show('Boost coil current range', 1.2 / .0096, 'A', 70)
show('Boost coil filter time constant', 6e3 * 100e-12 * 1e6, 'us', None, 1)
show('Coil trip delay: sensor 3.5 + filter + worst logic (simulated: 5.5)', 3.5 + .6 + 1.1, 'us', None, 5.5)
show('96 V current scale', .6 * 800 / 150, 'mV/A'); show('96 V current range', 1.2 / .0032, 'A', 150)
vd = lambda t, i, d: t - .5 * i * 1.0 - 3.3 * d - .8      # volts left across the switch at trip
des = (vd(8.5, 1.14, 1.05), vd(9.15, 1, 1), vd(9.8, .86, .95))
show('Shorted-switch trip, hot (37 mOhm, estimate)', tuple(v / .037 for v in des), 'A', 80)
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
show('Gate supply load at 65 kHz', qg * 20 * 65e3 + .006 * 20, 'W', None, 1.8)
show('Gate supply load at 110 kHz (frequency ceiling)', qg * 20 * 1.1e5 + .006 * 20, 'W', None, 1.8)
show('Each 10 ohm turn-on resistor at 110 kHz', qg * 20 * 1.1e5 / 2 * .8 / 2, 'W', None, .5)
show('Feedback input, contact open', tuple(v * 13 / (113 + 2.35) for v in (21.6, 24, 28)), 'V', 2.31, 3.3)
show('Feedback contact current', 24 / 2.35, 'mA', 5)
show('Each feedback resistor, contact closed at 28 V', 28 ** 2 / 4700, 'W', None, .2)
show('Q_ISOL driver loss during 3.8 A pull-in', 3.8 ** 2 * .040 * 1.8, 'W', None, 1.5)
show('Coil supply, contactors held in: EV200 0.1 A, K_AC 0.31 A (listed 7.4 W)', .1 + 7.4 / 24, 'A', None, 3.75)
i5 = 4 * 41 + 25 * 3 + 5 + 60
show('5 V rail load', i5, 'mA', None, 700)
show('24 V logic load at 110 kHz incl. card 0.5 A', i5 * 5 / 24 / .9 / 1e3 + 6 * 1.69 / 24 / .75 + .5 + .05, 'A', None, 2.25)
show('24 V fan load, four at 0.6 A', 2.4, 'A', None, 3.75)

def bom():
    """Parts list, with maker and LCSC numbers carried over from the generator board's list where the value is the same."""
    known = {}
    for r in csv.DictReader(open(os.path.join(HERE, '../../generator_converter/Signal_Board/Generator_Signal_Board_BOM.csv'), encoding='utf-8')):
        for v in r['Value'].split(' / '): known[v] = (r['Manufacturer'], r['Manufacturer part'], r['LCSC part'])
    known.update({'TI AMC3330DWE': ('TI', 'AMC3330DWER', ''), '110k 0.1% 1206': ('YAGEO', 'RT1206BRD07110KL', ''), '41.2k 0.1% 1206': ('YAGEO', 'RT1206BRD0741K2L', ''),
                  '6.19k 0.1%': ('YAGEO', 'RT0805BRD076K19L', ''), '2.74k 0.1%': ('YAGEO', 'RT0805BRD072K74L', '')})
    kinds = [('Gate, 3-way', known['Gate, 3-way 7.62 mm 500 V (G, KS, D)']), ('2-way 7.62', known['Input V sense, 2-way 7.62 mm 500 V']), ('LEM', ('JST', 'B5B-PH-K-S(LF)(SN)', 'C157993')),
             ('NTC', known['NTC 10k B3950, 2-way']), ('96 V sense', ('Phoenix Contact', '1715734', 'C480520')), ('2-way', ('Phoenix Contact', '1715721', 'C480516'))]
    rows = {}
    for r, p in P.items():
        m = known.get(p['value']) or next((k for t, k in kinds if t in p['value']), ('', '', ''))
        rows.setdefault(m if m[1] else p['value'], [[], [], m]); e = rows[m if m[1] else p['value']]; e[1].append(r)
        if p['value'] not in e[0]: e[0].append(p['value'])
    return [(len(e[1]), ' / '.join(e[0]), *e[2], ' '.join(e[1])) for e in rows.values()]

if __name__ == '__main__':
    print(f'{len(P)} parts, {len(nets)} nets, {len(dom)} isolated circuits')
    for n, a, b, c, u, lo, hi, g in rows:
        print(f"{'ok ' if g else 'BAD'} {n}: {b:.4g} {u}" + (f' ({a:.4g} to {c:.4g})' if a != c else '') + (f'  limit {"" if lo is None else f">= {lo:.4g} "}{"" if hi is None else f"<= {hi:.4g}"}' if (lo, hi) != (None, None) else ''))
    if '--write' in sys.argv:
        json.dump(dict(parts=P, nets={n: [f'{r}.{k}' for r, k in l] for n, l in sorted(nets.items())}), open(os.path.join(HERE, 'signal_board_netlist.json'), 'w', newline='\n'), indent=1); 
        w = csv.writer(open(os.path.join(HERE, 'Utility_Tie_Signal_Board_BOM.csv'), 'w', newline='', encoding='utf-8'), lineterminator='\n')
        w.writerow(['Qty', 'Value', 'Manufacturer', 'Manufacturer part', 'LCSC part', 'Designators']); w.writerows(bom()); print('wrote signal_board_netlist.json and the parts list')
    print('FAILED:\n ' + '\n '.join(bad) if bad else 'all checks pass'); sys.exit(bool(bad))
