"""Astros passive descent study. Run with Python 3 and NumPy. SI in dynamics.
This is a reduced-order panel model and geometric sampling, not CAD generation.
Optional --mesh points to the original 21-part Onshape STL zip (in mm).
"""
from pathlib import Path
import argparse, csv, hashlib, zipfile
import numpy as np
from math import pi, sin, cos, sqrt, acos, hypot
ROOT=Path(__file__).resolve().parent
G=9.80665
RHO=1.225
V=12.5
M=.32013
CN=1.28
R=32.7
RI=32.3
RM=(R+RI)/2
S=sqrt(.5)
Z0=22.
P=.00124 # provisional solid polymer, grams/mm3
BASE=pi*.032**2
CHUTE=2*M*G/(RHO*V**2) # whole V3 inferred drag area, chute included
def out(file,rows):
    with (ROOT/file).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        for row in rows:
            w.writerow({k:format(v,'.10g') if isinstance(v,(float,np.floating)) else v for k,v in row.items()})
def seg(r,x):
    return r*r*acos(x/r)-x*sqrt(r*r-x*x)
# V4 minus V3 shell volume measured in the two fine assembly exports.
# The final shell includes fork overlaps. See check_v4.py and volumes.csv.
SLOT=(44905.360224618984-43475.860234606815)*P
def geom(x,h,fin=0):
    # Cylindrical segment cut at local x. Integral 1.2 wide fin from x=17.5
    # passes through the arm and ends inside the brake wall.
    if (x,h,fin)==(19,17,1):return (617.6129993813774+617.6134309659751+617.613430518612)*P
    volume=(seg(R,x)-seg(RI,x)) if x else 0
    extra=1.2*((25.5-17.5)+(RI-30.5)) if fin else 0
    return 3*(volume+extra)*h*P
def patches(x,h,fin,n=50,nz=10):
    # Each row holds area [m2], body coordinates [m] and unit normal.
    rows=[]
    def add(xx,yy,zz,nx,ny,nz0,area):
        xr=28+S*(zz-10.5-(xx-28))
        zr=10.5-S*(zz-10.5+(xx-28))
        for a in (0,2*pi/3,4*pi/3):
            rows.append([area*1e-6,(xr*cos(a)-yy*sin(a))*.001,
                         (xr*sin(a)+yy*cos(a))*.001,zr*.001,
                         nx*cos(a)-ny*sin(a),nx*sin(a)+ny*cos(a),nz0])
    if x:
        # Discard strip hidden by 6 mm arm from incremental aerodynamic load.
        lo=np.arcsin(3/RM)
        d=(acos(x/RM)-lo)/n
        for a in lo+d*(np.arange(n)+.5):
            for sign in (-1,1):
                for z in Z0+(np.arange(nz)+.5)*h/nz:
                    add(RM*cos(a),sign*RM*sin(a),z,S*cos(a),-sign*sin(a),S*cos(a),RM*d*h/nz)
    if fin:
        for x0,x1 in [(17.5,25.5),(30.5,RI)]:
            for xx in x0+(np.arange(8)+.5)*(x1-x0)/8:
                for z in Z0+(np.arange(nz)+.5)*h/nz:
                    add(xx,0,z,0,1,0,(x1-x0)*h/(8*nz))
    return np.array(rows).reshape(-1,7)
def load(a,v=V,tilt=0,spin=0,cg=.055,pitch=0,cn=CN):
    r=a[:,1:4]-[0,0,cg]
    n=a[:,4:]
    flow=np.array([-sin(tilt)*v,0,cos(tilt)*v])-np.cross([0,pitch,spin],r)
    u=np.sum(flow*n,axis=1)
    forces=(.5*RHO*cn*a[:,0]*u*abs(u))[:,None]*n
    return forces.sum(0),np.cross(r,forces).sum(0)
def vt(m,area,rho=RHO):
    return sqrt(2*m*G/(rho*area))
def evaluate(label,x,h,fin,slope=0,n=50,nz=10):
    a=patches(x,h,fin,n,nz)
    # Compare flat 64 mm face with an ideal, full-radius shallow cone
    # at equal projected area. Only the incremental foreface drag is counted.
    db=CN*BASE*(cos(np.deg2rad(slope))**2-1)
    delta=load(a)[0][2]/(.5*RHO*V**2)+db
    new=0 if label=='V3' else SLOT+geom(x,h,fin)
    m=M+new/1000
    alpha=np.deg2rad(5)
    return dict(case=label,cut_x_mm=x,height_mm=h,fin=fin,base_slope_deg=slope,
        span_mm=2*sqrt(R**2-x*x) if x else 0,added_g=new,vehicle_g=1000*m,
        extra_CdA_m2=delta,extra_drag_N=.5*RHO*V**2*delta,
        equal_mass_speed_m_s=vt(M,CHUTE+delta),as_added_speed_m_s=vt(m,CHUTE+delta),
        spin_resistance_mNm=-1000*load(a,spin=2*pi)[1][2],
        pitch_torque_at_5deg_mNm=1000*load(a,tilt=alpha)[1][1],
        pitch_damping_mNm_s=-1000*(load(a,pitch=.2)[1][1]-load(a,pitch=-.2)[1][1])/.4,
        initial_braking_m_s2=.5*RHO*V**2*delta/m,
        mass_break_even_g=M*1000*delta/CHUTE)
def check_swing(cut,height,mesh):
    # Sample the complete 135 degree arc. The three stations are symmetric.
    radial=np.linspace(RI,R,9)[:,None]
    a=np.linspace(0,1,601)[None,:]*np.arccos(cut/radial)
    xx,yy=radial*np.cos(a),radial*np.sin(a)
    f=None
    if mesh:
        z=zipfile.ZipFile(mesh)
        print('STL archive SHA256',hashlib.sha256(Path(mesh).read_bytes()).hexdigest())
        def verts(tail):
            b=z.read(next(s for s in z.namelist() if s.endswith(tail)))
            return np.frombuffer(b[84:],dtype=[('n','<f4',3),('v','<f4',(3,3)),('c','<u2')])['v'].reshape(-1,3).astype(float)
        tri=np.vstack([verts('Arm 01.stl'),verts('Sole 01.stl')]).reshape(-1,3,3)
        f,indices=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True)
        indices=indices.reshape(-1,3)
        edge=np.unique(np.sort(np.stack((indices,np.roll(indices,1,axis=1)),axis=-1).reshape(-1,2),axis=1),axis=0)
        assert np.max(abs(f[:,1]))<=3.001
    rows=[]
    for deg in np.linspace(0,135,541):
        t=np.deg2rad(deg)
        # Lower panel edge is nearest to shell as sin(t)>=0.
        xb=28+(xx-28)*cos(t)+(Z0-10.5)*sin(t)
        gap=np.hypot(xb,yy).min()-32
        amin=60-np.degrees(np.arctan2(yy,xb)).max()
        zlow=10.5-(R-28)*sin(t)+min((Z0-10.5)*cos(t),(Z0+height-10.5)*cos(t))
        row=dict(angle_deg=deg,brake_shell_gap_mm=gap,sector_reserve_deg=amin,
                 brake_low_Z_mm=zlow,brake_above_TPU_landing_plane_mm=zlow+14.988)
        if f is not None:
            x,y,z=f.T
            heights=10.5-(x-28)*sin(t)+(z-10.5)*cos(t)
            # Conservative radial wall slab. Include edge crossings, since
            # the mesh has long shank triangles with neither end in the wall.
            xp=28+(x-28)*cos(t)+(z-10.5)*sin(t)
            limits=(sqrt(30.2**2-3**2),32.)
            band=heights[(xp>=limits[0])&(xp<=limits[1])]
            i,j=edge.T
            for limit in limits:
                pick=(xp[i]-limit)*(xp[j]-limit)<0
                u,w=i[pick],j[pick]
                band=np.r_[band,heights[u]+(limit-xp[u])*(heights[w]-heights[u])/(xp[w]-xp[u])]
            row.update(side_gap_mm=3.4-abs(y).max(),top_gap_mm=47.6-heights.max(),
                       bottom_gap_at_wall_mm=band.min()-2.5 if len(band) else float('nan'))
        # Bound the fin against stationary volumes near its swept path.
        # A conservative centre section over the entire 1.2 mm thickness.
        fx,fz=np.meshgrid(np.linspace(17.5,32.5,151),np.linspace(Z0,Z0+height,171))
        X=28+(fx-28)*cos(t)+(fz-10.5)*sin(t)
        Z=10.5-(fx-28)*sin(t)+(fz-10.5)*cos(t)
        row['fin_to_central_stack_bound_mm']=X.min()-16
        row['fin_to_guide_head_bound_mm']=np.hypot(np.maximum(0,abs(X-19)-2.25),np.maximum(0,Z-19)).min()
        row['fin_to_keeper_bound_mm']=np.hypot(np.maximum(0,X-22),np.maximum(0,Z-17.5)).min()
        row['fin_above_floor_in_body_mm']=Z[X<=32].min()-2.5 if (X<=32).any() else float('nan')
        rows.append(row)
    if mesh: out('sweep.csv',rows)
    else: out('sweep_panels_only.csv',rows)
    for k in rows[0]:
        print('minimum',k,round(np.nanmin([q[k] for q in rows]),5))
    assert min(r['brake_shell_gap_mm'] for r in rows)>.29
    assert min(r['sector_reserve_deg'] for r in rows)>0
    assert rows[-1]['brake_above_TPU_landing_plane_mm']>=2
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--mesh')
    args=ap.parse_args()
    trials=[evaluate('V3',0,0,0),evaluate('Tight slots',0,0,0),evaluate('Fins only',0,17,1)]
    for slope in (0,10,20):
        for x in (31,29,27,25,23,21,19):
            for h in (11,13,15,17):
                for fin in (0,1):
                    trials.append(evaluate(f'X{x}-H{h}-F{fin}-B{slope}',x,h,fin,slope))
    out('candidates.csv',trials)
    print('restored slot estimate g',SLOT)
    winner=max((t for t in trials if t["fin"] and t["base_slope_deg"]==0),key=lambda t:t['extra_drag_N'])
    x,h=winner["cut_x_mm"],winner["height_mm"]
    print(winner)
    check_swing(x,h,args.mesh)
    # Check resolution and reflection symmetry.
    check=evaluate('fine',x,h,1,0,100,20)
    for key in ['extra_drag_N','spin_resistance_mNm','pitch_torque_at_5deg_mNm']:
        err=abs(check[key]/winner[key]-1)
        print('refinement relative change',key,err)
        assert err<.001
    a=patches(x,h,1)
    assert np.linalg.norm(load(a)[1])<1e-10
    assert load(a,spin=-2*pi)[1][2]>0
    # Baseline is the V3 vehicle under an unchanged, already open canopy.
    # Each trial has the same assumed baseline drag area at its reference speed.
    # Exposure multiplies incremental panel loads only. It is a scenario.
    sensitivity=[]
    m=winner['vehicle_g']/1000
    for speed in [10,11,12.5,14,15]:
        ref=2*M*G/(RHO*speed**2)
        for cn in [.8,1.28,1.6]:
            for exposure in [.4,.7,1]:
                k=winner['extra_CdA_m2']*cn/CN*exposure
                sensitivity.append(dict(reference_m_s=speed,cn=cn,exposure=exposure,
                    equal_mass_m_s=vt(M,ref+k),added_mass_m_s=vt(m,ref+k),
                    extra_force_N=.5*RHO*speed**2*k,net_speed_change_m_s=vt(m,ref+k)-speed))
    out('sensitivity.csv',sensitivity)
    # Numerical integration. Start at the old terminal speed for each mass
    # with the panels inactive, then apply the entire incremental drag at t=0.
    history=[]
    for label,mass,scale in [('equal mass',M,1),('added mass',m,1),('added mass, 40% exposure',m,.4)]:
        area=CHUTE+winner['extra_CdA_m2']*scale
        v=vt(mass,CHUTE)
        def acc(u): return G-.5*RHO*area*u*abs(u)/mass
        dt=.01
        for i in range(601):
            if not i%5:history.append(dict(case=label,time_s=dt*i,speed_m_s=v,braking_m_s2=-acc(v)))
            v+=dt*acc(v+.5*dt*acc(v))
        assert abs(v-vt(mass,area))<.00005
    out('response.csv',history)
    # Only incremental moments. Up is +Z. A positive pitch displaces the
    # top towards +X. Tether tension is modelled as vertical at the attachment.
    moments=[]
    for cg in [.04,.055,.07]:
        for deg in [-15,-10,-5,0,5,10,15]:
            angle=np.deg2rad(deg)
            torque=load(a,tilt=angle,cg=cg)[1][1]
            for offset in [0,.005,.02,.04]:
                tension=2.8
                tether=-tension*offset*sin(angle)
                moments.append(dict(cg_mm=cg*1000,tilt_deg=deg,lever_mm=offset*1000,tension_N=tension,
                    panel_pitch_mNm=torque*1000,tether_mNm=tether*1000,
                    combined_mNm=(torque+tether)*1000))
    out('moments.csv',moments)
    print([t for t in moments if t['tilt_deg']==5 and t['cg_mm']==55])
    # Drag and torque about one hinge, including central strip for a load screen.
    # Integral of pressure on each side of the curved plate, free-stream only.
    rows=[]
    for speed in [10,12.5,15]:
        for deg in np.linspace(0,135,136):
            t=np.deg2rad(deg)
            phi=np.linspace(-acos(x/RM),acos(x/RM),501)
            ca=np.cos(phi)
            normal=-sin(t)*ca
            q=.5*RHO*CN*speed**2
            da=RM*h*1e-6
            # unit normal of original outer face rotated about +Y.
            # local torque y = (z-10.5)*cos(phi) times signed pressure.
            moment=da*q*np.trapezoid(normal*abs(normal)*ca,phi)*(Z0+h/2-10.5)
            rows.append(dict(speed_m_s=speed,angle_deg=deg,opening_moment_Nmm=moment))
    out('hinge.csv',rows)
    print('peak adverse hinge moment',min(rows,key=lambda e:e['opening_moment_Nmm']))


