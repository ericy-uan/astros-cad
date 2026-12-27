"""Orthographic comparison of the actual Onshape meshes, lower 58 mm.
No new solids. Run with the two exported zip files used by check_v4.py.
"""
from check_v4 import parts,v3,station,matrix,tm,np,Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.ndimage import maximum_filter,minimum_filter
def view(source,angle,az,el,half,centre):
    a,e=np.radians([az,el])
    w=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)])
    u=np.array([-np.sin(a),np.cos(a),0])
    v=np.cross(w,u)
    basis=np.stack((u,v,w),axis=1)
    n=1280
    scale=n/2/half
    depth=np.full((n,n),-1000.)
    pixels=np.full((n,n,3),[238.,245.,247.])
    palette={'arm':[29,106,160],'brake':[13,155,145],'tpu':[248,141,54],'shell':[166,193,209],'steel':[89,109,122]}
    for k,obj in source.items():
        if k.startswith(('Withdrawal','Torsion','Pin ','Coil','Return','Stator','Magnet','Axial','Guide','Armature','Astros access','Actuator')):continue
        coords=obj.vertices.copy()
        t=matrix(station(k),angle) if station(k) else np.eye(4)
        pts=(tm.transform_points(coords,t)-[0,0,centre])@basis
        pts[:,:2]=n/2+scale*pts[:,:2]
        normal=obj.face_normals@t[:3,:3].T@basis
        local=np.linalg.norm(coords[:,:2],axis=1)
        for i in np.flatnonzero(normal[:,2]>0.00001):
            ids=obj.faces[i]
            q=pts[ids]
            x0,y0=np.maximum(0,np.ceil(q.min(0)[:2]).astype(int))
            x1,y1=np.minimum(n,np.floor(q.max(0)[:2]).astype(int)+1)
            if x1<=x0 or y1<=y0: continue
            y,x=np.ogrid[y0:y1,x0:x1]
            A,B,C=q
            dx=x-A[0]
            dy=y-A[1]
            bx,by,bz=B-A
            cx,cy,cz=C-A
            den=bx*cy-cx*by
            if abs(den)<1e-9:continue
            b=(dx*cy-dy*cx)/den
            c=(dy*bx-dx*by)/den
            z=A[2]+b*bz+c*cz
            d=depth[y0:y1,x0:x1]
            mask=(b>=-1e-7)&(c>=-1e-7)&(b+c<=1.0000001)&(z>d)
            if not mask.any():continue
            d[mask]=z[mask]
            key='steel'
            if k.startswith('Arm 0'):
                key='arm'
                if local[ids].min()>32.25 and coords[ids,2].min()>21:key='brake'
            if k.startswith('TPU'):key='tpu'
            if k.startswith('Astros'):key='shell'
            shade=.5+.52*max(0,normal[i]@[-.44,.48,.76])+.12*normal[i,2]
            pixels[y0:y1,x0:x1][mask]=np.array(palette[key])*shade
    edge=(depth-minimum_filter(depth,3)>.69)&(depth>-1000)
    pixels[edge]*=.57
    return pixels.clip(0,255).astype('uint8')
navy='#153348'
fig=plt.figure(figsize=(14,6.1),facecolor='white')
fig.text(.035,.937,'ASTROS     /     ONSHAPE GEOMETRY     •     V3  AND  V4',color='#047f78',weight='bold',size=11)
fig.text(.035,.854,'How the brake clears the narrow opening',weight='bold',size=25,color=navy)
for j,(label,source,deg,half,zc) in enumerate([('V3   /   14 mm opening',v3,0,37,23),('V4   /   6.8 mm opening',parts,0,37,23),('V4   /   135° deployment',parts,135,64,17)]):
    x=.035+j*.318
    fig.text(x,.773,label,color=navy,size=14,weight='bold')
    ax=fig.add_axes([x,.085,.297,.654])
    ax.imshow(view(source,deg,-31,14 if j<2 else 23,half,zc),origin='lower')
    ax.axis('off')
fig.text(.035,.042,'Lower shell from exported meshes   /   Teal airbrakes, blue arms and fins, orange TPU soles   /   Wider field of view at right. Internal parts omitted.',color='#476174',size=11)
fig.savefig(Path(__file__).with_name('assembly.png'),dpi=155)
