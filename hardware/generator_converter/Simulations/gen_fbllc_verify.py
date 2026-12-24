"""Time-domain check of the 5 kW generator converter (full-bridge LLC, 110-275 V DC to the 96 V bus).

Steps the tank equations against a stiff bus until steady, then finds the switching frequency for each load.
Generator voltages are the loaded DC values estimated for the 5 kW axial generator; none are measured yet.
"max" is the most power the tank can pass at that voltage. "floor" is a coarse estimate of the peak-gain frequency.
Not modelled: MOSFET capacitance, dead time, leakage between the two secondaries, core loss, rectifier ripple.

Run (about 30 s, needs numpy): python hardware/generator_converter/Simulations/gen_fbllc_verify.py
"""
import numpy as np
# generator DC side (loaded volts from the generator model), per engine speed
PTS=[("3600 rpm 5.0 kW",231.2,5000),("3600 rpm 2.0 kW",238,2000),("2800 rpm 3.5 kW",179.3,3500),("2800 rpm 1.5 kW",186,1500),("1800 rpm 1.8 kW",114.4,1800),("1800 rpm 0.8 kW",118.6,800)]
def sim(Vin,Vo,f,Lr,Lm,Cr,n,Vf=1.5,R=.03,cyc=140,N=600,last=20):
    f=np.asarray(f,float); dt=1/(f*N); z=np.zeros_like(f); i=z.copy();im=z.copy();v=z.copy();st=z.copy()
    Vc=n*(Vo+Vf); q=z.copy();i2=z.copy();pk=z.copy();vp=z.copy();sw=z.copy();mpk=z.copy();qin=z.copy()
    for c in range(cyc):
        rec=c>=cyc-last
        for k in range(N):
            s=1. if k<N//2 else -1.
            u=s*Vin-v-R*i
            off=u*Lm/(Lr+Lm)
            st=np.where(st==0,np.where(off>=Vc,1.,np.where(off<=-Vc,-1.,0.)),st)
            on=st!=0
            vm=np.where(on,st*Vc,off)
            i=i+(u-vm)/Lr*dt; im=im+vm/Lm*dt; v=v+i/Cr*dt
            d=i-im; end=on&(d*st<=0)
            i=np.where(end,im,i); im=np.where(~on,i,im)
            st=np.where(end,0.,st)
            if rec:
                q+=np.abs(i-im)*dt; i2+=i*i; pk=np.maximum(pk,abs(i)); vp=np.maximum(vp,abs(v)); mpk=np.maximum(mpk,abs(im))
                if k==N//2-1: sw+=i/last
    T=last/f; Io=n*q/T
    return dict(P=Io*Vo,Irms=np.sqrt(i2/(last*N)),Ipk=pk,Vcp=vp,Isw=sw,Impk=mpk)

from concurrent.futures import ProcessPoolExecutor
def solve(a):
    nm,V,P,Vo,Lr,Lm,Cr,n,tag=a; fr=1/(2*np.pi*np.sqrt(Lr*Cr))
    f=np.linspace(.42,3.4,60)*fr; p=sim(V,Vo,f,Lr,Lm,Cr,n,cyc=70,N=300,last=8)['P']; j=int(np.argmax(p)); mx=p[j]; fp=f[j]
    if mx<P: return tag,nm,Vo,None,mx,fp
    k=j
    while k<len(f)-1 and p[k]>P:k+=1
    lo,hi=f[k-1],f[k]
    if p[k]>P: return tag,nm,Vo,'burst',mx,fp
    for _ in range(3):
        g=np.linspace(lo,hi,9); q=sim(V,Vo,g,Lr,Lm,Cr,n,cyc=110,N=400,last=10)['P']
        m=next((i for i in range(1,9) if q[i]<P),8); lo,hi=g[m-1],g[m]
    r=sim(V,Vo,[(lo+hi)/2],Lr,Lm,Cr,n); return tag,nm,Vo,((lo+hi)/2,{x:float(y[0]) for x,y in r.items()}),mx,fp
if __name__=="__main__":
    Lr,Lm,Cr,n=14.3e-6,50e-6,.75e-6,2.; J=[]
    X=PTS+[("3600 cold idle 300 W",256,300),("3600 rpm 5.5 kW",230,5500)]
    for nm,V,P in X:
        for Vo in (91.2,96,100.8): J.append((nm,V,P,Vo,Lr,Lm,Cr,n,'nominal'))
    J.append(("1800 rpm 1.8 kW",114.4,1800,104,Lr,Lm,Cr,n,'nominal'))
    for t,a,b,c in (('loose Lr+15 Lm-15 Cr+5',1.15,.85,1.05),('tight Lr-15 Lm+15 Cr-5',.85,1.15,.95)):
        for nm,V,P,Vo in (("3600 rpm 5.0 kW",231.2,5000,96),("3600 rpm 5.0 kW",231.2,5000,91.2),("2800 rpm 3.5 kW",179.3,3500,100.8),("1800 rpm 1.8 kW",114.4,1800,100.8)):
            J.append((nm,V,P,Vo,Lr*a,Lm*b,Cr*c,n,t))
    with ProcessPoolExecutor(4) as e:
        for tag,nm,Vo,r,mx,fp in e.map(solve,J):
            if r is None or r=='burst': print(tag,'|',nm,Vo,r,f"max {mx:.0f}"); continue
            f,g=r; print(f"{tag} | {nm} bus {Vo}: f={f/1e3:.1f}k floor={fp/1e3:.1f}k max={mx/1e3:.1f}kW Irms={g['Irms']:.1f} Ipk={g['Ipk']:.1f} Isw={g['Isw']:.1f} Vc={g['Vcp']:.0f} B={(Vo+1.5)/(4*f*6*840e-6)*1e3:.0f} P={g['P']:.0f}")
