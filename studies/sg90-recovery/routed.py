"""Check native V5 export for shaft, case and leg motion. Use fine individual STL in mm."""
import sys, math, csv, hashlib, zipfile, io
from pathlib import Path
import numpy as np, trimesh as tm
from trimesh.collision import CollisionManager as CM
from trimesh.transformations import rotation_matrix as rot, translation_matrix as shift
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Downloads'/'Astros V5 routing.zip'
print('Archive SHA256',hashlib.sha256(p.read_bytes()).hexdigest())
with zipfile.ZipFile(p) as z:
    parts={Path(k).stem.split('gear - ')[-1]:tm.load_mesh(io.BytesIO(z.read(k)),file_type='stl') for k in z.namelist() if k.endswith('.stl') and 'Surface' not in k}
print(len(parts),'solids, max diameter',max(2*np.linalg.norm(v.vertices[:,:2],axis=1).max() for v in parts.values()))
with open('solids.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f)
    w.writerow(['name','closed','components','volume_mm3','xmin','ymin','zmin','xmax','ymax','zmax'])
    for k,v in sorted(parts.items()):
        w.writerow([k,v.is_volume,v.body_count,v.volume,*v.bounds.flatten()])
        print(k,v.is_volume,v.body_count,v.bounds.flatten().round(4))
assert all(v.is_volume for k,v in parts.items() if 'Tendon' not in k)

# The Part Studio exports the plunger tips flush at local y=-3.
# Check after 0.2 mm withdrawal and advance up to 2 mm at the down stop.
legs=[CM() for _ in range(3)]
def station(k):
    if k.startswith(('Arm ','TPU ','Magnet ','Plug ')):return int(k.split(' 0')[-1][0])-1
def axis(i):
    a=i*math.tau/3
    return np.array([-math.sin(a),math.cos(a),0.])
def swing(i,t):
    n=axis(i)
    return rot(math.radians(t),n,[28*n[1],-28*n[0],10.5])
fixed,drum,base,support=CM(),CM(),CM(),CM()
pins=[]
for k,v in parts.items():
    i=station(k)
    if i is not None:legs[i].add_object(k,v)
    elif 'Common shaft' in k or 'Horn insert' in k:
        shaft=k
        drum.add_object(k,v)
    elif k.startswith('Lock plunger'):
        pins.append(k)
        fixed.add_object(k,v,transform=shift(-.2*axis(int(k[-1])-1)))
    elif not k.startswith(('Pin 0','Torsion','Brake','Gusset','Tendon')):
        fixed.add_object(k,v)
        (support if 'SG90' in k else base).add_object(k,v)
def hits(a,b):
    return ' | '.join(k+' vs '+j for k,j in sorted(a.in_collision_other(b,return_names=True)[1]))
print('Static cradle and case vs shell and lid (floor bond is intended)',hits(support,base))
def pose(i,t):
    for k in parts:
        if station(k)==i:legs[i].set_transform(k,swing(i,t))
def put(fn,rows):
    with open(fn+'.csv','w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def cm(k):
    g=CM()
    g.add_object(k,parts[k])
    return g
managers={k:cm(k) for k in parts}
from itertools import combinations
new=('Pin capture','Pin seat','Fairlead','SG90','Tendon')
report=[]
for a,b in combinations(parts,2):
    if not a.startswith(new) and not b.startswith(new):continue
    gap=managers[a].min_distance_other(managers[b])
    if gap<.45:report.append(dict(part1=a,part2=b,distance_mm=gap,contact=hits(managers[a],managers[b])))
put('close_pairs',report)
rows=[]
for t in np.linspace(0,135,541):
    alpha=math.radians(t)*4.7/7.5
    for key in parts:
        if 'Common shaft' in key or 'Horn insert' in key:
            drum.set_transform(key,rot(alpha,[0,0,1]))
    for i in range(3):pose(i,t)
    r=dict(leg_deg=t,shaft_index_deg=math.degrees(alpha),shaft_gap_mm=drum.min_distance_other(fixed),shaft_contact=hits(drum,fixed))
    for i,m in enumerate(legs):
        r['leg'+str(i+1)]=hits(m,fixed) or hits(m,legs[(i+1)%3]) or hits(m,drum)
    rows.append(r)
for limit in [0,135]:
    for i in range(3):pose(i,limit)
    for i in range(3):
        for r in rows:
            pose(i,r['leg_deg'])
            r[f'leg{i+1}_others{limit}']=''.join(hits(legs[i],m) for j,m in enumerate(legs) if i!=j)
        pose(i,limit)
put('motion',rows)
print('min shaft clearance',min(r['shaft_gap_mm'] for r in rows),'contacts',set(v for r in rows for v in list(r.values())[3:] if v))
lock=[]
for d in np.linspace(-.2,2,45):
    for k in pins:
        i=int(k[-1])-1
        pm=CM()
        pm.add_object(k,parts[k],transform=shift(d*axis(i)))
        lock.append(dict(station=i+1,insertion_mm=d,contact=hits(pm,legs[i]) or hits(pm,base),gap_to_arm=pm.min_distance_other(legs[i])))
put('lock',lock)
print('lock contacts',set(r['contact'] for r in lock),'final',lock[-1])

# Routes occupy nested arcs; use both maximum wraps together for a conservative bound.
# Rotor-tail and hub-tail ends of line move inside the drilled ports with their owners.
from scipy.spatial.distance import cdist
import fcl
a=math.radians(65)
gx=(7.5+1.45-1.45*math.sin(a))/math.cos(a)
print('post x',gx)
routes=[]
for i in range(3):
    n=axis(i);e=np.array([n[1],-n[0],0.]);z=np.array([0.,0.,1.])
    pt=lambda x,y,h:x*e+y*n+h*z
    ring=lambda t:pt(7.5*math.cos(t),7.5*math.sin(t),5.8)
    eye=lambda t:pt(gx-1.45*math.cos(t),1.45-1.45*math.sin(t),5.8)
    line=np.vstack([[ring(t) for t in np.linspace(a+math.radians(88.802),a,248)],
        np.linspace(ring(a),eye(a),360)[1:],[eye(t) for t in np.linspace(a,math.pi/2,31)[1:]],
        np.linspace(eye(math.pi/2),pt(28,0,5.8),201)[1:],
        [pt(28+4.7*math.sin(t),0,10.5-4.7*math.cos(t)) for t in np.linspace(0,math.radians(135),241)[1:]]])
    routes.append(line)
print('min line-line surface gap',min(cdist(x,y).min() for x,y in combinations(routes,2))-.4)
put('wrap_envelope',[dict(station=i+1,index=j,x=x,y=y,z=z) for i,u in enumerate(routes) for j,(x,y,z) in enumerate(u)])
# Closest distance from a 0.4 mm line sampled every <=0.05 mm to fixed triangles.
checks=[]
for k,v in parts.items():
    if 'Common shaft' in k or k.startswith('Tendon') or station(k)!=None:continue
    g=fcl.BVHModel()
    g.beginModel(len(v.faces),len(v.vertices));g.addSubModel(v.vertices,v.faces);g.endModel()
    obj=fcl.CollisionObject(g)
    if k in pins:obj.setTranslation(-.2*axis(int(k[-1])-1))
    ball=fcl.CollisionObject(fcl.Sphere(.2))
    req=fcl.DistanceRequest()
    for i,line in enumerate(routes):
        if np.any(v.bounds[0]>line.max(0)+6) or np.any(v.bounds[1]<line.min(0)-6):continue
        def dist(p):
            ball.setTranslation(p)
            return fcl.distance(obj,ball,req,fcl.DistanceResult())
        gap=np.array([dist(p) for p in line])
        checks.append(dict(station=i+1,part=k,min_gap_mm=gap.min(),point_mm=str(line[gap.argmin()])))
put('routing',checks)
print('nearest stationary except fairlead',min((r for r in checks if not r['part'].startswith('Fairlead')),key=lambda x:x['min_gap_mm']))
print('pin events',[(r['station'],r['insertion_mm'],r['contact']) for r in lock if r['contact']][:12])
print('arm contacts',[(r['leg_deg'],r['leg1']) for r in rows if r['leg1']][:5])
