"""Solar MPPT Variant A: both boards as data, with checks. Source for the schematics.

It lists every part and the net on each pin of the power card and the control card, then checks:
  1. every IC pin is connected or marked NC, and no net has only one part
  2. the controller's pins follow Control_Card/pin_plan.py and the header follows Control_Card/README.md
  3. the two boards meet correctly BY POSITION (the control card's plug is on its underside, so numbers are mirrored)
  4. the cable side and the panel side touch only through the three isolators
  5. an unplugged or unpowered control card leaves everything off, and a missing power card reads as a trip
  6. scaling, trips, supplies and part stress with tolerances
Run (about 1 s, standard library only): python hardware/solar_mppt/Netlists/solar_mppt_netlist.py [--write]
--write saves power_card_netlist.json and control_card_netlist.json for drawing the schematics.
Pin numbers were read from the makers' datasheets, except the common SOT-23 transistors (usual 1-2-3 order: check at layout).
"""
import itertools, json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); CC = os.path.join(HERE, '..', 'Control_Card')
sys.path.insert(0, CC); sys.dont_write_bytecode = True
from pin_plan import PLAN
NC, G, COM = 'NC', 'GND', 'COM'          # GND = LV_BUS-, panel side. COM = 24 V return, cable side.
BOARD = {'power': {}, 'control': {}}; cur = block = ''; count = {}

def part(ref, value, pins):
    assert ref not in BOARD[cur], ref
    BOARD[cur][ref] = dict(value=value, block=block, pins={str(k): v for k, v in pins.items()})
def auto(k): count[cur, k] = count.get((cur, k), 0) + 1; return f'{k}{count[cur, k]}'
def two(ref, value, a, b): part(ref, value, {1: a, 2: b})
def R(v, a, b): two(auto('R'), v, a, b)
def C(v, a, b): two(auto('C'), v, a, b)
def D(v, anode, cathode): part(auto('CR'), v, {'A': anode, 'K': cathode})
def J(ref, v, *nets): part(ref, v, dict(enumerate(nets, 1)))
def fet8(ref, v, g, d, s): part(ref, v, {1: s, 2: s, 3: s, 4: g, 5: d, 6: d, 7: d, 8: d})      # TDSON-8: S 1-3, G 4, D 5-8
def sot(ref, v, a, b, c): part(ref, v, {1: a, 2: b, 3: c})      # N-FET: G, S, D.  NPN: B, E, C

# Header, numbered as on the control card's PLUG
HDR = {1: '12V', 2: G, 3: '3V3', 4: G, 5: 'PWM_A1', 6: G, 7: 'PWM_A2', 8: G, 9: 'PWM_B1', 10: 'PWM_B2', 11: 'PUMP', 12: 'KA_OK', 13: 'DRV_FLT_N', 14: G,
       15: 'IL_P', 16: 'IL_N', 17: 'V_PV', 18: 'V_CIN', 19: 'V_BUS', 20: G, 21: 'NTC_CASE', 22: 'NTC_L', 23: 'CARD_ID', 24: 'AIN_SPARE'}
MATE = lambda n: n + 1 if n % 2 else n - 1      # socket contact n meets plug pin MATE(n)

# ================================================================ power card, Variant A
cur, block = 'power', '1 Panel input and rapid-shutdown switch'
J('J_PVP', 'Panel + lead', 'PV_P'); J('J_PVN', 'Panel - lead', 'PV_N')
D('SMDJ70A', 'PV_N', 'PV_P')
C('220nF 250V X7R', 'PV_P', 'PV_N')
fet8('Q_IN', 'BSC040N10NS5', 'QIN_G', 'PV_P', 'CIN_P')
for _ in range(6): C('4.7uF 100V X7S 1210', 'CIN_P', 'PV_N')
R('2.00m 1% 3W 2512', G, 'PV_N')
R('22', 'PUMP_OUT', 'PUMP_X'); C('4.7nF 250V', 'PUMP_X', 'PUMP_C')
sot('D_PUMP', 'BAV99', 'CIN_P', 'QIN_G', 'PUMP_C')      # 1 = A1, 2 = K2, 3 = K1 + A2: charge goes CIN_P -> gate
R('4.7k', 'QIN_G', 'CIN_P'); D('BZT52C15', 'CIN_P', 'QIN_G')
for _ in (1, 2): R('2k 2W 2512', 'QIN_G', 'QOFF_D')       # 1 k together
sot('Q_OFF', 'BSS123', 'QOFF_G', G, 'QOFF_D'); R('10k', '12V', 'QOFF_G')
sot('Q_INV', 'MMBT3904', 'QINV_B', G, 'QOFF_G'); R('10k', 'KA_OK', 'QINV_B'); R('10k', 'QINV_B', G)
block = '2 Boost stage'
two('L1A', '10uH 31A sat', 'CIN_P', 'L_MID'); two('L1B', '10uH 31A sat', 'L_MID', 'SW')
fet8('Q1', 'BSC093N15NS5', 'Q1_G', 'SW', G)
R('4.7 0805', 'Q1_DRV', 'Q1_G'); D('B5819W', 'Q1_G', 'Q1_OFF'); R('1 0805', 'Q1_OFF', 'Q1_DRV'); R('10k', 'Q1_G', G)
R('5.1 2W 2512', 'SW', 'SNUB'); C('470pF 250V C0G', 'SNUB', G)
part('D1', 'STPS30150CG', {1: 'SW', 2: 'VO', 3: 'SW'})
block = '3 Output'
for _ in range(4): C('220nF 250V X7R', 'VO', G)
for _ in range(2): C('10uF 250V film', 'VO', G)
C('100uF 160V', 'VO', G)
for _ in range(2): D('5.0SMDJ100A', G, 'VO')
R('33k 1206', 'VO', 'BLEED'); R('33k 1206', 'BLEED', G)
two('F1', '15A 500V fuse', 'VO', 'BUS_P'); J('J_BUSP', 'LV_BUS+ (96 V)', 'BUS_P'); J('J_BUSN', 'LV_BUS-', G)
block = '4 Gate driver'
part('U_DRV', 'UCC27524ADR', {1: '12V', 2: 'PWM_A1', 3: G, 4: 'PUMP', 5: 'PUMP_OUT', 6: '12V', 7: 'Q1_DRV', 8: 'KA_OK'})
C('1uF 25V', '12V', G); C('100nF', '12V', G); C('10uF 50V', '12V', G)
R('10k', 'PWM_A1', G); R('10k', 'PUMP', G)
R('6.8k', 'KA_OK', G); R('6.8k', 'KA_OK', G)              # two, because the driver's enable pin turns ON when it floats
block = '5 Sensing and header'
def divider(hot, out, top, cap):
    R(f'{top} 0.1% 1206', hot, out + '_M'); R(f'{top} 0.1% 1206', out + '_M', out); R('10.0k 0.1%', out, G); C(cap, out, G)
divider('PV_P', 'V_PV', '169k', '1nF C0G'); divider('CIN_P', 'V_CIN', '169k', '1nF C0G'); divider('VO', 'V_BUS', '249k', '100pF C0G')
two('RT_CASE', 'NTC 10k', 'NTC_CASE', G); two('RT_L', 'NTC 10k', 'NTC_L', G)
R('2.20k 1%', 'CARD_ID', G); R('1k', '3V3', 'DRV_FLT_N')
SIG = {'IL_P': G, 'IL_N': 'PV_N', 'PWM_A2': NC, 'PWM_B1': NC, 'PWM_B2': NC, 'AIN_SPARE': NC}
part('J_HDR', '2x12 2.54 mm socket', {n: SIG.get(HDR[MATE(n)], HDR[MATE(n)]) for n in range(1, 25)})

# ================================================================ control card
cur, block = 'control', '1 Cable side: 24 V, CAN, keep-alive'
J('J_CABLE', 'M12 5-pin A-coded', COM, '24V_IN', 'KA_IN', 'CANH_X', 'CANL_X')
two('F1', '1A 63V 1206', '24V_IN', '24V_F'); D('5.0SMDJ24A', COM, '24V_F')
C('10uF 50V', '24V_F', COM); C('10uF 50V', '24V_F', COM); C('100nF 50V', '24V_F', COM)
part('U_5V', 'TPS560430XFDBV', {1: 'B5', 2: COM, 3: 'FB5', 4: '24V_F', 5: '24V_F', 6: 'SW5'})
C('100nF', 'B5', 'SW5'); two('L_5V', '18uH 1.1A', 'SW5', '5V_BUS'); C('22uF 25V 1210', '5V_BUS', COM); C('100nF', '5V_BUS', COM)
R('88.7k 1%', '5V_BUS', 'FB5'); R('22.1k 1%', 'FB5', COM)
part('U_ISO', 'F2412S-2WR3', {1: '24V_F', 2: COM, 5: G, 7: '12V'})
part('U_CAN', 'CA-IS3050W', {1: '3V3', 2: G, 3: 'CAN_RX', 4: NC, 5: NC, 6: 'CAN_TX', 7: G, 8: G, 9: COM, 10: COM, 11: NC, 12: 'CANL', 13: 'CANH', 14: NC, 15: COM, 16: '5V_BUS'})
C('100nF', '3V3', G); C('100nF', '5V_BUS', COM); R('10k', '3V3', 'CAN_TX')
part('L_CAN', 'ACT45B-510-2P', {1: 'CANH', 4: 'CANH_X', 2: 'CANL', 3: 'CANL_X'})
sot('D_CAN', 'SM24CANB', 'CANH_X', 'CANL_X', COM)
D('SMBJ28A', COM, 'KA_IN'); R('6.8k 1206', 'KA_IN', 'KA_LED'); D('1N4148W', COM, 'KA_LED')
part('U_KA', 'TLP293(GB)', {1: 'KA_LED', 2: COM, 3: 'KA_OK', 4: 'KA_C'}); R('470', '3V3', 'KA_C')
block = '2 Panel-side supply'
C('2.2uF 25V', '12V', G); C('10uF 50V', '12V', G); C('100nF 50V', '12V', G)
part('U_3V3', 'TPS54202DDC', {1: G, 2: 'SW3', 3: '12V', 4: 'FB3', 5: NC, 6: 'B3'})
C('100nF', 'B3', 'SW3'); two('L_3V3', '10uH 1.5A', 'SW3', '3V3'); C('22uF 10V', '3V3', G); C('22uF 10V', '3V3', G)
R('100k 1%', '3V3', 'FB3'); R('22.1k 1%', 'FB3', G); C('56pF C0G', '3V3', 'FB3')
two('FB1', 'Ferrite 600R', '3V3', '3V3A'); C('1uF', '3V3A', G); C('100nF', '3V3A', G)
block = '3 Controller'
RAIL = {'3V3': '3V3', '3V3A': '3V3A', 'GND': G}; mcu = {}
for n, (port, use, *_) in PLAN.items():
    w = re.split(r'[ ,:]', use)[0]
    mcu[n] = {'PF0': 'XTAL_IN', 'PF1': 'XTAL_OUT', 'PB8': 'BOOT0', 'PA0': 'IL_AMP', 'PA1': 'OA_P', 'PA3': 'OA_N'}.get(port) or (('SER_RX' if port == 'PA10' else NC) if w == 'spare' else RAIL.get(w, w))
part('U1', 'STM32G474CBT6', mcu)
for _ in range(4): C('100nF', '3V3', G)
C('1uF', 'VREF', G); C('100nF', 'VREF', G)
part('Y1', '24 MHz 8 pF 105 C 3225', {1: 'XTAL_IN', 2: G, 3: 'XTAL_OUT', 4: G}); C('10pF C0G', 'XTAL_IN', G); C('10pF C0G', 'XTAL_OUT', G)
C('100nF', 'NRST', G); R('10k', 'BOOT0', G)
D('LED green', 'LED_A', 'LED_N'); R('1.5k', '3V3', 'LED_A')
J('J_SWD', '1x7 test pads (LIVE at panel potential)', '3V3', 'SWDIO', 'SWCLK', 'NRST', 'SWO', 'SER_RX', G)
R('499 0.1%', 'IL_P', 'IL_PF'); R('499 0.1%', 'IL_PF', 'OA_P'); R('499 0.1%', 'IL_N', 'IL_NF'); R('499 0.1%', 'IL_NF', 'OA_N'); C('1nF C0G', 'IL_PF', 'IL_NF')
R('191k 0.1%', 'VREF', 'OA_P'); R('40.2k 0.1%', 'OA_P', G); R('33.2k 0.1%', 'OA_N', 'IL_AMP')
R('47k', '12V', 'V12_MON'); R('10k', 'V12_MON', G); C('10nF', 'V12_MON', G)
for s in ('NTC_CASE', 'NTC_L', 'CARD_ID'): R('10.0k 1%', 'VREF', s); C('100nF', s, G)
R('10k', 'DRV_FLT_N', G); R('100k', 'AIN_SPARE', G); R('22', 'KA_OK', 'QIN_INH_N')
for s in ('PWM_A2', 'PWM_B1', 'PWM_B2'): R('10k', s, G)     # not used by Variant A: keep them defined
part('J_HDR', '2x12 2.54 mm plug, underside', HDR)

# ================================================================ checks
bad = []
def ok(c, msg):
    if not c: bad.append(msg)
PINS = {'UCC27524ADR': range(1, 9), 'STM32G474CBT6': range(1, 49), 'CA-IS3050W': range(1, 17), 'TPS54202DDC': range(1, 7), 'TPS560430XFDBV': range(1, 7), 'TLP293(GB)': range(1, 5),
        'F2412S-2WR3': (1, 2, 5, 7), 'ACT45B-510-2P': range(1, 5), 'BSC040N10NS5': range(1, 9), 'BSC093N15NS5': range(1, 9), 'STPS30150CG': range(1, 4)}
def nets_of(b):
    n = {}
    for r, p in BOARD[b].items():
        for k, v in p['pins'].items():
            if v != NC: n.setdefault(v, []).append((r, k))
    return n
N = {b: nets_of(b) for b in BOARD}
for b in BOARD:
    for r, p in BOARD[b].items():
        if p['value'] in PINS: ok(set(p['pins']) == {str(i) for i in PINS[p['value']]}, f'{b} {r}: pins missing')
        l = [v for v in p['pins'].values()]
        if len(l) == 2: ok(l[0] != l[1], f'{b} {r}: both ends on {l[0]}')
    for n, l in N[b].items(): ok(len({r for r, _ in l}) > 1, f'{b}: net {n} has one part: {l}')
# header against the document and by position
doc = {}
for a, x, c, y in re.findall(r'^\| (\d+) \| `(\w+)` \| (\d+) \| `(\w+)` \|', open(os.path.join(CC, 'README.md'), encoding='utf-8').read(), re.M): doc[int(a)] = x; doc[int(c)] = y
ok(doc == HDR, 'header differs from Control_Card/README.md')
pos_socket = {(2.54 * ((n - 1) % 2), 2.54 * ((n - 1) // 2)): BOARD['power']['J_HDR']['pins'][str(n)] for n in range(1, 25)}
pos_plug = {(2.54 * (n % 2), 2.54 * ((n - 1) // 2)): n for n in range(1, 25)}      # underside: columns swap when seen from the top
for xy, n in pos_plug.items():
    want = SIG.get(HDR[n], HDR[n]); ok(pos_socket[xy] == want, f'plug pin {n} ({HDR[n]}) meets a contact wired to {pos_socket[xy]}')
# off when unplugged
def pulled(b, net, to=G): return any(re.match(r'^[\d.]+k', p['value']) and set(p['pins'].values()) == {net, to} for p in BOARD[b].values())
for s in ('PWM_A1', 'PUMP', 'KA_OK'): ok(pulled('power', s), f'{s}: no pull-down on the power card')
ok(sum(set(p['pins'].values()) == {'KA_OK', G} for p in BOARD['power'].values()) >= 2, 'the enable pin needs two pull-downs'); ok(pulled('control', 'DRV_FLT_N'), 'DRV_FLT_N: a missing power card would not read as a trip')
# isolation, both boards joined through the header
par = {}
def find(x):
    par.setdefault(x, x)
    while par[x] != x: x = par[x]
    return x
ISO = {'F2412S-2WR3': [('1', '2'), ('5', '7')], 'CA-IS3050W': [tuple(map(str, range(1, 9))), tuple(map(str, range(9, 17)))], 'TLP293(GB)': [('1', '2'), ('3', '4')]}
def key(b, n): return G if n in (G, 'IL_P') and b == 'power' else (b, n) if n not in (G, COM) else n
for b in BOARD:
    for p in BOARD[b].values():
        for side in ISO.get(p['value'], [tuple(p['pins'])]):
            l = [key(b, p['pins'][k]) for k in side if p['pins'][k] != NC]
            for a in l[1:]: par[find(a)] = find(l[0])
dom = {}
for b in BOARD:
    for n in N[b]: dom.setdefault(find(key(b, n)), set()).add((b, n))
ok(len(dom) == 2 and find(G) != find(COM), f'{len(dom)} isolated circuits, expected 2')
cable = {n for b, n in dom.get(find(COM), ())}; ok(not cable & {G, '3V3', '12V', 'KA_OK'} and {'24V_IN', 'CANH_X', 'KA_IN'} <= cable, 'cable side mixed with panel side')
ok(all(b == 'control' for b, _ in dom.get(find(COM), ())), 'a cable-side net reaches the power card')

# ---- numbers
rows = []
def rng(f, *tol):
    v = [f(*[1 + s * t for s, t in zip(c, tol)]) for c in itertools.product((-1, 1), repeat=len(tol))]; return min(v), f(*[1] * len(tol)), max(v)
def show(name, r, u, lo=None, hi=None):
    if not isinstance(r, tuple): r = (r, r, r)
    good = (lo is None or min(r) >= lo) and (hi is None or max(r) <= hi); ok(good, f'{name} {r} outside {lo}..{hi}'); rows.append((name, *r, u, lo, hi, good))
def val(b, x, y):      # resistance in kohm between two nets, read from the netlist (parallel parts combined)
    g = 0
    for r, p in BOARD[b].items():
        m = re.match(r'([\d.]+)(m|k)?\b', p['value'])
        if re.match(r'R\d', r) and set(p['pins'].values()) == {x, y}: g += 1 / (float(m[1]) * {'m': 1e-6, 'k': 1, None: 1e-3}[m[2]])
    if not g: bad.append(f'{b}: no resistor between {x} and {y}')
    return 1 / g if g else 1e9
def ratio(hot, out): return val('power', out, G) / (val('power', hot, out + '_M') + val('power', out + '_M', out) + val('power', out, G))
VREF = 2.9; Rsh = val('power', G, 'PV_N') * 1e3; rin = val('control', 'IL_N', 'IL_NF') + val('control', 'IL_NF', 'OA_N'); rfb = val('control', 'OA_N', 'IL_AMP')
bt, bb = val('control', 'VREF', 'OA_P'), val('control', 'OA_P', G); gain = rfb / rin; z = VREF * bb / (bb + bt)
ok(abs(bt * bb / (bt + bb) / rfb - 1) < .01, 'current amplifier: bias network does not balance the feedback resistor')
f3 = val('control', '3V3', 'FB3') / val('control', 'FB3', G); f5 = val('control', '5V_BUS', 'FB5') / val('control', 'FB5', COM)
v33 = tuple(vf * (1 + f3 * a / b) for vf, a, b in ((.581, .99, 1.01), (.596, 1, 1), (.611, 1.01, .99)))
show('3.3 V rail (the 2.9 V reference needs 3.135 V)', v33, 'V', 3.135, 3.6)
show('5 V rail for CAN, with tolerances', rng(lambda r, a, b: r * (1 + f5 * a / b), .015, .01, .01), 'V', 4.5, 5.5)
show('Current amplifier output at zero', (z - .003 * 34, z, z + .003 * 34), 'V', .1)
show('Current scale', Rsh * gain * 1e3, 'mV/A'); show('Current range', (VREF - z) / (Rsh * gain), 'A', 32)
show('Overcurrent trip, after zeroing at start', rng(lambda s, g, o: (26 * Rsh * gain + (o - 1)) / (Rsh * s * gain * g), .01, .004, .009 + .0008 * 34), 'A', 24.2, 27.3)
show('Trip delay: filter, amplifier (7 to 13 MHz), logic', tuple(.499 * c + 34.3 / (2 * math.pi * g) + .08 for c, g in ((.95, 13), (1, 13), (1.05, 7))), 'us', None, 2.0)
kb, kv = ratio('VO', 'V_BUS'), ratio('PV_P', 'V_PV'); ok(ratio('CIN_P', 'V_CIN') == kv, 'the two panel dividers differ')
show('96 V bus range', VREF / kb, 'V', 125); show('Overvoltage trip', rng(lambda r, a, o: (108 * kb * r + (o - 1)) / (kb * a), .004, .002, .009), 'V', 106.3, 109.7)
show('Overvoltage filter delay', 10 * 498 / 508 * .1, 'us', None, 1.2); show('Bus pin at the 181 V surge case', 181 * kb, 'V', None, 3.6)
show('Panel voltage range', VREF / kv, 'V', 80); show('Panel pin while the input clamp holds 113 V', 113 * kv, 'V', None, 3.6)
show('Each 249 k resistor at 181 V', 181 * 249 / 508, 'V', None, 200)
led = tuple((v - vf) / r for v, vf, r in ((21.6, 1.4, 6.87), (24, 1.2, 6.8), (28, 1.0, 6.73))); show('Keep-alive LED current', led, 'mA', 1)
vh = lambda v, n: (v - .3) * (6.8 / n) / (6.8 / n + .47) ; need = vh(v33[0], 2) / 3.4 + (vh(v33[0], 2) - .7) / 10
show('Enable pin, keep-alive present (needs 2.3 V)', vh(v33[0], 2), 'V', 2.3); show('Optocoupler output needed / available with half its gain lost', need / (led[0] * .5), '', None, .8)
off = lambda n: 13.5 * (6.8 / n) / (200 * .7 + 6.8 / n); show('Enable pin, no keep-alive (limit 0.8 V)', off(2), 'V', None, .8); show('The same with one resistor broken', off(1), 'V', None, .8)
show('Enable pin while the controller holds Q_IN off', 3.43 * (.022 + .05) / (.47 + .072), 'V', None, .8); show('Q_INV base then, and with one resistor broken (off below 0.45 V)', max(.456, off(1)) / 2, 'V', None, .45)
show('Q_INV gain needed to hold Q_OFF off', 13.5 / 10 / ((vh(v33[0], 2) - .75) / 10 - .075), '', None, 30)
show('Crystal drive needed (chip gives 1.5)', 4 * 30 * (2 * math.pi * 24e6) ** 2 * (11e-12) ** 2 * 1e3, 'mA/V', None, .75)
show('Pin current then', 3.43 / .54, 'mA', None, 8)
show('Each Q_OFF resistor if Q_IN has failed shorted, 44 V panel', (44 / 2) ** 2 / 1000 * 2, 'W', None, 2.0); show('The same, cold 66 V panel (short time only)', 66 ** 2 / 2000, 'W', None, 4)
show('Q_OFF current, cold panel', 66 / 1.0, 'mA', None, 150); show('Input capacitors empty through Q_OFF, 60 V to 5 V', 28.2 * 1.05 * math.log(12), 'ms', None, 200)
show('Snubber resistor', 470e-12 * 97 ** 2 * 120e3, 'W', None, 1.0); show('Each bleeder resistor at 108 V', 54 ** 2 / 33e3, 'W', None, .125)
show('Card ID voltage, Variant A', VREF * 2.2 / 12.2, 'V', .4, .65); show('Card ID with no power card', VREF, 'V', 2.8)
show('12 V monitor range', VREF * 5.7, 'V', 15); show('NTC reading at 95 C (about 0.97 k)', VREF * .97 / 10.97, 'V', .15); show('Reference load', (VREF * 3 / 10 + VREF / 231), 'mA', None, 4)
i33 = 85; i12 = i33 * 3.3 / 12 / .85 + 33e-9 * 120e3 * 1e3 + 15; show('12 V load (supply gives 167 mA, wants at least 17)', i12, 'mA', 17, 120)
show('Module supply from 24 V', (i12 * 12 / .80 + 50 * 5 / .85) / 1e3 , 'W', None, 1.05)

if __name__ == '__main__':
    for b in BOARD: print(f'{b} card: {len(BOARD[b])} parts, {len(N[b])} nets')
    print(f'{len(dom)} isolated circuits')
    for n, a, b, c, u, lo, hi, g in rows:
        print(f"{'ok ' if g else 'BAD'} {n}: {b:.4g} {u}" + (f' ({a:.4g} to {c:.4g})' if a != c else '') + (f'  limit {"" if lo is None else f">= {lo:.4g} "}{"" if hi is None else f"<= {hi:.4g}"}' if (lo, hi) != (None, None) else ''))
    if '--write' in sys.argv:
        for b in BOARD:
            with open(os.path.join(HERE, f'{b}_card_netlist.json'), 'w', newline='\n') as f: json.dump(dict(parts=BOARD[b], nets={n: [f'{r}.{k}' for r, k in l] for n, l in sorted(N[b].items())}), f, indent=1)
        print('wrote power_card_netlist.json and control_card_netlist.json')
    print('FAILED:\n ' + '\n '.join(bad) if bad else 'all checks pass'); sys.exit(bool(bad))
