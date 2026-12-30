"""Fold-out ribs for the V5 brake: geometry, stress, quasi-static opening, restraint, release pin.
Six spring steel strips under the film at 30+60n degrees. mm, N, N.mm, MPa. Angles from vertical.
ASSUMED: E 193 GPa, nu 0.3, yield 965-1400 MPa, uniform preform curvature, pressure laws below.
A sizing estimate. It is not a dynamic deployment simulation, a test or flight validation.
"""
from math import *
from pathlib import Path
import csv
import numpy as np
import bridle
root=Path(__file__).resolve().parent
def save(f,rows):
    with (root/(f+'.csv')).open('w',newline='',encoding='utf8') as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
E,nu,rho=193e3,.3,7.85e-3
Ep=E/(1-nu**2)          # strip is 50 times wider than thick, so plate bending
Y=(965.,1400.)
R0,Z0,R1,Z1=32.,53.,80.,77.
PHI=atan2(R1-R0,Z1-Z0);S=hypot(R1-R0,Z1-Z0)
END=46.                 # rib end, slant distance from the film root
def geometry(L,end=END):
    r=L/PHI;T=r*tan(PHI/2);zb=Z0-T
    return dict(bend_mm=L,bend_radius_mm=r,tangent_slant_mm=T,bend_start_Z=zb,
        tip_R=R0+end*sin(PHI),tip_Z=Z0+end*cos(PHI),free_length_mm=L+end-T,
        packed_tip_Z=zb+L+end-T,film_to_arc_gap_mm=r*(1/cos(PHI/2)-1))
def section(t,w):return Ep*w*t**3/12
def flex(L,at):
    """Delivered hinge moment / ideal end moment. The straight part of the strip bends too.
    Single resultant at film slant 'at', small deflection cantilever from the bend start."""
    T=geometry(L)['tangent_slant_mm'];a=T+at
    return 3*L*(a-L/2)*(a-T)/a**3
def torque(t,w,pre,L,phi):return section(t,w)*(radians(pre)-phi)/L
def beam(t,w,pre,L,bands,gap=.2,h=.25):
    """Packed strip, bend zone preformed. Shell is a hard limit at 0. A band caps lift at 'gap'
    (film stack and cord give). Both are one-sided. Returns z, lift, band forces, shell forces."""
    g=geometry(L);zb=g['bend_start_Z'];n=round(g['free_length_mm']/h);h=g['free_length_mm']/n
    EI=section(t,w);k0=radians(pre)/L
    k=EI/h**3*np.array([[12,6*h,-12,6*h],[6*h,4*h*h,-6*h,2*h*h],[-12,-6*h,12,-6*h],[6*h,2*h*h,-6*h,4*h*h]])
    N=2*(n+1);K=np.zeros((N,N));F=np.zeros(N)
    for e in range(n):
        j=slice(2*e,2*e+4);K[j,j]+=k
        q=min(max((L-e*h)/h,0),1)          # share of the element inside the bend zone
        F[2*e+1]-=EI*k0*q;F[2*e+3]+=EI*k0*q
    z=zb+np.arange(n+1)*h
    # Reduce to lift only, then solve the bounded quadratic by projected Newton steps.
    free=np.arange(2,N);w_=np.arange(0,len(free),2);r_=w_+1
    A=K[np.ix_(free,free)];f=F[free]
    G=np.linalg.solve(A[np.ix_(r_,r_)],np.c_[A[np.ix_(r_,w_)],f[r_]])
    Kc=A[np.ix_(w_,w_)]-A[np.ix_(w_,r_)]@G[:,:-1];fc=f[w_]-A[np.ix_(w_,r_)]@G[:,-1]
    lo=np.zeros(n);hi=np.full(n,np.inf);hold=[int(round((b-zb)/h))-1 for b in bands];hi[hold]=gap
    state=np.zeros(n,int);state[hold]=1
    for it in range(3000):
        x=np.where(state==1,np.where(np.isfinite(hi),hi,0),0.);m=state==0
        x[m]=np.linalg.solve(Kc[np.ix_(m,m)],fc[m]-Kc[np.ix_(m,~m)]@x[~m])
        q=Kc@x-fc                          # support force on the strip, outward positive
        cand=[(-(x[i])/.01,i,-1) for i in np.flatnonzero(m&(x<-1e-9))]
        cand+=[((x[i]-hi[i])/.01,i,1) for i in np.flatnonzero(m&(x>hi+1e-9))]
        if not cand:cand=[(-q[i],i,0) for i in np.flatnonzero((state==-1)&(q<-1e-9))]+[(q[i],i,0) for i in np.flatnonzero((state==1)&(q>1e-9))]
        if not cand:break
        _,i,st=max(cand);state[i]=st
    else:print('contact iteration not settled',bands)
    return z,np.r_[0,x],[max(0,-q[i]) for i in hold],np.where(state==-1,q,0)

def pressure(phi,law,tilt=0):
    """Pressure relative to the fully open value."""
    s=max(0,sin(min(phi+tilt,pi/2)))/sin(PHI)
    return {'newton':s*s,'linear':s,'constant':1.}[law]
def lever_area(phi):
    """Integral of slant distance times exposed width, one 60 degree station, pleats hidden."""
    return pi/3*(R0*S**2/2+sin(phi)*S**3/3)
def aero(v,F,k,phi,law='linear',tilt=0):
    """Closing. Reduces to brace_loads.csv at the open angle for tilt=0."""
    p=F*(v/12.5)**2*k/(pi*(R1**2-R0**2))
    return p*pressure(phi,law,tilt)*lever_area(phi)
def balance(t,w,pre,L,stays,law,v,F,k,tilt=0,knock=None):
    knock=flex(L,END) if knock is None else knock
    out=[]
    for s in stays:
        phi=radians(s['fold_angle_deg'])
        rib=torque(t,w,pre,L,phi)*knock
        c=aero(v,F,k,phi,law,tilt)
        out.append((degrees(phi),rib,s['opening_per_fin_Nmm'],c,rib+s['opening_per_fin_Nmm']-c))
    return np.array(out)
def stall(b):
    j=np.flatnonzero(b[:,4]<=0)
    return None if len(j)==0 else b[j[0],0]
def main():
    # a. Tangency
    geo=[geometry(L) for L in [12,15,18]];save('fold_geometry',geo)
    for g in geo:print('geometry',{k:round(v,3) for k,v in g.items()})
    g=geometry(15)
    a=np.linspace(0,PHI,20001);c=.5*(a[1:]+a[:-1]);da=a[1]-a[0];r=15/PHI
    x=R0+(np.sin(c)*r*da).sum();z=g['bend_start_Z']+(np.cos(c)*r*da).sum()
    print('integrated arc end',round(x,4),round(z,4),'distance off cone',round((x-R0)*cos(PHI)-(z-Z0)*sin(PHI),6))
    # b. 81 strips
    stays=bridle.evaluate(12,32.6,5)
    rows=[]
    for t in [.08,.1,.12]:
        for w in [4,5,6]:
            for pre in [90,100,110]:
                for L in [12,15,18]:
                    e=t/2*radians(pre)/L;kn=flex(L,END)
                    W=balance(t,w,pre,L,stays,'linear',15,2.302298,1.5)
                    rows.append(dict(t_mm=t,w_mm=w,preform_deg=pre,bend_mm=L,strain_pct=100*e,stress_uniaxial_MPa=E*e,
                      stress_plate_MPa=Ep*e,SF_on_965=Y[0]/(Ep*e),SF_on_1400=Y[1]/(Ep*e),
                      ideal_packed_Nmm=torque(t,w,pre,L,0),ideal_open_Nmm=torque(t,w,pre,L,PHI),delivered_share=kn,
                      delivered_packed_Nmm=kn*torque(t,w,pre,L,0),delivered_open_Nmm=kn*torque(t,w,pre,L,PHI),
                      min_margin_15mps_k1p5_Nmm=W[:,4].min(),at_deg=W[W[:,4].argmin(),0],
                      six_ribs_g=6*rho*t*w*(geometry(L)['free_length_mm']+10)))
    save('fold_strips',rows)
    ask=next(r for r in rows if (r['t_mm'],r['w_mm'],r['preform_deg'],r['bend_mm'])==(.1,5,100,15))
    print('as asked',{k:round(v,3) for k,v in ask.items()})
    ok=[r for r in rows if r['SF_on_965']>=1.15]
    print('strips with 1.15 on low yield',len(ok),'of',len(rows))
    for r in sorted(ok,key=lambda r:-r['min_margin_15mps_k1p5_Nmm'])[:6]:print('ranked',{k:round(v,3) for k,v in r.items()})
    best=max(ok,key=lambda r:r['min_margin_15mps_k1p5_Nmm'])
    B=(best['t_mm'],best['w_mm'],best['preform_deg'],best['bend_mm']);A=(.1,5,100,15)
    print('CHOSEN',B,geometry(B[3]))
    # c. Opening
    print('open aero check against brace_loads',aero(15,2.302298,1.5,PHI),'expect 28.4169')
    rows=[];curve=[]
    for name,q in [('asked',A),('chosen',B)]:
        for law,tilt in [('newton',0),('linear',0),('linear',10),('constant',0)]:
            for v in [10,12.5,15]:
                for F in [1.32857314,2.01084468,2.302298]:
                    for k in [1,1.5,2]:
                        b=balance(*q,stays,law,v,F,k,radians(tilt));s=stall(b)
                        rows.append(dict(strip=name,law=law,tilt_deg=tilt,v_mps=v,axial_ref_N=F,peak=k,
                            packed_margin_Nmm=b[0,4],min_margin_Nmm=b[:,4].min(),min_at_deg=b[b[:,4].argmin(),0],
                            open_margin_Nmm=b[-1,4],first_stall_deg='' if s is None else s))
                        if v==15 and F>2.3 and k==1.5:
                            for d in b[::4]:curve.append(dict(strip=name,law=law,tilt_deg=tilt,angle_deg=d[0],
                                rib_Nmm=d[1],stays_Nmm=d[2],aero_closing_Nmm=d[3],net_Nmm=d[4]))
    save('fold_balance',rows);save('fold_opening',curve)
    for name in ['asked','chosen']:
        for law,tilt in [('newton',0),('linear',0),('linear',10),('constant',0)]:
            s=[r for r in rows if r['strip']==name and r['law']==law and r['tilt_deg']==tilt]
            hit=[r for r in s if r['first_stall_deg']!='']
            print(name,law,'tilt',tilt,'stalls',len(hit),'of',len(s),
              [(r['v_mps'],round(r['axial_ref_N'],2),r['peak'],round(r['first_stall_deg'],1)) for r in hit])
    for r in rows:
        if r['law']=='linear' and r['tilt_deg']==0 and r['axial_ref_N']>2.3:
            print('balance',r['strip'],r['v_mps'],r['peak'],'packed',round(r['packed_margin_Nmm'],2),'min',round(r['min_margin_Nmm'],2),
              'at',round(r['min_at_deg'],1),'open',round(r['open_margin_Nmm'],2))
    none=[]
    for v in [10,12.5,15]:
        for k in [1,1.5,2]:
            s=stall(balance(*B,stays,'linear',v,2.302298,k,0,0));none.append((v,k,None if s is None else round(s,2)))
    print('stays only, no ribs, first stall',none)
    # Raising stay preload, other terms unchanged
    hi=[dict(s,opening_per_fin_Nmm=s['opening_per_fin_Nmm']*(s['assumed_preload_N']+.3)/s['assumed_preload_N']) for s in stays]
    for name,q in [('asked',A),('chosen',B)]:
        for law,tilt in [('linear',0),('linear',10),('constant',0)]:
            print('0.8 N stays',name,law,'tilt',tilt,[(v,k,'min',round(b[:,4].min(),2),'stall',None if stall(b) is None else round(stall(b),1))
              for v in [12.5,15] for k in [1,1.5,2] for b in [balance(*q,hi,law,v,2.302298,k,radians(tilt))]])
    # d. Packed restraint
    out=[]
    for name,q in [('asked',A),('chosen',B)]:
        zb=geometry(q[3])['bend_start_Z']
        for bands in [[95],[60],[62],[63],[64],[65],[66],[68],[60,95],[63,95],[64,95],[65,95],[66,80]]:
            z,d,P,C=beam(*q,bands)
            z2,d2,P2,C2=beam(*q,bands,h=.5)
            out.append(dict(strip=name,bands=' '.join(map(str,bands)),max_bow_mm=d.max(),bow_at_Z=z[d.argmax()],
                bow_coarse_mesh_mm=d2.max(),coarse_N=' '.join(f'{p:.3f}' for p in P2),shell_sum_N=C.sum(),max_bow_above_film_root_mm=d[z>=Z0].max(),
                radial_N_per_rib=' '.join(f'{p:.3f}' for p in P),hoop_N=' '.join(f'{p/(2*sin(pi/6)):.3f}' for p in P)))
            print('packed',out[-1])
    save('fold_packed',out)
    # closed form check of the single cord case
    L=15;a=95-geometry(L)['bend_start_Z'];k0=radians(100)/L
    print('closed form single cord N',3*section(.1,5)*k0*L*(a-L/2)/a**3)
    fit=min((r for r in out if r['strip']=='chosen'),key=lambda r:r['max_bow_mm']);print('BAND',fit)
    Pmax=max(float(x) for x in fit['radial_N_per_rib'].split())
    ribm=rho*B[0]*B[1]*(geometry(B[3])['free_length_mm']+10)
    station=18882.7*.05*1.39e-3/6+829.44*.1*1.39e-3+ribm       # g
    g20=station/1000*20*9.80665
    T=Pmax+g20
    print('station g',station,'20 g lateral N',g20,'hoop incl 20 g N',T,'pin load, no friction credit',T,'x3',3*T)
    for mu in [.1,.2,.3]:print('mu',mu,'pin tension if wrap friction helps',T*exp(-mu*radians(330)))
    for d in [.6,.8,1.]:print('pin dia',d,'root bending MPa at x3 load, 2 mm arm',32*3*T*2/(pi*d**3))
    # e. Mass
    for name,q in [('asked',A),('chosen',B)]:
        ribs=6*rho*q[0]*q[1]*(geometry(q[3])['free_length_mm']+10)
        cord=(2*2*pi*32.8+60)*pi*.15**2*.97e-3
        print('mass',name,'ribs',ribs,'two turn 0.3 mm cord',cord,'vehicle',283.2423+ribs+cord)
    # f. Pin withdrawal. Eye fixed in the body, pin rotates with the arm about X28 Z10.5.
    rows=[]
    for face in [25.5,28.,30.5]:
        for grip in [0,.5,1.]:                    # eye starts this far out from the pin root
            H=43-10.5;ex=face-grip-28;tip=face-2-28
            th=np.radians(np.linspace(0,20,200001))
            xb=ex*np.cos(th)-H*np.sin(th);i=np.argmax(xb<=tip);q=th[i]
            zb=H*cos(q)+ex*sin(q)
            rows.append(dict(pin_root_X=face,eye_from_root_mm=grip,release_deg=degrees(q),
                tip_dz_mm=H*cos(q)-tip*sin(q)-H,tip_dx_mm=tip*cos(q)+H*sin(q)-tip,
                eye_offset_across_pin_mm=zb-H,upward_pull_along_pin_share=sin(q),upward_pull_across_share=cos(q)))
            print('pin',{k:round(v,3) for k,v in rows[-1].items()})
    save('fold_pin',rows)
    print('travel lost per degree of arm play',H*radians(1))
if __name__=='__main__':main()
