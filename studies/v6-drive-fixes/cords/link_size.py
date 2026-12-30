"""Sizing for the V6 cords, weak links and length setting. mm, N, N mm, deg. One process, a few minutes.
Run: python -B link_size.py    (writes link_size.txt next to this file)
Final version by the checking lead. Everything is CALCULATED. Tags: [M] measured from STL  [S] sourced (design.md)  [A] assumed
[J] taken from another V6 job (stow: catch 0.41 to 0.45 N at Z40; lock: pin drag 0.66 / 1.66 N mm per leg).
Friction, drag and the drum model come unchanged from servo-drive/torque/drive_budget.py; the radii are changed for 0.2 braid.
"""
import os, io, contextlib
from pathlib import Path
from math import *
import numpy as np
HERE=Path(__file__).resolve().parent
T=HERE.parents[1]/'Astros - SG90 recovery'/'servo-drive'/'torque'
src=(T/'drive_budget.py').read_text(encoding='utf-8-sig').split("# ================================================================ STOW + BREAKAWAY")[0]
src=src.replace("open(here/'results.txt','w',encoding='utf8')","open(os.devnull,'w')").replace("def save(name,rows):","def save(name,rows):\n    return\ndef _old(name,rows):")
_f=str(T/'drive_budget.py'); D={'__file__':_f,'os':os}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,_f,'exec'),D)
# ---------------------------------------------------------------- the design (same numbers as design.md and AstrosCordLink.fs)
BRAID=0.2; RH=4.5+BRAID/2; R=7.3+BRAID/2                 # [M] hub 4.5, drum 7.3
LINK=8.5; HOOK=22.5                                      # hook to hook, height of the lower hook
RATED=1.13*9.80665; LINE='fluorocarbon 0.12, 2.5 lb, 1.13 kg'
ACC_F=(6.0,9.5); ACC_K=(6.,14.)                          # accepted break load and stiffness
PROOF=0.50*9.80665                                       # proof load
W=0.250*9.80665; SET,FLY=93.,94.5                        # setting weight; servo angle while setting, and in flight
D['RH']=RH; D['RD']=R
TRAVEL=RH*radians(135); K_BRAID=33.                      # [A] torque study figure for the braid
FOOT,EDGE=.92,.90                                        # [A] tension kept past the taped foot, and past the hole edge (41 deg)
RELAX=.15                                                # [A] link relaxation
LOCK={'nominal':.66,'adverse':1.66}                      # [J]
CATCH=(('band low',.41),('band high',.45),('band high, then 0.15 closer',.509),('never tuned, strongest',.629))   # [J] N at Z40
STALL={'clone':103.0,'book SG90':154.5,'SG92R':214.5}
CASE=D['CASE']; CASE['worn']=dict(CASE['adverse'],fric=3.,muf=.45,muh=.45); LOCK['worn']=1.66   # dirty or worn hinge [A]
out=open(HERE/'link_size.txt','w',encoding='utf8')
def say(*a):
    s=' '.join(str(x) for x in a); print(s,flush=True); out.write(s+'\n')
ser=lambda k: 1/(1/k+1/K_BRAID)
# magnet pull against gap, scaled from the stow job's own table (gap mm: N)
GAPS=np.array([1.5,1.65,1.8,1.95,2.1,2.25,2.4,3.,4.,6.,8.]); PULLS=np.array([.59,.52,.46,.41,.37,.33,.29,.19,.10,.03,.0])
def catch(F0,d):
    g0=np.interp(-F0,-PULLS,GAPS) if F0<=.59 else 1.5-(F0-.59)/.47
    f=np.where(d>39,0,np.interp(g0+29.5*np.sin(np.radians(np.minimum(d,40))),GAPS,PULLS)); f[0]=F0; return f*29.5
STATE={'F':(0,0,0)}
def resist(leg,c,v,spring,detent,pan):
    d=np.arange(0,135.01,.1); m=np.array([D['swing'](c,v,x,spring,pan) for x in d])
    return d,m+(catch(STATE['F'][leg.idx],d) if STATE['F'][leg.idx] else 0)
D['resist']=resist

say('1 GEOMETRY  drum %.2f, hub %.2f (0.2 braid): cord travel %.2f mm, taut servo angle %.1f deg; %.0f deg winds %.2f mm, %.1f deg winds %.2f mm'%(R,RH,TRAVEL,degrees(TRAVEL/R),SET,R*radians(SET),FLY,R*radians(FLY)))
need={cn:(max(D['swing'](CASE[cn],15.,d) for d in np.arange(125,135.1,1))+LOCK[cn])/RH/D['eta'](CASE[cn]) for cn in CASE}
rel={(cn,f):(D['swing'](CASE[cn],15.,0)+LOCK[cn]+f*29.5)/RH/D['eta'](CASE[cn]) for cn in CASE for _,f in CATCH}
say('  cord force needed over the last 10 deg at 15 m/s, lock pin drag included: '+', '.join('%s %.2f N'%i for i in need.items()))
say('  cord force that opens the catch (all of these are NORMAL openings, the link must survive them):')
for nm,f in CATCH: say('    %-29s %.3f N at Z40: nominal %.2f, adverse %.2f, worn %.2f N | adverse servo peak %.0f N mm (%s) | margin of a %.1f N link %.2f adverse, %.2f worn'%(nm,f,rel['nominal',f],rel['adverse',f],rel['worn',f],3*R*rel['adverse',f],', '.join('%s %.2fx'%(s,x/3/R/rel['adverse',f]) for s,x in STALL.items()),ACC_F[0],ACC_F[0]/rel['adverse',f],ACC_F[0]/rel['worn',f]))
TOP=rel['adverse',.45]; DRIFT=rel['adverse',.509]

say('\n2 LINK  one strand, a loop at each end, %.1f hook to hook; about %.1f single strand between knots, the doubled loops add 1.8 of stretch length'%(LINK,LINK-5+.1))
rng=np.random.default_rng(1); n=200000
def link(name,rated,length,eta=(.6,.85),el=(.18,.30)):
    F=rng.normal(rated,.05*rated,n); L=rng.uniform(length-5.6,length-4.2,n)+1.8
    kn=np.minimum(rng.uniform(*eta,n),rng.uniform(*eta,n)); B=F*kn; k=F/(rng.uniform(*el,n)*L)
    p=lambda x: '%.1f / %.1f / %.1f'%tuple(np.percentile(x,[2.5,50,97.5]))
    say('  %-36s knots %.2f-%.2f: break N %s | stiffness N/mm %s | below %.1f: %.0f %%, above %.1f: %.0f %%, below %.2f N (band high + drift): %.1f %%'%(name,*eta,p(B),p(k),ACC_F[0],100*(B<ACC_F[0]).mean(),ACC_F[1],100*(B>ACC_F[1]).mean(),DRIFT,100*(B<DRIFT).mean()))
say('  2.5 / 50 / 97.5 percent points')
link('OLD: fluorocarbon 0.10, 0.91 kg, 9 long',.91*9.80665,9.)
link('NEW: '+LINE,RATED,LINK); link('NEW, poor knot',RATED,LINK,(.5,.6))
link('one size up: 0.14, 3 lb, 1.36 kg',1.36*9.80665,LINK); link('one size up, poor knot',1.36*9.80665,LINK,(.5,.6))
say('  proof load %.2f N: %.2f x the adverse force at the top of the catch band, %.2f x after 0.15 drift, %.0f %% of the weakest accepted link'%(PROOF,PROOF/TOP,PROOF/DRIFT,100*PROOF/ACC_F[0]))
say('  room for the lower braid loop to move before the hole edge %.2f; worst accepted link (%.1f N, %.0f N/mm) moves %.2f from the set pull'%(HOOK-1.6-18.871,ACC_F[1],ACC_K[0],(ACC_F[1]-W)/ACC_K[0]))
say('  nylon check, patent US4459337 example A, 0.33 line [S]: stretch stiffness up to 1/3 of break load %.0f MPa at 50 %% RH, %.0f after 2 h in water (%.0f %%); initial modulus 1421 to 705; strength %.0f %%'%(669/3/.116,555/3/.104,100*(555/3/.104)/(669/3/.116)-100,100*555/669-100))

T1=W*FOOT*EDGE*(1-RELAX)                                 # typical pull at the setting angle, link relaxed
def sim(cn,kl,F,errs=(0,0,0),jam=None,fuse=1e9,cmd=FLY,step=.1,T0=T1):
    k=ser(kl); s=R*radians(SET)-TRAVEL-T0/k
    legs=[D['Leg'](R,s,k,0,err=errs[i],jam=jam if i==0 else None,fuse=fuse) for i in range(3)]
    for i,l in enumerate(legs): l.idx=i
    STATE['F']=F if isinstance(F,tuple) else (F,)*3
    return D['run'](legs,CASE[cn],15.,(LOCK[cn],0),0,False,theta_max=cmd,step=step),[l.broken for l in legs],s
say('\n3 NORMAL OPENING, cords set with 250 g at %.0f deg, flown to %.1f deg, catch 0.45 N, adverse'%(SET,FLY))
say('  link k | slack stowed | peak cord N | peak torque N mm | end torque | all home at | end cord N')
for kl in (6,8.5,14):
    o,_,s=sim('adverse',kl,.45,step=.05); say('  %4.1f   | %.2f mm | %.2f | %.1f | %.1f | %.1f deg | %.2f'%(kl,s,o[:,5:8].max(),o[:,1].max(),o[-1,1],D['first_done'](o),o[-1,5]))
o,_,s=sim('adverse',8.5,.45,errs=(.08,0,0)); say('  one cord 0.08 long: peak cord %.2f, peak torque %.1f, home at %.1f deg'%(o[:,5:8].max(),o[:,1].max(),D['first_done'](o)))
o,_,s=sim('adverse',8.5,.45,errs=(-.08,0,0)); say('  one cord 0.08 short: peak cord %.2f, end cord %.2f N'%(o[:,5:8].max(),o[-1,5]))

say('\n4 SETTING ERROR, sampled. Per cord after the weights come off')
N=200000; kl=rng.uniform(7,11,(N,1))*rng.uniform(.85,1.15,(N,3)); k=ser(kl)
fr=rng.uniform(-.10,.10,(N,3)); slip=rng.uniform(0,.06,(N,3)); db=rng.uniform(-.055,.055,(N,1))      # [A] [A] [C half a 10 us step]
raw=W*FOOT*EDGE*(1+fr)/k; set_=raw*(1-RELAX)-slip+db; mm=raw-slip; mm=mm.max(1)-mm.min(1)
extra=R*radians(FLY-SET); Ts=np.maximum(set_*k,0); Tf=np.maximum((set_+extra)*k,0); q=lambda x:'%.2f / %.2f / %.2f'%tuple(np.percentile(x,[2.5,50,97.5]))
say('  pull at %.0f deg: %s N (2.5/50/97.5 %%); under the adverse need %.2f N: %.0f %% <- why flight goes %.1f deg further (%.2f mm more cord)'%(SET,q(Ts),need['adverse'],100*(Ts<need['adverse']).mean(),FLY-SET,extra))
say('  pull at %.1f deg: %s N; under %.2f N: %.1f %%; largest %.2f N against %.2f N at catch release'%(FLY,q(Tf),need['adverse'],100*(Tf<need['adverse']).mean(),np.percentile(Tf,99.9),TOP))
say('  cord that can still be lost or be too long before a leg stops short, adverse: %s mm'%q((Tf-need['adverse'])/k))
say('  length spread longest to shortest: median %.3f, 95 %% %.3f mm, over 0.08 in %.0f %% of builds'%(*np.percentile(mm,[50,95]),100*(mm>.08).mean()))
touch=SET-np.degrees((set_-.27/k)/R)                     # bench: only light friction, 0.27 N, holds the leg back
sp=touch.max(1)-touch.min(1); say('  servo angle at which a leg first touches its stop on the bench: %s deg; spread between legs %s deg; all three by 93.0 in %.1f %%, spread over 1.0 deg in %.1f %%'%(q(touch),q(sp),100*(touch.max(1)<=93).mean(),100*(sp>1).mean()))
say('  servo holds %.0f N mm at the end of travel (typical)'%(3*R*np.median(Tf)))
slack=R*radians(SET)-TRAVEL-Ts/k; say('  slack when stowed: %s mm; with hub +/-0.2 and drum +/-0.1 print error the middle value moves %.2f to %.2f'%(q(slack),np.median(slack)-.1*radians(SET)-.2*radians(135),np.median(slack)+.1*radians(SET)+.2*radians(135)))

say('\n5 ONE LEG JAMMED, adverse, catch 0.45 N, command %.1f deg'%FLY)
for kl in (6,8.5,14):
    for F in ACC_F:
        r=[]; pk=0; sd=0
        for j in (0,45,90,110,120,125,130):
            o,b,_=sim('adverse',kl,.45,jam=j,fuse=F); pk=max(pk,o[:,1].max()); sd=max(sd,o[:,8].max())
            r.append('%d %s%s'%(j,'broke' if b[0] else 'held','' if (o[-1,3:5]>=134.95).all() and not (b[1] or b[2]) else ' OTHERS NOT HOME'))
        say('  link %4.1f N/mm, breaks %.1f N: %s | peak torque %.0f | side pull on the shaft up to %.1f N'%(kl,F,', '.join(r),pk,sd))

end=R*radians(FLY)-(7.0+HOOK-22+3.3)
say('\n6 LOOSE END  hub 45 deg point to link hook %.1f mm; drum winds at most %.1f. Jam at 0: braid end stops %.1f mm round the hub, %.1f mm short of the hub bottom'%(10.3+HOOK-22,R*radians(FLY),end,RH*radians(135)-end))

say('\n7 ARM STRENGTH  plain 6 x 5 at Z15 = 1.00. Foot load at Z46, bending in the swing plane')
def sect(z):
    y=np.linspace(-3,3,241); x=np.linspace(25.5,30.5,201); X,Y=np.meshgrid(x,y); m=np.ones_like(X,bool)
    if 18.5<z<32.5: m&=~((abs(Y)<.8)&(X<26.7))
    t=(z-10.5-4.35*sqrt(.5))/sqrt(.5); xc=28+4.35*sqrt(.5)-t*sqrt(.5)
    if t>-1: m&=~((((X-xc)*sqrt(.5))**2+Y**2<.65**2)&(X>25))
    if abs(z-33.9)<.8: m&=~((abs(Y)<sqrt(max(.8**2-(z-33.9)**2,0)))&(X<29.6))
    A=m.sum(); c=(X*m).sum()/A; I=((X-c)**2*m).sum(); return I/max(30.5-c,c-25.5)
Z0=(np.ones((241,201))*((np.linspace(25.5,30.5,201)-28)**2)).sum()/2.5
for z in (15,18.8,25,33.9): say('  Z%.1f section %.2f of plain, stress %.2f'%(z,sect(z)/Z0,(46-z)/31*Z0/sect(z)))
out.close()
