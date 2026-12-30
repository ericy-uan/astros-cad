"""Material sweeps for the V5 brake ring. python study.py ribs|soft|cone|mesh  Units mm, N, MPa.
Property basis: D = datasheet value found, A = assumed / handbook, replace with the supplier's sheet before buying."""
import os,sys,csv,json,time
os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
from multiprocessing import Pool
import numpy as np
from fea import *
here=Path(__file__).resolve().parent
def save(n,rows):
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with (here/(n+'.csv')).open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
# name: E, nu, usable stress, density g/cm3, share of torque left after storage, thicknesses, plateau, basis
RIBS={'301 stainless, full hard':(193e3,.3,965,7.9,1,(.05,.08,.1,.127,.15),None,'D'),
 'Blue tempered carbon steel C100S/1095':(206e3,.3,1445,7.85,1,(.05,.08,.1,.127,.15,.2),None,'D tensile 1700, yield assumed 85%'),
 'Beryllium copper C17200':(128e3,.3,965,8.3,1,(.05,.08,.1,.127,.15,.2),None,'D, low end of 965-1205'),
 'Nitinol, superelastic':(58e3,.33,900,6.5,1,(.1,.15,.2,.25,.3),138,'D plateau on release 138, strain limit used'),
 'Glass-epoxy sheet (G10)':(20e3,.15,400,1.85,.95,(.1,.2,.25,.3,.4),None,'A'),
 'Pultruded carbon strip':(25e3,.3,325,1.55,.95,(.5,),None,'D 20-30 GPa, 250-400 MPa'),
 'Polyester (PET) strip':(4.9e3,.38,75,1.39,.7,(.19,.25,.35,.5),None,'D E, A stress and relaxation'),
 '3D printed PETG':(2.0e3,.38,40,1.27,.5,(.4,.6,.8),None,'A')}
ANG=np.r_[2,4,6,8,12,18,25,32,40,48,56,63.4]
def full(a):return P0*np.pi/3*(R0*S**2/2+np.sin(np.radians(a))*S**3/3)            # full open-ring pressure at any angle
def stay_moment(a,T,k,at='fin'):
    q=np.radians(a);s=S if at=='fin' else SOFF;b=np.radians(12);An=np.array([32.6*np.cos(b),32.6*np.sin(b),5.])
    P=lambda q:np.array([R0+s*np.sin(q),0,Z0+s*np.cos(q)]);L0=np.linalg.norm(P(A)-An);v=An-P(q);L=np.linalg.norm(v)
    return 2*(T+k*(L-L0))*np.cross(P(q)-[R0,0,Z0],v/L)[1]
def rib(j):
    name,t,w=j;E,nu,y,rho,keep,_,pl,basis=RIBS[name];law=Law(E,nu,t,w,pl);r=Rib(law);c=r.curve(ANG);M=c[:,1]*keep;k=r.k0.max()
    strain=t/2*k*100;stress=law.Ep*t/2*k if not pl else None
    sf=y/stress if stress else 6./strain                                           # nitinol: against 6 % recoverable strain
    st=np.array([stay_moment(a,.8,.015) for a in ANG]);fu=np.array([full(a) for a in ANG]);share=(M+st)/fu
    lin=M+st-fu*1.44*np.sin(np.radians(ANG))/np.sin(A)
    return dict(material=name,t_mm=t,w_mm=w,packed_strain_pct=strain,packed_MPa=stress,safety=sf,torque_2deg=M[0],torque_12deg=M[4],torque_open=M[-1],
        pressure_share_at_2deg=share[0],worst_share=share.min(),worst_at_deg=ANG[share.argmin()],margin_15mps_Nmm=lin.min(),six_ribs_g=6*rho*t*w*(LRIB+10)/1000,solver_residual=c[:,3].max(),basis=basis)
def ribs():
    jobs=[(n,t,w) for n,v in RIBS.items() for t in v[5] for w in (6,8)]
    with Pool(12) as p:rows=p.map(rib,jobs)
    sys.path.insert(0,str(here.parent/'Astros - SG90 recovery'/'ring-extension'));import packing as K    # read only: the ring study's stacking map
    fits={}
    for t in sorted({j[1] for j in jobs}):K.RIB=t;c,s,_,_,_,T=K.stack((1,-1,1,-1),'normal');m=abs(c-K.BAY/2)<3;fits[t]=float(T[:,m].max())
    for r in rows:r['stack_at_rib_mm']=fits[r['t_mm']];r['verdict']='ok' if r['safety']>=1.15 and r['stack_at_rib_mm']<=1 else 'overstressed' if r['safety']<1.15 else 'too thick'
    save('ribs',rows)
    for r in rows:print({k:(round(v,3) if isinstance(v,float) else v) for k,v in r.items() if k not in('basis',)})
    print('fin line stack, mm:')
    for g in (.05,.1):
        for rb in (0,.05,.08,.1):
            K.GUS=g;K.RIB=0;c,s,_,_,_,T=K.stack((1,-1,1,-1),'normal');m=np.minimum(c,K.BAY-c)<3;Q=s<46;print(' fin',g,'strip on fin line',rb,round(float((T[Q][:,m]+(rb+.05 if rb else 0)).max()),3))
FILMS={'PET 50':(4000,.38,.05,1.39,100,'D density, yield; E of ring study'),'PET 23':(4900,.38,.023,1.39,100,'D'),'Kapton HN 50':(2500,.34,.05,1.42,69,'D'),
 'Coated ripstop nylon 60':(400,.3,.06,.65,40,'D thickness, strength; A stiffness'),'LDPE 50':(200,.42,.05,.92,9,'A'),'TPU film 100':(30,.48,.1,1.2,5,'A')}
def soft():
    rows=[];area=np.pi*(R0+R1)*S;fin=829.44
    x=np.linspace(.003,.997,4000)
    for n,(E,nu,t,rho,y,b) in FILMS.items():
        Eb=E if 'nylon' not in n else 40.;B=Eb*t**3/12/(1-nu**2);gap=.3;st=2.396/(gap-t)*t/2
        out=dict(film=n,mass_g=area*t*rho/1000,B_Nmm=B,fold_strain_pct=100*st,yield_strain_pct=100*y/E,fold_damage='woven, sheet strain does not apply' if 'nylon' in n else 'creases permanently' if st>y/E else 'springs back')
        for Lc in (5,10,30):
            k=B/Lc;th=np.arccos(2*x-1);U=8*S*k/2*(th-np.pi/2)**2;ph=np.arcsin(x*np.sin(A));M=-np.gradient(U,ph)
            stm=np.array([stay_moment(np.degrees(q),.8,.015) for q in ph[::40]]);net=M[::40]+stm+1.3-np.array([full(np.degrees(q)) for q in ph[::40]])
            bad=np.flatnonzero((net<0)&(ph[::40]>np.radians(20)));out[f'crease_Nmm_at_10deg_L{Lc}']=float(np.interp(np.radians(10),ph,M));out[f'crease_Nmm_at_55deg_L{Lc}']=float(np.interp(np.radians(55),ph,M))
            out[f'lip_R_reached_L{Lc}']=float(R0+S*np.sin(ph[::40][bad[0]])) if len(bad) else 80.
        rows.append(dict(out,basis=b));print({k:(round(v,4) if isinstance(v,float) else v) for k,v in rows[-1].items()})
    save('films_folding',rows);rows=[]
    # stays, neo-Hookean T = area G (l - 1/l^2). Latex G from 3 MPa at 500 %. Silicone 40A from 1.07 MPa at 100 %.
    for n,G,br in (('Natural latex rubber',.503,850),('Silicone 40A',.61,510),('TPU 85A',4.,500)):
        for lo in (1.5,2,3,4,5):
            for at,L0,Lp in (('fin',85.7,100.7),('rib',)+tuple(np.linalg.norm(np.array([R0+SOFF*np.sin(q),0,Z0+SOFF*np.cos(q)])-[32.6*np.cos(np.radians(12)),32.6*np.sin(np.radians(12)),5]) for q in (A,0))):
                ar=.8/(G*(lo-lo**-2));lp=lo*Lp/L0;rows.append(dict(material=n,attached_at=at,stretch_open=lo,free_length_mm=L0/lo,free_diameter_mm=2*np.sqrt(ar/np.pi),open_N=.8,packed_N=ar*G*(lp-lp**-2),
                    rate_N_per_mm=ar*G*(1+2/lo**3)*lo/L0,packed_stretch_pct=100*(lp-1),share_of_break_pct=100*100*(lp-1)/br,packed_diameter_mm=2*np.sqrt(ar/np.pi/lp)))
                if at=='fin':print({k:(round(v,3) if isinstance(v,float) else v) for k,v in rows[-1].items()})
    save('stays',rows)
STEEL=dict(E=193e3,nu=.3,t=.08,w=6)
LAY={'as drawn: stays on fins, ribs between':dict(rib=1,batten=0,at='fin'),'stays moved to rib tips':dict(rib=1,batten=0,at='rib'),
 'as drawn + straight strip on fins':dict(rib=1,batten=1,at='fin'),'ribs moved onto fins':dict(rib=0,batten=1,at='fin')}
def cone(j):
    lay,film,load,ref,T,ribt=j;L=LAY[lay];t0=time.time();E,nu,t=FILMS[film][:3];law=Law(193e3,.3,ribt,6)
    c=Cone((E,nu,t),law if L['rib'] else None,(T,.015),fin=(E,nu,2*t if 'PET' in film else t),refine=ref,batten=Law(193e3,.3,.08,6) if L['batten'] else None,stay_at=L['at'])
    x=c.solve(P0*load);r=dict(layout=lay,film=film,load_x_nominal=load,stay_set_N=T,rib_t=ribt,mesh=ref,**c.report(x),iterations=c.it,sec=round(time.time()-t0,1))
    return r,(c.X.tolist(),x.tolist(),c.tri.tolist(),c.kind.tolist(),[B['c'].tolist() for B in c.beams],int(c.tip),c.anchor.tolist())
def cones(jobs,name):
    rows=[];sh={}
    with Pool(min(len(jobs),10)) as p:
        for r,g in p.imap_unordered(cone,jobs):
            rows.append(r);sh['|'.join(map(str,(r['layout'],r['film'],r['load_x_nominal'],r['mesh'],r['stay_set_N'],r['rib_t'])))]=g
            print({k:(round(v,2) if isinstance(v,float) else v) for k,v in r.items() if k in('layout','film','load_x_nominal','mesh','ok','residual','area_pct','lip_R_fin','lip_R_rib','lip_Z_max','film_MPa','fin_MPa','rib_MPa','batten_MPa','stay_N','sec','rib_t')},flush=True)
    save(name,rows);(here/(name+'_shapes.json')).write_text(json.dumps(sh))
STRIP={'301 full hard 0.08':('301 stainless, full hard',.08),'Blue tempered 0.10':('Blue tempered carbon steel C100S/1095',.1),'Beryllium copper 0.10':('Beryllium copper C17200',.1),
 'Nitinol 0.20':('Nitinol, superelastic',.2),'G10 0.25':('Glass-epoxy sheet (G10)',.25),'PET strip 0.19':('Polyester (PET) strip',.19)}
def cone2(j):
    """layout: drawn | strip (extra straight strip on fins) | spring (spring ribs on the fin lines, run to the lip)"""
    lay,film,strip,load,ref,w=j;t0=time.time();E,nu,t=FILMS[film][:3];n,rt=STRIP[strip];R=RIBS[n];law=Law(R[0],R[1],rt,w,R[6])
    def make(k):return Cone((E,nu,t),law,(.8,.015),fin=(E,nu,.1 if 'PET' in film else t),refine=k,batten=Law(193e3,.3,.08,6) if lay=='strip' else None,rib_at='fin' if lay=='spring' else 'mid',rib_end=S if lay=='spring' else SOFF)
    c=make(1);x=c.solve(P0*load)
    if ref>1:f=make(ref);y=f.start_from(c,x);c,x=f,f.solve(P0*load,y,maxit=260)
    r=dict(layout=lay,film=film,strip=strip,strip_w=w,load_x_nominal=load,mesh=ref,**c.report(x),iterations=c.it,sec=round(time.time()-t0,1))
    if not R[6]:r['rib_safety']=R[2]/r['rib_MPa']
    else:
        B=c.beams[0];k=c.ang(x[B['b']],B['cs'])/B['bl']-B['k0'];r['rib_strain_pct']=float(100*rt/2*abs(k).max());r.pop('rib_MPa')
    return r,(c.X.tolist(),x.tolist(),c.tri.tolist(),c.kind.tolist(),[B['c'].tolist() for B in c.beams],int(c.tip),c.anchor.tolist())
def cones2(jobs,name,n):
    rows=[];sh={}
    with Pool(n) as p:
        for r,g in p.imap_unordered(cone2,jobs):
            rows.append(r);sh['|'.join(str(r[k]) for k in('layout','film','strip','load_x_nominal','mesh'))]=g
            print(r['layout'],'|',r['film'],'|',r['strip'],'| load',r['load_x_nominal'],'mesh',r['mesh'],'ok',r['ok'],'res %.1e'%r['residual'],*[f"{k} {r[k]:.2f}" for k in('area_pct','lip_R_fin','lip_R_rib','lip_Z_fin','lip_Z_max','film_MPa','fin_MPa','stay_N','root_line_N_per_mm','rib_MPa','rib_strain_pct','rib_safety') if k in r],r['sec'],'s',flush=True)
    save(name,rows);(here/(name+'_shapes.json')).write_text(json.dumps(sh))
BAT={'steel 0.08':(193e3,.3,.08),'steel 0.05':(193e3,.3,.05),'G10 0.10':(20e3,.15,.1)}
def cone3(j):
    """Mixed set: panel film, separate fin film, ribs midway, straight strip on each fin line."""
    film,fin,strip,bat,load,ref=j;t0=time.time();n,rt=STRIP[strip];R=RIBS[n];law=Law(R[0],R[1],rt,6,R[6]);b=BAT[bat]
    def make(k):return Cone(FILMS[film][:3],law,(.8,.015),fin=FILMS[fin][:3],refine=k,batten=Law(*b,6))
    c=make(1);x=c.solve(P0*load,maxit=250)
    if ref>1:f=make(ref);x=f.solve(P0*load,f.start_from(c,x),maxit=200);c=f
    r=dict(layout='mixed',film=film,fin=fin,strip=strip,fin_strip=bat,load_x_nominal=load,mesh=ref,**c.report(x),iterations=c.it,sec=round(time.time()-t0,1));r['rib_safety']=R[2]/r['rib_MPa']
    return r,(c.X.tolist(),x.tolist(),c.tri.tolist(),c.kind.tolist(),[B['c'].tolist() for B in c.beams],int(c.tip),c.anchor.tolist())
def mixed(jobs,name,n):
    rows=[];sh={}
    with Pool(n) as p:
        for r,g in p.imap_unordered(cone3,jobs):
            rows.append(r);sh['|'.join(str(r[k]) for k in('film','fin','strip','fin_strip','load_x_nominal','mesh'))]=g
            print(r['film'],'| fin',r['fin'],'|',r['strip'],'|',r['fin_strip'],'| load',r['load_x_nominal'],'mesh',r['mesh'],'ok',r['ok'],'res %.1e'%r['residual'],*[f"{k} {r[k]:.2f}" for k in('area_pct','lip_R_fin','lip_R_rib','lip_Z_fin','lip_Z_max','film_MPa','fin_MPa','stay_N','root_line_N_per_mm','rib_MPa','rib_safety','batten_MPa')],r['sec'],'s',flush=True)
    save(name,rows);(here/(name+'_shapes.json')).write_text(json.dumps(sh))
def pack():
    sys.path.insert(0,str(here.parent/'Astros - SG90 recovery'/'ring-extension'));import packing as K
    rows=[]
    for name,film,fin,rib,bat in (('as drawn',.05,.1,.08,0),('drawn + steel strip',.05,.1,.08,.08),('PET 50, 50 fins, G10 0.25, steel 0.08 strip',.05,.05,.25,.08),('PET 23, 50 fins, G10 0.25, steel 0.08 strip',.023,.05,.25,.08),('PET 23, 50 fins, G10 0.25, steel 0.05 strip',.023,.05,.25,.05),('PET 23, 50 fins, G10 0.25 on fin line',.023,.05,0,.25),('nylon, 50 fins, G10 0.25, steel 0.08 strip',.06,.05,.25,.08)):
        for cr in ('normal','springy'):
            K.GUS=fin;K.RIB=rib;c,s,_,_,_,T=K.stack((1,-1,1,-1),cr,film=film)
            if not rib:T=T-K.GLUE*((abs(c-K.BAY/2)<3)[None,:]&(s<46)[:,None])
            if bat:T=T+(bat+K.GLUE)*((np.minimum(c,K.BAY-c)<3)[None,:])
            i=np.unravel_index(T.argmax(),T.shape);rows.append(dict(set=name,creases=cr,thickest_mm=float(T.max()),radius_mm=32+float(T.max()),at_Z=float(53+s[i[0]]),fits_R33=bool(T.max()<=1.0001)));print(rows[-1])
    save('packing',rows)
if __name__=='__main__' and sys.argv[1] in('mixed','final','pack'):
    w=sys.argv[1]
    if w=='pack':pack()
    if w=='mixed':mixed([('PET 23','PET 50',s,'steel 0.08',q,1) for s in ('301 full hard 0.08','Blue tempered 0.10','G10 0.25') for q in (1,2.88)]+[('Coated ripstop nylon 60','PET 50','G10 0.25','steel 0.08',1,1),('PET 23','PET 50','G10 0.25','steel 0.05',2.88,1),('PET 23','PET 50','G10 0.25','G10 0.10',2.88,1)],'mixed',5)
    if w=='final':mixed([('PET 23','PET 50','G10 0.25','steel 0.08',q,2) for q in (1,2.88)],'final',2)
if __name__=='__main__':
    w=sys.argv[1]
    if w=='ribs':ribs()
    if w=='soft':soft()
    if w=='layouts':cones([(l,'PET 50',q,1,.8,.08) for l in LAY for q in (1,2.88)],'layouts')
    if w=='strips':cones2([('spring','PET 50',s,q,1,6) for s in STRIP for q in (1,2.88)],'strips',8)
    if w=='films':cones2([('strip',f,'301 full hard 0.08',1,1,6) for f in FILMS],'films',4)
    if w=='mesh':cones2([(l,'PET 50','301 full hard 0.08',1,2,6) for l in ('drawn','strip','spring')],'mesh',3)