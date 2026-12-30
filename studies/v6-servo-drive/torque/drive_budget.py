"""One SG90, three legs: travel, torque, jam, side load, power, time.  mm, N, N mm, deg.
Python 3 + NumPy. Single thread. Reads ../../../Astros - Passive drag study/hinge.csv only.
[M] measured from project CAD/STL, [S] sourced on the web, [A] assumption to be bench tested.
"""
from math import *
from pathlib import Path
import csv, sys
import numpy as np
here=Path(__file__).resolve().parent
proj=here.parents[2]
log=open(here/'results.txt','w',encoding='utf8')
def say(*a):
    s=' '.join(str(x) for x in a); print(s); log.write(s+'\n')
def save(name,rows):
    with open(here/name,'w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader()
        for r in rows: w.writerow({k:(round(v,4) if isinstance(v,float) else v) for k,v in r.items()})
G=9.80665; KGCM=98.0665
# ---------------------------------------------------------------- PASS MARKS (fixed first)
PASS_TORQUE=2.0      # clone stall at sagged voltage / worst servo demand
PASS_TRAVEL=10.      # deg spare in usable servo range
PASS_STOW=2.0        # holding moment / 20 g moment, any direction, power off
PASS_LOCK_DEG=1.013  # [M] lock socket window, index_tolerance.csv
# ---------------------------------------------------------------- GEOMETRY [M]
RH=4.7; RD=7.5; TRAVEL=RH*radians(135); WRAP=radians(25); RPIN=1.0
PIVOT_FOOT=36.6; ARM_W=6.
MASS=1.6051e-3; CG=14.468            # leg+sole+magnet, loading.log
DETENT_ARM=31.5                      # z42 on the arm, above hinge z10.5
BRAKE_ARM=29.5                       # brake release pin z40
# ---------------------------------------------------------------- SERVO
STALL_BOOK=1.8*KGCM                  # [S] common datasheet value, 4.8 V
STALL_CLONE=1.2*KGCM                 # [S] lowest published SG90 value, 4.8 V
V_SAG=4.2; V_LIPO=3.3                # [A] drooping 5 V boost; 1S LiPo wired direct (out of spec)
USABLE=160.                          # [S] lowest reported 500-2400 us travel
def stall(v,base=STALL_CLONE): return base*v/4.8
AVAIL=stall(V_SAG); LIMIT=AVAIL/PASS_TORQUE
say('Available torque N mm: book 4.8 V %.0f | clone 4.8 V %.0f | clone 4.2 V %.0f (pass limit %.1f) | clone 3.3 V %.0f'%(STALL_BOOK,STALL_CLONE,AVAIL,LIMIT,stall(V_LIPO)))
# ---------------------------------------------------------------- LOADS
hinge={}
for r in csv.DictReader(open(proj/'Astros - Passive drag study'/'hinge.csv')):
    hinge.setdefault(float(r['speed_m_s']),[]).append((float(r['angle_deg']),-float(r['opening_moment_Nmm'])))
def panels(v,deg):                    # V4 brake panels on the legs. V5 arms carry none [M, STL Y extent +-3]
    a=np.array(hinge[v]); return np.interp(deg,a[:,0],a[:,1])
def bare(v,deg,cn):                   # strip theory, 6 mm arm r 4.5-36.6, plus 45 deg foot pad
    t=radians(deg); q=.5*1.225*v*v*1e-6
    return q*cn*ARM_W*(PIVOT_FOOT**2-4.5**2)/2*sin(t)**2+q*cn*36*cos(t-radians(135))**2*PIVOT_FOOT*(deg>45)
CASE={'nominal':dict(muf=.15,muh=.20,fric=.5,tip=.15,cn=1.2,grav=+1,pan=1.0,det=1.18,brk=.8*2*.15*BRAKE_ARM),
      'adverse':dict(muf=.30,muh=.35,fric=2.,tip=.30,cn=1.8,grav=-1,pan=1.25,det=1.36,brk=1.2*2*.25*BRAKE_ARM)}
M20=MASS*20*G*CG; HOLD=PASS_STOW*M20
say('20 g lateral moment per leg %.2f; axial 20 g %.4f; required hold %.2f N mm = %.2f N at the foot detent'%(M20,MASS*20*G*8.4e-3,HOLD,HOLD/DETENT_ARM))
def eta(c): return exp(-c['muf']*WRAP)*(1-c['muh']*RPIN/RH)
for n,c in CASE.items(): say(n,'cord path efficiency %.3f (fairlead capstan %.3f, hinge bearing %.3f), brake pin drag on leg 01 %.1f N mm'%(eta(c),exp(-c['muf']*WRAP),1-c['muh']*RPIN/RH,c['brk']))
def swing(c,v,deg,spring=(0.,0.),pan=False):
    """moment opposing opening while moving. spring=(M0,per rad), + closes, - opens."""
    m=c['fric']+c['tip']+bare(v,deg,c['cn'])-c['grav']*MASS*G*CG*sin(radians(deg))+spring[0]+spring[1]*radians(deg)
    return m+(c['pan']*panels(v,deg) if pan else 0)
# ================================================================ 1 TRAVEL
say('\n1 TRAVEL')
say('cord travel %.3f mm, taut servo angle %.1f deg at R7.5, cord error to leg error %.1f deg/mm'%(TRAVEL,degrees(TRAVEL/RD),degrees(1/RH)))
say('cord mismatch that uses the whole lock window: +-%.3f mm'%(RH*radians(PASS_LOCK_DEG)))
say('10 us dead band = %.2f deg servo = %.3f mm cord = %.1f deg leg'%(10*160/1900,radians(10*160/1900)*RD,degrees(radians(10*160/1900)*RD/RH)))
# ================================================================ 2 MOVING TORQUE, present geometry
say('\n2 MOVING TORQUE, three legs, R7.5 / R4.7')
SPR={'no spring':(0,0),'closing 0.5+0.5/rad (V5 notes)':(.5,.5),'closing 1+1/rad':(1.,1.),'opening 2 N mm':(-2.,0)}
rows=[];curve=[]
for cn,c in CASE.items():
    for sn,s in SPR.items():
        for pan in (False,True):
            for v in (10.,12.5,15.):
                d=np.arange(0,135.1,1)
                m=np.array([swing(c,v,x,s,pan) for x in d]); i=m.argmax()
                q=max(3*max(m.max(),0)/RH*RD/eta(c),.01)
                rows.append(dict(case=cn,spring=sn,leg_panels=pan,v=v,peak_leg_Nmm=float(m[i]),at_deg=float(d[i]),end_Nmm=float(m[-1]),cord_N=float(m[i]/RH),servo_Nmm=float(q),margin_4p2V=float(AVAIL/q),margin_3p3V=float(stall(V_LIPO)/q),margin_book=float(STALL_BOOK/q)))
        for x in range(0,136,5): curve.append(dict(case=cn,spring=sn,deg=x,**{f'leg_{v}':float(swing(c,v,x,s)) for v in (10.,12.5,15.)}))
save('moving_budget.csv',rows); save('moving_curves.csv',curve)
for r in rows:
    if r['case']=='adverse' or r['spring']=='no spring': say('%-8s %-31s panels %-5s %4.1f m/s peak %.2f at %3.0f deg, servo %.1f, margin 4.2V %.2f 3.3V %.2f'%(r['case'],r['spring'],r['leg_panels'],r['v'],r['peak_leg_Nmm'],r['at_deg'],r['servo_Nmm'],r['margin_4p2V'],r['margin_3p3V']))
# ================================================================ QUASI-STATIC DRUM MODEL
class Leg:
    def __init__(s,R,slack,k,brake=0.,jam=None,fuse=1e9,err=0.): s.R,s.slack,s.k,s.brake,s.jam,s.fuse=R,slack+err,k,brake,jam,fuse; s.phi=0.;s.T=0.;s.broken=False
def resist(leg,c,v,spring,detent,pan):
    d=np.arange(0,135.01,.1)
    m=np.array([swing(c,v,x,spring,pan) for x in d])
    m=m+detent*np.clip(1-d/2.,0,1)+leg.brake*np.where(d<4.,1,0)     # detent fades in 2 deg, eye clears at 4 deg
    return d,m
def run(legs,c,v=15.,spring=(0,0),detent=0.,pan=False,theta_max=100.,cap=1e9,step=.1):
    """Sweep the drum. Each cord is a spring k; a leg moves on when cord moment beats resistance."""
    e=eta(c); tab=[resist(l,c,v,spring,detent,pan) for l in legs]; out=[]
    for th in np.arange(0,theta_max+1e-9,step):
        Q=0
        for l,(d,m) in zip(legs,tab):
            if l.broken: l.T=0; continue
            pull=radians(th)*l.R-l.slack
            stopat=135. if l.jam is None else l.jam
            i=int(round(l.phi*10)); T=max(0,l.k*(pull-RH*radians(d[i])))
            while T*RH*e>m[i] and d[i]<stopat-1e-6:
                i+=1; T=max(0,l.k*(pull-RH*radians(d[i])))
            l.phi=float(d[i]); l.T=T
            if T>l.fuse: l.broken=True; l.T=T
            Q+=l.T*l.R
        F=[l.T for l in legs]
        side=hypot(F[0]-.5*F[1]-.5*F[2],sqrt(3)/2*(F[1]-F[2]))
        out.append((th,Q,*[l.phi for l in legs],*F,side))
        if Q>cap: break
    return np.array(out)
def first_done(o): 
    ok=(o[:,2:5]>=134.99).all(1); return o[ok.argmax(),0] if ok.any() else nan
# ================================================================ STOW + BREAKAWAY
say('\n2b BREAKAWAY with a stow detent of 2.0x at 20 g (nominal +18 %, adverse +36 % on the minimum)')
KC=20.
brk={}
opt=[]
def design(name,R,slack,k,brakecase,c,cn,err=(0,0,0),detent=True,extra=0.):
    legs=[Leg(R[i],slack[i],k,brakecase if i==0 else 0,err=err[i]) for i in range(3)]
    o=run(legs,c,detent=HOLD*c['det'] if detent else 0)
    end=first_done(o)
    use=o[o[:,0]<=end+extra+1e-6] if end==end else o
    before=o[o[:,0]<=(end if end==end else 1e9)]
    r=dict(design=name,case=cn,k=k,brake_drag=brakecase,done_deg=float(end),cmd_deg=float(end+extra),peak_open_Nmm=float(before[:,1].max()),at_deg=float(before[before[:,1].argmax(),0]),end_Nmm=float(use[-1,1]),peak_all=float(use[:,1].max()),margin=float(AVAIL/use[:,1].max()),max_cord_N=float(use[:,5:8].max()),max_side_N=float(use[:,8].max()),max_lag_deg=float((use[:,2:5].max(1)-use[:,2:5].min(1)).max()))
    opt.append(r); return r,o
def show(r): say('%-44s %-7s k%4.0f open peak %.1f @%.0f, end %.1f, margin %.2f, all home %.1f deg, cord max %.1f N, side %.1f N, lag %.1f deg'%(r['design'],r['case'],r['k'],r['peak_open_Nmm'],r['at_deg'],r['end_Nmm'],r['margin'],r['done_deg'],r['max_cord_N'],r['max_side_N'],r['max_lag_deg']))
OVER=1.0  # deg command past the last leg home, one dead band
for cn,c in CASE.items():
    show(design('present, no stow hold, no brake pin',(7.5,)*3,(0,)*3,KC,0,c,cn,detent=False,extra=OVER)[0])
    show(design('present, no stow hold, brake pin',(7.5,)*3,(0,)*3,KC,c['brk'],c,cn,detent=False,extra=OVER)[0])
    show(design('present + detents, all at once',(7.5,)*3,(0,)*3,KC,c['brk'],c,cn,extra=OVER)[0])
LOWBRK=1.2*2*.15*BRAKE_ARM  # polished steel pin, waxed eye, hoop <=1.2 N
say('brake pin drag with polished pin and waxed eye (mu 0.15, 1.2 N): %.1f N mm'%LOWBRK)
end=radians(degrees(TRAVEL/7.5))
def stag(R): return tuple(r*end-TRAVEL for r in R)
best=None; scan=[]
for r2 in (7.5,7.6,7.7,7.8,7.9,8.0):
    for r3 in (7.5,7.6,7.8,7.9,8.0,8.1,8.2,8.4):
        if r3<r2: continue
        for k in (3,5,8,10,15,20,30):
            R=(7.5,r2,r3)
            w=0
            for err in ((0,0,0),(.08,0,-.08),(-.08,0,.08),(0,.08,-.08),(-.08,.08,.08)):
                legs=[Leg(R[i],stag(R)[i],k,LOWBRK if i==0 else 0,err=err[i]) for i in range(3)]
                o=run(legs,CASE['adverse'],detent=HOLD*CASE['adverse']['det'],step=.25,theta_max=100)
                e=first_done(o); u=o[o[:,0]<=e+OVER+1e-6] if e==e else o
                w=max(w,u[:,1].max() if e==e else 999)
            scan.append(dict(R2=r2,R3=r3,k=k,worst_Nmm=float(w),margin=float(AVAIL/w)))
save('stagger_scan.csv',scan)
for s in sorted(scan,key=lambda x:x['worst_Nmm'])[:8]: say('scan',s)
b=min((s for s in scan if s['R3']<=8.0),key=lambda x:x['worst_Nmm']); say('best with R3<=8.0',b)
save('design_options.csv',opt)
# ================================================================ 3 JAMS on present geometry
say('\n3 JAM / FEWER LEGS (present R7.5, cord 20 N/mm, adverse, 15 m/s, no detent)')
jam=[]
for n in (3,2,1):
    q=n*max(swing(CASE['adverse'],15.,x) for x in range(136))/RH*RD/eta(CASE['adverse']); say(n,'legs moving: %.1f N mm, margin %.2f'%(q,AVAIL/q))
for j in (0,45,90,134):
    for k in (1,3,20):
        legs=[Leg(7.5,0,k,jam=j if i==1 else None) for i in range(3)]
        o=run(legs,CASE['adverse'],theta_max=120,cap=AVAIL)
        r=dict(jam_deg=j,k=k,stall_at_servo_deg=float(o[-1,0]),free_leg_deg=float(o[-1,2]),jam_cord_N=float(o[-1,6]),free_legs_home=bool(o[-1,2]>=134.9 and o[-1,4]>=134.9),torque=float(o[-1,1]))
        jam.append(r); say(r)
save('jam.csv',jam)
s=TRAVEL
say('floating (whippletree) drum, one leg jammed at 0: drum rotation %.1f mm at rim, lateral float needed %.2f mm'%(2*s/3,2*s/3))
say('float needed to equalise a cord error e: 2/3 e, so 0.2 mm error needs %.2f mm'%(.4/3))
say('series spring for a leg jammed at 0 must stretch %.1f mm; with 5 N start and 81 N mm total its rate <= %.2f N/mm'%(s,(LIMIT*1.5/7.5-5-2*1.0)/s))
# ================================================================ PIN ENGAGEMENT
say('\n2c LOCK PIN')
Br=1.38; mu0=4e-7*pi
def B(z,Rm=1.,L=1.): return Br/2*((z+L)/hypot(Rm,z+L)-z/hypot(Rm,z))
for z in (2.8,1.8,.8,.5):
    b_=B(z); say('magnet gap %.1f mm: B %.3f T, pull on 1.5 mm pin %.4f to %.4f N (flux gain 1 to 3); pin weight %.4f N, friction at 20 g up to %.4f N'%(z,b_,b_*b_*pi*.75e-3**2/(2*mu0),(3*b_)**2*pi*.75e-3**2/(2*mu0),1.2065e-4*G,1.2065e-4*20*G))
d,D,n=.15,2.5,3.; kp=77000*d**4/(8*D**3*n)
say('proposed conical pin spring wire 0.15, mean dia 2.5, 3 turns: %.3f N/mm; free 3.9 -> %.2f N withdrawn (0.9 long), %.2f N engaged (2.9)'%(kp,kp*3.0,kp*1.0),'shear MPa %.0f'%(8*kp*3*D/(pi*d**3)*1.1))
# ================================================================ 4b LANDING
say('\n4b LANDED')
lev=(36.6-2)*sin(radians(45))
for g,lab in ((1,'resting'),(5,'5 g'),(20,'20 g')):
    F=.320*G*g/3; m=F*lev; p=m/sqrt(8); say('%s, equal share: foot %.1f N, hinge %.0f N mm, lock pin %.0f N, pin shear %.0f MPa, socket bearing %.0f MPa'%(lab,F,m,p,p/(pi*.75**2),p/(1.5*1.9)))
v=10.45; say('stop from %.2f m/s in 20 mm = %.0f g'%(v,v*v/2/.02/G))
# ================================================================ 4 POWER, 5 TIME
say('\n4 POWER / 5 TIME')
W0=radians(60)/.12  # [S] no load, 4.8 V
for lab,V,Q in (('nominal',4.8,None),('adverse',4.2,None)):
    c=CASE['nominal' if lab=='nominal' else 'adverse']; t=0;E=0;pk=0;im=0
    for x in np.arange(0,89.0,.5):
        leg=min(135,x*RD/RH); q=3*max(0,swing(c,15.,leg))/RH*RD/eta(c)+(20 if x<4 and lab=='adverse' else 0)
        w=W0*V/4.8*max(.05,1-q/stall(V)); dt=radians(.5)/w; t+=dt; E+=q*1e-3*radians(.5); pk=max(pk,q*1e-3*w); im=max(im,q/stall(V))
    say('%s %.1f V: opening %.2f s, shaft work %.3f J, peak shaft power %.2f W, load fraction max %.2f'%(lab,V,t,E,pk,im))
for lab,Is in (('measured SG90',.36),('typical datasheet',.65),('MS18 class',.75),('bad clone, maker figure',1.4)):
    ib=Is*5/.88/3.5; say('stall %.2f A (%s): battery %.2f A at 3.5 V, sag at 0.20 ohm %.2f V, over 1 A boost limit: %s'%(Is,lab,ib,ib*.2,Is>1))
say('bridging a 0.4 A shortfall for 20 ms at 0.5 V droop needs %.0f uF'%(.4*.02/.5*1e6))
# ================================================================ 6 SMALLEST CHANGE
say('\n6 RECOMMENDED CHANGE: staggered start, common finish (lever arm differs per cord, lost motion inside drum)')
A=CASE['adverse']; ERR=((0,0,0),(.08,0,-.08),(-.08,0,.08),(0,.08,-.08),(-.08,.08,.08),(.08,-.08,-.08))
PILOT=3.0   # drum on floor pilot: 0.3 x 8 N x 1.25 mm
def worst(R,k,c=A,spring=(0,0),det=None,v=15.,pan=False,over=OVER,errs=ERR,step=.25,brake=LOWBRK,slack=None):
    q=0;home=0;cord=[0,0,0];side=0;lag=0
    for err in errs:
        sl=slack or tuple(r*end-min(R)*end for r in R)
        legs=[Leg(R[i],sl[i],k,brake if i==0 else 0,err=err[i]) for i in range(3)]
        o=run(legs,c,v,spring,(HOLD*c['det'] if det is None else det),pan,step=step,theta_max=110); e=first_done(o)
        if e!=e: return dict(q=999.,home=nan,cord=cord,side=0,lag=0)
        u=o[o[:,0]<=e+over+1e-6]; q=max(q,u[:,1].max()+PILOT); home=max(home,e); side=max(side,u[:,8].max())
        cord=[max(cord[i],u[:,5+i].max()) for i in range(3)]; lag=max(lag,(u[:,2:5].max(1)-u[:,2:5].min(1)).max())
    return dict(q=float(q),home=float(home),cord=[round(float(x),2) for x in cord],side=float(side),lag=float(lag))
scan2=[]
from itertools import product
for R in product((7.5,7.8,8.0,8.2,8.4,8.6),repeat=3):
    if min(R)!=7.5: continue
    for k in (4,5,6,8): 
        w=worst(R,k,errs=ERR[:3],step=.5); scan2.append(dict(R1=R[0],R2=R[1],R3=R[2],k=k,worst_Nmm=w['q'],home=w['home']))
save('stagger_scan.csv',scan2)
for s in sorted(scan2,key=lambda x:x['worst_Nmm'])[:6]: say('scan',s)
fine=[]
for R in ((7.5,7.5,8.6),(7.5,7.5,8.4),(7.8,7.5,7.5),(7.9,7.5,7.5),(8.0,7.5,7.5),(8.2,7.5,7.5),(8.0,7.5,7.8)):
    for k in (5,6,7,8):
        w=worst(R,k,step=.1); fine.append(dict(R1=R[0],R2=R[1],R3=R[2],k=k,worst_Nmm=w['q'],home=w['home'],lag=w['lag'],side=w['side'])); say('fine',fine[-1])
save('fine_scan.csv',fine)
CH=(8.0,7.5,7.5); K=8.
SERV={'SG90 clone 1.2 @4.2 V':stall(4.2),'SG90 clone @3.3 V (LiPo direct)':stall(3.3),'SG90 book 1.8 @4.2 V':stall(4.2,STALL_BOOK),'SG92R book 2.5 @4.2 V':stall(4.2,2.5*KGCM)}
say('lost motion mm',[round((r-7.5)*end,3) for r in CH])
final=[]
for lab,kw in {
 'A present cords (stiff 58 N/mm), no detents, brake pin mu .25':dict(R=(7.5,)*3,k=58,det=0.,brake=A['brk']),
 'B same with 8 N/mm springs':dict(R=(7.5,)*3,k=K,det=0.,brake=A['brk']),
 'C equal drum, detents 2.0x, springs, low-drag brake pin':dict(R=(7.5,)*3,k=K),
 'D staggered drum, detents 2.0x, springs':dict(R=CH,k=K),
 'E staggered, detents 1.5x':dict(R=CH,k=K,det=.75*HOLD*A['det']),
 'F as D nominal loads':dict(R=CH,k=K,c=CASE['nominal']),
 'G as D with closing 0.5+0.5/rad springs':dict(R=CH,k=K,spring=(.5,.5)),
 'H as D with V4 leg panels':dict(R=CH,k=K,pan=True)}.items():
    w=worst(step=.1,**kw); r=dict(design=lab,worst_Nmm=w['q'],home_deg=w['home'],cord1_N=w['cord'][0],cord2_N=w['cord'][1],cord3_N=w['cord'][2],side_N=w['side'],lag_deg=w['lag'],**{s:AVAIL_/w['q'] for s,AVAIL_ in SERV.items()}); final.append(r)
    say(lab,'| worst %.1f N mm, home %.1f deg, cords %s N, side %.1f N, lag %.1f deg |'%(w['q'],w['home'],w['cord'],w['side'],w['lag']),' '.join('%s %.2fx;'%(s,a/w['q']) for s,a in SERV.items()))
for v in (10.,12.5,15.): say('D at',v,'m/s: %.1f N mm'%worst(CH,K,v=v)['q'])
save('design_options.csv',opt); save('final_designs.csv',final)
say('fuse check, design D: leg 01 link 8.5-10.5 N, legs 02/03 link 5.0-6.5 N')
end_cmd=88.
for R,nm in ((CH,'staggered'),((7.5,)*3,'equal')):
  for i in range(3):
    for j in (0,45,90,134):
        sl=tuple(r*end-7.5*end for r in R); fz=(10.5,6.5,6.5)
        legs=[Leg(R[n],sl[n],K,LOWBRK if n==0 else 0,jam=j if n==i else None,fuse=fz[n]) for n in range(3)]
        o=run(legs,A,detent=HOLD*A['det'],theta_max=end_cmd); others=[n for n in range(3) if n!=i]
        say(nm,'leg',i+1,'jammed at',j,'| peak %.1f N mm (clone 4.2 V margin %.2f), other legs end %s, links broken %s'%(o[:,1].max(),AVAIL/o[:,1].max(),[round(float(o[-1,2+n]),1) for n in others],[l.broken for l in legs]))
ks=77000*.4**4/(8*2.0**3*4); say('drum anchor spring: 0.40 wire, mean dia 2.0 (OD 2.4), 4 active: %.2f N/mm, shear at 8.5 N %.0f MPa, solid %.1f mm, free 4.0'%(ks,8*8.5*2/(pi*.4**3)*1.31,6*.4))
say('side load on output shaft without pilot: %.1f N x 4.6 mm = %.0f N mm bending'%(final[3]['side_N'],final[3]['side_N']*4.6))
REQ=PASS_TORQUE*final[3]['worst_Nmm']
say('servo acceptance: measured stall >= %.0f N mm (%.2f kg cm) on the sagged 4.2 V rail, i.e. about %.2f kg cm at 4.8 V'%(REQ,REQ/KGCM,REQ/KGCM*4.8/4.2))
say('\nWORK SHARE (N mm rad per leg, 15 m/s)')
for cn,c in CASE.items():
    mv=sum(swing(c,15.,x+.5) for x in range(135))*radians(1); det=.5*HOLD*c['det']*radians(2); br=LOWBRK*radians(4)
    a=mv+det+br; o=mv+det; say(cn,'leg 01 %.2f, legs 02/03 %.2f each: shares %.0f/%.0f/%.0f %%, peak cord force ratio leg01:02 %.1f'%(a,o,100*a/(a+2*o),100*o/(a+2*o),100*o/(a+2*o),(HOLD*c['det']+LOWBRK)/(HOLD*c['det'])))
log.close()
