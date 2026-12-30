# HISTORY: checks the FIRST DRAFT (0.10 line, 9 mm link, one 93 deg command). Final numbers: link_size.py and check_fit_checker.py.
"""Fit check of the new cord parts against the V5 routing STLs. python -I check_fit.py <this folder>. MEASURED distances
from sampled points on the new shapes to the exported triangles (sampling error about 0.1 on curved shapes)."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from geo_common import *
P=np.array
def rod(a,b,r,n=24):
    a,b=P(a,float),P(b,float); u=(b-a)/np.linalg.norm(b-a); v=np.cross(u,[0,1,0] if abs(u[1])<.9 else [1,0,0]); v/=np.linalg.norm(v); w=np.cross(u,v)
    L=np.linalg.norm(b-a); t=np.linspace(0,L,max(3,int(L/.2))); A=np.linspace(0,2*pi_,n,endpoint=False); rr=np.linspace(.2,1,5)*r
    side=[a+s*u+r*(np.cos(q)*v+np.sin(q)*w) for s in t[::3] for q in A[::2]]; caps=[c+k*(np.cos(q)*v+np.sin(q)*w) for c in (a,b) for k in rr for q in A]
    return np.array(side+caps)
pi_=math.pi
def opened(p,deg):
    a=math.radians(deg); q=p.copy(); dx,dz=p[:,0]-28,p[:,2]-10.5; q[:,0]=28+dx*math.cos(a)+dz*math.sin(a); q[:,2]=10.5-dx*math.sin(a)+dz*math.cos(a); return q
s2=math.sqrt(.5); h=P([28,0,10.5]); u=P([s2,0,s2]); t=P([-s2,0,s2])
lip=P([26.57,0,18.82]); A=P([26.37,0,22.]); B=P([25.81,0,31.]); scr=P([25.5,0,33.9])
parts={'cord in hole':rod(h+4.6*u,lip,.1),'braid loop and knot A':rod(P([26.47,0,20.4]),A,.4),'link':rod(A,B,.35),'knot B':rod(B,P([25.77,0,31.7]),.4),
       'screw head + washer':rod(scr-P([1.6,0,0]),scr,2.0)}
near=lambda p,t_,r=9: t_[(np.linalg.norm(t_.mean(1)-p.mean(0),axis=1)<60)]
near_=lambda q,T: (lambda g: ptd(q,g).min() if len(g) else 99)(T[((T.max(1)>q.min(0)-4)&(T.min(1)<q.max(0)+4)).all(1)])
skip=lambda n,k: ('Arm 0%d'%(k+1)==n) or 'endon' in n or 'Surface' in n
for k in range(3):
    print('STATION',k+1)
    for nm,p in parts.items():
        row=[]
        for d in (0,45,90,120,135):
            q=opened(p,d)[::2]; best=(99,'')
            for n,tri in M.items():
                if skip(n,k): continue
                T=L(tri,k); 
                lo,hi=q.min(0)-4,q.max(0)+4; keep=((T.max(1)>lo)&(T.min(1)<hi)).all(1)
                if not keep.any(): continue
                # hub inserts turn with the leg
                g=T[keep]
                if ('lug 0%d'%(k+1) in n) or ('agnet 0%d'%(k+1) in n) or ('Sole 0%d'%(k+1) in n): g=opened(T.reshape(-1,3),d).reshape(-1,3,3)
                x=ptd(q,g).min(); best=min(best,(x,n))
            row.append('%d: %.2f %s'%(d,best[0],best[1][:22]))
        print('  %-22s'%nm,' | '.join(row),'| max r folded %.1f, min x %.1f'%(np.hypot(p[:,0],p[:,1]).max(),p[:,0].min()))
# hole and plugs
print('hole axis to plug/magnet/bore centres (perp distance from line, minus radii):')
o=h+4.35*u
for nm,c,r in (('pin bore',h,1.),('plug',P([26,.3,12.5]),1.),('magnet',P([28,.3,7.67]),1.)):
    w=c-o; s=max(0,float(w@t)); print('  ',nm,round(np.linalg.norm(np.delete(w-s*t,1))-.65-r,2))
# fairlead gate and drum lips, station by station
gate=np.array([[x,y,z] for x in np.linspace(17.2,18.9,8) for y in np.linspace(-2.0,-0.9,6) for z in np.linspace(2.5,7.35,18)]+[[x,y,z] for x in np.linspace(17.2,18.9,8) for y in np.linspace(-.9,.3,5) for z in np.linspace(6.5,7.35,4)])
a=np.linspace(0,2*pi_,120,endpoint=False)
lipr=np.array([[r*math.cos(q),r*math.sin(q),z] for q in a for r in (7.4,8.0) for z in (4.2,4.6,5.1,6.5,6.9,7.4)])
r0=tautRoute(0,cord=.2,drum=7.4,hub=4.6)
print('route p,q,s,e with 0.2 braid',[tuple(round(v,3) for v in r0[c]) for c in 'pqse'],'nu %.2f'%r0['nu'],'outside %.2f'%r0['outside'])
for k in range(3):
    res=[]
    for n,tri in M.items():
        if 'airlead 0%d'%(k+1) in n: continue
        T=L(tri,k); x=near_(gate[::3],T); res.append((round(float(x),2),n))
    print('gate',k+1,sorted(res)[:4])
res=[(round(float(near_(lipr[::3],tri)),2),n) for n,tri in M.items() if 'shaft' not in n and 'endon' not in n]; print('lips',sorted(res)[:4])
for deg in (0,):
    c=[]
    for f in np.linspace(0,1,60): c.append(P(r0['p'])*(1-f)+P(r0['q'])*f)
    for f in np.linspace(0,1,40): c.append(P(r0['s'])*(1-f)+P(r0['e'])*f)
    c=np.array(c); d=np.linalg.norm(c[:,None]-gate[None],axis=2).min(1); print('cord centre to gate min',round(d.min(),2),'(cord radius 0.1)')
