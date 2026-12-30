import sys; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from geo_common import *
F=M['Fairlead 01']; c=np.array((18.068,1.45,0))
print('fairlead radial extent from its axis by z')
for z in (2.6,3,4,5,5.15,5.4,5.8,6.2,6.45,6.6,7,7.3):
    print(z,[[(float(a),float(b)) for a,b in runs(c+(0,0,z),(math.cos(math.radians(a_)),math.sin(math.radians(a_)),0),4,F)] for a_ in (0,90,200)])
C=M[[n for n in M if 'cradle' in n][0]]
print('cradle verts unique'); print(np.unique(C.reshape(-1,3).round(2),axis=0).tolist())
def sect(t,z,xr,yr,st):
    xs=np.arange(xr[0],xr[1],st)+0.0137
    for y in np.arange(yr[1],yr[0]-1e-9,-st):
        P=np.c_[xs,np.full_like(xs,y+0.0071),np.full_like(xs,z+0.003)]
        print(f'{y:6.1f} '+''.join('#' if q else '.' for q in inside(P,t)))
    print('x',xr,'step',st,'z',z)
S=M['Astros unibody']
for z in (3.0,5.8,8.0): sect(S,z,(12,33),(-7,7),0.5)
print('floor under drum / anchors: solid z intervals in shell')
for r,a in ((0,0),(1,0),(4,0),(4,120),(4,240),(6,65),(12,30),(15,0)):
    print(r,a,[(float(p),float(q)) for p,q in runs((r*math.cos(math.radians(a))+.011,r*math.sin(math.radians(a))+.007,-1),(0,0,1),12,S)])
