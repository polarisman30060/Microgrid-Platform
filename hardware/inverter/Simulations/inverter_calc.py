"""Hand calculations behind the inverter design: losses, ripple, inductor, bus current, pre-charge, sync error.

Datasheet values are typical ones from onsemi NTH4L025N065SC1 (Rev 3), onsemi FCH023N65S3L4 and Magnetics 78908A7.
Switching loss is scaled from one datasheet point, so treat losses as +/-30%.
Run (instant, standard library only): python hardware/inverter/Simulations/inverter_calc.py
"""
import math
PI = math.pi; W = 2 * PI * 60; F = 50e3; VR = 200.; VP = 120 * math.sqrt(2); M = VP / VR
N = 2000; TH = [2 * PI * (k + .5) / N for k in range(N)]
mean = lambda f: sum(f(t) for t in TH) / N
def rms(f): return math.sqrt(mean(lambda t: f(t) ** 2))
d = lambda t: (1 + M * math.sin(t)) / 2

print('--- switch loss per leg (two switches), 50 kHz, 400 V')
RHOT = 25e-3 * 24 / 19                                       # 15 V drive, scaled to 175 C with the 18 V figures
def sic(I):
    ip = I * math.sqrt(2)
    e = lambda t: 1.3 * (35e-6 + 158e-6 * abs(ip * math.sin(t)) / 45)   # 193 uJ at 45 A; x1.3 for slower gate resistors
    return I * I * RHOT, mean(e) * F, 2 * 4.7 * 150e-9 * F * mean(lambda t: abs(ip * math.sin(t)))
for I in (20, 40):
    c, s, dt = sic(I); print(f'NTH4L025N065SC1 at {I} A rms: conduction {c:.0f} W, switching {s:.0f} W, dead time {dt:.1f} W, total {c+s+dt:.0f} W')
q = mean(lambda t: 17.9e-6 * abs(20 * math.sqrt(2) * math.sin(t)) / 37.5)
print(f'FCH023N65S3L4 at 20 A rms: body-diode recovery alone {q*400*F:.0f} W (charge scaled with current)')
print(f'  its recovery current at 1000 A/us would peak near {math.sqrt(2*17.9e-6*1e9):.0f} A at 37.5 A load; SiC part: 14 A')

print('--- inductor: 48 turns on 3 stacked Magnetics 78908A7')
n, st = 48, 3; AE, LE, AL = 221e-6 * st, .196, 37e-9 * st
sat = lambda i: 1 / (1 + (i / 123.5) ** 2.43)
for i in (0, 28.3, 60, 85): print(f'{i:5.1f} A: {n*i/LE/79.58:4.0f} Oe, {AL*n*n*sat(i)*1e6:4.0f} uH (at least {.92*AL*n*n*sat(i)*1e6:.0f})')
L = AL * n * n; pp = 2 * VR * .25 / (L * F); B = L * pp / 2 / (n * AE)
vol = 43.4 * st; print(f'ripple {pp:.1f} A p-p at zero crossing, {B*1e3:.0f} mT; core loss at most {850*(B/.1)**2*vol/1e3:.0f} W')
wl = 8.2; Rw = 1.72e-8 * 1.35 * wl / 4.64e-6      # wound length plus tails; turns and fit are in Magnetics/winding_check.py
print(f'copper 4.64 mm2, {wl} m, {Rw*1e3:.0f} mohm hot, {400*Rw:.0f} W at 20 A; fills {n*4.64/1830*100:.0f}% of the window with bare copper')
C = 10e-6; print(f'filter corner {1/(2*PI*math.sqrt(L*C)):.0f} Hz; output ripple {pp/(8*F*C):.1f} V p-p at zero crossing; capacitor current {120*W*C:.2f} A rms at 60 Hz')

print('--- current drawn from one rail by one leg, 20 A rms, unity power factor')
i = lambda t: 20 * math.sqrt(2) * math.sin(t); av = lambda t: i(t) * d(t)
dc = mean(av); a60 = 2 * mean(lambda t: av(t) * math.sin(t)) / math.sqrt(2)
print(f'average {dc:.1f} A, 60 Hz part {a60:.1f} A rms, total low-frequency {rms(av):.1f} A rms, 50 kHz part {math.sqrt(mean(lambda t: i(t)**2*d(t)*(1-d(t)))):.1f} A rms')
print(f'Variant B balanced: 60 Hz parts cancel, {math.sqrt(4*(rms(av)**2-a60**2)):.1f} A rms per rail; Variant B one leg loaded: as above')
I10 = 10e3 / 120; print(f'whole 10 kW as 120 V on one line: {I10/2:.0f} A rms at 60 Hz plus {I10/20*4.24:.0f} at 120 Hz = {math.hypot(I10/2, I10/20*4.24):.0f} A rms per bank half (bus spec says ~34); neutral {I10:.0f} A')
print(f'  60 Hz rail ripple then +/-{I10/2*math.sqrt(2)/(W*.06):.1f} V')
print('--- half-wave load: current pushed into the unloaded rail')
for nm, pk in (('1500 W heater on low', 17.7), ('20 A rms half-wave (worst for one leg)', 40.)):
    x = -pk * (1 / PI - M / 4) / 2; print(f'{nm}: {-x:.2f} A, rises {-x/.06:.0f} V/s, cancelled by {2*-x*200:.0f} W of ordinary load')

print('--- pre-charge, per rail: 100 ohm, 490 uF')
R, CP = 100, 490e-6; print(f'{200/R:.0f} A peak, within 1.5 V after {R*CP*math.log(200/1.5)*1e3:.0f} ms, {.5*CP*4e4:.0f} J; {200*200/R:.0f} W if left on a dead short; 22k bleeder: 50 V after {22e3*CP*math.log(4):.0f} s, {4e4/22e3:.1f} W')
print('--- sync')
for deg in (.1, .25, 1): print(f'{deg} deg = {deg/360/60*1e6:.1f} us: {120*math.radians(deg)/(2*(.25+.015)):.1f} A circulating between two modules with 0.25 ohm virtual resistance')
for ms in (100, 300, 1000): print(f'no pulses for {ms} ms, clocks 40 ppm apart: {40e-6*ms*1e-3*60*360:.2f} deg')
print(f'0.5% voltage-sensor mismatch: {.6/(2*.265):.1f} A; droop at 20 A: {20*.25:.0f} V')
