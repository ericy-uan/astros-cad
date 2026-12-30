import sys; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from geo_common import *
D=M[[n for n in M if 'Common shaft' in n][0]]
v=D.reshape(-1,3); r=np.hypot(v[:,0],v[:,1]); print('max r of shaft verts z<7.39:',r[v[:,2]<7.39].max(), ' z>7.41', r[v[:,2]>7.41].max(), r[v[:,2]>7.41].min())
H=M[[n for n in M if 'Horn' in n][0]]
for az in (0,120,240):
    a=math.radians(az); print('horn over anchor az',az,runs((4*math.cos(a),4*math.sin(a),0),(0,0,1),14,H))
A=M['Arm 01']
def sec(t,y,x0,x1,z0,z1,st=0.25):
    xs=np.arange(x0,x1+1e-9,st)+0.013
    for z in np.arange(z1,z0-1e-9,-st):
        m=inside(np.c_[xs,np.full_like(xs,y),np.full_like(xs,z+0.007)],t); print(f'{z:6.2f} '+''.join('#' if q else '.' for q in m))
    print('x from',x0,'to',x1,'step',st)
print('ARM y=0'); sec(A,0.013,22,34,5,18)
print('ARM y=1.5'); sec(A,1.5,22,34,5,18)
o=np.array((28,0,10.5))
print('radial rays from hinge in y=0 plane (solid intervals, mm from hinge axis); angle from +x toward +z')
for ang in range(0,360,15):
    a=math.radians(ang); u=(math.cos(a),0,math.sin(a)); print(ang,[(float(p),float(q)) for p,q in runs(o+(0,0.013,0),u,8,A)])
print('transverse width of port region: rays along y and normal through points on 45deg line')
u=np.array((1,0,1))/2**.5; w=np.array((-1,0,1))/2**.5
for s in (2.0,2.45,2.6,3,3.5,4,4.5,4.7,5.0):
    c=o+s*u
    print(s,'y',[(round(float(p)-4,3),round(float(q)-4,3)) for p,q in runs(c-(0,4,0),(0,1,0),8,A)],'n',[(round(float(p)-3,3),round(float(q)-3,3)) for p,q in runs(c-3*w,w,6,A)])
print('axial runs along 45deg line',[(float(p),float(q)) for p,q in runs(o,u,9,A)])
