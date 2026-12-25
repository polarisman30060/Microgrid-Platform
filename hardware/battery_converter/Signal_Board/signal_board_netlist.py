"""Battery converter signal board: the whole circuit as data, with checks.

This file is the source for the schematic. It lists every part and which net each pin joins, then checks:
  1. every pin of every IC is connected or marked NC, and no net has only one pin
  2. control-card signals sit on the header pins given in STM32_Control_Card_Pinout.md
  3. the isolated circuits touch each other only through the isolators
  4. scaling, trip levels, trip delay and power with part tolerances
Run (about 1 s, standard library only):
  python hardware/battery_converter/Signal_Board/signal_board_netlist.py [--write]
--write saves signal_board_netlist.json for drawing the schematic, and Battery_Signal_Board_BOM.csv.
Adapted from the Boost signal board script. New here: pack voltage sensing (section 5) and the BMS link (section 8).
"""
import csv, json, os, re, sys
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
USED = set('''PWM_A1 PWM_A2 PWM_B1 PWM_B2 PWM_C1 PWM_C2 PWM_D1 PWM_D2 FLT1_TRIP FLT3_AUX GATE_EN FAULT_LATCH_RST 
 CONT_CMD2 CONT_CMD3 CONT_FB2 CONT_FB3 FAN_PWM FAN_TACH BMS_TX BMS_RX BMS_DE'''.split()) | {f'AIN_{i:02d}' for i in range(1, 9)}
RENAME = {'+24V_IN': V24, 'GND_CTRL': G}
# The card's plugs are on its underside, so a socket's own numbering is their mirror image: socket contact 1 meets
# card pin 2, contact 2 meets card pin 1, and so on. The pin numbers below are the SOCKET's.
MATE = lambda n: n + 1 if n % 2 else n - 1
for ref, pins in CARD.items():
    part(ref, '2x10 2.54 mm socket', {n: RENAME.get(pins[MATE(n)], pins[MATE(n)] if pins[MATE(n)] in USED else NC) for n in sorted(pins)})

# ---------------------------------------------------------------- 2. power
block = '2 Power'
J('J_AUX', '24 V logic in, 2-way 5.08 mm', '24V_RAW', G)
two('F1', '5 A fuse, holder', '24V_RAW', V24)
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
    R('1k', S + 'DESAT', S + 'DS1'); D('MMSZ4690 5.6 V zener, reversed', S + 'DS2', S + 'DS1'); D('STTH112U 1200 V', S + 'DS2', S + 'DRAIN')
    J(f'J_G{n}', 'Gate, 3-way 5.08 mm (G, KS, D)', g, K, S + 'DRAIN')
for i, t in enumerate('ABCD'):      # Q1/Q2 leg A, Q3/Q4 leg B (pack bridge); Q5/Q6 leg C, Q7/Q8 leg D (96 V bridge)
    gate(2 * i + 1, f'PWM_{t}1', f'PWM_{t}2'); gate(2 * i + 2, f'PWM_{t}2', f'PWM_{t}1')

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
for u in ('U_OA1', 'U_OA2'): part(u, 'TI OPA2376AID', {4: G, 8: V3}); C('100nF', V3, G)
def divider(ch, hot, ret, n, r, tol='1%'):
    a = hot
    for i in range(1, n + 1):
        b = f'{ch}_IN' if i == n else f'{ch}_D{i}'
        R(f'{r} {tol} 1206', a, b); a = b
    R('1.00k 0.1%', a, ret); C('10nF C0G', a, ret)
amp('VMOD', 'LVN', 'VMOD_IN', 'FAULT_N'); divider('VMOD', 'LVP_MOD', 'LVN', 2, '29.4k', '0.1%')
amp('VBUS', 'LVN', 'VBUS_IN', 'FAULT_N'); divider('VBUS', 'LVP_BUS', 'LVN', 2, '29.4k', '0.1%')
J('J_V96', '96 V sense, 3-way: module +, bus +, common -', 'LVP_MOD', 'LVP_BUS', 'LVN')
# The pack is its own circuit: it floats from the 96 V bus. This is the converter side of the battery switch.
amp('VPK', 'PACKN', 'VPK_IN', 'FAULT_N'); divider('VPK', 'PACKP', 'PACKN', 2, '17.8k', '0.1%')
J('J_VPK', 'Pack V sense, 3-way 7.62 mm: pack +, empty, pack -', 'PACKP', NC, 'PACKN')
diffamp('VMOD', 'U_OA1', 'A', 'AIN_05', 'VMOD_SE'); diffamp('VBUS', 'U_OA1', 'B', 'AIN_08', 'VBUS_SE')
diffamp('VPK', 'U_OA2', 'A', 'AIN_04', 'VPK_SE')

# ---------------------------------------------------------------- 6. currents, temperatures, comparators
block = '6 Currents and comparators'
def hall(ref, v, out):
    s = ref[2:]
    J(ref, f'LEM {v} (+Uc, 0V, Uout, Uref, OCD)', V5, G, s + '_RAW', NC, NC); C('100nF', V5, G)
    R('10.0k 0.1%', s + '_RAW', out); R('15.0k 0.1%', out, G); C('10nF C0G', out, G)
hall('J_IPK', 'HO 100-S-0100', 'AIN_02'); hall('J_I96', 'HO 50-S-0100', 'AIN_03')
R('10.0k 0.1%', V3, 'MID_DIV'); R('10.0k 0.1%', 'MID_DIV', G); C('1uF', 'MID_DIV', G)
P['U_OA2']['pins'].update({'5': 'MID_DIV', '6': 'MID_FB', '7': 'MID_OA'})
R('10', 'MID_OA', 'VMID'); C('10uF 10V', 'VMID', G); R('10k', 'VMID', 'MID_FB'); C('10nF', 'MID_OA', 'MID_FB')
J('J_CT', 'Tank transformer 1:200, 2-way', 'CT_S', 'VMID')      # on the pack-side tank lead
for _ in range(6): R('10.0 1% 1206', 'CT_S', 'VMID')
R('1k', 'CT_S', 'TANK_F'); C('100pF C0G', 'TANK_F', G); part(auto('D'), 'BAT54S', {1: G, 2: V3, 3: 'TANK_F'})
R('100', 'TANK_F', 'AIN_01'); C('100pF C0G', 'AIN_01', G)
def th(net, top, bot): R(top + ' 0.1%', V3, net); R(bot + ' 0.1%', net, G); C('10nF', net, G)
th('TH_TANK_HI', '1.00k', '16.2k'); th('TH_TANK_LO', '16.2k', '1.00k'); th('TH_OV', '2.20k', '10.0k')
# TLV3502 D-8: 1 +INA 2 -INA 3 +INB 4 -INB 5 V- 6 OUTB 7 OUTA 8 V+. A low output means trip.
part('U_CMP1', 'TI TLV3502AID', {1: 'TH_TANK_HI', 2: 'TANK_F', 3: 'TANK_F', 4: 'TH_TANK_LO', 5: G, 6: 'TANK_LO_N', 7: 'TANK_HI_N', 8: V3})
# One threshold serves both voltages: 66 V on the pack scale, 108 V on the 96 V scale.
part('U_CMP2', 'TI TLV3502AID', {1: 'TH_OV', 2: 'VPK_SE', 3: 'TH_OV', 4: 'VMOD_SE', 5: G, 6: 'VMOD_OV_N', 7: 'VPK_OV_N', 8: V3})
for _ in range(2): C('100nF', V3, G)
for a, b in (('TANK_HI_N', 'TANK_LO_N'), ('VPK_OV_N', 'VMOD_OV_N')):
    part(auto('D'), 'BAT54A', {1: a, 2: b, 3: 'FAULT_N'})
for ref, out in (('J_NTC_HS', 'AIN_06'), ('J_NTC_MAG', 'AIN_07')):
    s = ref[2:]; J(ref, 'NTC 10k B3950, 2-way', s, G); R('10.0k 0.1%', V3, s); R('1k', s, out); C('100nF', out, G)

# ---------------------------------------------------------------- 7. safety chain, coils, fan
block = '7 Coils, safety chain, fan'
CO = '24V_COIL'
J('J_COIL_IN', '24 V coil supply (E-Stop switched), 2-way', '24V_COIL_RAW', G); two('F2', '5 A fuse, holder', '24V_COIL_RAW', CO)
D('SMBJ28A', G, CO); C('100uF 50V', CO, G)
J('J_THERM', 'Thermal discs of T1, L_EXT in series, 2-way', CO, 'CHAIN_2')
def opto(ref, a, k, c, e): part(ref, 'Vishay SFH615A-3', {1: a, 2: k, 3: e, 4: c})
R('4.3k 1206', 'CHAIN_2', 'EST_A'); opto('U_EST', 'EST_A', G, V3, 'FLT3_AUX'); R('10k', 'FLT3_AUX', G); C('10nF', 'FLT3_AUX', G)
part('U_BUF', 'TI SN74AHCT125', {1: G, 2: G, 3: NC, 4: G, 5: 'CONT_CMD2', 6: 'GD_2', 7: G, 8: 'GD_3', 9: 'CONT_CMD3',
     10: G, 11: NC, 12: G, 13: G, 14: V5}); C('100nF', V5, G)
for n, cmd, what in ((2, 'CONT_CMD2', 'Q_ISOL coil'), (3, 'CONT_CMD3', '96 V bus discharge relay coil, NC contact, startup node only')):
    R('10k', cmd, G); R('100', f'GD_{n}', f'GQ_{n}'); R('10k', f'GQ_{n}', G)
    part(f'Q_C{n}', 'onsemi NTD5C688NL (N-channel, 60 V)', {'G': f'GQ_{n}', 'D': f'COIL{n}_LOW', 'S': G})
    D('SMBJ33A', G, f'COIL{n}_LOW'); J(f'J_COIL{n}', f'{what}, 2-way', CO, f'COIL{n}_LOW')
for n, what in ((2, 'Q_ISOL mirror'), (3, '96 V bus discharge relay mirror')):
    s = f'FB{n}_W'; J(f'J_FB{n}', f'{what} contact, 2-way', s, G); R('4.7k 1206', V24, s); R('4.7k 1206', V24, s); C('1uF 50V', s, G)
    R('100k', s, f'CONT_FB{n}'); R('13k', f'CONT_FB{n}', G); C('10nF', f'CONT_FB{n}', G)
J('J_FAN', 'Heatsink fan, 4-way: 0 V, +24 V, tach, PWM', G, V24, 'TACH_IN', 'FAN_PWM_OD')
R('10k', V3, 'TACH_IN'); R('1k', 'TACH_IN', 'FAN_TACH'); C('10nF', 'FAN_TACH', G)
part('Q_FAN', '2N7002', {'G': 'FAN_PWM', 'D': 'FAN_PWM_OD', 'S': G}); R('10k', 'FAN_PWM', G)

# ---------------------------------------------------------------- 8. BMS link
# BMSN is its own circuit, NOT joined to PACKN: when the BMS opens, its ground and the converter's pack - differ by the
# pack voltage. The BMS model is unknown, so both RS-485 and a plain serial port (3.3 or 5 V) are provided.
block = '8 BMS link'
B, B5, B3 = 'BMSN', '5V_BMS', '3V3_BMS'
part('U_BPS', 'ADI ADuM6020-5BRIZ', {1: NC, 2: G, 3: G, 4: G, 5: V5, 6: G, 7: NC, 8: G, 9: B, 10: NC, 11: B, 12: B5, 13: B, 14: B5, 15: B, 16: NC})
for v, g in ((V5, G), (B5, B)): C('10uF 10V', v, g); C('100nF', v, g)
part('U_BLDO', 'TI TLV76133 3.3 V LDO', {'IN': B5, 'GND': B, 'OUT': B3}); C('10uF 10V', B3, B); C('100nF', B3, B)
# The F version's outputs go low when the card side is dead, so the RS-485 driver is off.
part('U_BISO', 'TI ISO7731FDW', {1: V3, 2: G, 3: 'BMS_TX', 4: 'BMS_DE', 5: 'BMS_RX_R', 6: NC, 7: V3, 8: G, 9: B, 10: B3, 11: NC, 12: 'B_RX', 13: 'B_DE', 14: 'B_TX', 15: B, 16: B3})
C('100nF', V3, G); C('100nF', B3, B)
R('10k', V3, 'BMS_TX'); R('10k', 'BMS_DE', G); R('100', 'BMS_RX_R', 'BMS_RX')      # serial idles high; driver off without the card
part('U_485', 'TI THVD1450D', {1: 'B_RO', 2: 'B_DE', 3: 'B_DE', 4: 'B_TX', 5: B, 6: 'B_A', 7: 'B_B', 8: B3}); C('100nF', B3, B)
R('10k', B3, 'B_RO'); R('10k', 'B_DE', B)
part('D_485', 'SM712', {1: 'B_A', 2: 'B_B', 3: B})
R('120 1206', 'B_A', 'B_TERM'); J('JP_TERM', 'Jumper, 2-way: fit to end the RS-485 line', 'B_TERM', 'B_B')
J('J_RS485', 'BMS RS-485, 4-way: A, B, GND, GND', 'B_A', 'B_B', B, B)
R('1k', 'B_TX', 'B_UTX'); part(auto('D'), 'BAT54S', {1: B, 2: B3, 3: 'B_UTX'})
R('10k', B3, 'B_URX'); R('1k', 'B_URX', 'B_URX_F'); part(auto('D'), 'BAT54S', {1: B, 2: B3, 3: 'B_URX_F'})
J('J_UART', 'BMS serial, 3-way: TX to BMS, RX from BMS, GND', 'B_UTX', 'B_URX', B)
J('JP_RX', 'Jumper, 3-way: 1-2 RS-485, 2-3 serial', 'B_RO', 'B_RX', 'B_URX_F'); R('10k', B3, 'B_RX')

# ================================================================ checks
bad = []
def ok(c, msg):
    if not c: bad.append(msg)
NEED = {'TI UCC21750DW': 16, 'TI AMC3311DWE': 16, 'TI SN74LVC1G74DCU': 8, 'TI SN74LVC1G11DBV': 6, 'TI OPA2376AID': 8, 'TI TLV3502AID': 8, 'TI SN74AHCT125': 14, 'Vishay SFH615A-3': 4,
        'ADI ADuM6020-5BRIZ': 16, 'TI ISO7731FDW': 16, 'TI THVD1450D': 8}
nets = {}
for r, p in P.items():
    if p['value'] in NEED: ok(set(p['pins']) == {str(i) for i in range(1, NEED[p['value']] + 1)}, f'{r}: pins missing')
    for k, n in p['pins'].items():
        if n != NC: nets.setdefault(n, []).append((r, k))
for n, l in nets.items(): ok(len({r for r, _ in l}) > 1, f'net {n} has one part: {l}')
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
for s in ('PWM_A1', 'PWM_A2', 'PWM_B1', 'PWM_B2', 'PWM_C1', 'PWM_C2', 'PWM_D1', 'PWM_D2', 'GATE_EN', 'FAULT_LATCH_RST', 'CONT_CMD2', 'CONT_CMD3', 'FAN_PWM', 'BMS_DE'):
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
    if v in ('TI UCC21750DW', 'TI AMC3311DWE', 'ADI ADuM6020-5BRIZ', 'TI ISO7731FDW'): return [[str(i) for i in range(1, 9)], [str(i) for i in range(9, 17)]]
    if 'SFH615A' in v: return [['1', '2'], ['3', '4']]
    return [list(q)]
for p in P.values():
    for side in sides(p):
        l = [p['pins'][k] for k in side if p['pins'].get(k, NC) != NC]
        for a in l[1:]: par[find(a)] = find(l[0])
dom = {}
for n in nets: dom.setdefault(find(n), set()).add(n)
want = [{G}, {'LVN'}, {'PACKN'}, {'BMSN'}] + [{f'KS{i}'} for i in range(1, 9)]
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
def res(a, b):
    """Resistance in kilohm of the resistors fitted between nets a and b in the circuit above."""
    g = 0
    for r, p in P.items():
        if re.fullmatch(r'R\d+', r) and set(p['pins'].values()) == {a, b}:
            m = re.match(r'([\d.]+)(k?)', p['value']); g += 1 / (float(m[1]) * (1 if m[2] else 1e-3))
    ok(g, f'no resistor between {a} and {b}'); return 1 / g if g else 1e9
def gain(ch, top, ret, net):      # volts at the difference amplifier's output per volt at the terminals
    i, d = f'{ch}_IN', f'{ch}_D1'; k = [res(f'{ch}_{x}', y) / res(f'{ch}_OUT{z}', f'{ch}_{x}') for x, y, z in (('IP', G, 'P'), ('IM', net, 'N'))]
    ok(abs(k[0] - k[1]) < 1e-9, f'{ch}: difference amplifier unbalanced')
    return k[0] * res(i, ret) / (res(top, d) + res(d, i) + res(i, ret))
def level(net): return res(net, G) / (res(net, V3) + res(net, G))      # threshold as a fraction of 3.3 V
def hall_k(s, out, turn): return res(out, G) / (res(out, G) + res(s + '_RAW', out)) * .8 / turn      # LEM HO-S: 0.8 V at rated current
rail = .015; amp_t = .006      # LDO 1.5 %; amplifier, divider and difference amplifier together 0.6 % (plus the top resistors)
kpk, k96, kbus = gain('VPK', 'PACKP', 'PACKN', 'VPK_SE'), gain('VMOD', 'LVP_MOD', 'LVN', 'VMOD_SE'), gain('VBUS', 'LVP_BUS', 'LVN', 'VBUS_SE')
ok(abs(k96 - kbus) < 1e-12, 'module and bus side 96 V scales differ')
show('Pack voltage full scale (3.0 V at ADC)', 3.0 / kpk, 'V', 70)
show('96 V full scale (3.0 V at ADC)', 3.0 / k96, 'V', 112)
ov = lambda k: rng(lambda a, b: 3.3 * a * level('TH_OV') / (k * b), rail, amp_t)
show('Pack overvoltage trip (pack tops out at 58.4 V)', ov(kpk), 'V', 64, 68)
show('96 V overvoltage trip (bus limit 108 V)', ov(k96), 'V', 105, 110.5)
burd = res('CT_S', 'VMID') * 1e3
# 151 A peak = worst legitimate case (3 kW, 58.4 V pack, 84 V bus, inductance 15 % low), from Simulations/dab_verify.py
show('Tank trip', rng(lambda a, b: 3.3 * a * (level('TH_TANK_HI') - level('MID_DIV')) * 200 / (burd * b), rail, .012), 'A pk', 151 * 1.1, 190)
ok(abs(level('TH_TANK_HI') + level('TH_TANK_LO') - 2 * level('MID_DIV')) < 1e-9, 'tank trip differs between directions')
show('Tank ADC range', 1.65 * 200 / burd, 'A pk', 182)
show('Each tank burden resistor at 85 A RMS', (85 / 200) ** 2 * burd / 6, 'W', None, .125)
ipk, i96 = hall_k('IPK', 'AIN_02', 100), hall_k('I96', 'AIN_03', 50)
show('Pack current scale', ipk * 1e3, 'mV/A'); show('Pack current range', 1.2 / ipk, 'A', 85 * 1.5)
show('96 V current scale', i96 * 1e3, 'mV/A'); show('96 V current range', 1.2 / i96, 'A', 36 * 1.5)
vd = lambda t, i, d: t - .5 * i * 1.0 - 5.6 * d - .8      # volts left across the switch at trip
des = (vd(8.5, 1.14, 1.05), vd(9.15, 1, 1), vd(9.8, .86, .95))
show('Shorted-switch trip, hot (6.3 mOhm, estimate)', tuple(v / .0063 for v in des), 'A', 180)
show('Shorted-switch trip, cold (3.5 mOhm)', tuple(v / .0035 for v in des), 'A', None, 1000)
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
show('Driver fault: delay before the latch', tuple(x[0] for x in sim), 'us', 375e-9 * 1.5 / .4 * 1e6, 2.5)
show('Driver fault: lowest latch input (limit 0.8 V)', tuple(sorted(x[1] for x in sim)), 'V', None, .7)
show('Driver fault: latch input released after', tuple(sorted(x[2] for x in sim)), 'us', 5, 1000)
qg = 375e-9 * 2.0      # -5 to +15 V, scaled from the 10 V figure
show('Gate supply load at 75 kHz', qg * 20 * 75e3 + .006 * 20, 'W', None, 1.8)
show('Each 10 ohm turn-on resistor at 75 kHz', qg * 20 * 75e3 / 2 * .8 / 2, 'W', None, .5)
show('Feedback input, contact open', tuple(v * 13 / (113 + 2.35) for v in (21.6, 24, 28)), 'V', 2.31, 3.3)
show('Feedback contact current', 24 / 2.35, 'mA', 5)
show('Each feedback resistor, contact closed at 28 V', 28 ** 2 / 4700, 'W', None, .2)
show('Q_ISOL driver loss during 3.8 A pull-in', 3.8 ** 2 * .040 * 1.8, 'W', None, 1.5)
# BMS link: the RS-485 driver puts at most 3.3 V across two 120 ohm terminations. Supply efficiency 30 % is an estimate.
ib = 3300 / 60 + 6 + 3
show('BMS link supply load, transmitting', ib, 'mA', None, 100)
i5 = 3 * 41 + 25 * 2 + 5 + 60 + ib / .30
show('5 V rail load', i5, 'mA', None, 700)
show('24 V logic load incl. card 0.5 A and fan 0.6 A', i5 * 5 / 24 / .9 / 1e3 + 8 * (qg * 20 * 75e3 + .12) / 24 / .75 + .5 + .6 + .05, 'A', None, 3.75)

# ---- parts list: value -> (maker, part, LCSC part). Numbers come from the Boost board's list; blank = not looked up.
BUY = {
    '2x10 2.54 mm socket': ('XFCN', 'PM254V-12-20-H85', 'C46595987'),
    '5 A fuse, holder': ('Littelfuse', '0154005.DR', 'C206916'),
    'SMBJ28A': ('', 'SMBJ28A', 'C151845'),
    '22uF 50V': ('PANASONIC', 'EEEFK1H220P', 'C128458'),
    '100nF 50V': ('SAMSUNG', 'CL21B104KBCNNNC', 'C1711'),
    '100nF': ('SAMSUNG', 'CL21B104KBCNNNC', 'C1711'),
    'Traco TSR 1-2450': ('', 'TSR 1-2450', 'C9900016002'),
    '22uF 10V': ('SAMSUNG', 'CL31A226KAHNNNE', 'C12891'),
    'TI TLV76133 3.3 V LDO': ('TI', 'TLV76133DCYR', 'C7527500'),
    '10uF 10V': ('', 'CL21A106KAYNNNE', 'C2980800'),
    'LED green': ('KENTO', 'KT-0805G', 'C2297'),
    '1k': ('YAGEO', 'RC0805FR-071KL', 'C95781'),
    'Murata MGJ2D241505SC': ('muRata', 'MGJ2D241505SC', 'C22409301'),
    '4.7uF 50V': ('SAMSUNG', 'CL31B475KBHNNNE', 'C51205'),
    '47': ('YAGEO', 'RC0805FR-0747RL', 'C114541'),
    '10k': ('YAGEO', 'RC0805FR-0710KL', 'C84376'),
    '100pF': ('SAMSUNG', 'CL21C101JBANNNC', 'C1790'),
    '100pF C0G': ('SAMSUNG', 'CL21C101JBANNNC', 'C1790'),
    'TI UCC21750DW': ('TI', 'UCC21750DWR', 'C5216339'),
    '1uF': ('SAMSUNG', 'CL21B105KBFNNNE', 'C28323'),
    '1uF 50V': ('SAMSUNG', 'CL21B105KBFNNNE', 'C28323'),
    '10uF 35V': ('muRata', 'GRM31CR6YA106KA12L', 'C162491'),
    '10 2512': ('YAGEO', 'RC2512FK-0710RL', 'C137032'),
    '4.7 2512': ('YAGEO', 'RC2512FK-074R7L', 'C878096'),
    'SMBJ18CA (bidirectional)': ('元基', 'SMBJ18CA', 'C127557'),
    '47pF C0G': ('SAMSUNG', 'CL21C470JBANNNC', 'C14857'),
    'BAT54': ('Doeshare', 'BAT54', 'C2931736'),
    'MMSZ4690 5.6 V zener, reversed': ('onsemi', 'MMSZ4690T1G', 'C152307'),
    'STTH112U 1200 V': ('ST', 'STTH112U', 'C56792'),
    '4.7k': ('YAGEO', 'RC0805FR-074K7L', 'C60816'),
    '470': ('YAGEO', 'RC0805FR-07470RL', 'C114564'),
    '1.5nF C0G': ('SAMSUNG', 'CL21C152JBFNNNE', 'C159768'),
    '47k': ('YAGEO', 'RC0805FR-0747KL', 'C126351'),
    'TI SN74LVC1G74DCU': ('TI', 'SN74LVC1G74DCUR', 'C70285'),
    '100': ('YAGEO', 'RC0805FR-07100RL', 'C105577'),
    'LED red': ('KENTO', 'KT-0805R', 'C2295'),
    'TI SN74LVC1G11DBV': ('TI', 'SN74LVC1G11DBVR', 'C22046'),
    'TI OPA2376AID': ('TI', 'OPA2376AIDRG4', 'C2060615'),
    'TI AMC3311DWE': ('TI', 'AMC3311DWER', 'C22441843'),
    '1nF': ('SAMSUNG', 'CL21C102JBCNNNC', 'C1791'),
    '29.4k 0.1% 1206': ('YAGEO', 'RT1206BRD0729K4L', 'C870615'),
    '1.00k 0.1%': ('YAGEO', 'RT0805BRD071KL', 'C110774'),
    '10nF C0G': ('SAMSUNG', 'CL21C103JBFNNNE', 'C27071'),
    '10.0k 0.1%': ('YAGEO', 'RT0805BRD0710KL', 'C110775'),
    '15.0k 0.1%': ('YAGEO', 'RT0805BRD0715KL', 'C728642'),
    '10': ('YAGEO', 'RC0805FR-0710RL', 'C96347'),
    '10nF': ('SAMSUNG', 'CL21B103KBANNNC', 'C1710'),
    '10.0 1% 1206': ('YAGEO', 'RC1206FR-0710RL', 'C108080'),
    'BAT54S': ('', 'BAT54S', 'C268450'),
    '16.2k 0.1%': ('YAGEO', 'RT0805BRD0716K2L', ''),
    'TI TLV3502AID': ('TI', 'TLV3502AIDR', 'C131165'),
    'BAT54A': ('onsemi', 'BAT54ALT1G', 'C92068'),
    '100uF 50V': ('ROQANG', 'VT1H101M0810', 'C141428'),
    '4.3k 1206': ('YAGEO', 'RC1206FR-074K3L', 'C137264'),
    'Vishay SFH615A-3': ('VISHAY', 'SFH615A-3X009T', 'C499481'),
    'TI SN74AHCT125': ('TI', 'SN74AHCT125DR', 'C155176'),
    'onsemi NTD5C688NL (N-channel, 60 V)': ('onsemi', 'NTD5C688NLT4G', 'C887710'),
    'SMBJ33A': ('', 'SMBJ33A', 'C184271'),
    '4.7k 1206': ('YAGEO', 'RC1206FR-074K7L', 'C137262'),
    '100k': ('YAGEO', 'RC0805FR-07100KL', 'C96346'),
    '13k': ('YAGEO', 'RC0805FR-0713KL', 'C137592'),
    '2N7002': ('', '2N7002', 'C414014'),
    '17.8k 0.1% 1206': ('YAGEO', 'RT1206BRD0717K8L', ''),
    '2.20k 0.1%': ('YAGEO', 'RT0805BRD072K2L', ''),
    '120 1206': ('YAGEO', 'RC1206FR-07120RL', ''),
    'ADI ADuM6020-5BRIZ': ('ADI', 'ADUM6020-5BRIZ', ''),
    'TI ISO7731FDW': ('TI', 'ISO7731FDWR', ''),
    'TI THVD1450D': ('TI', 'THVD1450DR', ''),
    'SM712': ('Semtech', 'SM712.TCT', ''),
    '24 V logic in*': ('Phoenix Contact', '1715721', 'C480516'),
    '24 V coil supply*': ('Phoenix Contact', '1715721', 'C480516'),
    'Tank transformer*': ('Phoenix Contact', '1715721', 'C480516'),
    'Thermal discs*': ('Phoenix Contact', '1715721', 'C480516'),
    'Q_ISOL*': ('Phoenix Contact', '1715721', 'C480516'),
    '96 V bus discharge*': ('Phoenix Contact', '1715721', 'C480516'),
    'Gate, 3-way*': ('Phoenix Contact', '1715734', 'C480520'),
    '96 V sense*': ('Phoenix Contact', '1715734', 'C480520'),
    'Pack V sense*': ('Phoenix Contact', '1731734', 'C480591'),
    'LEM HO*': ('JST', 'B5B-PH-K-S(LF)(SN)', 'C157993'),
    'NTC 10k*': ('JST', 'B2B-PH-K-S(LF)(SN)', 'C131337'),
    'BMS serial*': ('JST', 'B3B-PH-K-S(LF)(SN)', ''),
    'BMS RS-485*': ('JST', 'B4B-PH-K-S(LF)(SN)', ''),
    'Heatsink fan*': ('MOLEX', '470531000', 'C240840'),
    'Jumper, 2-way*': ('', '2.54 mm header, 1x2, with jumper', ''),
    'Jumper, 3-way*': ('', '2.54 mm header, 1x3, with jumper', ''),
}
def buy(v):
    for k, b in BUY.items():
        if v == k or (k.endswith('*') and v.startswith(k[:-1])): return b
    bad.append(f'{v}: not in the parts list'); return ('', '', '')
bom = {}
for r, p in P.items(): bom.setdefault(buy(p['value']) if any(buy(p['value'])) else p['value'], []).append((r, p['value']))

if __name__ == '__main__':
    print(f'{len(P)} parts, {len(nets)} nets, {len(dom)} isolated circuits')
    for n, a, b, c, u, lo, hi, g in rows:
        print(f"{'ok ' if g else 'BAD'} {n}: {b:.4g} {u}" + (f' ({a:.4g} to {c:.4g})' if a != c else '') + (f'  limit {"" if lo is None else f">= {lo:.4g} "}{"" if hi is None else f"<= {hi:.4g}"}' if (lo, hi) != (None, None) else ''))
    if '--write' in sys.argv:
        json.dump(dict(parts=P, nets={n: [f'{r}.{k}' for r, k in l] for n, l in sorted(nets.items())}), open(os.path.join(HERE, 'signal_board_netlist.json'), 'w', newline='\n'), indent=1); 
        with open(os.path.join(HERE, 'Battery_Signal_Board_BOM.csv'), 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow('Qty,Value,Manufacturer,Manufacturer part,LCSC part,Designators'.split(','))
            for l in bom.values(): w.writerow([len(l), ' / '.join(dict.fromkeys(v for _, v in l)), *buy(l[0][1]), ' '.join(r for r, _ in l)])
        print('wrote signal_board_netlist.json and Battery_Signal_Board_BOM.csv')
    print('FAILED:\n ' + '\n '.join(bad) if bad else 'all checks pass'); sys.exit(bool(bad))
