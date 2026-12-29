"""Brace placement, worst case relative leg / flare position, and return load estimates.
Each pair is symmetric about a fin. All lengths in mm, all angles degrees.
"""
from math import *
from pathlib import Path
import csv
import numpy as np
root=Path(__file__).resolve().parent
def save(f,rows):
    with (root/(f+'.csv')).open('w',newline='',encoding='utf8') as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
phi0=atan2(.32,52.55)
phimax=atan2(48,24)
length=hypot(47,23.5)
diam=.4
def anchor(beta,R,h):
    return np.array([R*cos(radians(beta)),R*sin(radians(beta)),h])
def end(phi):
    # A line ends on a 0.30 offset from a nominal film station one mm inside the lip.
    return np.array([32+length*np.sin(phi)+.30*np.cos(phi),np.ones_like(phi)*.50,
                     53+length*np.cos(phi)-.30*np.sin(phi)])
def check(beta,R,h,pr=120,n=360):
    A=anchor(beta,R,h)
    theta=np.linspace(phi0,phimax,pr+1)
    P=end(theta)
    u=np.linspace(0,1,n+1)[None,:]
    x,y,z=[a+(b[:,None]-a)*u for a,b in zip(A,P)]
    # A cylinder of radius 36.63 overbounds every vertex swept about the hinge.
    # Use positive-part distances to the finite cylinder for every cross section.
    over=np.maximum(0,np.hypot(x-28,z-10.5)-36.63)
    lateral=np.maximum(0,abs(y)-3.001)
    D=np.hypot(over,lateral)-diam/2
    r=np.hypot(x,y)
    # Tight continuous radius bound on every chord. X endpoint grows monotonically
    # with phi, so the stowed line gives the smallest margin to the shell.
    v=P[:2,0]-A[:2]
    lam=np.clip(-np.dot(v,A[:2])/np.dot(v,v),0,1)
    Rmin=np.linalg.norm(A[:2]+lam*v)-diam/2
    Rmax=r[0].max()+diam/2
    # Refine using analytic nearest point per line and rotation bound. Uniform
    # sampling error bound here works for all points of the sampled arcs.
    motion_bound=hypot(length,.30)*(phimax-phi0)/(2*pr)
    segment_bound=np.linalg.norm(P-A[:,None],axis=0).max()/(2*n)
    j,k=np.unravel_index(D.argmin(),D.shape)
    a=P[:,0]-np.array([32,0,53])
    initial=np.cross(a,(A-P[:,0])/np.linalg.norm(A-P[:,0]))[1]
    return dict(beta_deg=beta,anchor_R_mm=R,anchor_Z_mm=h,
        min_leg_clearance_mm=D.min(),leg_conservative_bound_mm=D.min()-motion_bound-segment_bound,
        at_flare_deg=degrees(theta[j]),at_line_parameter=k/n,
        min_shell_mm=Rmin-32,launch_outer_R_mm=Rmax,opening_lever_mm=initial)
def evaluate(beta,R,h):
    A=anchor(beta,R,h);O=np.array([32,0,53])
    nominal=np.linalg.norm(end(phimax)-A)
    rows=[]
    for phi in np.linspace(phi0,phimax,241):
        P=end(phi)
        L=np.linalg.norm(P-A)
        arm=np.cross(P-O,(A-P)/L)[1]
        rows.append(dict(fold_angle_deg=degrees(phi),anchor_x_mm=A[0],anchor_y_mm=A[1],anchor_z_mm=A[2],
                x_mm=P[0],y_mm=P[1],z_mm=P[2],line_mm=L,extra_extension_mm=L-nominal,
                opening_lever_mm=arm,assumed_preload_N=.5+.015*(L-nominal),
                opening_per_fin_Nmm=2*arm*(.5+.015*(L-nominal))))
    return rows
def main():
    tests=[]
    for h in [5,7,9]:
        for R in [32.4,32.5,32.6]:
            for beta in [10,11,12,13,14,15,16]:
                tests.append(check(beta,R,h))
    save('brace_search',tests)
    print('positive candidates',sum(r['leg_conservative_bound_mm']>0 and r['min_shell_mm']>.08 and r['opening_lever_mm']>.10 for r in tests))
    for a in tests:
        if a['anchor_R_mm']==32.6 and a['anchor_Z_mm']==5:
            print('beta',a['beta_deg'],'leg',round(a['min_leg_clearance_mm'],3),'shell',round(a['min_shell_mm'],3),'lever',round(a['opening_lever_mm'],3),'folded R',round(a['launch_outer_R_mm'],4))
    beta,R,h=12,32.6,5
    print('refined',check(beta,R,h,800,2400))
    rows=evaluate(beta,R,h)
    print('folded',rows[0],'open',rows[-1])
    save('brace_motion',rows)
    # Entire deployed fin + film force assigned to 6 equal rib stations.
    # Force direction normal to the cone, weighted radius via annular area.
    xbar=(2/3)*(80**3-32**3)/(80**2-32**2)-32
    aero=[]
    for v in [10,12.5,15]:
        for f in [1.32857314,2.01084468,2.302298]:
            for factor in [1,1.5,2]:
                load=f*(v/12.5)**2*factor
                m=load*xbar*1.25/6
                T=m/(2*rows[-1]['opening_lever_mm'])
                aero.append(dict(v_mps=v,ref_axial_load_N=f,local_peak_factor=factor,
                    assumed_per_station_Nmm=m,min_per_strand_N=T,margin_at_05N_Nmm=rows[-1]['opening_per_fin_Nmm']-m,
                    margin_at_08N_Nmm=1.6*rows[-1]['opening_lever_mm']-m))
    save('brace_loads',aero)
    print('loaded example',aero[-2])
    # Cable path reference in both positions for all 12 paths.
    all_braces=[]
    for i in range(6):
        a=radians(60*i)
        rot=np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
        for sign in [-1,1]:
            clip=anchor(beta*sign,R,h)
            for stage,t in [('packed',phi0),('open',phimax)]:
                for where,v in [('shell',clip),('lip',end(t)*[1,sign,1])]:
                    x,y,z=rot@v
                    all_braces.append(dict(station=i+1,side=sign,state=stage,end=where,x_mm=x,y_mm=y,z_mm=z))
    save('brace_paths',all_braces)
if __name__=='__main__':main()
