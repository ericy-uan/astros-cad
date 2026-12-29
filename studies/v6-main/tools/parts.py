"""Read an Onshape binary STL Part Studio export, keeping the assembly axes (mm)."""
from pathlib import Path
import io, csv, sys, zipfile
import numpy as np
import trimesh as tm
import math

ROOT=Path(__file__).resolve().parent.parent
X,Y,Z=np.eye(3)
def rotate(deg, axis=Z, point=None):
    return tm.transformations.rotation_matrix(math.radians(deg),axis,point)
def translated(vec):
    return tm.transformations.translation_matrix(np.array(vec))
def transformed(part,T):
    return part.copy().apply_transform(T)
def moved(part,vec):
    return part.copy().apply_translation(vec)
def station(i):
    return rotate(120*(i-1))
def swing(i,a):
    U=station(i)
    return U@rotate(a,Y,[28,0,10.5])@np.linalg.inv(U)
def load(filename='V6.0.zip'):
    meshes={}
    with zipfile.ZipFile(ROOT/'source'/filename) as z:
        for f in z.namelist():
            if not f.lower().endswith('.stl'): continue
            name=Path(f).stem.replace('Astros - Shell and gear - ','')
            if name.startswith("Surface "):continue
            part=tm.load_mesh(io.BytesIO(z.read(f)),file_type='stl')
            if name in meshes: raise ValueError('Duplicate name '+name)
            meshes[name]=part
    return meshes
def find(parts,prefix):
    relevant=[k for k in parts if k.startswith(prefix)]
    if len(relevant)!=1:raise ValueError(f'{prefix}: {relevant}')
    return parts[relevant[0]]
def ray(part,p,axis):
    return sorted([float(np.round((r-p)@axis,5)) for r in part.ray.intersects_location([p],[axis])[0]])
def vtxt(v):return ' '.join('%g'%val for val in np.round(v,4))
def inventory(filename):
    parts=load(filename)
    with (ROOT/'analysis'/(Path(filename).stem+'_inventory.csv')).open('w',encoding='utf-8',newline='') as fp:
        writer=csv.writer(fp)
        writer.writerow(['name','volume_mm3','min_xyz','max_xyz','dimensions_mm','Rmax_mm','triangle_count','body_count','watertight','outward'])
        for k,m in sorted(parts.items()):
            row=[k,round(m.volume,4),vtxt(m.bounds[0]),vtxt(m.bounds[1]),vtxt(m.extents),round(np.linalg.norm(m.vertices[:,:2],axis=1).max(),5),len(m.faces),m.body_count,m.is_watertight,m.is_volume]
            writer.writerow(row)
            if ('02' not in k and '03' not in k and 'posed' not in k) or not m.is_volume or m.body_count!=1: print(*row[:4],*row[5:7],'' if m.is_volume and m.body_count==1 else row[7:])
    print(len(parts),'solids')
    for name in ['Astros unibody','Arm 01','Pin 01']:
        if name not in parts: continue
        part=parts[name]
        for x,z in [(28,10.5),(28.9,10.5),(29.03,10.5),(29.10,10.5),(26,12.5)]:
            print(name,x,z,np.round(np.array(ray(part,[x,-35,z],Y))-35,4))
    if 'Astros unibody' in parts:print('floor',ray(parts['Astros unibody'],[0,0,-1],Z))
if __name__=='__main__':inventory(sys.argv[1] if len(sys.argv)>1 else 'V6.0.zip')
