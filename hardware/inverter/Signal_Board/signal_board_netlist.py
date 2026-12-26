"""Inverter signal board: the whole circuit as data, with checks.

One board for both variants. Parts marked fit = 'B' (leg 2) are left off for the 120 V Variant A.
It lists every part and which net each pin joins, then checks, for both variants:
  1. every pin of every IC is connected or marked NC, and no net has only one pin
  2. control-card signals sit on the header pins given in STM32_Control_Card_Pinout.md
  3. the isolated circuits touch each other only through the isolators
  4. scaling, trip levels, trip delay and power with part tolerances
Run (about 2 s, standard library only):
  python hardware/inverter/Signal_Board/signal_board_netlist.py [--write]
--write saves signal_board_netlist.json for drawing the schematic, and the parts list.
"""
import csv, json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PINOUT = os.path.join(HERE, '..', '..', 'STM32_control_card', 'STM32_Control_Card_Pinout.md')
P = {}      # ref -> dict(value, block, fit, pins{pin: net})
NC = 'NC'
G, V3, V5, V24 = 'GND_CTRL', '3V3_HOST', '5V_HOST', '24V_LOGIC'
VR = '3V3_DIG'      # the card's 3.3 V: feeds only the trip levels and mid-point, so they move with the card's ADC reference
block, fit = '', 'AB'

def part(ref, value, pins):
    assert ref not in P, ref
    P[ref] = dict(value=value, block=block, fit=fit, pins={str(k): v for k, v in pins.items()})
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
USED = set('''PWM_A1 PWM_A2 PWM_B1 PWM_B2 PWM_C1 PWM_C2 FLT1_TRIP FLT3_AUX GATE_EN FAULT_LATCH_RST SYNC_OUT SYNC_IN ENG_PWM1 3V3_DIG
 CONT_CMD1 CONT_CMD2 CONT_CMD3 CONT_FB1 CONT_FB2 CONT_FB3 FAN_PWM FAN_TACH'''.split()) | {f'AIN_{i:02d}' for i in range(1, 17)}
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
    C('33pF C0G', S + 'DESAT', K); D('BAT54', K, S + 'DESAT')
    R('1k', S + 'DESAT', S + 'DS1'); D('MMSZ4682 2.7 V zener, reversed', S + 'DS2', S + 'DS1'); D('STTH112U 1200 V', S + 'DS2', S + 'DRAIN')
    J(f'J_G{n}', 'Gate, 3-way 7.62 mm 500 V (G, KS, D)', g, K, S + 'DRAIN')
gate(1, 'PWM_A1', 'PWM_A2'); gate(2, 'PWM_A2', 'PWM_A1')      # leg 1
fit = 'B'
gate(3, 'PWM_B1', 'PWM_B2'); gate(4, 'PWM_B2', 'PWM_B1')      # leg 2
fit = 'AB'
gate(5, 'PWM_C1', 'PWM_C2'); gate(6, 'PWM_C2', 'PWM_C1')      # rail balancer
for s in ('PWM_B1', 'PWM_B2'): R('10k', s, G)                 # keeps both lines low when leg 2 is not fitted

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

# Any latched trip or an open E-Stop chain drops all three contactor coils in hardware.
part('U_COIL', 'TI SN74LVC1G00DBV', {1: 'TRIP_OK', 2: 'FLT3_AUX', 3: G, 4: 'COIL_OFF', 5: V3})
C('100nF', V3, G); R('100k', V5, 'COIL_OFF')

# ---------------------------------------------------------------- 5. voltages, all measured from HV_MID (= N = PE)
block = '5 Isolated voltages'
H = 'HV_MID'
def amp(ch, diag='FAULT_N'):
    A = f'{ch}_'
    part(f'U_{ch}', 'TI AMC3330DWE', {1: A + 'DCDC', 2: H, 3: A + 'DCDC', 4: H, 5: A + 'HLDO', 6: A + 'IN', 7: H, 8: H, 9: G,
         10: A + 'OUTN', 11: A + 'OUTP', 12: V5, 13: A + 'LDO', 14: diag, 15: G, 16: A + 'LDO'})
    C('1nF', A + 'DCDC', H); C('1uF', A + 'DCDC', H); C('1nF', A + 'HLDO', H); C('100nF', A + 'HLDO', H)
    C('100nF', A + 'LDO', G); C('1nF', V5, G); C('1uF', V5, G)
def divider(ch, hot):
    a = hot
    for i in range(1, 5):
        b = f'{ch}_IN' if i == 4 else f'{ch}_D{i}'
        R('30.9k 0.1% 1206', a, b); a = b
    R('499 0.1%', a, H); C('10nF C0G', a, H)
def diffamp(ch, u, half, out, ref, rin, swap=False):
    pins = {'A': (3, 2, 1), 'B': (5, 6, 7)}[half]; A = f'{ch}_'; net = A + 'SE'
    P[u]['pins'].update({str(pins[0]): A + 'IP', str(pins[1]): A + 'IM', str(pins[2]): net})
    p, n = ('OUTN', 'OUTP') if swap else ('OUTP', 'OUTN')
    R(rin + ' 0.1%', A + p, A + 'IP'); R('15.0k 0.1%', A + 'IP', ref); C('100pF C0G', A + 'IP', ref)
    R(rin + ' 0.1%', A + n, A + 'IM'); R('15.0k 0.1%', A + 'IM', net); C('100pF C0G', A + 'IM', net)
    R('100', net, out); C('10nF C0G', out, G)
def oa(u, supply=V3): part(u, 'TI OPA2376AID', {4: G, 8: supply}); C('100nF', supply, G)
for u in ('U_OA1', 'U_OA2', 'U_OA3', 'U_OA5'): oa(u)
oa('U_OA6', V5)
def volt(ch, hot, u, half, out, kind):
    amp(ch); divider(ch, hot)
    # rails read 0 to 3 V, the negative ones with the amplifier outputs swapped; AC reads either side of VMID
    if kind == 'ac': diffamp(ch, u, half, out, 'VMID', '20.0k')
    else: diffamp(ch, u, half, out, G, '10.0k', swap=kind == '-')
volt('VP', 'HVP_MOD', 'U_OA1', 'A', 'AIN_01', '+'); volt('VN', 'HVN_MOD', 'U_OA1', 'B', 'AIN_02', '-')
volt('VPB', 'HVP_BUS', 'U_OA2', 'A', 'AIN_03', '+'); volt('VNB', 'HVN_BUS', 'U_OA2', 'B', 'AIN_04', '-')
volt('V1', 'L1_INV', 'U_OA3', 'A', 'AIN_05', 'ac'); volt('V1L', 'L1_LINE', 'U_OA3', 'B', 'AIN_06', 'ac')
J('J_DC', 'DC sense, 5-way 7.62 mm 500 V: + module, + bus, HV_MID, - module, - bus', 'HVP_MOD', 'HVP_BUS', H, 'HVN_MOD', 'HVN_BUS')
J('J_AC1', 'L1 sense, 2-way 7.62 mm 500 V: inverter side, line side', 'L1_INV', 'L1_LINE')
fit = 'B'
oa('U_OA4'); volt('V2', 'L2_INV', 'U_OA4', 'A', 'AIN_09', 'ac'); volt('V2L', 'L2_LINE', 'U_OA4', 'B', 'AIN_10', 'ac')
J('J_AC2', 'L2 sense, 2-way 7.62 mm 500 V: inverter side, line side', 'L2_INV', 'L2_LINE')
fit = 'AB'

# ---------------------------------------------------------------- 6. currents, leakage, comparators, temperatures
block = '6 Currents and comparators'
def hall(ref, what, out, fast):
    s = ref[2:]
    J(ref, f'LEM HO 50-S-0100, {what} (+Uc, 0V, Uout, Uref, OCD)', V5, G, s + '_RAW', NC, NC); C('100nF', V5, G)
    f = s + '_F'; R('2.00k 0.1%', s + '_RAW', f); R('3.00k 0.1%', f, G); C('220pF C0G' if fast else '2.2nF C0G', f, G)
    R('1k', f, out); C('1nF', out, G)
hall('J_IL1', 'L1 inductor', 'AIN_07', True); hall('J_IO1', 'L1 output', 'AIN_08', False)
hall('J_IBAL', 'balancer, 10 turns', 'AIN_14', True)
# mid-point for every two-way signal
R('10.0k 0.1%', VR, 'MID_DIV'); R('10.0k 0.1%', 'MID_DIV', G); C('1uF', 'MID_DIV', G)
P['U_OA5']['pins'].update({'3': 'MID_DIV', '2': 'MID_FB', '1': 'MID_OA', '5': G, '6': 'OA_SPARE5', '7': 'OA_SPARE5'})
R('10', 'MID_OA', 'VMID'); C('10uF 10V', 'VMID', G); R('10k', 'VMID', 'MID_FB'); C('10nF', 'MID_OA', 'MID_FB')
# leakage: 4 V/A sensor, gain 2.55 about VMID. Its zero can be 24 mA off, so the 30 mA hardware trip is AC-coupled.
J('J_LEAK', 'LEM CTSR 0.3-P on its own carrier, 4-way: +5 V, 0 V, Uout, Uref', V5, G, 'LK_OUT', 'LK_REF'); C('100nF', V5, G)
R('1M', 'LK_OUT', G); R('1M', V5, 'LK_REF')      # unplugged sensor reads as a trip; a plug linking Uout to Uref reads zero
R('100k 0.1%', 'LK_OUT', 'LK_IP'); R('255k 0.1%', 'LK_IP', 'VMID'); C('100pF C0G', 'LK_IP', 'VMID')
R('100k 0.1%', 'LK_REF', 'LK_IM'); R('255k 0.1%', 'LK_IM', 'LK_AMP'); C('100pF C0G', 'LK_IM', 'LK_AMP')
P['U_OA6']['pins'].update({'3': 'LK_IP', '2': 'LK_IM', '1': 'LK_AMP', '5': G, '6': 'OA_SPARE6', '7': 'OA_SPARE6'})
R('10k', 'LK_AMP', 'LK_F'); C('100nF', 'LK_F', G); part(auto('D'), 'BAT54S', {1: G, 2: V3, 3: 'LK_F'}); R('1k', 'LK_F', 'AIN_13'); C('1nF', 'AIN_13', G)
two(auto('C'), '1uF film 50V', 'LK_F', 'LK_AC'); R('1M', 'LK_AC', 'VMID')
part('Q_LKT', '2N7002', {'G': 'ENG_PWM1', 'D': 'LK_REF', 'S': G}); R('10k', 'ENG_PWM1', G)      # sensor self-test
def th(net, top, bot): R(top + ' 0.1%', VR, net); R(bot + ' 0.1%', net, G); C('10nF', net, G)
th('TH_HV', '2.55k', '10.0k'); th('TH_I_HI', '4.22k', '10.0k'); th('TH_I_LO', '38.3k', '10.0k')
th('TH_AC_HI', '1.80k', '10.0k'); th('TH_AC_LO', '10.0k', '1.80k'); th('TH_LK_HI', '5.90k', '10.0k'); th('TH_LK_LO', '10.0k', '5.90k')
th('TH_LKD_HI', '1.50k', '10.0k'); th('TH_LKD_LO', '10.0k', '1.50k')
# TLV3502 D-8: 1 +INA 2 -INA 3 +INB 4 -INB 5 V- 6 OUTB 7 OUTA 8 V+. A low output means trip. Outputs join only through diodes.
def window(n, sig, hi, lo):
    part(f'U_W{n}', 'TI TLV3502AID', {1: hi, 2: sig, 3: sig, 4: lo, 5: G, 6: f'W{n}_LO_N', 7: f'W{n}_HI_N', 8: V3}); C('100nF', V3, G)
    part(auto('D'), 'BAT54A', {1: f'W{n}_HI_N', 2: f'W{n}_LO_N', 3: 'FAULT_N'})
part('U_W1', 'TI TLV3502AID', {1: 'TH_HV', 2: 'VP_SE', 3: 'TH_HV', 4: 'VN_SE', 5: G, 6: 'VN_OV_N', 7: 'VP_OV_N', 8: V3}); C('100nF', V3, G)
part(auto('D'), 'BAT54A', {1: 'VP_OV_N', 2: 'VN_OV_N', 3: 'FAULT_N'})
window(2, 'IL1_F', 'TH_I_HI', 'TH_I_LO'); window(3, 'IBAL_F', 'TH_I_HI', 'TH_I_LO')
R('10k', 'V1_SE', 'V1_OVF'); C('10nF C0G', 'V1_OVF', G); window(4, 'V1_OVF', 'TH_AC_HI', 'TH_AC_LO')
window(5, 'LK_AC', 'TH_LK_HI', 'TH_LK_LO'); window(6, 'LK_F', 'TH_LKD_HI', 'TH_LKD_LO')
fit = 'B'
hall('J_IL2', 'L2 inductor', 'AIN_11', True); hall('J_IO2', 'L2 output', 'AIN_12', False)
window(7, 'IL2_F', 'TH_I_HI', 'TH_I_LO'); R('10k', 'V2_SE', 'V2_OVF'); C('10nF C0G', 'V2_OVF', G); window(8, 'V2_OVF', 'TH_AC_HI', 'TH_AC_LO')
fit = 'AB'
for ref, out in (('J_NTC_HS', 'AIN_15'), ('J_NTC_L', 'AIN_16')):
    s = ref[2:]; J(ref, 'NTC 10k B3950, 2-way', s, G); R('10.0k 0.1%', VR, s); R('1k', s, out); C('100nF', out, G)

# ---------------------------------------------------------------- 7. sync pair (pulses only, no CAN messages)
block = '7 Sync'
S0, S5 = 'GND_SYNC', '5V_SYNC'
part('U_SPS', 'ADI ADuM6020-5BRIZ', {1: NC, 2: G, 3: G, 4: G, 5: V5, 6: G, 7: NC, 8: G, 9: S0, 10: NC, 11: S0, 12: S5, 13: S0, 14: S5, 15: S0, 16: NC})
C('10uF 10V', V5, G); C('100nF', V5, G); C('10uF 10V', S5, S0); C('100nF', S5, S0)
part('U_SYNC', 'TI ISO1042DWV', {1: V3, 2: 'SYNC_TX', 3: 'SYNC_RX', 4: G, 5: S0, 6: 'SYNC_L', 7: 'SYNC_H', 8: S5})
C('100nF', V3, G); C('100nF', S5, S0)
R('47', 'SYNC_OUT', 'SYNC_TX'); R('10k', V3, 'SYNC_TX'); R('47', 'SYNC_RX', 'SYNC_IN')      # high = line released
part(auto('D'), 'NUP2105LT1G', {1: 'SYNC_H', 2: 'SYNC_L', 3: S0})
J('J_TERM', 'Termination link, 2-way: fit at both ends of the pair only', 'SYNC_H', 'SYNC_T'); R('60.4', 'SYNC_T', 'SYNC_S'); R('60.4', 'SYNC_S', 'SYNC_L'); C('4.7nF 100V', 'SYNC_S', S0)
for n in (1, 2): J(f'J_SYNC{n}', 'Sync pair, 3-way: high, 0 V, low', 'SYNC_H', S0, 'SYNC_L')

# ---------------------------------------------------------------- 8. safety chain, coils, fan
block = '8 Coils, safety chain, fan'
CO = '24V_COIL'
J('J_COIL_IN', '24 V coil supply (E-Stop switched), 2-way', '24V_COIL_RAW', G); two('F2', '5 A fuse, holder', '24V_COIL_RAW', CO)
D('SMBJ28A', G, CO); C('100uF 50V', CO, G)
J('J_THERM', 'Thermal discs in series, 2-way', CO, 'CHAIN_1'); J('J_EXT', 'External trip contact, e.g. shared leakage sensor (link if absent), 2-way', 'CHAIN_1', 'CHAIN_2')
def opto(ref, a, k, c, e): part(ref, 'Vishay SFH615A-3', {1: a, 2: k, 3: e, 4: c})
R('4.3k 1206', 'CHAIN_2', 'EST_A'); opto('U_EST', 'EST_A', G, V3, 'FLT3_AUX'); R('10k', 'FLT3_AUX', G); C('10nF', 'FLT3_AUX', G)
part('U_BUF', 'TI SN74AHCT125', {1: 'COIL_OFF', 2: 'CONT_CMD1', 3: 'GD_1', 4: 'COIL_OFF', 5: 'CONT_CMD2', 6: 'GD_2', 7: G, 8: 'GD_3', 9: 'CONT_CMD3',
     10: 'COIL_OFF', 11: NC, 12: G, 13: V5, 14: V5}); C('100nF', V5, G)
for n, cmd, what in ((1, 'CONT_CMD1', 'K_AC coil'), (2, 'CONT_CMD2', 'K_DC coil'), (3, 'CONT_CMD3', 'K_PRE coil')):
    R('10k', cmd, G); R('100', f'GD_{n}', f'GQ_{n}'); R('10k', f'GQ_{n}', G)
    part(f'Q_C{n}', 'onsemi NTD5C688NL (N-channel, 60 V)', {'G': f'GQ_{n}', 'D': f'COIL{n}_LOW', 'S': G})
    D('SMBJ33A', G, f'COIL{n}_LOW'); J(f'J_COIL{n}', f'{what}, 2-way', CO, f'COIL{n}_LOW')
for n, what in ((1, 'K_AC mirror'), (2, 'K_DC mirror'), (3, 'K_PRE mirror')):
    s = f'FB{n}_W'; J(f'J_FB{n}', f'{what} contact, 2-way', s, G); R('4.7k 1206', V24, s); R('4.7k 1206', V24, s); C('1uF 50V', s, G)
    R('100k', s, f'CONT_FB{n}'); R('13k', f'CONT_FB{n}', G); C('10nF', f'CONT_FB{n}', G)
J('J_FAN', 'Heatsink fan, 4-way: 0 V, +24 V, tach, PWM', G, V24, 'TACH_IN', 'FAN_PWM_OD')
part('Q_FAN', '2N7002', {'G': 'FAN_PWM', 'D': 'FAN_PWM_OD', 'S': G}); R('10k', 'FAN_PWM', G)
R('10k', V3, 'TACH_IN'); R('1k', 'TACH_IN', 'FAN_TACH'); C('10nF', 'FAN_TACH', G)

# ================================================================ checks
bad = []
def ok(c, msg):
    if not c: bad.append(msg)
NEED = {'TI UCC21750DW': 16, 'TI AMC3330DWE': 16, 'TI SN74LVC1G74DCU': 8, 'TI SN74LVC1G11DBV': 6, 'TI OPA2376AID': 8, 'TI TLV3502AID': 8, 'TI SN74AHCT125': 14, 'Vishay SFH615A-3': 4, 'TI SN74LVC1G00DBV': 5, 'TI ISO1042DWV': 8, 'ADI ADuM6020-5BRIZ': 16}
nets = {}
for r, p in P.items():
    if p['value'] in NEED: ok(set(p['pins']) == {str(i) for i in range(1, NEED[p['value']] + 1)}, f'{r}: pins missing')
    for k, n in p['pins'].items():
        if n != NC: nets.setdefault(n, []).append((r, k))
for v in 'AB':      # the same test on the parts actually fitted; card pins of leg 2 may end alone on a bare header
    for n, l in nets.items():
        on = {r for r, _ in l if v in P[r]['fit']}
        ok(len(on) != 1 or n.startswith('OA_SPARE') or (v == 'A' and on <= set(CARD) and n in ('AIN_09', 'AIN_10', 'AIN_11', 'AIN_12')), f'variant {v}: net {n} has one part: {on}')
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
for s in ('PWM_A1', 'PWM_A2', 'PWM_B1', 'PWM_B2', 'PWM_C1', 'PWM_C2', 'GATE_EN', 'FAULT_LATCH_RST', 'CONT_CMD1', 'CONT_CMD2', 'CONT_CMD3', 'ENG_PWM1', 'FAN_PWM'):
    near = {s} | {n for p in P.values() if p['value'] == '47' and s in p['pins'].values() for n in p['pins'].values()}
    ok(any(p['value'] == '10k' and 'A' in p['fit'] and G in p['pins'].values() and near & set(p['pins'].values()) for p in P.values()), f'{s}: no pull-down')
# isolation: join nets through every part, but split the isolators into their two sides
par = {}
def find(x):
    par.setdefault(x, x)
    while par[x] != x: x = par[x]
    return x
def sides(p):
    v, q = p['value'], p['pins']
    if v.startswith('Murata MGJ2'): return [['+VIN', '-VIN'], ['+VOUT', '0V', '-VOUT']]
    if v in ('TI UCC21750DW', 'TI AMC3330DWE'): return [[str(i) for i in range(1, 9)], [str(i) for i in range(9, 17)]]
    if 'ADuM6020' in v: return [[str(i) for i in range(1, 9)], [str(i) for i in range(9, 17)]]
    if 'ISO1042' in v: return [['1', '2', '3', '4'], ['5', '6', '7', '8']]
    if 'SFH615A' in v: return [['1', '2'], ['3', '4']]
    return [list(q)]
for p in P.values():
    for side in sides(p):
        l = [p['pins'][k] for k in side if p['pins'][k] != NC]
        for a in l[1:]: par[find(a)] = find(l[0])
dom = {}
for n in nets: dom.setdefault(find(n), set()).add(n)
want = [{G}, {H}, {S0}] + [{f'KS{i}'} for i in range(1, 7)]
ok(len(dom) == len(want), f'{len(dom)} isolated circuits, expected {len(want)}: ' + str([sorted(d)[:3] for d in dom.values()]))
for w in want: ok(sum(w <= d for d in dom.values()) == 1 and all(len(d & {next(iter(x)) for x in want}) == 1 for d in dom.values()), f'domain {w}')

# push-pull comparator outputs must never share a net
for n, l in nets.items(): ok(sum(P[r]['value'] == 'TI TLV3502AID' and k in '67' for r, k in l) < 2, f'{n}: comparator outputs tied together')
# a latched trip must reach every contactor driver
ok(all(P['U_BUF']['pins'][k] == 'COIL_OFF' for k in ('1', '4', '10')), 'contactor drivers not held off by the latch')

# ---- numbers
def rng(f, *tol):
    import itertools
    v = [f(*[1 + s * t for s, t in zip(c, tol)]) for c in itertools.product((-1, 1), repeat=len(tol))]; return min(v), f(*[1] * len(tol)), max(v)
rows = []
def show(name, r, u, lo=None, hi=None):
    if not isinstance(r, tuple): r = (r, r, r)
    good = (lo is None or r[0] >= lo) and (hi is None or r[2] <= hi); ok(good, f'{name} {r} outside {lo}..{hi}')
    rows.append((name, *r, u, lo, hi, good))
rail = .015; amp_t = .008      # 3.3 V 1.5 %; amplifier, divider and difference amplifier together 0.8 %
# Resistor values below are read from the circuit above, so a wrong part there fails a limit here.
def res(a, b):
    v = [p['value'] for r, p in P.items() if re.fullmatch(r'R\d+', r) and set(p['pins'].values()) == {a, b}]
    ok(len(v) == 1, f'{len(v)} resistors between {a} and {b}, expected 1'); m = re.match(r'([\d.]+)([kM]?)', v[0]); return float(m[1]) * {'': 1, 'k': 1e3, 'M': 1e6}[m[2]]
def div(net): t, b = res(VR, net), res(net, G); return b / (t + b)
def same(name, l): ok(max(l) - min(l) < 1e-9 * max(l), f'{name} differ between channels: {l}'); return l[0]
def vscale(ch, hot, ref):
    c = [hot] + [f'{ch}_D{i}' for i in (1, 2, 3)] + [f'{ch}_IN']; bot = res(c[-1], H)
    top = sum(res(a, b) for a, b in zip(c, c[1:])); legs = []
    for o in 'PN':
        q = [x for x in (f'{ch}_IP', f'{ch}_IM') if any(set(p['pins'].values()) == {f'{ch}_OUT{o}', x} for p in P.values())]
        ok(len(q) == 1, f'{ch}: amplifier output {o} not on one input'); legs.append(res(q[0], ref if q[0].endswith('IP') else f'{ch}_SE') / res(f'{ch}_OUT{o}', q[0]))
    return 2 * same(ch + ' gain', legs) * bot / (bot + top)
khv = same('rail scales', [vscale(c, h, G) for c, h in (('VP', 'HVP_MOD'), ('VN', 'HVN_MOD'), ('VPB', 'HVP_BUS'), ('VNB', 'HVN_BUS'))])
kac = same('AC scales', [vscale(c, h, 'VMID') for c, h in (('V1', 'L1_INV'), ('V1L', 'L1_LINE'), ('V2', 'L2_INV'), ('V2L', 'L2_LINE'))])
khall = same('current scales', [res(f'{x}_F', G) / (res(f'{x}_F', G) + res(f'{x}_RAW', f'{x}_F')) for x in ('IL1', 'IL2', 'IO1', 'IO2', 'IBAL')]); ki = khall * .016
klk = 4 * same('leakage gain', [res('LK_IP', 'VMID') / res('LK_OUT', 'LK_IP'), res('LK_IM', 'LK_AMP') / res('LK_REF', 'LK_IM')])
for a in ('TH_AC', 'TH_LK', 'TH_LKD'): ok(abs(div(a + '_HI') + div(a + '_LO') - 1) < 1e-6, f'{a}: levels not symmetrical')
show('Rail full scale (3.0 V at ADC)', 3.0 / khv, 'V', 230)
show('Rail overvoltage trip (bus normal limit 207.5 V per rail)', rng(lambda a, b: 3.3 * a * div('TH_HV') / (khv * b), rail, amp_t), 'V', 211, 224)
show('AC voltage full scale', 1.65 / kac, 'V pk', 215)
show('AC overvoltage trip (normal peak 170 V, 178 V at +5 %)', rng(lambda a, b: 3.3 * a * (div('TH_AC_HI') - .5) / (kac * b), rail, amp_t), 'V pk', 183, 197)
ih = lambda a, o, g: (3.3 * a * div('TH_I_HI') / khall - 2.5 - o * .02) / (.016 * g)
il = lambda a, o, g: (2.5 + o * .02 - 3.3 * a * div('TH_I_LO') / khall) / (.016 * g)
def rng2(f): v = [f(1 + s * rail, q, 1 + r * .015) for s in (-1, 1) for q in (-1, 1) for r in (-1, 1)]; return min(v), f(1, 0, 1), max(v)
# 69 A = worst normal peak, from Simulations/inverter_sim.py
show('Inductor trip, positive (worst normal peak 69 A)', rng2(ih), 'A pk', 69 * 1.08, 95)
show('Inductor trip, negative', rng2(il), 'A pk', 69 * 1.08, 95)
show('Inductor trip delay incl. 3.5 us sensor', (2.5 + .26 + .17, 3.5 + .26 + .22, 3.5 + .35 + 1.07), 'us', None, 5.0)
show('Inductor current scale', ki * 1e3, 'mV/A'); show('Balancer current scale (10 turns)', ki * 10e3, 'mV/A'); show('Balancer trip', tuple(x / 10 for x in rng2(ih)), 'A pk', 5, 10)
lk = lambda n: rng(lambda a, b: 3.3 * a * (div(n) - .5) / (klk * b) * 1e3, rail, .035)
f60 = 1 / math.sqrt(1 + (377 * 1e-3) ** 2)      # 10k and 100 nF
show('Leakage trip at 60 Hz', tuple(x / math.sqrt(2) / f60 for x in lk('TH_LK_HI')), 'mA rms', 27, 35)
show('Leakage trip, DC, before the sensor offset of up to 24 mA', lk('TH_LKD_HI'), 'mA', 100, 140)
show('Leakage scale at ADC', klk, 'mV/mA'); show('Leakage sensor self-test, sensor minimum unknown', 1.2 / 4 * 1e3, 'mA', 145)
show('Leakage amplifier input level (OPA2376 on 5 V allows 3.7 V)', (2.5 * klk / 4 + 1.65) / (klk / 4 + 1), 'V', None, 3.6)
vd = lambda t, i, d: t - .5 * i * 1.0 - 2.7 * d - .8      # volts left across the switch at trip
des = (vd(8.5, 1.14, 1.05), vd(9.15, 1, 1), vd(9.8, .86, .95))
show('Shorted-switch trip, hot (31.6 mOhm)', tuple(v / .0316 for v in des), 'A', 110)
show('Shorted-switch trip, hottest and worst part (47 mOhm, estimate)', des[0] / .047, 'A', 75)
show('Shorted-switch trip, cold (25 mOhm; switch pulse rating 323 A)', tuple(v / .025 for v in des), 'A', None, 323)
show('Shorted-switch detection after turn-on', tuple(.2 + 33e-6 * t / i * 1e3 + f for t, i, f in ((8.5, .57, .05), (9.15, .5, .14), (9.8, .43, .23))), 'us', None, 1.5)
show('Fast trip: signal to gate-off command', (.174 - .07, .219 - .07, 1.074 - .12), 'us', None, 1.1)
qg = 164e-9 * 20 / 23      # datasheet 164 nC over -5 to +18 V, scaled to -5 to +15 V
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
show('Driver fault: delay before the latch', tuple(x[0] for x in sim), 'us', qg * 1.5 / .4 * 1e6, 2.5)
show('Driver fault: lowest latch input (limit 0.8 V)', tuple(sorted(x[1] for x in sim)), 'V', None, .7)
show('Driver fault: latch input released after', tuple(sorted(x[2] for x in sim)), 'us', 5, 1000)
show('Gate supply load at 50 kHz', qg * 20 * 5e4 + .006 * 20, 'W', None, 1.8)
show('Each 10 ohm turn-on resistor at 50 kHz', qg * 20 * 5e4 / 2 * .8 / 2, 'W', None, .5)
show('Feedback input, contact open', tuple(v * 13 / (113 + 2.35) for v in (21.6, 24, 28)), 'V', 2.31, 3.3)
show('Each feedback resistor, contact closed at 28 V', 28 ** 2 / 4700, 'W', None, .2)
show('Contactor driver loss during 3.8 A pull-in', 3.8 ** 2 * .040 * 1.8, 'W', None, 1.5)
show('Load on the card 3.3 V reference', 3.3 * (1 / 20 + 1 / 12.55 + 1 / 14.22 + 1 / 48.3 + 2 / 11.8 + 2 / 15.9 + 2 / 11.5 + 2 / 20), 'mA', None, 20)
i5 = {'A': 6 * 41 + 3 * 25 + 22 + 20 + 65 + 4 * 6, 'B': 8 * 41 + 5 * 25 + 22 + 20 + 65 + 6 * 6}      # amplifiers, HO, CTSR, sync, logic, drivers
for v in 'AB':
    show(f'Variant {v}: 5 V rail load (1 A supply)', i5[v], 'mA', None, 800)
    show(f'Variant {v}: 24 V load incl. card 0.5 A and fan 0.6 A', i5[v] * 5 / 24 / .9 / 1e3 + (4 if v == 'A' else 6) * (qg * 20 * 5e4 + .12) / 24 / .75 + .5 + .6 + .05, 'A', None, 2.25)

# Parts chosen while drawing the board in EasyEDA (Engineer_Review.md, section 5): value -> maker, part, LCSC. Not price-checked.
CHOSEN = {
 '33pF C0G': ('SAMSUNG', 'CL21C330JBANNNC', 'C1814'), '220pF C0G': ('SAMSUNG', 'CL21C221JBANNNC', 'C61747'), '2.2nF C0G': ('SAMSUNG', 'CL21C222JBFNNNE', 'C28260'),
 'MMSZ4682 2.7 V zener, reversed': ('onsemi', 'MMSZ4682T1G', 'C236213'), 'TI SN74LVC1G00DBV': ('TI', 'SN74LVC1G00DBVR', 'C7826'),
 'TI AMC3330DWE': ('TI', 'AMC3330DWER', 'C2999368'), '30.9k 0.1% 1206': ('YAGEO', 'RT1206BRD0730K9L', 'none found'),
 '499 0.1%': ('YAGEO', 'RT0805BRD07499RL', 'C865521'), '1.80k 0.1%': ('YAGEO', 'RT0805BRD071K8L', 'C706227'), '2.00k 0.1%': ('YAGEO', 'RT0805BRD072KL', 'C865384'),
 '2.55k 0.1%': ('YAGEO', 'RT0805BRD072K55L', 'C728648'), '3.00k 0.1%': ('YAGEO', 'RT0805BRD073KL', 'C728652'), '4.22k 0.1%': ('YAGEO', 'RT0805BRD074K22L', 'C865526'),
 '5.90k 0.1%': ('YAGEO', 'RT0805BRD075K9L', 'C865580'), '20.0k 0.1%': ('YAGEO', 'RT0805BRD0720KL', 'C469660'), '38.3k 0.1%': ('YAGEO', 'RT0805BRD0738K3L', 'C326641'),
 '100k 0.1%': ('YAGEO', 'RT0805BRD07100KL', 'C122537'), '255k 0.1%': ('YAGEO', 'RT0805BRD07255KL', 'C865330'), '60.4': ('YAGEO', 'RC0805FR-0760R4L', 'C273897'), '1M': ('YAGEO', 'RC0805FR-071ML', 'C107700'),
 '4.7nF 100V': ('', 'CC0805CG100V472JN', 'C54916695'), '1uF film 50V': ('', '50MU105MC14532', 'C3776011'),
 'ADI ADuM6020-5BRIZ': ('ADI', 'ADUM6020-5BRIZ', 'C661386'), 'TI ISO1042DWV': ('TI', 'ISO1042DWVR', 'C2671714'), 'NUP2105LT1G': ('onsemi', 'NUP2105LT1G', 'C14486')}
def chosen(v, refs):      # connectors go by designator, because their value text describes the wiring
    j = {'J_DC': ('', 'KF142R-7.62-5P', 'C7435830'), 'J_AC1': ('', 'GMKDS 3/ 2-7,62', 'C5183940'), 'J_AC2': ('', 'GMKDS 3/ 2-7,62', 'C5183940'), 'J_SYNC1': ('', '1715734', 'C480520'),
         'J_LEAK': ('JST', 'B4B-PH-K-S(LF)(SN)', 'C131334'), 'J_TERM': ('', 'PZ254V-11-02P', 'C492401')}
    if refs[0] in j: return j[refs[0]]
    if re.match(r'J_(EXT|COIL\d|FB\d)$', refs[0]): return 'Phoenix Contact', '1715721', 'C480516'
    if re.match(r'J_I(L|O|BAL)', refs[0]): return 'JST', 'B5B-PH-K-S(LF)(SN)', 'C157993'
    return CHOSEN.get(v)

def bom():
    known = {}
    for m in ('generator_converter/Signal_Board/Generator_Signal_Board_BOM.csv',):
        for r in csv.DictReader(open(os.path.join(HERE, '..', '..', m), encoding='utf-8-sig')):
            for v in r['Value'].split(' / '): known[v.strip()] = r
    rows_ = {}
    for r, p in P.items(): rows_.setdefault(p['value'], []).append(r)
    with open(os.path.join(HERE, 'Inverter_Signal_Board_BOM.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['Qty A', 'Qty B', 'Value', 'Manufacturer', 'Manufacturer part', 'LCSC part', 'Stock and price', 'Designators']); miss = 0
        for v, l in rows_.items():
            k = known.get(v, {}); c = chosen(v, l)
            if c and not k: k = dict(zip(('Manufacturer', 'Manufacturer part', 'LCSC part'), c))
            miss += not k
            w.writerow([sum('A' in P[r]['fit'] for r in l), len(l), v, k.get('Manufacturer', ''), k.get('Manufacturer part', 'to choose' if k else 'as value / to choose'), k.get('LCSC part', ''), 'unchecked', ' '.join(l)])
    return len(rows_), miss

if __name__ == '__main__':
    print(f"{sum('A' in p['fit'] for p in P.values())} parts in Variant A, {len(P)} in Variant B, {len(nets)} nets, {len(dom)} isolated circuits")
    for n, a, b, c, u, lo, hi, g in rows:
        print(f"{'ok ' if g else 'BAD'} {n}: {b:.4g} {u}" + (f' ({a:.4g} to {c:.4g})' if a != c else '') + (f'  limit {"" if lo is None else f">= {lo:.4g} "}{"" if hi is None else f"<= {hi:.4g}"}' if (lo, hi) != (None, None) else ''))
    if '--write' in sys.argv:
        json.dump(dict(parts=P, nets={n: [f'{r}.{k}' for r, k in l] for n, l in sorted(nets.items())}), open(os.path.join(HERE, 'signal_board_netlist.json'), 'w', newline='\n'), indent=1); print('wrote signal_board_netlist.json; parts list lines, and lines without a proven part number:', *bom())
    print('FAILED:\n ' + '\n '.join(bad) if bad else 'all checks pass'); sys.exit(bool(bad))
