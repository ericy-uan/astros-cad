"""Packing proof: how thick is the folded film at every point, and does it stay inside R33?

Units mm, N, MPa. Flat-fold geometry is exact (each pleat is two equal wedges hinged at the root).
c = distance round the shell from a fin line (0) to the next fin (33.51). The rib is at 16.76.
Crease thickness, adhesive and strap sizes are ASSUMED and listed in PLY / CREASE below.
"""
from pathlib import Path
import csv
import numpy as np
root=Path(__file__).resolve().parent
R0,R1,Z0,Z1=32.,80.,53.,77.
S=np.hypot(R1-R0,Z1-Z0); BAY=2*np.pi*R0/6
FILM,GUS,RIB,GLUE,CORD,STAY,BAND=.05,.10,.08,.05,.30,.40,.20
# thickness added where a 180 degree fold line runs, above the two plies themselves
CREASE={'hard pressed':(0.,0.),'normal':(.15,.25),'springy':(.30,.60)}     # film, gusset
def stack(dirs,crease,gusset=True,R1=R1,film=FILM,n=(671,215),stays=True):
    S=np.hypot(R1-R0,(R1-R0)/2)
    c=np.linspace(0,BAY,n[0],endpoint=False); s=np.linspace(0,S,n[1])
    C,Q=np.meshgrid(c,s)
    P=len(dirs); depth=(R1-R0)*2*np.pi/6/(2*P)*s/S
    ply=np.ones_like(C); T=np.full_like(C,film); fold=np.zeros_like(C)
    cf,cg=CREASE[crease]
    for k,d in enumerate(dirs):
        c0=(k+.5)*BAY/P
        x=((C-c0)*d+BAY/2)%BAY-BAY/2               # distance into the pleat
        inside=(x>=0)&(x<=depth[:,None])
        ply+=2*inside; T+=2*film*inside
        for edge in (0,depth[:,None]): fold+=cf*((abs(x-edge)<.25)&(depth[:,None]>.3))
    G=np.zeros_like(C)
    if gusset:                                      # two 0.1 leaves folded to one side of the fin
        a=np.arctan2(R1-R0,(R1-R0)/2); H=34.56*(R1-R0)/48
        D=np.hypot(18.803,30.423)*(R1-R0)/48; dx,dy=D*np.sin(a/2),D*np.cos(a/2)
        low=C*dy/dx                                 # crease line
        for top in (S,H): G+=(Q>=low)&(Q<=top+(dy-top)*C/dx)&(C<=dx)
        T+=GUS*G; fold+=cg*((abs(Q-low)<.35)&(C<=dx))
    ribs=(abs(C-BAY/2)<3)&(Q<46); T+=(RIB+GLUE)*ribs
    T+=BAND*(Q<3)
    z=Z0+Q
    if stays:                                       # line from Z5, 12 deg off, to the lip corner
        for u in (-1,1):
            line=u*(np.radians(12)*32.6+(.5-np.radians(12)*32.6)*(z-5)/(Z0+S-5))
            T+=STAY*(abs((C-line+BAY/2)%BAY-BAY/2)<STAY/2)
    T+=CORD*(abs(z-66)<.35)
    return c,s,ply,G,T,T+fold
def main():
    rows=[]
    layouts={'as drawn in patterns.py (all one way)':(1,1,1,1),'alternating + - + -':(1,-1,1,-1),'mirrored + + - -':(1,1,-1,-1)}
    print('mean plies at lip',503/203,' pleat depth at lip',50.265/8,' pitch',BAY/4)
    for name,d in layouts.items():
        # A pleat may not cross a fin line, the gusset is joined there.
        depth=50.265/8; cross=0
        for k,q in enumerate(d):
            c0=(k+.5)*BAY/4; e=c0+q*depth
            cross=max(cross,-e,e-BAY)
        start=S*(BAY/8)/depth if cross>0 else None
        for cr in CREASE:
            c,s,ply,G,plain,T=stack(d,cr)
            i=np.unravel_index(T.argmax(),T.shape); over=(T.max(1)>1.0)
            rows.append(dict(layout=name,crease=cr,max_film_plies=int(ply.max()),max_gusset_plies=int(G.max()),
                max_stack_mm=round(T.max(),3),max_at_Z=round(Z0+s[i[0]],1),max_at_c=round(c[i[1]],1),
                worst_R_mm=round(32+T.max(),3),heights_over_R33_pct=round(100*over.mean(),1),
                stack_at_cord_Z66=round(T[abs(Z0+s-66).argmin()].max(),3),
                stack_above_Z90=round(T[Z0+s>90].max(),3),
                pleat_crosses_fin_line_mm=round(max(cross,0),2),crosses_above_Z=None if start is None else round(Z0+start,1)))
            print(rows[-1])
    with (root/'packing.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    E,nu,sy=4000.,.38,100.; h=FILM; B=E*h**3/12/(1-nu**2)
    print('film B N.mm',B,'gusset B',B*8)
    for D in (1.,.5,.3,.15):                        # D = gap that a fresh 180 deg fold is squeezed into
        k=2.396/(D-h); print(f'gap {D}: elastic outer strain {100*k*h/2:.1f}% (PET yields near 2.5-4%), elastic squeeze force {B*k*k/2:.2f} N per mm of fold')
    # rib and film do not share a length when folded: rib arc 18 mm, film to tangent point 10.05 mm
    zr,zf=42.952+18,53+10.048; gap=zf-zr
    span=zr-53; bulge=np.sqrt(3/8*span*gap)
    print(f'rib tangent point packs at Z{zr:.2f}, the same film point at Z{zf:.2f}: {gap:.2f} mm slip needed. If glued, the film hoop bulges about {bulge:.1f} mm')
if __name__=='__main__':main()
