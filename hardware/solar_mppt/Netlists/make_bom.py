"""Makes the parts lists for both Solar MPPT boards from the netlist, so the two cannot disagree.

Writes power_card_bom.csv and control_card_bom.csv, and the two board tables inside ../Solar_MPPT_BOM.md.
Stops with an error if any part in the netlist has no entry below, or an entry is no longer used.
Prices: JLCPCB public parts search, 2026-12-25 and 26, USD each at 500 pieces. Blank code = not chosen. Blank price = not checked.
Run: python hardware/solar_mppt/Netlists/make_bom.py
"""
import csv, os, re, sys
sys.dont_write_bytecode = True
from solar_mppt_netlist import BOARD, HERE
# netlist value: (maker's part number, LCSC code, package, USD each, note)
Y, U = 'YAGEO', 'UNI-ROYAL'
PARTS = {
 'BSC093N15NS5': ('Infineon BSC093N15NS5', 'C454270', 'TDSON-8', .9692, ''), 'BSC040N10NS5': ('Infineon BSC040N10NS5', 'C534334', 'TDSON-8', .474, ''),
 'STPS30150CG': ('ST STPS30150CG-TR', 'C74219', 'D2PAK', 1.4383, 'NO STOCK when checked; STPS20150CG-TR C222195 fits, 0.2 W hotter'),
 '10uH 31A sat': ('Fangcheng FC-SE2918-100M-28A', 'C3037600', '2918', 1.2732, 'bought ready-made; confirm saturation at 100 C'),
 '4.7uF 100V X7S 1210': ('TDK C3225X7S2A475KT000N', 'C342614', '1210', .2926, ''), '10uF 250V film': ('Faratronic C222E106K90C000', 'C328801', 'through-hole', .6358, 'confirm 4.2 A RMS at 120 kHz'),
 '100uF 160V': ('Aishi EGW2CM101W20OT', 'C106374', 'through-hole', .1166, ''), '220nF 250V X7R': (Y+' CC1210KKX7RYBB224', 'C326671', '1210', .1315, ''),
 '5.0SMDJ100A': ('Liown 5.0SMDJ100A', 'C2990383', 'SMC', .2125, ''), 'SMDJ70A': ('TWGMC SMDJ70A', 'C4154738', 'SMC', .1522, ''),
 '2.00m 1% 3W 2512': ('Milliohm HoLLR2512-3W-2mR-1%', 'C2994640', '2512', .0476, ''), '15A 500V fuse': ('Littelfuse 0505015.MXP', 'C3165450', '6.3 x 32 mm', 1.6442, 'only 32 in stock; confirm DC breaking rating; holder not chosen'),
 'UCC27524ADR': ('TI UCC27524ADR', 'C185857', 'SOIC-8', .1417, ''), 'NTC 10k': ('Murata NCP18XH103F03RB', 'C13564', '0603', .0259, ''),
 '2x12 2.54 mm socket': ('LXWCONN 254PM-2x12P-V', 'C53202169', '2x12, 2.54 mm', .1409, ''), '2k 2W 2512': ('Ever Ohms CRH2512J2K00E04Z', 'C175463', '2512', .0287, ''),
 'BSS123': ('LRC LBSS123LT1G', 'C8491', 'SOT-23', .0218, ''), 'MMBT3904': ('Changjing MMBT3904', 'C20526', 'SOT-23', .0079, ''), 'BAV99': ('Nexperia BAV99,215', 'C2500', 'SOT-23', .008, ''),
 'BZT52C15': ('Changjing BZT52C15', 'C2104', 'SOD-123', .0157, ''), 'B5819W': ('Changjing B5819W SL', 'C8598', 'SOD-123', .0177, ''),
 '4.7nF 250V': (Y+' CC0805KRX7RYBB472', 'C107168', '0805', .0128, ''), '470pF 250V C0G': (Y+' CC0805JRNPOYBN471', 'C277525', '0805', .0088, ''),
 '5.1 2W 2512': ('Ever Ohms CRH2512F5R10E04Z', 'C175234', '2512', .0515, ''), '33k 1206': (U+' 1206W4F3302T5E', 'C18004', '1206', .0045, ''),
 '4.7 0805': (U+' 0805W8F470KT5E', 'C17675', '0805', .0052, ''), '1 0805': (U+' 0805W8F100KT5E', 'C25271', '0805', .006, ''),
 '169k 0.1% 1206': (Y+' RT1206BRD07169KL', 'C870447', '1206', .0658, ''), '249k 0.1% 1206': (Y+' RT1206BRD07249KL', 'C870574', '1206', .0605, ''), '10.0k 0.1%': (Y+' RT0603BRD0710KL', 'C95204', '0603', .0203, ''),
 '10k': (U+' 0603WAF1002T5E', 'C25804', '0603', .0014, ''), '10.0k 1%': (U+' 0603WAF1002T5E', 'C25804', '0603', .0014, ''), '1k': (U+' 0603WAF1001T5E', 'C21190', '0603', .0015, ''),
 '4.7k': (U+' 0603WAF4701T5E', 'C23162', '0603', .0014, ''), '6.8k': (U+' 0603WAF6801T5E', 'C23212', '0603', .0016, ''), '22': (U+' 0603WAF220JT5E', 'C23345', '0603', .0014, ''), '2.20k 1%': (U+' 0603WAF2201T5E', 'C4190', '0603', .0015, ''),
 '1uF 25V': ('Samsung CL10B105KA8NNNC', 'C29936', '0603', .0053, ''), '1uF': ('Samsung CL10B105KA8NNNC', 'C29936', '0603', .0053, ''), '10uF 50V': ('Samsung CL31B106KBHNNNE', 'C89632', '1206', .0644, ''),
 '100nF': (Y+' CC0603KRX7R9BB104', 'C14663', '0603', .0042, ''), '100nF 50V': (Y+' CC0603KRX7R9BB104', 'C14663', '0603', .0042, ''), '1nF C0G': (Y+' CC0603JRNPO9BN102', 'C106246', '0603', .0039, ''), '100pF C0G': (Y+' CC0603JRNPO9BN101', 'C14665', '0603', .0039, ''),
 'STM32G474CBT6': ('ST STM32G474CBT6', 'C730123', 'LQFP-48', 2.9697, ''), 'CA-IS3050W': ('Chipanalog CA-IS3050W', 'C970940', 'SOIC-16 wide', .7208, ''), 'F2412S-2WR3': ('EVISUN F2412S-2WR3', 'C22395030', 'SIP, 19.7 x 7 mm', 1.0689, 'only 80 in stock; isolation rating needs the engineer'),
 'TPS54202DDC': ('TI TPS54202DDCR', 'C191884', 'SOT-23-6', .0981, ''), 'TPS560430XFDBV': ('TI TPS560430XFDBVR', 'C523980', 'SOT-23-6', .5165, ''), 'TLP293(GB)': ('Toshiba TLP293(GB-TPL,E', 'C77656', 'SO-4', .0893, ''),
 '10uH 1.5A': ('Sunlord SWPA4030S100MT', 'C38117', '4 x 4 mm', .0336, 'bought ready-made'), '18uH 1.1A': ('Sunlord SWPA4030S180MT', 'C96895', '4 x 4 mm', .044, 'bought ready-made'),
 '24 MHz 8 pF 105 C 3225': ('SCTF SX3B24.000F0810G30', 'C7302029', '3225', .0538, ''), 'SM24CANB': ('Littelfuse SM24CANB-02HTG', 'C151237', 'SOT-23', .1476, ''), 'ACT45B-510-2P': ('TDK ACT45B-510-2P-TL003', 'C76584', '4.5 x 3.2 mm', .2893, ''),
 '5.0SMDJ24A': ('Brightking 5.0SMDJ24A/TR13', 'C522681', 'SMC', .2763, ''), 'SMBJ28A': ('Littelfuse SMBJ28A', 'C178227', 'SMB', .0641, ''), '1A 63V 1206': ('JDT JFC1206-1100FS', 'C136343', '1206', .0316, ''), '1N4148W': ('Changjing 1N4148W', 'C2099', 'SOD-123', .0076, ''),
 '2x12 2.54 mm plug, underside': ('HanElectricity 2541WV-2x12P', 'C5383110', '2x12, 2.54 mm', .0543, 'fit on the UNDERSIDE'), '22uF 25V 1210': ('CCTC TCC1210X7R226K250MT', 'C49118556', '1210', .1094, ''), '22uF 10V': ('CCTC TCC0805X7R226M100FT', 'C53133025', '0805', .038, ''),
 '2.2uF 25V': (Y+' CC0805KKX7R8BB225', 'C277470', '0805', .0119, ''), '56pF C0G': (Y+' CC0603JRNPO9BN560', 'C107053', '0603', .0038, ''), '10pF C0G': (Y+' CC0603JRNPO9BN100', 'C106245', '0603', .003, ''), '10nF': (Y+' CC0603KRX7R9BB103', 'C100042', '0603', .0033, ''),
 '88.7k 1%': (U+' 0603WAF8872T5E', 'C23258', '0603', .0017, ''), '22.1k 1%': (U+' 0603WAF2212T5E', 'C25961', '0603', .0016, ''), '100k 1%': (U+' 0603WAF1003T5E', 'C25803', '0603', .0015, ''), '100k': (U+' 0603WAF1003T5E', 'C25803', '0603', .0015, ''),
 '47k': (U+' 0603WAF4702T5E', 'C25819', '0603', .0033, ''), '1.5k': (U+' 0603WAF1501T5E', 'C22843', '0603', .0015, ''), '470': (U+' 0603WAF4700T5E', 'C23179', '0603', .0018, ''), '6.8k 1206': (U+' 1206W4F6801T5E', 'C26034', '1206', .0046, ''),
 '499 0.1%': ('Fenghua TD03G4990BT', 'C666886', '0603', .019, ''), '191k 0.1%': (Y+' RT0603BRD07191KL', 'C861179', '0603', .0254, ''), '40.2k 0.1%': ('Fenghua TD03G4022BT', 'C667101', '0603', .0179, ''), '33.2k 0.1%': (Y+' RT0603BRD0733K2L', 'C705767', '0603', .0237, ''),
 'Ferrite 600R': ('Murata BLM18KG601SN1D', 'C85833', '0603', .0135, ''), 'LED red': ('Kento KT-0603R', 'C2286', '0603', .0077, 'rated to 85 C; may fade in a hot box'),
 'M12 5-pin A-coded': ('see box and wiring list', '', '5 wire pads', None, 'the M12 connector sits in the box wall'), '1x7 test pads (LIVE at panel potential)': ('no part: bare pads', '', '1x7 pads', 0, 'LIVE at panel potential'),
 'Panel + lead': ('', '', '', None, 'NOT CHOSEN: 30 A terminal or solder pad'), 'Panel - lead': ('', '', '', None, 'NOT CHOSEN: 30 A terminal or solder pad'), 'LV_BUS+ (96 V)': ('', '', '', None, 'NOT CHOSEN: 10 A terminal or solder pad'), 'LV_BUS-': ('', '', '', None, 'NOT CHOSEN: 10 A terminal or solder pad')}
key = lambda r: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', r)]
if __name__ == '__main__':
    used = {p['value'] for b in BOARD.values() for p in b.values()}
    if used != set(PARTS): sys.exit(f'no order entry: {sorted(used - set(PARTS))}; unused entries: {sorted(set(PARTS) - used)}')
    md = {}
    for b in BOARD:
        rows = {}
        for r, p in BOARD[b].items():
            e = PARTS[p['value']]; rows.setdefault((e if e[1] else p['value']), (p['value'], e, []))[2].append(r)
        rows = sorted(rows.values(), key=lambda x: -(x[1][3] or 0) * len(x[2])); tot = 0; t = ['| Qty | Value | Part | LCSC | Package | USD each | USD | Where | Note |', '| ---: | :--- | :--- | :--- | :--- | ---: | ---: | :--- | :--- |']
        with open(os.path.join(HERE, f'{b}_card_bom.csv'), 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(['Qty', 'Value', 'Manufacturer part', 'LCSC', 'Package', 'USD each at 500', 'USD total', 'Designators', 'Note'])
            for v, (mpn, code, pk, usd, note), refs in rows:
                refs.sort(key=key); c = None if usd is None else usd * len(refs); tot += c or 0
                a, s = ('unchecked', '') if usd is None else (f'{usd:.4f}', f'{c:.3f}'); w.writerow([len(refs), v, mpn or 'NOT CHOSEN', code, pk, a, s, ' '.join(refs), note])
                t.append(f"| {len(refs)} | {v} | {mpn or '**not chosen**'} | {code} | {pk} | {a} | {s} | {', '.join(refs)} | {note} |")
        n = sum(len(x[2]) for x in rows); assert n == len(BOARD[b]); t.append(f'\n**{n} parts, {len(rows)} lines, ${tot:.2f} in priced parts.**'); md[b] = '\n'.join(t); print(f'{b} card: {n} parts, {len(rows)} lines, ${tot:.2f}')
    path = os.path.join(HERE, '..', 'Solar_MPPT_BOM.md'); s = open(path, encoding='utf-8').read()
    for b, t in md.items():
        s, n = re.subn(rf'(<!-- {b} start -->\n).*?(<!-- {b} end -->)', lambda m: m[1] + t + '\n' + m[2], s, flags=re.S); assert n == 1, f'marker for {b} missing in the BOM'
    open(path, 'w', encoding='utf-8', newline='\n').write(s)
