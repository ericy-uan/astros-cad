"""V6: no brake ring, no release pin. Equal drum R7.5, no lost motion, no hinge springs.
Loads, legs and the quasi-static drum model come unchanged from drive_budget.py (sections 1-3 definitions).
Stricter than before in one way: ONE fixed servo command must bring every tolerance case home.
"""
import os, io
from pathlib import Path
from math import *
import numpy as np
here=Path(__file__).resolve().parent
src=(here/'drive_budget.py').read_text(encoding='utf-8-sig').split("# ================================================================ STOW + BREAKAWAY")[0]
src=src.replace("open(here/'results.txt','w',encoding='utf8')","open(os.devnull,'w')").replace("def save(name,rows):","def save(name,rows):\n    return\ndef _old(name,rows):")
import contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,'drive_budget.py','exec'))
out=open(here/'v6_no_ring.txt','w',encoding='utf8')
def say(*a):
    s=' '.join(str(x) for x in a); print(s); out.write(s+'\n')
R=7.5; V=15.; OVER=1.0; MU_PIN=.3; R_PIN=1.25; E=.08
SERVO={'clone 1.2 @4.2V':stall(4.2),'book SG90 1.8 @4.2V':stall(4.2,STALL_BOOK),'SG92R 2.5 @4.2V':stall(4.2,2.5*KGCM)}
ERRS={'perfect':(0,0,0),'leg 1 cord 0.08 short':(-E,0,0),'leg 1 cord 0.08 long':(E,0,0)}
def sim(cn,k,err,det,cmd,jam=None,fuse=1e9,step=.04):
    legs=[Leg(R,0,k,0,err=err[i],jam=jam if i==0 else None,fuse=fuse) for i in range(3)]
    o=run(legs,CASE[cn],V,(0,0),det,False,theta_max=cmd,step=step)
    return o,[l.broken for l in legs]
def torque(o): return o[:,1]+MU_PIN*R_PIN*o[:,8]          # floor pin friction
def command(k,det):                                       # last leg home in the worst case, plus one dead band
    return max(first_done(sim('adverse',k,e,det*CASE['adverse']['det'],100.)[0]) for e in ERRS.values())+OVER
def m(q): return ', '.join('%s %.2fx'%(s,a/q) for s,a in SERVO.items())
say('V6, NO BRAKE RING. 15 m/s, three drum cords at R7.5, hub 4.7, no pin drag, no hinge springs.')
say('ASSUMED: friction, drag coefficients, detent fade in 2 deg, 8 N/mm anchor spring, 0.3 mm UHMWPE cord 33 N/mm, 1 deg dead band, 4.2 V rail.')
say('Servo limits N mm:',{s:round(a,1) for s,a in SERVO.items()})
KS=1/(1/8+1/33); say('spring 8 N/mm in series with cord 33 N/mm = %.2f N/mm'%KS)
CMD=command(KS,HOLD); say('fixed servo command %.1f deg (%.0f deg spare of 160)'%(CMD,USABLE-CMD))
say('\n1+2 PEAK TORQUE, WORK SHARE, CORD FORCE (detent min %.2f N mm; nominal x1.18, adverse x1.36)'%HOLD)
def block(k,det,cmd,title):
    say(title); top={}
    for cn in CASE:
        for en,er in ERRS.items():
            o,_=sim(cn,k,er,det*CASE[cn]['det'] if det else 0,cmd); q=torque(o)
            w=(o[1:,5:8]*R*np.diff(np.radians(o[:,0]))[:,None]).sum(0); sh=100*w/w.sum()
            early=q[o[:,0]<20].max(); late=q[o[:,0]>60].max(); home=(o[-1,2:5]>=134.9).all()
            top[cn]=max(top.get(cn,(0,))[0],q.max()),max(top.get(cn,(0,0))[1],o[:,5:8].max())
            say('  %-7s %-22s peak %.1f (release %.1f, end %.1f) | %s | share %s %% | peak cord %s N | side %.2f N | all home %s'%(cn,en,q.max(),early,late,m(q.max()),'/'.join('%.0f'%x for x in sh),'/'.join('%.2f'%x for x in o[:,5:8].max(0)),o[:,8].max(),home))
    return top
top=block(KS,HOLD,CMD,'with anchor springs')
say('\n3 SMALLEST DETENT')
say('minimum holding moment for 2x at 20 g sideways: %.2f N mm = %.3f N at Z42 (31.5 mm arm)'%(HOLD,HOLD/DETENT_ARM))
for cn in CASE:
    f=lambda h: max(torque(sim(cn,KS,e,h,CMD)[0]).max() for e in ERRS.values())
    q=f(HOLD); z=f(0.); say('  %s: detent exactly at that minimum, peak %.1f, clone %.2fx; with no detent at all %.1f, clone %.2fx'%(cn,q,AVAIL/q,z,AVAIL/z))
    if z<LIMIT:
        lo,hi=0.,HOLD*2
        for _ in range(12):
            mid=(lo+hi)/2; lo,hi=(mid,hi) if f(mid)<=LIMIT else (lo,mid)
        say('    largest detent actually fitted that keeps clone at 2x: %.2f N mm = %.2f N at Z42 = %.2fx at 20 g'%(lo,lo/DETENT_ARM,lo/M20))
say('\n4 ONE IDENTICAL BREAK LINK')
TN=top['adverse'][1]; say('highest normal cord force, adverse, any 0.08 mm error: %.2f N'%TN)
def jams(k,cmd,F,cn='adverse',errs=ERRS):
    r=[]
    for j in (0,45,90,134):
        best=None
        for er in errs.values():
            o,b=sim(cn,k,er,HOLD*CASE[cn]['det'],cmd,jam=j,fuse=F); q=torque(o)
            t=(q.max(),b[0],b[1] or b[2],bool((o[-1,3:5]>=134.9).all()),o[:,8].max()); best=t if best is None or t[0]>best[0] else best
        r.append((j,)+best)
    return r
for F in (4.5,5.,5.5,6.,6.5,7.,8.):
    r=jams(KS,CMD,F); say('  link breaks at %.1f N: '%F+'; '.join('%d deg %.1f N mm (clone %.2fx) %s%s, others home %s'%(j,q,AVAIL/q,'breaks' if b else 'holds',' + GOOD LINK BREAKS' if g else '',h) for j,q,b,g,h,s in r))
for j in range(95,135,3):
    o,b=sim('adverse',KS,(0,0,0),HOLD*1.36,CMD,jam=j,fuse=6.5)
    if not b[0]: say('  6.5 N link stops breaking for jams beyond about %d deg; other legs home %s'%(j,(o[-1,3:5]>=134.9).all())); break
say('\n5 SIMPLER OPTIONS')
def option(name,k,F):
    cmd=command(k,HOLD); r=[]
    for cn in CASE:
        for e in ERRS.values():
            o,_=sim(cn,k,e,HOLD*CASE[cn]['det'],cmd); r.append((torque(o).max(),o[:,5:8].max(),(o[-1,2:5]>=134.9).all()))
    q=max(x[0] for x in r); t=max(x[1] for x in r)
    say('  %s: k %.1f N/mm, command %.1f deg, normal peak %.1f N mm (clone %.2fx, book %.2fx, SG92R %.2fx), cord max %.2f N, link margin %.2f'%(name,k,cmd,q,*[a/q for a in SERVO.values()],t,F[0]/t if F else nan))
    say('     jam at %s: '%('no link' if not F else '%.1f N'%F[1])+'; '.join('%d deg %.1f%s, others home %s'%(j,x,' breaks' if b else '',h) for j,x,b,g,h,s in jams(k,cmd,F[1] if F else 1e9)))
option('springs, no links',KS,None)
option('links, no springs (stiff cord)',33.,(5.,6.5))
for kn in (4.,6.,8.,12.): option('single nylon link, %.0f N/mm'%kn,1/(1/kn+1/33),(5.,6.5))
say('  nylon link free length for stiffness k: L = F/(0.20 k) with 20 percent stretch at break ASSUMED; F 5.75 N: '+', '.join('%.0f N/mm %.1f mm'%(k,5.75/.2/k) for k in (4,6,8,12)))
say('\n6 SIDE LOAD')
o,_=sim('adverse',KS,(0,0,0),HOLD*1.36,CMD); say('  equal pulls: %.2f N'%o[:,8].max())
say('  one cord 0.08 mm out: %.2f N'%max(sim('adverse',KS,e,HOLD*1.36,CMD)[0][:,8].max() for e in ERRS.values()))
s=max(x[5] for x in jams(KS,CMD,6.5)); say('  one jam, 6.5 N link: %.2f N, x 4.6 mm = %.0f N mm bending at the servo face without the floor pin'%(s,s*4.6))
say('\n7 EXTRA: WHAT GETS TO 2x (not asked for, same model)')
cmd6=command(1/(1/6+1/33),HOLD); K6=1/(1/6+1/33)
for s,a in SERVO.items():
    f=lambda h,k,c: max(torque(sim('adverse',k,e,h,c)[0]).max() for e in ERRS.values())
    for nm,k,c in (('8 N/mm springs',KS,CMD),('6 N/mm nylon link',K6,cmd6)):
        if f(0.,k,c)>a/2: say('  %s, %s: cannot reach 2x with any detent (%.1f N mm with none)'%(s,nm,f(0.,k,c))); continue
        lo,hi=0.,40.
        for _ in range(12):
            mid=(lo+hi)/2; lo,hi=(mid,hi) if f(mid,k,c)<=a/2 else (lo,mid)
        say('  %s, %s: strongest detent allowed %.2f N mm = %.3f N at Z42 (needs >= %.3f N): %s'%(s,nm,lo,lo/DETENT_ARM,HOLD/DETENT_ARM,'OK' if lo>=HOLD else 'NO'))
q=max(torque(sim('adverse',K6,e,HOLD*1.36,cmd6)[0]).max() for e in ERRS.values())
say('  servo acceptance with detents 0.29-0.39 N: stall >= %.0f N mm (%.2f kg cm) measured at 4.2 V'%(2*q,2*q/KGCM))
for F in (5.,6.5):
    s=max(x[5] for x in jams(K6,cmd6,F)); say('  6 N/mm nylon link breaking at %.1f N: jam side load %.2f N'%(F,s))
for F in (6.5,):
    for j in range(95,135):
        o,b=sim('adverse',K6,(0,0,0),HOLD*1.36,cmd6,jam=j,fuse=F)
        if not b[0]: say('  that link stops breaking for jams beyond about %d deg'%j); break
out.close()

SUMMARY='''SUMMARY FOR DESIGN. Calculated only, nothing bench tested. This replaces the V5 leg 01 changes (8.0 sector, lost motion, 8.5-10.5 N link).
CALCULATED: peak 86.5 N mm adverse, 60.7 nominal. Adverse margin 1.19x weak clone, 1.79x book SG90, 2.48x SG92R (pass mark 2x).
USE: drum cord radius 7.5 on all three, hub 4.7, no lost motion, no hinge springs, servo command about 87.5 deg after calibration.
USE: detent minimum 0.29 N at Z42 (2x at 20 g sideways). Hold 0.29-0.34 N for a book SG90, 0.29-0.39 N for an SG92R.
USE: identical break links, 5.0-6.5 N measured with their knots. Normal cord force reaches 3.84 N adverse.
USE: floor pin dia 2.5 steel in a 2.6 bore. Side load 0 N equal, 3.2 N with one cord 0.08 mm out, 5.9 N with one jam.
OPTION: one nylon link per cord, about 5 mm free length, about 6 N/mm, can replace both spring and link.
  ASSUMED 20 percent stretch at break. Test stiffness and break load first, and check in CAD that it clears the drum and fairlead.
DO NOT omit compliance: links on bare stiff cord see 10.2 N in normal opening and break. DO NOT omit links: springs alone stall on a jam.
LIMIT: a jam within roughly the last 10 deg does not break the link. The other two still get home.
SERVO: stall figures are catalogue values scaled to 4.2 V, not measured. Accept only >= 172 N mm (1.76 kg cm) measured at 4.2 V
  with 0.29-0.39 N detents. ASSUMED inputs are listed next.

'''
f=here/'v6_no_ring.txt'; f.write_text(SUMMARY+f.read_text(encoding='utf8'),encoding='utf8')
