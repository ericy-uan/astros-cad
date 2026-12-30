import sys; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from geo_common import *
for th in (0,45,90,120,135):
    r=tautRoute(th); print(th,{k:(round(v,3) if not isinstance(v,tuple) else tuple(round(x,3) for x in v)) for k,v in r.items()}, 'pull',round(tautRoute(0)['outside']-r['outside'],3))
D=M[[n for n in M if 'Common shaft' in n][0]]
v=D.reshape(-1,3)
rr=np.hypot(v[:,0],v[:,1])
print('z levels',np.unique(v[:,2].round(2)))
for z in np.unique(v[:,2].round(2)):
    s=rr[abs(v[:,2]-z)<0.006]; u,c=np.unique(s.round(1),return_counts=True); print(z,[(float(a),int(b)) for a,b in zip(u,c) if b>3])
for z in (4.4,5.0,5.45,5.8,6.15,6.6,7.0,7.8,8.5,9.5):
    print('z',z)
    for az in range(0,360,15):
        a=math.radians(az); print('   az',az,runs((0,0,z),(math.cos(a),math.sin(a),0),12,D))
