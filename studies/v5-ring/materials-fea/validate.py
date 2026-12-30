"""Solver checks against theory, run side by side. python validate.py -> validation.json"""
import json,os,time
os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
from multiprocessing import Pool
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from fea import *
law=Law(193e3,.3,.08,6)
def elastica(a):
    def end(m):return solve_ivp(lambda s,y:[y[1],-a*np.cos(y[0]),np.sin(y[0])],(0,1),[0,m,0],rtol=1e-10,atol=1e-12).y[:,-1]
    return end(brentq(lambda m:end(m)[1],0,a*1.01))[2]
def beam():
    o={}
    for a in (.1,1,5):
        for n in (36,72):
            r=Rib(law,0,n,wall=False);y=r.solve(np.zeros(n),tip=a*law.EI/LRIB**2);d=np.sin(y).sum()*r.h/LRIB;e=elastica(a)
            o[f'cantilever PL2/EI={a} n={n}']=dict(fea=d,theory=e,err_pct=100*(d/e-1))
    r=Rib(law);o['free preform angle deg']=dict(fea=float(np.degrees(r.solve(np.zeros(r.n)+.01)[-1])),theory=100.);return o
def gradient():
    c=Cone((4000,.38,.05),law,(.8,.015),fin=(4000,.38,.1),batten=Law(193e3,.3,.08,4));g=np.random.default_rng(1)
    x=c.X+(c.T@g.normal(0,.05,c.T.shape[1])).reshape(-1,3);d=(c.T@g.normal(0,1,c.T.shape[1])).reshape(-1,3);e=1e-6
    F,_=c.assemble(x,0);n=(c.energy(x+e*d)-c.energy(x-e*d))/(2*e);a=float(F@d.ravel())
    return {'force = slope of energy':dict(fea=a,theory=float(n),err_pct=100*(a/n-1)),
        'vertical load on flat sector N':dict(fea=float(c.press(c.X,P0)[:,2].sum()),theory=2.302298/12,err_pct=float(100*(c.press(c.X,P0)[:,2].sum()/(2.302298/12)-1)))}
def disc(n):
    """Flat round sheet, clamped edge, pressure: Hencky w0 = 0.653 a (p a/(E t))^(1/3), centre force 0.431 (E t p2 a2)^(1/3), nu 0.3"""
    a,E,t_,p=40.,4000.,.05,1e-3;na=6;c=Cone.__new__(Cone);X=[[0,0,0]];T=['c'];g=[[0]*(na+1)]
    for j in range(1,n+1):
        g.append([]);
        for i in range(na+1):
            q=np.pi/6*i/na;X.append([a*j/n*np.cos(q),a*j/n*np.sin(q),0]);T.append('fix' if j==n else 'p0' if i==0 else 'p30' if i==na else 'free');g[-1].append(len(X)-1)
    tri=[k for j in range(n) for i in range(na) for k in ((g[j][i],g[j+1][i],g[j+1][i+1]),(g[j][i],g[j+1][i+1],g[j][i+1])) if len(set(k))==3]
    c.X=np.array(X,float);c.tri=np.array(tri);m=len(tri);c.C=np.tile([E*t_,.3],(m,1));x=c.X[c.tri];u=x[:,1]-x[:,0];v=x[:,2]-x[:,0];l=np.linalg.norm(u,axis=1);h=np.cross(u,v)[:,2]/l
    c.D=np.c_[1/l,-(u*v).sum(1)/l/(l*h),1/h];c.A=l*h/2;c.sg=np.ones(m);c.beams=[];c.tip=0;c.anchor=np.array([0,0,-1.]);c.stay=(0,0);c.L0=1
    R,C,V,k=[],[],[],0
    for i,q in enumerate(T):
        for w in {'c':[(0,0,1)],'p0':[(1,0,0),(0,0,1)],'p30':[(np.cos(np.pi/6),.5,0),(0,0,1)],'free':[(1,0,0),(0,1,0),(0,0,1)],'fix':[]}[q]:
            for z in range(3):
                if w[z]:R.append(3*i+z);C.append(k);V.append(w[z])
            k+=1
    import scipy.sparse as sp
    c.T=sp.csr_matrix((V,(R,C)),shape=(3*len(X),k));y=c.X.copy();y[:,2]=3*(1-(np.hypot(y[:,0],y[:,1])/a)**2);y=c.solve(p,y)
    t1,t2=green(y[c.tri[:na]],c.D[:na],c.C[:na])[5:7];w0=.653*a*(p*a/(E*t_))**(1/3);N=.431*(E*t_*p*p*a*a)**(1/3);f=float((t1+t2).mean()/2)
    return {f'inflated disc n={n}, centre rise mm':dict(fea=float(y[0,2]),theory=w0,err_pct=100*(y[0,2]/w0-1),converged=bool(c.ok)),f'inflated disc n={n}, centre force N/mm':dict(fea=f,theory=N,err_pct=100*(f/N-1))}
def sector(a):
    t=time.time();c=Cone((4000,.38,.05),law,(.8,.015),fin=(4000,.38,.1),refine=a[0],batten=Law(193e3,.3,.08,4) if a[1] else None);x=c.solve(P0)
    return {f'sector refine {a[0]} batten {a[1]}':dict(c.report(x),it=c.it,sec=round(time.time()-t,1))}
def go(j):
    try:return j[0](*j[1:])
    except Exception as e:return {f'{j[0].__name__}{j[1:]}':'FAILED '+repr(e)}
if __name__=='__main__':
    out={}
    with Pool(8) as p:
        for q in p.imap(go,[(beam,),(gradient,),(disc,10),(disc,20)]):
            out.update(q);print(json.dumps(q),flush=True)
    Path(__file__).with_name('validation.json').write_text(json.dumps(out,indent=1))