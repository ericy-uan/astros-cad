"""Augment V5 routing STL with dimension-matched retainer models. No Onshape changes.
The spring is represented by its bounding annulus. Final brake by a conservative box
in section. These proxies check neighbours, not a replacement for a re-export.
"""
import sys, math, csv, hashlib, zipfile, io
from pathlib import Path
from itertools import combinations
import numpy as np, trimesh as tm
from trimesh.collision import CollisionManager as CM
from trimesh.transformations import rotation_matrix as rot, translation_matrix as shift
def read(p):
    with zipfile.ZipFile(p) as z:
        return {Path(k).stem.split('gear - ')[-1]:tm.load_mesh(io.BytesIO(z.read(k)),file_type='stl') for k in z.namelist() if k.endswith('.stl') and 'Surface' not in k}
def write(f,rows):
    with open(f+'.csv','w',newline='',encoding='utf8') as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def cyl(a,b,r):
    return tm.creation.cylinder(radius=r,segment=[a,b],sections=128)
def unite(*solids):
    return tm.boolean.union(solids,engine='manifold')
def remove(s,*tools):
    return tm.boolean.difference([s,*tools],engine='manifold')
def retainer(w=0):
    def X(a,b,r):return cyl([a,-8.1,12.5],[b,-8.1,12.5],r)
    def Y(a,b,r):return cyl([26,a,12.5],[26,b,12.5],r)
    seat=remove(Y(-6.5,-6,2.25),Y(-7,-5,.95),cyl([28,-7,10.5],[28,-5,10.5],1.15))
    cup=remove(Y(-10.3,-6.5,2.25),Y(-9.5,-6.3,1.72),Y(-10.6,-9.25,.88))
    cup=remove(unite(cup,X(18,24.25,1.55)),X(17,22.6,1.13),X(22.4,25.55,.8))
    bush=remove(X(18,18.6,1.1),X(17,19,.43))
    cross=unite(X(21.9,24.5,.7),X(21.15,21.95,1),X(16.05,21.25,.32),X(16.05,16.65,.75))
    cross.apply_translation([w,0,0])
    spring=remove(X(18.60,21.15+w,.87),X(18,22,.77))
    return {'Pin capture':cup,'Keeper bushing':bush,'Cross keeper':cross,
            'Keeper spring envelope':spring,'Pin seat':seat}
def ring(i):return rot(i*math.tau/3,[0,0,1])
def axis(i):return ring(i)[:3,1]
def swing(i,t):
    return rot(math.radians(t),axis(i),28*ring(i)[:3,0]+[0,0,10.5])
def station(k):
    if k.startswith(('Arm ','TPU ','Magnet ','Plug ')):return int(k.split(' 0')[-1][0])-1
def cm(parts):
    out=CM()
    for k,v in parts.items():out.add_object(k,v)
    return out
def gap(g,t):return max(0,g.min_distance_other(t))
def hits(g,t):
    return ' | '.join(a+' vs '+b for a,b in sorted(g.in_collision_other(t,return_names=True)[1]))
def load(p):
    parts=read(p)
    for k in list(parts):
        if k.startswith(('Pin seat','Pin capture')):del parts[k]
    keeper=retainer()
    for k,v in keeper.items():
        assert v.is_volume
        for i in range(3):
            parts[k+f' 0{i+1}']=v.copy().apply_transform(ring(i))
    return parts
def main(p):
    print('V5 routing SHA256',hashlib.sha256(p.read_bytes()).hexdigest())
    parts=load(p)
    assert len(parts)==48
    local=retainer()
    for k,v in local.items():print(k,round(v.volume,6),'mm3',v.is_volume)
    stat={k:v for k,v in parts.items() if station(k) is None and not k.startswith(('Lock plunger','Tendon','Cross keeper','Keeper spring','SG90 - Common','SG90 - Horn'))}
    rotors={k:v for k,v in parts.items() if k.startswith(('SG90 - Common','SG90 - Horn'))}
    moving={k:v for k,v in parts.items() if station(k) is not None}
    plungers={k:v for k,v in parts.items() if k.startswith('Lock plunger')}
    cross={k:v for k,v in parts.items() if k.startswith('Cross keeper')}
    stat_cm=cm(stat)
    checkers={k:cm({k:v}) for k,v in parts.items()}
    pairs=[]
    for a,b in combinations(parts,2):
        if not any(k.startswith(tuple(local)) for k in [a,b]):continue
        if np.any(parts[a].bounds[0]>parts[b].bounds[1]+2) or np.any(parts[b].bounds[0]>parts[a].bounds[1]+2):continue
        d=gap(checkers[a],checkers[b])
        if d>2:continue
        overlap=0.
        if d<1e-4:
            overlap=abs(tm.boolean.intersection([parts[a],parts[b]],engine='manifold').volume)
        pairs.append(dict(part_a=a,part_b=b,gap_mm=d,volume_overlap_mm3=overlap))
    write('cartridge_pairs',pairs)
    print('possible cartridge overlap >.0001 mm3', [r for r in pairs if r['volume_overlap_mm3']>.0001])
    print('nearest servo',min((r for r in pairs if 'SG90' in r['part_a']+r['part_b']),key=lambda r:r['gap_mm'],default='>2mm'))
    # Entire spring is inside its outer barrel. A full stroke cross pin envelope
    # checks the pull bead, the only part outside the cup, for all three stations.
    envelopes={}
    for i in range(3):
        envelopes[f'bead{i}']=cyl([16.05,-8.1,12.5],[17.3,-8.1,12.5],.75).apply_transform(ring(i))
        envelopes[f'stem{i}']=cyl([16.05,-8.1,12.5],[18.0,-8.1,12.5],.32).apply_transform(ring(i))
    print('pull bead and stem clearance to external parts',gap(cm(envelopes),cm({k:v for k,v in parts.items() if not k.startswith(tuple(local))})))
    for k,v in plungers.items():v.apply_translation(-.2*axis(int(k[-1])-1))
    # The compressed springs are enclosed inside the cartridge. Axles and sleeves
    # checked separately as coaxial running interfaces in the parent model.
    fixed=cm({**{k:v for k,v in stat.items() if not k.startswith(('Pin 0','Torsion'))},**plungers,**cross})
    drum=cm(rotors)
    legs=[cm({k:v for k,v in moving.items() if station(k)==i}) for i in range(3)]
    keeperonly=cm({k:v for k,v in stat.items() if k.startswith(tuple(local))}|cross)
    poses=[]
    for j in range(541):
        t=j/4
        for k in rotors:drum.set_transform(k,rot(math.radians(t*4.7/7.5),[0,0,1]))
        for k in moving:
            i=station(k)
            legs[i].set_transform(k,swing(i,t))
        zmax=max((swing(station(k),t)[2,:3]@v.vertices.T+swing(station(k),t)[2,3]).max() for k,v in moving.items() if station(k)==0)
        r=dict(arm_deg=t,shaft_deg=t*4.7/7.5,shaft_gap_mm=gap(drum,fixed),shaft_contact=hits(drum,fixed),
            min_keeper_clearance_mm=min(gap(g,keeperonly) for g in legs),zmax_leg01=zmax,
            flare_vertical_clearance_mm=52.94-zmax,band_vertical_clearance_mm=50-zmax)
        for i,g in enumerate(legs):
            r[f'leg{i+1}']=hits(g,fixed) or hits(g,legs[(i+1)%3]) or hits(g,drum)
        poses.append(r)
    write('with_keepers',poses)
    for col in ['shaft_gap_mm','min_keeper_clearance_mm','flare_vertical_clearance_mm','band_vertical_clearance_mm']:
        print(col,min(r[col] for r in poses))
    events=[(r['arm_deg'],r[k]) for r in poses for k in ['shaft_contact','leg1','leg2','leg3'] if r[k]]
    print(len(events),'events',events[:5])
    assert len(events)==3 and all(x==135 and 'unibody' in k for x,k in events)
    # Arc/angle parity and contact plane of soles.
    for k,v in moving.items():
        if k.startswith('TPU'):
            print(k, 'deployed zmin mm',v.copy().apply_transform(swing(station(k),135)).bounds[0,2])
    # Positive per-angle clearance to cartridge excludes a near miss between samples
    # if it exceeds the maximum one-sided circumferential displacement of any point.
    dmax=max(np.hypot(v.vertices[:,0]-28,v.vertices[:,2]-10.5).max() for k,v in moving.items() if station(k)==0)
    print('between-sample bound mm',2*dmax*math.sin(math.radians(.25/4)))
if __name__=='__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Downloads'/'Astros V5 routing.zip')
