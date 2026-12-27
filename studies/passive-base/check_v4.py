"""Sample actual V4 triangle meshes, in assembly coordinates, through the released swing.
Dependencies: trimesh, scipy, numpy, python-fcl. No CAD geometry is generated.
Usage: python check_v4.py [path to the stowed V4 STL zip] [path to V3 zip]
"""
import sys
from pathlib import Path
import numpy as np, trimesh as tm,zipfile,io,hashlib
import fcl
def load_mesh(path):
    print('SHA256',hashlib.sha256(path.read_bytes()).hexdigest())
    with zipfile.ZipFile(path) as z:
        return {Path(k).stem.split('assembly - ')[-1]:tm.load_mesh(io.BytesIO(z.read(k)),file_type='stl') for k in z.namelist() if k.lower().endswith('.stl')}
p=Path.home()/'Downloads'
parts=load_mesh(Path(sys.argv[1]) if len(sys.argv)>1 else p/'Astros V4 stowed check.zip')
assert len(parts)==36 and all(v.is_volume for v in parts.values())
print('Folded diameter',max(2*np.linalg.norm(v.vertices[:,:2],axis=1).max() for v in parts.values()))
print('Shell volume',parts['Astros unibody'].volume,'arm volume',parts['Arm 01'].volume)

import csv,math
v3=load_mesh(Path(sys.argv[2]) if len(sys.argv)>2 else p/'Astros V3 stowed check.zip')
assert set(v3)==set(parts) and all(m.is_volume for m in v3.values())
with Path(__file__).with_name('volumes.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['part','v3_mm3','v4_mm3','net_mm3','added_polymer_g'])
    for k,v in sorted(parts.items()):
        dv=v.volume-v3[k].volume
        if abs(dv)>.001:
            assert k.startswith(('Arm 0','Astros unibody'))
            w.writerow([k,v3[k].volume,v.volume,dv,dv*.00124])
for name,m in [('V3',v3),('V4',parts)]:
    b=m['Astros unibody'].vertices
    print(name,'wall edges near station 1',np.unique(np.round(b[(b[:,0]>29.5)&(abs(b[:,1])<8)&(b[:,2]>42)&(b[:,2]<55)],3),axis=0))

from trimesh.collision import CollisionManager
def station(k):
    if k.startswith(('Arm 0','TPU','Magnet')):
        return int(k.split(' 0')[-1][0])
    return 0
def matrix(i,deg=0,retract=False):
    a=(i-1)*math.tau/3
    axis=np.array([-np.sin(a),np.cos(a),0.])
    if retract:return tm.transformations.translation_matrix(-axis*2)
    return tm.transformations.rotation_matrix(math.radians(deg),axis,[28*np.cos(a),28*np.sin(a),10.5])
moving={i:CollisionManager() for i in range(1,4)}
fixed=CollisionManager()
for k,v in parts.items():
    if station(k):
        moving[station(k)].add_object(k,v)
    elif not k.startswith(('Return spring','Pin ','Torsion spring')):
        mat=np.eye(4)
        if k.startswith('Lock plunger'):mat=matrix(int(k[-1]),retract=True)
        if k.startswith(('Axial keeper','Armature')):mat[2,3]=3.5
        fixed.add_object(k,v,transform=mat)
def pose(i,deg):
    T=matrix(i,deg)
    for k in parts:
        if station(k)==i:moving[i].set_transform(k,T)

# Clearance of coincident bearing surfaces cannot be judged by independently
# tessellated cylinders. Exclude shafts, torsion sleeves and compressible ring.
def names(a,b):
    return sorted(a.in_collision_other(b,return_names=True)[1])
def fmt(pairs):
    return ' | '.join(a+' / '+b for a,b in pairs)
data=[]
for deg in np.linspace(0,135,541):
    for i in moving: pose(i,deg)
    for i in moving:
        hits=names(moving[i],fixed)
        hits2=names(moving[i],moving[i%3+1])
        row=dict(angle_deg=deg,station=i,fixed_contacts=fmt(hits),adjacent_contacts=fmt(hits2))
        data.append(row)
        if hits or hits2: print(row)
# Also compare a moving leg against both adjacent legs held at either limit.
for other in [0,135]:
    for i in moving:pose(i,other)
    for i in moving:
        for row in data[i-1::3]:
            pose(i,row['angle_deg'])
            hits=sum((names(moving[i],moving[j]) for j in moving if j!=i),[])
            row['neighbours_at_'+str(other)]=fmt(hits)
            if hits:print(row)
        pose(i,other)
with Path(__file__).with_name('v4_motion.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(data[0]))
    w.writeheader()
    w.writerows(data)
print('Station samples',len(data))

