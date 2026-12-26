"""STM32 control card V2: the whole circuit as data, with checks.

Lists every part, which net each pin joins and where the part sits, then checks:
  1. all five host headers match Rev 2.1 (read from its host_interface.json): place, pin numbers, signals and the MCU pin behind each
  2. every pin of every IC is connected or marked NC, every STM32 pin is used once, no net has only one pin
  3. the CAN side touches the control side only through the isolator, and the copper stays 8 mm apart
  4. no part overlaps another part, a header, a hole or the card edge
  5. supplies, reference, watchdog and current limit with part tolerances
Run (standard library only):
  python hardware/STM32_control_card_V2/control_card_v2_netlist.py [--write]
--write saves control_card_v2_netlist.json (for drawing the schematic and placing parts) and Control_Card_V2_BOM.csv.
"""
import csv, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
HOST = json.load(open(os.path.join(HERE, '..', 'STM32_control_card', 'host_interface', 'host_interface.json'), encoding='utf-8'))
P, NC = {}, 'NC'
G, V33, V5, VDDA, VREF, GI, V5I = 'GND_CTRL', '3V3_DIG', '5V_CTRL', 'VDDA', 'VREF+', 'GND_CAN_ISO', '5V_CAN_ISO'
block = ''
# value: (manufacturer, part number, LCSC number, footprint, size in mm with pads, height, unit price USD, price source)
DB = {}
def db(value, mfr, mpn, lcsc, fp, w, h, z, price, src='LCSC'): DB[value] = (mfr, mpn, lcsc, fp, w, h, z, price, src)
R8, C8 = ('0805', 3.0, 1.5, .6), ('0805', 3.0, 1.5, 1.3)
for v, code, lcsc in (('10k', '10KL', 'C84376'), ('1k', '1KL', 'C95781'), ('60.4', '60R4L', 'C273897'), ('33', '33RL', 'C126353'), ('4.7k', '4K7L', 'C60816'),
                      ('100k', '100KL', 'C96346'), ('274k', '274KL', 'C354261'), ('57.6k', '57K6L', 'C163405'), ('11k', '11KL', 'C137597'),
                      ('52.3k', '52K3L', ''), ('20k', '20KL', '')):
    db(v, 'Yageo', 'RC0805FR-07' + code, lcsc, *R8, .01)
for v, m, l, p in (('100nF', 'CC0805KRX7R9BB104', 'C49678', .012), ('1uF', 'CC0805KKX7R9BB105', 'C91185', .033), ('10uF', 'CC0805KKX7R7BB106', 'C326595', .118),
                   ('4.7nF', 'CC0805KRX7R0BB472', 'C282077', .011), ('15pF', 'CC0805JRNPO9BN150', 'C107110', .011)):
    db(v, 'Yageo', m, l, *C8, p)
db('10nF 0402', 'Yageo', 'CC0402KRX7R9BB103', 'C60133', '0402', 1.7, .8, .5, .002)
db('10uF 50V', 'Murata', 'GRM32ER71H106KA12L', 'C77102', '1210', 4.2, 2.9, 2.5, .281)
db('22uF 25V', 'Murata', 'GRM32ER71E226KE15L', 'C21397', '1210', 4.2, 2.9, 2.5, .271)
db('47uF 50V', 'Panasonic', 'EEEFK1H470P', 'C278400', 'SMD D8x6.2', 9.6, 8.6, 6.2, .324)
db('33x4', 'FH', 'RC-ML08W330JT', 'C169805', '0603x4 array', 2.8, 3.4, .5, .007)
db('100x4', 'Yageo', 'YC164-FR-07100RL', 'C136838', '0603x4 array', 2.8, 3.4, .5, .015)
db('220x4', 'FH', 'RC-ML08W221JT', 'C169804', '0603x4 array', 2.8, 3.4, .5, .013)
db('10kx4', 'Yageo', 'YC164-JR-0710KL', 'C107374', '0603x4 array', 2.8, 3.4, .5, .011)

def part(ref, value, pins, at, rot=0, what=''):
    assert ref not in P, ref
    assert value in DB, value
    P[ref] = dict(value=value, block=block, what=what, x=at[0], y=at[1], rot=rot, pins={str(k): v for k, v in pins.items()})
_n = {}
def auto(k): _n[k] = _n.get(k, 0) + 1; return f'{k}{_n[k]}'
def R(v, a, b, at, rot=0): part(auto('R'), v, {1: a, 2: b}, at, rot)
def C(v, a, b, at, rot=0): part(auto('C'), v, {1: a, 2: b}, at, rot)
def RN(v, pairs, at, rot=0):  # 4 resistors: pins 1-8, 2-7, 3-6, 4-5
    pairs = list(pairs) + [(NC, NC)] * (4 - len(pairs)); pins = {}
    for i, (a, b) in enumerate(pairs, 1): pins[i] = a; pins[9 - i] = b
    part(auto('RN'), v, pins, at, rot)

# ---------------------------------------------------------------- 1. host headers, copied from Rev 2.1
block = '1 Host headers'
HDR = {c['ref']: c for c in HOST['connectors']}
HOSTREFS = ('J_ANALOG', 'J_GPIO', 'J_PWM', 'J_POWER_COMMS', 'J3')
db('2x10 pin header', 'Sullins', 'PRPC010DAAN-RC', 'C3327539', '2x10 2.54 bottom side', 5.1, 25.4, 0, .36)
db('2x12 pin header', 'Sullins', 'PRPC012DAAN-RC', '', '2x12 2.54 bottom side', 30.5, 5.1, 0, .60, 'estimate')
RENAME = {'3V3_DIG': '3V3_HOST'}          # pin 16 is now current limited, so on the card it is its own net
cpu = {}                                  # MCU pin -> card net
for r in HOSTREFS:
    pins = {}
    for p in HDR[r]['pins']:
        pins[p['pin']] = RENAME.get(p['net'], p['net']) or NC
        for u in p['on_card']:
            if u.startswith('U1.') and p['net'] not in (G, V33): cpu[int(u[3:])] = p['net']
    x0, y0, x1, y1 = HDR[r]['pin_field_mm']
    part(r, '2x12 pin header' if r == 'J3' else '2x10 pin header', pins, ((x0 + x1) / 2, (y0 + y1) / 2), 0, 'Same place and pins as Rev 2.1')
HOSTSIG = dict((v, k) for k, v in cpu.items())
def m(net): return 'U1_' + net            # MCU side of a series resistor

# ---------------------------------------------------------------- 2. MCU
block = '2 MCU, clock, reset, debug'
db('STM32G474VET6', 'STMicroelectronics', 'STM32G474VET6', 'C431632', 'LQFP100 0.5', 16.6, 16.6, 1.6, 9.07, 'DigiKey, Rev 2.1 BOM')
U = {n: m(net) for n, net in cpu.items()}
U[HOSTSIG['GATE_EN']] = 'GATE_REQ'       # the MCU only asks; U5 decides
for n in (24, 49, 64, 75, 100, 6): U[n] = V33
for n in (23, 48, 63, 74, 99, 35): U[n] = G
U |= {36: VREF, 37: VDDA, 14: 'NRST', 12: 'OSC_IN', 13: 'OSC_OUT', 95: 'BOOT0', 76: 'SWDIO', 77: 'SWCLK', 90: 'SWO', 82: 'CAN_RX', 83: 'CAN_TX', 30: 'LED_STATUS',
      1: 'U1_LCD_SCK', 5: 'U1_LCD_MOSI', 91: 'LCD_DC', 98: 'LCD_RST', 94: 'LCD_BL',                 # as Rev 2.1
      97: 'LCD_CS', 78: 'I2C_SCL', 96: 'I2C_SDA', 92: 'KEY_INT_N', 85: 'WD_KICK', 84: 'GATE_EN_RB', # freed key pins
      89: 'CAN_STB', 58: 'SENSE_24V', 61: 'SENSE_5V', 8: 'HOST_3V3_FLT_N', 9: 'CAN_PWR_FLT_N'}
part('U1', 'STM32G474VET6', U, (47, 31), 0, 'Same MCU and same pin for every host signal as Rev 2.1')
for i, at in enumerate(((36.6, 20.4), (57.6, 20.4), (58.0, 41.6), (52.4, 42.2), (36.4, 41.9)), 1): C('100nF', V33, G, at, 90 if i in (1, 2, 5) else 0)
C('10uF', V33, G, (48.2, 42.2))
db('24MHz 10pF', 'YXC', 'X322524MMB4SI', 'C70583', 'SMD3225-4', 3.6, 2.9, .8, .096)
part('Y1', '24MHz 10pF', {1: 'OSC_IN', 2: G, 3: 'OSC_OUT', 4: G}, (34.6, 31.6), 90)
C('15pF', 'OSC_IN', G, (34.6, 34.9)); C('15pF', 'OSC_OUT', G, (34.6, 28.4))
db('TLV803S', 'Texas Instruments', 'TLV803SDBZR', 'C132016', 'SOT-23', 2.9, 3.0, 1.1, .20)
part('U2', 'TLV803S', {1: G, 2: 'NRST', 3: V33}, (24.5, 17), 0, 'Holds the MCU in reset below 2.93 V')
C('100nF', 'NRST', G, (28.4, 14.2), 90); R('10k', 'BOOT0', G, (56.7, 44.4))
db('B3F-1000', 'Omron', 'B3F-1000', 'C93157', '6x6 button', 8.0, 6.5, 4.3, .097)
part('SW1', 'B3F-1000', {1: 'NRST', 2: 'NRST', 3: G, 4: G}, (18.5, 11), 0, 'Reset')
db('2x5 box header', 'Sullins', 'SBH11-PBPC-D05-ST-BK', 'C7497904', '2x5 2.54 keyed', 20.4, 8.9, 9.0, .178)
part('J5', '2x5 box header', {1: V33, 2: 'SWDIO', 3: G, 4: 'SWCLK', 5: G, 6: 'SWO', 7: NC, 8: NC, 9: G, 10: 'NRST'}, (74.5, 5.2), 0, 'SWD, as Rev 2.1')

# ---------------------------------------------------------------- 3. signal conditioning
block = '3 Series resistors and safe pull-downs'
def ser(v, nets, at, rot=0): RN(v, [(m(n), n) if n != '-' else (NC, NC) for n in nets.split()], at, rot)
ser('220x4', 'AIN_09 AIN_10 AIN_11 AIN_12', (30.3, 28.5)); ser('220x4', 'AIN_01 AIN_02 AIN_03 AIN_04', (32.6, 24.3))
ser('220x4', 'AIN_05 AIN_06 AIN_07 AIN_08', (28.6, 22.5)); ser('220x4', 'AIN_13 AIN_14 AIN_15 AIN_16', (62.6, 21.9))
ser('33x4', 'PWM_C1 PWM_C2 PWM_D1 PWM_D2', (59.4, 26.2)); ser('33x4', 'PWM_F1_FLD PWM_F2 PWM_E1 PWM_E2', (59.4, 30.1)); ser('33x4', 'PWM_A1 PWM_A2 PWM_B1 PWM_B2', (59.4, 34))
ser('100x4', 'ENG_RPM_CAP ENG_CAP2 ENG_STRT_EN FAULT_LATCH_RST', (30.3, 38.5)); ser('100x4', 'ENG_PWM1 ENG_PWM2 ENG_IGN_EN FLT3_AUX', (26.6, 34.4))
ser('100x4', 'SYNC_OUT SYNC_IN FLT1_TRIP BMS_DE', (64.2, 33.2)); ser('100x4', 'FAN_PWM FAN_TACH HOST_UART4_TX HOST_UART4_RX', (71.0, 41.2))
ser('100x4', 'BMS_TX BMS_RX HOST_SPI3_MOSI CONT_FB3', (74.8, 41.2)); ser('100x4', 'CONT_CMD1 CONT_CMD2 CONT_CMD3 CONT_FB1', (66.6, 21.9))
ser('100x4', 'CONT_FB2 GPIO_PC5 GPIO_PB2 GPIO_PE7', (53.2, 18.9)); ser('100x4', 'GPIO_PE8 GPIO_PE9 GPIO_PE10', (49.4, 18.9))
RN('10kx4', [(n, G) for n in ('CONT_CMD1', 'CONT_CMD2', 'CONT_CMD3', 'BMS_DE')], (81.4, 36.6)); RN('10kx4', [(n, G) for n in ('ENG_IGN_EN', 'ENG_STRT_EN', 'ENG_PWM1', 'ENG_PWM2')], (14.5, 42.5))

# ---------------------------------------------------------------- 4. gate enable and watchdog
block = '4 Watchdog and gate enable'
db('SN74LVC1G123', 'Texas Instruments', 'SN74LVC1G123DCTR', 'C123302', 'SSOP-8 0.65', 4.6, 3.4, 1.3, 1.34)
db('SN74LVC1G11', 'Texas Instruments', 'SN74LVC1G11DBVR', 'C22046', 'SOT-23-6', 3.4, 3.4, 1.2, .12)
part('U4', 'SN74LVC1G123', {1: G, 2: 'WD_KICK', 3: 'NRST', 4: G, 5: 'WD_OK', 6: 'WD_C', 7: 'WD_RC', 8: V33}, (66.8, 28.2), 0, 'Watchdog: output stays high only while firmware keeps kicking')
R('10k', V33, 'WD_RC', (71.6, 25.4), 90); C('100nF', 'WD_C', 'WD_RC', (71.6, 21.7), 90); R('10k', 'WD_KICK', G, (69.6, 32.4)); C('100nF', V33, G, (69.6, 34.6))
part('U5', 'SN74LVC1G11', {1: 'GATE_REQ', 2: G, 3: 'WD_OK', 4: 'GATE_AND', 5: V33, 6: 'HOST_3V3_FLT_N'}, (82.2, 23.4), 0, 'GATE_EN = request AND watchdog AND host 3.3 V good')
C('100nF', V33, G, (82.2, 20.4)); R('33', 'GATE_AND', 'GATE_EN', (82.2, 26.4)); R('10k', 'GATE_EN', G, (82.2, 28.6)); R('10k', 'GATE_REQ', G, (82.2, 18.2))
R('1k', 'GATE_EN', 'GATE_EN_RB', (82.2, 30.8)); R('1k', 'GATE_AND', 'LED_G', (82.2, 13.2))
db('LED orange', 'Lite-On', 'LTST-C170KFKT', 'C284931', *C8[:3], .8, .025); db('LED green', 'Lite-On', 'LTST-C170GKT', 'C125090', *C8[:3], .8, .031)
part('LED3', 'LED orange', {1: G, 2: 'LED_G'}, (82.2, 11.0), 0, 'GATE_EN is on')

# ---------------------------------------------------------------- 5. display and keys
block = '5 Display, keys and memory'
db('2x20 pin header', 'Sullins', 'PRPC020DAAN-RC', '', '2x20 2.54', 50.8, 5.1, 2.5, 1.0, 'estimate')
db('1.3inch LCD HAT', 'Waveshare', '14972', '', 'module, 65 x 30.2', 0, 0, 0, 13.99, 'Rev 2.1 BOM')
db('TCA9554', 'Texas Instruments', 'TCA9554PWR', 'C477924', 'TSSOP-16', 7.0, 5.2, 1.2, .94); db('FM24V02A', 'Infineon', 'FM24V02A-GTR', 'C382041', 'SOIC-8', 6.6, 5.2, 1.7, 4.03)
KEYS = dict(KEY1=40, KEY2=38, KEY3=36, JOY_UP=31, JOY_DOWN=35, JOY_LEFT=29, JOY_RIGHT=37, JOY_PRESS=33)
J4 = {i: NC for i in range(1, 41)} | {1: V33, 17: V33} | {i: G for i in (6, 9, 14, 20, 25, 30, 34, 39)}
J4 |= {23: 'LCD_SCK', 19: 'LCD_MOSI', 24: 'LCD_CS', 22: 'LCD_DC', 13: 'LCD_RST', 18: 'LCD_BL'} | {v: k for k, v in KEYS.items()}
part('J4', '2x20 pin header', J4, (47, 52), 0, 'Waveshare 1.3 inch LCD HAT with joystick, same place as Rev 2.1')
R('33', 'U1_LCD_SCK', 'LCD_SCK', (44.2, 44.6)); R('33', 'U1_LCD_MOSI', 'LCD_MOSI', (40.6, 44.6)); R('10k', V33, 'LCD_CS', (48.2, 46.8)); R('10k', 'LCD_RST', G, (40.6, 46.8))
part('U6', 'TCA9554', {1: G, 2: G, 3: G, 4: 'KEY1', 5: 'KEY2', 6: 'KEY3', 7: 'JOY_UP', 8: G, 9: 'JOY_DOWN', 10: 'JOY_LEFT', 11: 'JOY_RIGHT', 12: 'JOY_PRESS', 13: 'KEY_INT_N', 14: 'I2C_SCL', 15: 'I2C_SDA', 16: V33}, (63.4, 45.4), 0, 'Reads the 3 keys and 5 joystick contacts')
C('100nF', V33, G, (58.0, 47.2), 90)
part('U7', 'FM24V02A', {1: G, 2: G, 3: G, 4: G, 5: 'I2C_SDA', 6: 'I2C_SCL', 7: G, 8: V33}, (64.6, 39.4), 0, '32 KB memory without wear-out: settings, calibration, fault log, energy counters')
C('100nF', V33, G, (70.2, 37.6))
RN('10kx4', [(V33, 'KEY_INT_N'), (V33, 'HOST_3V3_FLT_N'), (V33, 'CAN_PWR_FLT_N')], (24.2, 41.5)); R('4.7k', V33, 'I2C_SCL', (73.6, 45.4)); R('4.7k', V33, 'I2C_SDA', (73.6, 47.6))

# ---------------------------------------------------------------- 6. supplies
block = '6 Supplies and reference'
db('1812L050/60', 'Littelfuse', '1812L050/60MR', 'C87383', '1812', 5.8, 3.6, 1.8, .73); db('SS16', 'MDD', 'SS16', 'C2481', 'SMA', 6.4, 2.8, 2.3, .022)
db('SMBJ30A', 'Littelfuse', 'SMBJ30A', 'C83851', 'SMB', 6.6, 3.9, 2.4, .129)
db('LMR51610XF', 'Texas Instruments', 'LMR51610XFDBVR', 'C22428253', 'SOT-23-6', 3.4, 3.4, 1.2, 3.31); db('33uH', 'Sunlord', 'SWPA8040S330MT', 'C83467', '8x8x4', 8.4, 8.2, 4.2, .146)
db('TLV76133', 'Texas Instruments', 'TLV76133DCYR', 'C7527500', 'SOT-223', 7.0, 7.4, 1.8, .203); db('TLV75801', 'Texas Instruments', 'TLV75801PDBVR', 'C2877852', 'SOT-23-5', 3.4, 3.4, 1.2, .122)
db('REF3433', 'Texas Instruments', 'REF3433IDBVR', 'C882722', 'SOT-23-6', 3.4, 3.4, 1.2, 2.81); db('TPS2553', 'Texas Instruments', 'TPS2553DBVR', 'C55266', 'SOT-23-6', 3.4, 3.4, 1.2, .54)
db('BAT54WS', 'Diodes Inc.', 'BAT54WS-7-F', 'C124205', 'SOD-323', 3.2, 1.6, 1.1, .13)
part('F1', '1812L050/60', {1: '+24V_IN', 2: '24V_F'}, (71.4, 58.6), 0, 'Resettable fuse, 0.5 A hold')
part('D1', 'SS16', {'A': '24V_F', 'K': '24V_P'}, (64.4, 58.6), 0, 'Reversed supply'); part('D2', 'SMBJ30A', {'K': '24V_P', 'A': G}, (64.4, 63.2), 0, 'Surge clamp')
C('47uF 50V', '24V_P', G, (65.0, 71.2)); C('10uF 50V', '24V_P', G, (55.6, 69.0), 90); C('100nF', '24V_P', G, (52.6, 69.8), 90)
part('U8', 'LMR51610XF', {1: 'BUCK_CB', 2: G, 3: 'BUCK_FB', 4: 'BUCK_EN', 5: '24V_P', 6: 'BUCK_SW'}, (48.8, 70.6), 0, '24 V to 5 V, 1 A')
C('100nF', 'BUCK_CB', 'BUCK_SW', (48.8, 74.2)); R('274k', '24V_P', 'BUCK_EN', (50.4, 66.6)); R('20k', 'BUCK_EN', G, (50.4, 64.4))
part('L1', '33uH', {1: 'BUCK_SW', 2: V5}, (41.4, 72.0)); C('22uF 25V', V5, G, (34.6, 69.2), 90); C('22uF 25V', V5, G, (31.2, 69.2), 90)
R('52.3k', V5, 'BUCK_FB', (46.4, 66.6)); R('10k', 'BUCK_FB', G, (46.4, 64.4))
part('U9', 'TLV76133', {1: G, 2: V33, 3: V5}, (24.6, 69.6), 0, '5 V to 3.3 V'); C('1uF', V5, G, (24.6, 75.0)); C('10uF', V33, G, (18.6, 69.6), 90)
part('U10', 'TLV75801', {1: V5, 2: G, 3: V33, 4: 'VDDA_FB', 5: VDDA}, (35.8, 13.4), 0, 'Analog supply, 3.43 V; starts after the 3.3 V')
R('57.6k', VDDA, 'VDDA_FB', (40.0, 14.4)); R('11k', 'VDDA_FB', G, (40.0, 12.2)); C('1uF', V5, G, (35.8, 10.4)); C('1uF', VDDA, G, (40.0, 16.6)); C('100nF', VDDA, G, (43.0, 21.0), 90)
part('U11', 'REF3433', {1: G, 2: G, 3: VDDA, 4: V5, 5: VREF, 6: VREF}, (46.0, 13.0), 0, 'ADC reference, 3.300 V, 0.05 %')
C('100nF', V5, G, (49.8, 11.2)); C('10uF', VREF, G, (46.0, 16.4)); C('100nF', VREF, G, (45.2, 21.0), 90); part('D3', 'BAT54WS', {'A': VREF, 'K': VDDA}, (49.8, 13.4), 0, 'Reference never above VDDA at switch-off')
part('U12', 'TPS2553', {1: V33, 2: G, 3: V33, 4: 'HOST_3V3_FLT_N', 5: 'HOST_ILIM', 6: '3V3_HOST'}, (81.4, 47.4), 0, 'Current limit for the module board')
R('100k', 'HOST_ILIM', G, (81.4, 50.4)); C('1uF', V33, G, (81.4, 44.4)); C('1uF', '3V3_HOST', G, (81.4, 42.2))
R('100k', '24V_P', 'SENSE_24V', (57.4, 64.4)); R('10k', 'SENSE_24V', G, (57.4, 62.2)); C('100nF', 'SENSE_24V', G, (59.5, 39.2)); R('10k', V5, 'SENSE_5V', (31.2, 64.0)); R('10k', 'SENSE_5V', G, (31.2, 61.8)); C('100nF', 'SENSE_5V', G, (59.5, 37.0))
R('1k', V33, 'LED_P', (18.5, 5.2)); part('LED1', 'LED green', {1: G, 2: 'LED_P'}, (14.6, 5.2), 0, 'Power'); R('1k', 'LED_STATUS', 'LED_S', (28.0, 5.2)); part('LED2', 'LED green', {1: G, 2: 'LED_S'}, (24.1, 5.2), 0, 'Status, set by firmware')

# ---------------------------------------------------------------- 7. isolated CAN
block = '7 Isolated CAN'
db('ISOW1044B', 'Texas Instruments', 'ISOW1044BDFMR', 'C5216545', 'SOIC-20 wide', 10.9, 12.8, 3.55, 11.04, 'DigiKey listing')
db('ACT45B-510', 'TDK', 'ACT45B-510-2P-TL003', 'C76584', '4.5x3.2', 5.9, 3.4, 2.8, .476); db('NUP2105L', 'onsemi', 'NUP2105LT1G', 'C14486', 'SOT-23', 2.9, 3.0, 1.1, .07)
db('DSHP02', 'Kingtek', 'DSHP02TSGET', 'C40735', '2-way DIP switch', 5.6, 6.4, 2.5, .593); db('1757255', 'Phoenix Contact', '1757255', 'C92141', '3-way 5.08 plug-in', 12.2, 17.4, 8.6, .528)
part('U3', 'ISOW1044B', {1: V33, 2: G, 3: 'CAN_TX', 4: 'CAN_STB', 5: 'CAN_RX', 6: G, 7: NC, 8: 'CAN_PWR_FLT_N', 9: V5, 10: G, 11: GI, 12: V5I, 13: V5I, 14: NC, 15: GI, 16: GI, 17: GI, 18: 'CANL_T', 19: 'CANH_T', 20: V5I}, (78.0, 80.5), 0, 'Isolated CAN FD with its own isolated supply')
R('10k', 'CAN_STB', G, (68.4, 82.6)); C('100nF', V33, G, (68.4, 87.0)); C('10nF 0402', V5, G, (71.4, 75.0), 90); C('10uF', V5, G, (72.0, 72.0)); R('10k', V33, 'CAN_TX', (68.4, 84.8))
C('10nF 0402', V5I, GI, (84.6, 75.0), 90); C('10uF', V5I, GI, (85.2, 71.4), 90); C('100nF', V5I, GI, (85.2, 88.4), 90)
part('L2', 'ACT45B-510', {1: 'CANH_T', 4: 'CANH', 2: 'CANL_T', 3: 'CANL'}, (87.2, 92.4)); part('D4', 'NUP2105L', {1: 'CANH', 2: 'CANL', 3: GI}, (87.2, 96.4), 0, 'Surge clamp')
part('SW2', 'DSHP02', {1: 'CANH', 2: 'CANL', 3: 'TERM_L', 4: 'TERM_H'}, (94.8, 67.7), 90, 'End-of-bus resistor: both on at the two ends only')
R('60.4', 'TERM_H', 'TERM_M', (90.2, 66.4), 90); R('60.4', 'TERM_M', 'TERM_L', (88.0, 66.4), 90); C('4.7nF', 'TERM_M', GI, (85.2, 66.9), 90)
part('J_CAN', '1757255', {1: 'CANH', 2: 'CANL', 3: GI}, (94.9, 79.7), 0, 'Same connector and place as Rev 2.1')

# ---------------------------------------------------------------- checks
err, note = [], []
def ok(c, t):
    if not c: err.append(t)
nets = {}
for r, p in P.items():
    for k, n in p['pins'].items():
        if n != NC: nets.setdefault(n, []).append(f'{r}.{k}')
one = [n for n, v in nets.items() if len(v) < 2]; ok(not one, f'nets with one pin: {one}')
ok(sorted(int(k) for k in P['U1']['pins']) == list(range(1, 101)), f"MCU pins missing: {sorted(set(range(1, 101)) - {int(k) for k in P['U1']['pins']})}")
sig = [n for k, n in P['U1']['pins'].items() if n not in (G, V33, VDDA, VREF, NC)]; ok(len(sig) == len(set(sig)), 'an MCU net sits on two pins')
count = {'STM32G474VET6': 100, 'ISOW1044B': 20, 'TCA9554': 16, 'FM24V02A': 8, 'SN74LVC1G123': 8, 'SN74LVC1G11': 6, 'LMR51610XF': 6, 'TLV75801': 5, 'REF3433': 6, 'TPS2553': 6}
for r, p in P.items():
    if p['value'] in count: ok(len(p['pins']) == count[p['value']], f'{r}: {len(p["pins"])} pins listed')
# headers against Rev 2.1: each host signal must reach the same MCU pin through one series resistor
through = {}
for r, p in P.items():
    if r.startswith('RN'):
        for i in range(1, 5):
            a, b = p['pins'][str(i)], p['pins'][str(9 - i)]
            if a.startswith('U1_'): through[b] = a
hostpins = 0
for r in HOSTREFS:
    for p in HDR[r]['pins']:
        have = P[r]['pins'][p['pin']]; want = p['net'] or NC; hostpins += 1
        ok(have == RENAME.get(want, want), f'{r}.{p["pin"]}: {have} not {want}')
        for u in p['on_card']:
            if not u.startswith('U1.') or want in (G, V33): continue
            at = P['U1']['pins'][u[3:]]
            ok(at == (through.get(want) if want != 'GATE_EN' else 'GATE_REQ'), f'{want}: {u} joins {at}')
ok(len(cpu) == len(through) + 1, f'{len(cpu)} host signals, {len(through)} series resistors')
# isolation
cross = [r for r, p in P.items() if {n for n in p['pins'].values()} & {GI, V5I, 'CANH', 'CANL', 'CANH_T', 'CANL_T', 'TERM_M'} and {n for n in p['pins'].values()} & {G, V33, V5}]
ok(cross == ['U3'], f'parts across the barrier: {cross}')
for k, n in P['U3']['pins'].items():
    ok(n == NC or (n in (GI, V5I, 'CANH_T', 'CANL_T')) == (int(k) > 10), f'U3.{k} on the wrong side: {n}')
# placement
def box(r):
    p = P[r]; _, _, _, _, w, h, z, *_ = DB[p['value']]
    if p['rot'] % 180: w, h = h, w
    return p['x'] - w / 2, p['y'] - h / 2, p['x'] + w / 2, p['y'] + h / 2
W = HOST['card']['width_mm']; refs = list(P)
def gap(a, b): return math.hypot(max(b[0] - a[2], a[0] - b[2], 0), max(b[1] - a[3], a[1] - b[3], 0))
for i, a in enumerate(refs):
    A = box(a); ok(a == 'J_CAN' or (A[0] >= .5 and A[1] >= .5 and A[2] <= W - .5 and A[3] <= W - .5), f'{a} too near the edge')
    for b in refs[i + 1:]:
        if gap(A, box(b)) < .15: err.append(f'{a} and {b} overlap ({gap(A, box(b)):.2f})')
    for h in HOST['holes']:
        keep = 2.8 if h['drill_mm'] < 3 else 3.6
        ok(math.hypot(max(A[0] - h['x_mm'], h['x_mm'] - A[2], 0), max(A[1] - h['y_mm'], h['y_mm'] - A[3], 0)) >= keep, f'{a} on the hole at ({h["x_mm"]}, {h["y_mm"]})')
iso = {r for r, p in P.items() if set(p['pins'].values()) & {GI, V5I, 'CANH', 'CANL', 'TERM_M', 'TERM_H'}}
sideA = [r for r in refs if r not in iso]; sideB = [r for r in refs if r in iso and r != 'U3']
ux = P['U3']['x']; near = min((gap(box(a), box(b)), a, b) for a in sideA for b in sideB)
ok(near[0] >= 8, f'barrier only {near[0]:.1f} mm between {near[1]} and {near[2]}')
for r in sideB: ok(box(r)[0] >= ux + 4.15 and box(r)[1] >= 64.6, f'{r} reaches into the barrier')
ISLAND = (ux + 4.15, 64.6, W - .5, W - .5)          # copper area of the CAN side
for r in sideA: ok(gap(box(r), ISLAND) >= 8, f'{r} is {gap(box(r), ISLAND):.1f} mm from the CAN side')

# numbers
def lim(f, *tol):  # worst case over all corners
    v = []
    for i in range(2 ** len(tol)): v.append(f(*[1 + (t if i >> k & 1 else -t) for k, t in enumerate(tol)]))
    return min(v), max(v)
def show(name, v, unit, lo, hi, d=2):
    note.append(f'{name:46} {v[0]:.{d}f} to {v[1]:.{d}f} {unit}'); ok(lo <= v[0] and v[1] <= hi, f'{name} out of range {lo}..{hi}')
v5 = lim(lambda a, b, c: .8 * a * (1 + 52.3 * b / (10 * c)), .015, .01, .01); show('5 V supply', v5, 'V', 4.75, 5.25)
va = lim(lambda a, b, c: .55 * a * (1 + 57.6 * b / (11 * c)), .015, .01, .01); show('VDDA', va, 'V', 3.3 * 1.0005 + .01, 3.6, 3)
show('ADC reference', (3.3 * .9995, 3.3 * 1.0005), 'V', 3.29, va[0], 4)
show('24 V needed to start', lim(lambda a, b: 1.227 * (1 + 274 * a / (20 * b)), .01, .01), 'V', 14, 21)
show('Watchdog trips after', (1.0 * .9 * .99, 1.1 * 1.1 * 1.01), 'ms', .8, 1.3)
r = 100; show('3.3 V limit for the module board', (25230 / (r * 1.01) ** 1.016, 22980 / (r * .99) ** .94), 'mA', 150, 400, 0)
ripple = 5 * (1 - 5 / 24) / (33e-6 * 400e3); note.append(f'{"Coil ripple at 24 V":46} {ripple:.2f} A; peak at 1 A load {1 + ripple / 2:.2f} A')
i33 = .15 + .05 + .1; note.append(f'{"3.3 V regulator at 0.30 A":46} {(5 - 3.3) * i33:.2f} W, about {(5 - 3.3) * i33 * 95.4:.0f} C above the air (datasheet board)')
gm = 4 * 60 * (2 * math.pi * 24e6) ** 2 * (3e-12 + 10e-12) ** 2 * 1e3; note.append(f'{"Crystal needs / MCU allows":46} {gm:.2f} / 1.5 mA/V'); ok(gm < 1.5, 'crystal')
note.append(f'{"Largest input on the 24 V sense pin at 48.4 V":46} {48.4 / 11:.2f} V through 9 k: {(48.4 / 11 - va[0]) / 9.1:.2f} mA into the clamp, during a surge only')

if __name__ == '__main__':
    print(f'{len(P)} parts, {len(nets)} nets, {hostpins} host header pins compared with Rev 2.1')
    print(f'nearest parts across the CAN barrier: {near[0]:.1f} mm ({near[1]}, {near[2]})'); print('\n'.join(note))
    rows = {}
    for r, p in P.items(): rows.setdefault(p['value'], []).append(r)
    rows['1.3inch LCD HAT'] = ['LCD1']
    total = sum(DB[v][7] * len(rs) for v, rs in rows.items()); print(f'{len(rows)} BOM lines, about ${total:.2f} in parts without the circuit board')
    if err: print('\nPROBLEMS'); print('\n'.join(err)); sys.exit(1)
    print('all checks passed')
    if '--write' in sys.argv:
        hts = {r: DB[p['value']][6] for r, p in P.items()}
        json.dump(dict(card='STM32 control card V2 (Rev 3.0 proposal)', frame='mm from the lower-left corner, seen from the top', parts={r: p | dict(footprint=DB[p['value']][3], box=[round(v, 2) for v in box(r)], height=hts[r]) for r, p in P.items()}, nets=nets),
                  open(os.path.join(HERE, 'control_card_v2_netlist.json'), 'w', encoding='utf-8'), indent=1)
        with open(os.path.join(HERE, 'Control_Card_V2_BOM.csv'), 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f); w.writerow(['Refs', 'Qty', 'Value', 'Manufacturer', 'Manufacturer part', 'LCSC part', 'Footprint', 'Unit price USD', 'Price source', 'Purpose'])
            for v, rs in rows.items():
                d = DB[v]; w.writerow([' '.join(rs), len(rs), v, d[0], d[1], d[2], d[3], d[7], d[8], '; '.join(dict.fromkeys(P[r]['what'] for r in rs if r in P and P[r]['what']))])
