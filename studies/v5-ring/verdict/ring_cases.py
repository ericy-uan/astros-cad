"""All cases. The middle range and harsh lists were written down before any sweep result was seen and are the same for every design.
python -B cases.py energy numerics packing middle harsh scout variant variant_harsh pictures   (results.csv grows after every case)"""
import sys
from math import atan2,hypot,tan
sys.dont_write_bytecode=True
from runner import run
def crease(kind,d={}):
    """Stiffness = B/L. L scales with thickness (400, 200 or 60 thicknesses). set = fold angle the crease wants to keep."""
    n,a={'lo':(400,60),'mid':(200,90),'high':(60,120),'long':(60,160)}[kind];f,g=d.get('film_t',.05),d.get('gus_t',.10)
    return dict(crease_L=round(n*f,3),crease_set=a,gcrease_L=round(n*g,3))
def middle(tag,d):
    c=[];alt=.5 if d.get('stay_T')==.8 else .8                          # swap to the other stay preload
    for V in (10,12.5,15):
        for pk in (0,.1):
            for n in ('lo','mid'):c.append((f'V{V}_pack{pk}_crease-{n}',dict(V=V,Cp_pack=pk,**crease(n,d))))
        for n,k in ((f'stay{alt}',dict(stay_T=alt)),('tilt10',dict(tilt=10)),('rib75pct',dict(rib_scale={'0':.75}))):c.append((f'V{V}_{n}',{**crease('mid',d),'V':V,**k}))
    c+=[('mu0.1',{**crease('mid',d),'mu':.1}),('mu0.5',{**crease('mid',d),'mu':.5}),(f'mu0.1_stay{alt}_crease-lo',{**crease('lo',d),'mu':.1,'stay_T':alt})]
    return [(tag+'_mid_'+n,{**d,**k}) for n,k in c]
def harsh(tag,d):
    m=crease('mid',d)
    c=[('pack0.5_V12.5',dict(m,Cp_pack=.5)),('pack0.5_V15',dict(m,Cp_pack=.5,V=15)),('pack1.24_V12.5',dict(m,Cp_pack=1.24)),
       ('crease-high',crease('high',d)),('crease-longstored',crease('long',d)),('longstored_pack0.5_V15_mu0.5',dict(crease('long',d),Cp_pack=.5,V=15,mu=.5)),
       ('deadrib_V12.5',dict(m,rib_scale={'0':.02})),('load1.5x_V15',dict(m,Cp_open=1.86,V=15)),('tilt10_pack0.5_rib75_V15',dict(m,tilt=10,Cp_pack=.5,V=15,rib_scale={'0':.75}))]
    return [(tag+'_harsh_'+n,{**d,**k}) for n,k in c]
NUM=[('num_base',{}),('num_halfstep',dict(dt=5e-7,SUB=8)),('num_contact2us',dict(SUB=2)),('num_coarse',dict(wedge=1)),('num_fine',dict(nr=18,hc=3)),
     ('num_stillair',dict(V=0)),('num_stillair_flatfilm',dict(V=0,crease_set=0,gcrease_set=0)),('num_softfilm',dict(film_E=2000))]
ENERGY=[('num_energy',dict(tmax=.04,V=0,mu=0,damp=0,hinge_beta=0,mbeta=0,early=False))]
q=dict(tmax=.002,early=False,hold=.05)
def pack(tag,d,kinds=('lo','mid','long')):return [(f'pack{tag}_{n}_{m}',{**q,**d,**crease(n,d),**k}) for n in kinds for m,k in (('cord66',{}),('cords66+101',dict(cord_Z=[66,101.5])),('gauge33',dict(tube=33.0)))]
def lip(R1,t=.08):
    """Smaller lip, same slope. The rib still ends 7.7 mm short of the lip."""
    S=hypot(R1-32,(R1-32)/2);end=S-7.67;T=18/atan2(2,1)*tan(atan2(2,1)/2);return dict(R1=R1,s_off=round(end,3),rib_free=round(18+end-T,3))
GRP=dict(rib_t=.25,rib_E=20000,rib_nu=.15,rib_rho=1.9e-9,rib_Emem=3000,rib_pre=90)
BLUE=dict(rib_t=.10,rib_E=206000,rib_pre=80)
SETV=dict(film_t=.023,gus_t=.05,fin_strip_t=.08,stay_T=.8,stay_k=.0098,**GRP)             # materials study set
P8=dict(darts=[[.07,1],[.17,-1],[.27,1],[.37,-1],[.63,1],[.73,-1],[.83,1],[.93,-1]])
SCOUT={'gussets-off':dict(gusset='none'),'gusset-cut-from-shell':dict(gusset='noshell'),'lipR70':lip(70),'lipR60':lip(60),'8pleats-per-bay':P8,'film25um':dict(film_t=.025),
       'strips-only':dict(fin_strip_t=.08),'strips+blue0.10':dict(film_t=.023,gus_t=.05,fin_strip_t=.08,stay_T=.8,stay_k=.0098,**BLUE),
       'studyset70deg':{**SETV,'rib_pre':70},'studyset_lipR60':{**SETV,'rib_pre':70,**lip(60)},'strips_lipR60':dict(fin_strip_t=.08,**lip(60)),'lipR60_gus-off':dict(gusset='none',**lip(60))}
def scouts():return [(f'scout_{n}_V{V}',{**d,**crease('mid',d),'V':V}) for V in (12.5,15) for n,d in SCOUT.items()]
def main():
    for a in sys.argv[1:]:
        if a=='numerics':run(NUM,a)
        elif a=='energy':run(ENERGY,'numerics')
        elif a=='packing':run(pack('',{}),a)
        elif a=='middle':run(middle('present',{}),'present middle')
        elif a=='harsh':run(harsh('present',{}),'present harsh')
        elif a=='scout':run(scouts(),'scout')
        elif a=='vtest':run([('vtest',{**SETV,**crease('mid',SETV)}),('vtest_sub2',{**SETV,**crease('mid',SETV),'SUB':2})],'variant numerics')
        elif a=='variant':run(pack('V',SETV)+middle('studyset',SETV),'variant middle')
        elif a=='variant_harsh':run(harsh('studyset',SETV),'variant harsh')
        elif a=='pictures':run([('pic_present',dict(frames=1,tmax=.15)),('pic_studyset',{**SETV,**crease('mid',SETV),'frames':1,'tmax':.15})],'pictures')
if __name__=='__main__':main()
