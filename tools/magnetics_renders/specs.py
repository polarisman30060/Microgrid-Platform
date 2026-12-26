import json
S=[]
RED,BLK,COP,COP2='#c0392b','#2b2f36','#c9793a','#e0a35c'
def uu(dir,ref,title,shim,bin,bout,fl,pas,plate,rows,rods):
    S.append(dict(dir=dir,ref=ref,title=title,kind='UU',shim=shim,bin=bin,bout=bout,bh=94,fl=fl,ft=1.6,margin=8,zone=74.8,passes=pas,plate=plate,rods=rods,rows=rows))
def W(name,turns,d,ropes,turnw,side,leads,colors,layers=1,short=None,deep=1):
    return dict(k='wind',name=name,short=short or name,turns=turns,d=d,ropes=ropes,turnw=turnw,side=side,leads=leads,colors=colors,layers=layers,deep=deep)
def bar(t=0.71): return dict(k='tape',name='Barrier: 1 turn of 0.5 mm Nomex, then 3 layers of Kapton',short='Barrier',t=t,color='#d9a441')
def outer(t=0.64): return dict(k='tape',name='Outer wrap: 2 layers of Kapton, 1 of Nomex',short='Outer wrap',t=t,color='#e9dcb8')
rodsU=[[-22,-45],[-22,45],[76,-45],[76,45]]
SENSE='All windings go the same way round, from the bottom flange to the top'
uu('boost_converter','T1','Boost transformer T1 (T2 is identical)',1.52,[29,31.2],[35,37.2],[66,68],[
  W('Primary: 6 turns of 3 ropes, 40 strands each',6,3.66,3,11.2,-1,['PRI start','PRI end'],[COP,COP,COP],short='Primary, 6 turns'),bar(),
  W('Secondary: SEC1 and SEC2 side by side, 13 turns each, 22 strands',13,2.71,2,5.43,1,['SEC1 start','SEC1 end','SEC2 start','SEC2 end'],[RED,BLK],short='Secondary, 13 + 13 turns'),outer()],
  [120,110],[['Core','TDK B67345B0001X087, 2 halves'],['Shim','1.52 mm in both leg joints'],['Primary','6 turns, 3 ropes of 40 x 26 AWG, 1.5 m each'],['Secondary','13 + 13 turns, 22 x 26 AWG, 3.2 m each'],['Centre tap','SEC1 end + SEC2 start'],['Magnetising inductance','12.50 µH ± 2 %'],['Direction',SENSE]],rodsU)
uu('generator_converter','T1','Generator transformer T1',1.5,[29,31.2],[35,37.2],[66,68],[
  W('Primary: 12 turns of one rope, 60 strands',12,5.58,1,5.58,-1,['PRI start','PRI end'],[COP],short='Primary, 12 turns'),bar(),
  W('Secondary: SEC1 and SEC2 side by side, 6 turns each, 60 strands',6,5.58,2,11.16,1,['SEC1 start','SEC1 end','SEC2 start','SEC2 end'],[RED,BLK],short='Secondary, 6 + 6 turns'),outer()],
  [120,110],[['Core','TDK B67345B0001X087, 2 halves'],['Shim','1.5 mm in both leg joints'],['Primary','12 turns, 3 x 20 strands of 26 AWG, 2.5 m'],['Secondary','6 + 6 turns, 3 x 20 strands of 26 AWG, 2.0 m each'],['Centre tap','SEC1 end + SEC2 start'],['Magnetising inductance','50 µH ± 5 %'],['Direction',SENSE]],rodsU)
uu('utility_tie','T1','Utility-Tie transformer T1 (T2 is identical)',1.5,[29,31.2],[35,37.2],[68,70],[
  W('Primary: 12 turns of one rope, 60 strands',12,5.58,1,5.58,-1,['PRI start','PRI finish'],[COP],short='Primary, 12 turns'),bar(),
  W('Secondary: SEC1 and SEC2 side by side, 6 turns each, 60 strands',6,5.58,2,11.16,1,['SEC1 start','SEC1 finish','SEC2 start','SEC2 finish'],[RED,BLK],short='Secondary, 6 + 6 turns'),outer()],
  [115,98],[['Core','TDK B67345B0001X087, 2 halves'],['Shim','1.5 mm in both leg joints'],['Primary','12 turns, 3 x 20 strands of 26 AWG, 2.7 m'],['Secondary','6 + 6 turns, 3 x 20 strands of 26 AWG, 2.1 m each'],['Centre tap','SEC1 finish + SEC2 start'],['Magnetising inductance','50 µH ± 5 %'],['Direction',SENSE]],[[-24,-41],[-24,41],[71,-41],[71,41]])
uu('battery_converter','T1','Battery transformer T1',0.5,[29,31.2],[35,37.2],[72,74],[
  W('Pack winding: 4 turns of 2 ropes, 10 mm² litz',4,5.5,2,14.8,-1,['Pack start','Pack end'],[COP,COP2],short='Pack, 4 turns'),
  dict(k='tape',name='Holding tape and barrier: 2 Kapton, 1 turn of Nomex, 3 Kapton',short='Holding tape and barrier',t=.75,color='#d9a441'),
  W('Bus winding: 8 turns of one rope, 10 mm² litz',8,5.5,1,8.3,1,['Bus start','Bus end'],[RED],short='Bus, 8 turns'),outer(.6)],
  [120,110],[['Core','TDK B67345B0001X087, 2 halves'],['Shim','0.5 mm in both leg joints'],['Pack winding','4 turns, 2 ropes of 10 mm² litz, 1.5 m each'],['Bus winding','8 turns, 1 rope of 10 mm² litz, 2.5 m'],['Faces','pack leads at the front, bus leads at the back'],['Magnetising inductance','15.7 µH ± 10 % (pack side)'],['Direction',SENSE]],[[-22.5,-44],[-22.5,44],[74.5,-44],[74.5,44]])
def ee(dir,ref,title,shim,w,rows,plate,t=.14,tape='Kapton, 2 layers'):
    S.append(dict(dir=dir,ref=ref,title=title,kind='EE',shim=shim,bin=[17.7,21.7],bout=[20.3,23.6],bh=35.4,fl=[37,44],ft=1.0,margin=0,zone=33.4,passes=[w,dict(k='tape',name='Outer wrap: '+tape,short='Outer wrap',t=t,color='#d9a441')],plate=plate,rods=[[-34,0],[34,0]],rows=rows))
E0=['Core','TDK B66335G0000X187, 2 halves']; F0=['Bobbin','TDK B66252B0000M001, pins cut off']
ee('boost_converter','L_r','Boost resonant inductor L_r (one per phase)',2.0,W('Winding: 3 turns of 4 ropes, stacked 2 x 2',3,3.17,2,6.9,1,['Start','End'],[COP,COP2],deep=2,short='Winding, 3 turns'),
 [E0,F0,['Shim','start at 2.0 mm under all three legs'],['Winding','3 turns, 4 ropes of 30 x 26 AWG, 1.0 m each'],['Whole loop with T1','2.08 µH ± 1.5 %'],['Polarity','does not matter']],[80,30])
ee('generator_converter','L_r','Generator resonant inductor L_r',1.5,W('Winding: 2 layers of 4 turns, 2 ropes side by side',4,3.17,2,6.54,1,['Start','End'],[COP,COP2],layers=2,short='2 x 4 turns'),
 [E0,F0,['Shim','start at 1.5 mm under all three legs'],['Winding','8 turns in 2 layers, 2 ropes of 30 x 26 AWG, 2.0 m each'],['Between layers','1 layer of Kapton'],['Whole loop with T1','14.3 µH ± 3 %'],['Polarity','does not matter']],[80,30])
ee('utility_tie','LR1','Utility-Tie resonant coil LR1 (LR2 is identical)',1.5,W('Winding: 2 layers of 4 turns, 2 ropes side by side',4,3.17,2,6.48,1,['Start','Finish'],[COP,COP2],layers=2,short='2 x 4 turns'),
 [E0,F0,['Shim','start at 1.5 mm under all three legs'],['Winding','8 turns in 2 layers, 2 ropes of 30 x 26 AWG, 2.0 m each'],['Between layers','1 layer of Kapton'],['Coil + T1 leakage','14.3 µH ± 3 %'],['Polarity','does not matter']],[80,30])
ee('battery_converter','L_EXT','Battery series inductor L_EXT',1.9,W('Winding: 3 turns of one rope, 10 mm² litz',3,5.5,1,8.0,1,['Start','End'],[RED],short='Winding, 3 turns'),
 [E0,F0,['Shim','start at 1.9 mm under all three legs'],['Winding','3 turns, 1 rope of 10 mm² litz, 1.1 m'],['Whole loop with T1','2.6 µH ± 3 %'],['Polarity','does not matter']],[84,30],t=.2,tape='Kapton, 4 layers')
# rings. each layer: segments of (from deg, to deg, turns, colour); angle 0 = gap centre
def ring(dir,ref,title,od,id,h,stack,core,wrap,d,layers,gap,leads,rows,ropes=1,passw=None,ltape=.15):
    S.append(dict(dir=dir,ref=ref,title=title,kind='RING',od=od,id=id,h=h,stack=stack,core=core,wrap=wrap,d=d,layers=layers,gap=gap,leads=leads,rows=rows,ropes=ropes,passw=passw,ltape=ltape))
def cts(dir,ref,title,layers,gap,rows,pw,lead,col=COP):
    ring(dir,ref,title,34,20.5,12.5,1,'#6d6f73',.1,.241,layers,gap,lead,[['Core','TDK B64290L0048X087 ring, N87']]+rows,passw=pw)
one=[dict(name='200 turns in one layer',segs=[[15,345,200,COP]])]
L=['Start','End']
cts('boost_converter','CT','Boost tank current transformer CT (one per phase)',one,30,[['Winding','200 turns of 32 AWG in one layer, 11 m'],['Primary lead','the three T1 primary ropes, through once'],['Sleeving','4 kV'],['Inductance','about 110 mH ± 25 %'],['Never','run the converter with this winding unplugged']],dict(n=3,d=3.66,color=COP,name='Primary lead, once through'),L)
cts('generator_converter','CT','Generator tank current transformer CT',one,30,[['Winding','200 turns of 32 AWG in one layer, 11 m'],['Primary lead','the T1 primary rope, through once'],['Sleeving','4 kV'],['Inductance','about 110 mH ± 25 %'],['Never','run the converter with this winding unplugged']],dict(n=1,d=5.58,color=COP,name='Primary lead, once through'),L)
cts('battery_converter','CT','Battery tank current transformer CT',one,30,[['Winding','200 turns of 32 AWG in one layer, 11 m'],['Primary lead','both T1 pack start ropes, through once, together'],['Sleeving','4 kV'],['Resistance','4.8 Ω ± 15 %'],['Inductance','about 110 mH ± 25 %'],['Never','run the converter with this winding unplugged']],dict(n=2,d=5.5,color=COP,name='Pack start ropes, once through'),L)
cts('utility_tie','CT1','Utility-Tie tank current transformer CT1 (CT2 is identical)',[dict(name='Inner layer: 140 turns',segs=[[30,330,140,COP]]),dict(name='Second layer: 60 turns',segs=[[330,200,60,COP2]])],60,[['Winding','140 + 60 turns of 32 AWG, 10.5 m'],['Between layers','1 half-lapped layer of Kapton'],['Finish','brought back over the tape to the start'],['Primary lead','tank rope, one straight pass, in 4 kV sleeving'],['Inductance','112 mH ± 25 %']],dict(n=1,d=5.58,color=COP,name='Tank rope, once through'),['Start','Finish'])
KM=['Core','2 stacked Magnetics 0077735A7 rings']
ring('utility_tie','LB1','Utility-Tie boost coil LB1 (LB2 is identical)',74.09,45.29,17.5,2,'#4a4d52',.1,3.75,[dict(name='Inner layer: 26 turns, 13 each way',segs=[[180,15,13,COP],[180,345,13,RED]]),dict(name='Second layer: 14 turns, 7 each way',segs=[[15,110,7,COP],[345,250,7,RED]])],30,['Start','Finish'],[KM,['Rope','42 strands of 26 AWG, 8.8 m'],['Begin','middle of the rope at the bottom, opposite the gap'],['Then','wind each half to the gap, then back on top'],['Direction','both halves pass through the hole the same way'],['Inductance','282 µH ± 8 %, no DC current']])
ring('utility_tie','LDM','Utility-Tie line choke LDM (provisional)',74.09,45.29,17.5,2,'#4a4d52',.1,3.75,[dict(name='Inner layer: 14 turns, 7 each way',segs=[[180,15,7,COP],[180,345,7,RED]]),dict(name='Second layer: 11 turns, 5 and 6',segs=[[15,150,5,COP],[345,184,6,RED]])],30,['Start','Finish'],[KM,['Rope','2 ropes of 42 strands, 5.8 m each, kept side by side'],['Begin','middle of the ropes at the bottom, opposite the gap'],['Then','wind each half to the gap, then back on top'],['Inductance','110 µH ± 8 %, no DC current']],ropes=2)
XF='Magnetics 78908A7 ring'
ring('inverter','L1','Inverter output inductor L1 (240 V version: L2 is identical)',77.8,49.23,15.88,3,'#565a5e',.3,4.3,[dict(name='Layer 1: 28 turns',segs=[[12,336,28,COP]]),dict(name='Layer 2: 20 turns',segs=[[12,336,20,COP2]])],24,['Start','Finish'],[['Core','3 stacked '+XF+'s'],['Rope','36 strands of 26 AWG (3 x 12), 9.0 m'],['Turns','28 + 20, both layers the same way round'],['Crossover','over the gap on the outside, back to the start'],['Inductance','256 µH ± 8 %, no DC current']])
ring('inverter','L_BAL','Inverter balancer inductor L_BAL',77.8,49.23,15.88,1,'#565a5e',.3,1.38,[dict(name='Layer 1: 90 turns',segs=[[12,336,90,COP]]),dict(name='Layer 2: 74 turns',segs=[[12,336,74,COP2]])],24,['Start','Finish'],[['Core','1 '+XF],['Wire','16 AWG solid, 15.3 m'],['Turns','90 + 74, both layers the same way round'],['Finish tail','1.1 m longer: it carries on as W_IBAL'],['Inductance','995 µH ± 8 %, no DC current']])
S.append(dict(dir='inverter',ref='W_IBAL',title='Inverter balancer current-sensor winding W_IBAL',kind='WIN',rows=[['Sensor','LEM HO 50-S-0100, bought (shape simplified)'],['Wire','the 16 AWG finish tail of L_BAL, 1.1 m'],['Sleeving','PTFE, 600 V, at most 2.5 mm outside'],['Turns','10, in 2 rows of 5 through the 15 x 8 mm window'],['Direction','every turn passes through the way the arrow points'],['Test','1.0 A must move the output 160 mV']]))
json.dump(S,open('specs.json','w'),ensure_ascii=False)
print(len(S))
