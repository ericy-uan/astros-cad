# HISTORY: checks the FIRST DRAFT (0.10 line, 9 mm link, one 93 deg command). Final numbers: link_size.py and check_fit_checker.py.
"""Independent numbers check of the V6 cord/link design. Own code, nothing imported from the lead's scripts.
Loads and friction are the torque study's ASSUMED values, typed in again. mm, N, N mm, deg. All CALCULATED.
Run: python -B check_numbers.py      (prints only)
"""
import numpy as np
from math import *
rng=np.random.default_rng(7)
R,RH,CMD,KB=7.4,4.6,93.0,33.0
W=0.25*9.80665
M,CG=1.6051e-3,14.468
HOLD=2*M*20*9.80665*CG                      # detent minimum
ADV=dict(mf=.30,mh=.35,fr=2.0,tip=.30,cn=1.8,grav=-1,det=1.36)
ser=lambda k:1/(1/k+1/KB)

def eta(c,rh=RH): return exp(-c['mf']*radians(25))*(1-c['mh']*1.0/rh)
def resist(c,a,det=None,extra=0.0,v=15.0):
    t=radians(a); q=0.5*1.225*v*v*1e-6
    air=q*c['cn']*6*(36.6**2-4.5**2)/2*sin(t)**2+(q*c['cn']*36*cos(t-radians(135))**2*36.6 if a>45 else 0)
    d=HOLD*c['det'] if det is None else det
    return c['fr']+c['tip']+air-c['grav']*M*9.80665*CG*sin(t)+d*max(0,1-a/2)+extra

print('--- geometry')
travel=RH*radians(135)
print('travel %.3f  taut servo %.2f deg  winding at %.0f deg %.3f  over-winding %.3f'%(travel,degrees(travel/R),CMD,R*radians(CMD),R*radians(CMD)-travel))
e=eta(ADV); T0=resist(ADV,0)/(RH*e); Tend=max(resist(ADV,a) for a in np.arange(125,135.01,.25))/(RH*e)
print('detent min %.2f N mm  eta %.3f  release cord force %.3f N  need in last 10 deg %.3f N'%(HOLD,e,T0,Tend))
q=3*T0*R
print('peak torque %.1f; margins clone %.2f book %.2f SG92R %.2f'%(q,103/q,154.5/q,214.5/q))
print('margin to link: 5.0 N %.3f, 6.0 N %.3f, proof 4.51 N / release %.3f; proof as share of a 5.0 N link %.0f %%'%(5/T0,6/T0,0.46*9.80665/T0,100*0.46*9.80665/5))

print('--- worst combination for the servo (peak = three releases together)')
for lab,stall,volt_f,hot_f in (('clone 4.2V',103,1,1),('clone 4.2V, winding +30 K (-11%)',103,1,.89),('clone 3.3V',103,3.3/4.2,1),('book 4.2V hot',154.5,1,.89),('SG92R 4.2V hot',214.5,1,.89)):
    print('  %-34s avail %.1f  margin %.2f'%(lab,stall*volt_f*hot_f,stall*volt_f*hot_f/q))
print('--- worst combination for the link (release force)')
for lab,det,fr,mf,mh in (('study adverse',None,2.0,.30,.35),('worn/dirty: friction 3, mu .45/.45',None,3.0,.45,.45),('detent built 25% high on top',HOLD*1.36*1.25,2.0,.30,.35),('both',HOLD*1.36*1.25,3.0,.45,.45)):
    c=dict(ADV,fr=fr,mf=mf,mh=mh); T=resist(c,0,det)/(RH*eta(c))
    print('  %-36s cord %.2f N  margin to 5.0 N link %.2f  torque %.0f'%(lab,T,5/T,3*T*R))

print('--- link distribution (lead assumptions, own sampling)')
n=400000
F=rng.normal(8.9,.445,n); eta_k=np.minimum(rng.uniform(.6,.85,n),rng.uniform(.6,.85,n)); B=F*eta_k
L=rng.uniform(3.4,4.8,n)+1.8; K=F/(rng.uniform(.18,.30,n)*L)
print('  break 2.5/50/97.5: %s   k: %s'%(np.round(np.percentile(B,[2.5,50,97.5]),2),np.round(np.percentile(K,[2.5,50,97.5]),2)))
for lo,hi in ((.5,.6),(.7,.7)):
    b=F*rng.uniform(lo,hi,n); print('  knot %.2f-%.2f: break median %.2f, share under 5.0 N %.1f %%'%(lo,hi,np.median(b),100*(b<5).mean()))

print('--- stowed slack, home angle, length allowance')
for kl in (3,3.5,6,10):
    k=ser(kl); s=R*radians(CMD)-travel-W/k
    home=degrees((travel+s+Tend/k)/R)
    print('  link %4.1f: slack %.2f  home %.1f deg  allow long %.3f  (with end tension 1.76: %.3f, with 1.27: %.3f)  short to 3.94 N %.3f'%(kl,s,home,(W-Tend)/k,(1.76-Tend)/k,(1.27-Tend)/k,(T0-W)/k))
print('  print error: hub radius +/-0.2, drum +/-0.1, link 3.5 and 10')
for rh in (4.4,4.6,4.8):
    for rd in (7.3,7.5):
        print('    hub %.1f drum %.1f: slack %s'%(rh,rd,' '.join('%.2f'%(rd*radians(CMD)-rh*radians(135)-W/ser(k)) for k in (3.5,10))))

print('--- setting spread (lead assumptions, own sampling)')
N=200000
base=rng.uniform(3.5,10,(N,1)); kl=base*rng.uniform(.85,1.15,(N,3)); k=ser(kl)
fr=rng.uniform(-.1,.1,(N,3)); slip=rng.uniform(0,.06,(N,3)); db=rng.uniform(-.055,.055,(N,1))
mm=W*.92*fr/k-slip; sp=mm.max(1)-mm.min(1)
print('  spread median %.3f  95%% %.3f  share over 0.08: %.0f %%'%(np.median(sp),np.percentile(sp,95),100*(sp>.08).mean()))
Te=np.maximum((W*.92*(1+fr)/k*.85-slip+db),0)*k
print('  end tension 2.5/50/97.5: %s'%np.round(np.percentile(Te,[2.5,50,97.5]),2))
st=W/kl; d=st.max(1)-st.min(1)
print('  step 6 "three link stretches match within 0.1": PERFECTLY set legs fail it %.0f %% of the time (stiffness +/-15%% only)'%(100*(d>.1).mean()))
st=W/(base*rng.uniform(.95,1.05,(N,3))); d=st.max(1)-st.min(1)
print('  same with +/-5%% stiffness: %.1f %%'%(100*(d>.1).mean()))

print('--- jam (leg 1 stops at j; does its link reach F by the end command?)')
for kl in (3.5,6,10):
    k=ser(kl)
    for Fb in (5,8):
        for Tset in (W,1.27):
            j=135-degrees((Fb-Tset)/k/RH)
            print('  link %4.1f, breaks %d N, end tension %.2f: breaks for jams up to %.0f deg'%(kl,Fb,Tset,j))

print('--- lower braid loop to hole edge (link stretching)')
h,s2=10.5,sqrt(.5); wall=4.35+.65; reach=(28+wall*s2-26.7)/s2; corner=h+(wall+reach)*s2
print('  hole edge z %.2f, loop bottom drawn z 20.4, clear %.2f; extra stretch from 2.45 N to 8 N at 3.5 N/mm link: %.2f'%(corner,20.4-corner,(8-W)/3.5))

print('--- arm section at Z15, plain 6 x 5 with inclined 1.3 hole')
y=np.linspace(-3,3,601); x=np.linspace(25.5,30.5,501); X,Y=np.meshgrid(x,y)
def Zmod(mask):
    A=mask.sum(); c=(X*mask).sum()/A; I=((X-c)**2*mask).sum()*(x[1]-x[0])*(y[1]-y[0]); return I/max(30.5-c,c-25.5)
p=np.array([X,Y,np.full_like(X,15.0)])
ax=np.array([28+4.35*s2,0,h+4.35*s2]); u=np.array([-s2,0,s2])
w=p-ax[:,None,None]; along=np.tensordot(u,w,1); perp=np.sqrt(np.maximum((w**2).sum(0)-along**2,0))
print('  stress ratio %.3f'%(Zmod(np.ones_like(X,bool))/Zmod(perp>.65)))
print('  slack bow over 15.76 span for 0.85 slack: %.2f mm'%sqrt(3*15.76*.85/8))
print('  nylon secant from patent table (MPa): at 1/3 break load dry %.0f, 2 h wet %.0f; initial modulus 1421 -> 705; strength %.0f %%'%(669/3/.116,555/3/.104,100*(555/669-1)))
