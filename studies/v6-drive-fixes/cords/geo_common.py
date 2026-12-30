import sys, os
sys.dont_write_bytecode=True
R=r"PROJECT\servo-drive\review"
sys.path.insert(0,R)
from mesh import *
M=load()
def comps(t):
    v=t.reshape(-1,3).round(3); u,i=np.unique(v,axis=0,return_inverse=True); f=i.reshape(-1,3)
    p=np.arange(len(u))
    def fd(a):
        while p[a]!=a: p[a]=p[p[a]]; a=p[a]
        return a
    for a,b,c in f:
        for x in (b,c): p[fd(x)]=fd(a)
    lab=np.array([fd(a) for a in f[:,0]])
    e=np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],axis=1); _,n=np.unique(e,axis=0,return_counts=True)
    return [t[lab==l] for l in np.unique(lab)], int((n!=2).sum())
def vol(t): return np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6
def bb(t): return t.reshape(-1,3).min(0).round(2).tolist(), t.reshape(-1,3).max(0).round(2).tolist()
def L(t,k): return t@rotz(120*k)   # world -> local of station k
def tautRoute(theta,drum=7.5,cord=0.4,hub=4.7,wrap=135,hx=28,hz=10.5,px=18.068,py=1.45,post=1.25,cz=5.8):
    from math import atan2,acos,asin,sin,cos,sqrt,hypot,radians as rd,degrees as dg,pi
    rf=post+cord/2; span=hypot(px,py); nu=atan2(py,px)+acos((drum+rf)/span); au=rd(wrap-90-theta)
    ex,ez=hx,hz-hub; low=rd(-90); left=0
    for i in range(40):
        wr=hypot(px-ex,py); back=atan2(py,px-ex)%(2*pi); mu=back-acos(rf/wr)
        sx,sy=px-rf*cos(mu),py-rf*sin(mu)
        vr=hypot(hx-sx,hz-cz); low=atan2(hz-cz,hx-sx)+acos(hub/vr)-pi; left=au-low
        if left<0: low=au
        ex=hx+hub*cos(low); ez=hz+hub*sin(low)
    br=mu-nu
    p=(drum*cos(nu),drum*sin(nu),cz); q=(px-rf*cos(nu),py-rf*sin(nu),cz); s=(sx,sy,cz); e=(ex,0,ez)
    d=lambda a,b: sqrt(sum((i-j)**2 for i,j in zip(a,b)))
    out=d(q,p)+rf*br+d(e,s)+max(left,0)*hub
    return dict(nu=dg(nu),bearing=dg(br),low=dg(low),left=dg(left),p=p,q=q,s=s,e=e,outside=out,feed=d(p,q),arc=rf*br,run=d(s,e),wraplen=max(left,0)*hub)
def ptd(P,t):
    """distance from each point to triangle soup"""
    a,b,c=t[:,0],t[:,1],t[:,2]; ab,ac=b-a,c-a
    out=np.empty(len(P))
    n=np.cross(ab,ac); nn=(n*n).sum(1); nn=np.where(nn<1e-18,1e-18,nn)
    for i,p in enumerate(P):
        ap=p-a; d=(ap*n).sum(1)
        g=(np.cross(ab,ap)*n).sum(1)/nn; bb_=(np.cross(ap,ac)*n).sum(1)/nn
        inface=(g>=0)&(bb_>=0)&(g+bb_<=1)
        best=np.where(inface,d*d/nn,np.inf)
        for u,v in ((a,b),(b,c),(c,a)):
            e=v-u; s=np.clip(((p-u)*e).sum(1)/np.maximum((e*e).sum(1),1e-18),0,1)
            q=p-u-s[:,None]*e; best=np.minimum(best,(q*q).sum(1))
        out[i]=math.sqrt(best.min())
    return out
def route(k,th=0,n=None):
    r=tautRoute(th); seg={}
    R=rotz(120*k)
    p,q,s,e=[np.array(r[x]) for x in 'pqse']
    seg['feed']=np.array([p+(q-p)*f for f in np.linspace(0,1,33)])@R.T
    seg['run']=np.array([s+(e-s)*f for f in np.linspace(0,1,21)])@R.T
    return seg
