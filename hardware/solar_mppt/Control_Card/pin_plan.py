"""Pin plan of the Solar MPPT control card, checked against ST's published pin data.

Every signal below names the chip functions it needs. The script downloads ST's own pin lists (used by STM32CubeMX) and
checks that each pin has them, on the chosen chip and on the cheaper STM32G431CB, which could serve Variant A only.
Run (needs internet, a few seconds): python hardware/solar_mppt/Control_Card/pin_plan.py
"""
import re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
BASE = 'https://raw.githubusercontent.com/STMicroelectronics/STM32_open_pin_data/master/mcu/'
CHIP, ALT = 'STM32G474C(B-C-E)Tx', 'STM32G431C(6-8-B)Tx'
# pin number: (port, net, functions needed on both chips, functions needed on the G474 only)
PLAN = {
 1: ('VBAT', '3V3', [], []), 2: ('PC13', 'LED_N', ['GPIO'], []), 3: ('PC14', 'spare', [], []), 4: ('PC15', 'spare', [], []),
 5: ('PF0', 'crystal 24 MHz', ['RCC_OSC_IN'], []), 6: ('PF1', 'crystal 24 MHz', ['RCC_OSC_OUT'], []), 7: ('PG10', 'NRST', [], []),
 8: ('PA0', 'IL_SNS (from PA2, for the overcurrent trip)', ['COMP3_INP', 'ADC1_IN1'], []),
 9: ('PA1', 'IL_P (shunt)', ['OPAMP1_VINP'], []), 10: ('PA2', 'IL_AMP', ['OPAMP1_VOUT', 'ADC1_IN3'], []), 11: ('PA3', 'IL_N (shunt)', ['OPAMP1_VINM0'], []),
 12: ('PA4', 'AIN_SPARE (output current on B and C)', ['ADC2_IN17'], []), 13: ('PA5', 'V_CIN', ['ADC2_IN13'], []), 14: ('PA6', 'V12_MON', ['ADC2_IN3'], []),
 15: ('PA7', 'V_PV', ['COMP2_INP', 'ADC2_IN4'], []), 16: ('PB0', 'CARD_ID', ['ADC1_IN15'], []),
 17: ('PB1', 'V_BUS (overvoltage trip)', ['COMP1_INP', 'ADC1_IN12'], []), 18: ('PB2', 'NTC_CASE', ['ADC2_IN12'], []),
 19: ('VSSA', 'GND', [], []), 20: ('VREF+', 'VREF (internal 2.9 V buffer)', [], []), 21: ('VDDA', '3V3A', [], []),
 22: ('PB10', 'KA_OK (rapid-shutdown wire present)', ['TIM1_BKIN'], ['HRTIM1_FLT3']), 23: ('VSS', 'GND', [], []), 24: ('VDD', '3V3', [], []),
 25: ('PB11', 'NTC_L', ['ADC1_IN14'], []), 26: ('PB12', 'QIN_INH_N (open drain, low = Q_IN off)', ['GPIO'], []), 27: ('PB13', 'spare', [], []),
 28: ('PB14', 'PWM_B1 (B and C only)', ['TIM1_CH2N'], ['HRTIM1_CHD1']), 29: ('PB15', 'PWM_B2 (B and C only)', ['TIM1_CH3N'], ['HRTIM1_CHD2']),
 30: ('PA8', 'PWM_A1 (Q1)', ['TIM1_CH1'], ['HRTIM1_CHA1']), 31: ('PA9', 'PWM_A2 (B and C only)', ['TIM1_CH2'], ['HRTIM1_CHA2']),
 32: ('PA10', 'spare, test point (serial RX)', ['USART1_RX'], []), 33: ('PA11', 'CAN_RX', ['FDCAN1_RX'], []), 34: ('PA12', 'CAN_TX', ['FDCAN1_TX'], []),
 35: ('VSS', 'GND', [], []), 36: ('VDD', '3V3', [], []), 37: ('PA13', 'SWDIO', ['SYS_JTMS-SWDIO'], []), 38: ('PA14', 'SWCLK', ['SYS_JTCK-SWCLK'], []),
 39: ('PA15', 'DRV_FLT_N (low = trip)', ['TIM1_BKIN'], ['HRTIM1_FLT2']), 40: ('PB3', 'SWO', ['SYS_JTDO-SWO'], []),
 41: ('PB4', 'spare: pulled down at reset by the USB-C circuit', [], []), 42: ('PB5', 'spare', [], []), 43: ('PB6', 'spare: pulled down at reset by the USB-C circuit', [], []),
 44: ('PB7', 'PUMP (drives Q_IN)', ['TIM4_CH2'], []), 45: ('PB8', 'BOOT0, 10 k to GND', [], []), 46: ('PB9', 'spare', [], []), 47: ('VSS', 'GND', [], []), 48: ('VDD', '3V3', [], [])}
SHARED = [('PA2', 'PA0')]       # joined on the board on purpose

def st(name):
    t = ET.fromstring(urllib.request.urlopen(BASE + urllib.parse.quote(name) + '.xml', timeout=30).read()); q = t.tag.split('}')[0] + '}'
    return {int(p.get('Position')): (p.get('Name'), {s.get('Name') for s in p.findall(q + 'Signal')}) for p in t.findall(q + 'Pin')}

if __name__ == '__main__':
    bad = []
    for chip, extra in ((CHIP, True), (ALT, False)):
        data = st(chip); miss = []
        for n in range(1, 49):
            port, net, both, own = PLAN[n]; name, sig = data[n]
            if re.split(r'-', name)[0] != port: miss.append(f'pin {n} is {name}, plan says {port}')
            miss += [f'pin {n} {port} has no {f}' for f in both + (own if extra else []) if f not in sig]
        print(f'{chip}: ' + ('all 48 pins agree with ST' if not miss else '; '.join(miss))); bad += miss
    outs = [v[1] for v in PLAN.values() if 'spare' not in v[1] and v[1] not in ('GND', '3V3', 'crystal 24 MHz')]
    if len(outs) != len(set(outs)): bad.append('a net is used twice')
    print('FAILED' if bad else 'all checks pass'); sys.exit(bool(bad))
