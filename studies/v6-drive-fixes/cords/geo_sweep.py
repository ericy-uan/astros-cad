import sys; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from geo_common import *
h=np.array((28,0,10.5))
A=M['Arm 01']; S=M['Astros unibody']
def sw(p,deg):
    a=math.radians(deg); d=p-h
    return h+np.array((d[0]*math.cos(a)+d[2]*math.sin(a), d[1], -d[0]*math.sin(a)+d[2]*math.cos(a)))
u=np.array((1,0,1))/2**.5
print('deg | arm+sole+magnet+plug bbox | hub port exit (r4.5) and axis dir | exit ray: first hit shell/arm ahead')
for th in (0,15,30,45,60,75,90,105,120,135):
    B=np.concatenate([swing(M[n],0,th).reshape(-1,3) for n in ('Arm 01','TPU 85A - Sole 01')])
    e=sw(h+4.6*u,th); v=sw(h+u,th)-h
    hit=[(round(float(a),2),round(float(b),2)) for a,b in runs(e,v,60,S)]
    pts=np.array([sw(h+s*u,th) for s in np.linspace(2.45,4.5,5)])
    print(th,B.min(0).round(2).tolist(),B.max(0).round(2).tolist(),'| exit',e.round(2).tolist(),'dir',v.round(2).tolist(),'| shell ahead',hit[:2], 'max r', round(float(np.hypot(B[:,0],B[:,1]).max()),1))
print('min distance arm(+sole) to run cord points (x=18.07..24, y0, z5.8) and fairlead vertices per angle')
P=np.array([[x,0,5.8] for x in (18.07,20,22,23,24)])
for th in (0,45,90,120,135):
    T=np.concatenate([swing(M[n],0,th) for n in ('Arm 01',)])
    print(th,ptd(P,T).round(2).tolist(),'fairlead',float(ptd(M['Fairlead 01'].reshape(-1,3)[::7],T).min().round(2)))
T=M['Tendon folded 01'].reshape(-1,3)
print('tendon01 far end verts', T[T[:,0]>30].min(0).round(2), T[T[:,0]>30].max(0).round(2))
print('tendon01 drum end verts', T[T[:,0]<1].min(0).round(2), T[T[:,0]<1].max(0).round(2))
