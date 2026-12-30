"""Packing, cord tension and release-pin load for the variants. Uses packing.py and ../fold.py without changing them.
Units mm, N, MPa. The cord sits at Z66. ASSUMED: glass-epoxy E 20 GPa, 400 MPa; blue steel yield 1445 MPa; 301 steel yield 965 MPa."""
import sys,csv
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent;sys.path[:0]=[str(here),str(here.parent)]
import packing as K, fold
RIB={'steel 0.08, 100 deg':(.08,193e3,.3,100,965.),'glass-epoxy 0.25, 90 deg':(.25,20e3,.15,90,400.),'glass-epoxy 0.25, 70 deg':(.25,20e3,.15,70,400.),'blue steel 0.10, 80 deg':(.10,206e3,.3,80,1445.)}
#        film, fin film, rib, fin-line strip, stay when packed, cord, lip radius
SET={'as drawn':(.05,.10,'steel 0.08, 100 deg',0,.40,.30,80),
     'drawn + strips':(.05,.10,'steel 0.08, 100 deg',.08,.40,.30,80),
     'materials study set':(.023,.05,'glass-epoxy 0.25, 90 deg',.08,.33,.30,80),
     'materials study set, 0.15 cord':(.023,.05,'glass-epoxy 0.25, 90 deg',.08,.33,.15,80),
     'materials study set, lip R60, 0.15 cord':(.023,.05,'glass-epoxy 0.25, 70 deg',.08,.33,.15,60)}
def pack(s,crease):
    film,fin,rib,strip,stay,cord,R1=SET[s]
    keep=(K.FILM,K.GUS,K.RIB,K.STAY,K.CORD);K.GUS,K.RIB,K.STAY,K.CORD=fin,RIB[rib][0],stay,cord
    try:c,z,ply,G,plain,T=K.stack((1,-1,1,-1),crease,R1=R1,film=film)
    finally:K.FILM,K.GUS,K.RIB,K.STAY,K.CORD=keep
    if strip:m=np.minimum(c,K.BAY-c)<3;T=T.copy();T[:,m]+=strip+K.GLUE
    i=np.unravel_index(T.argmax(),T.shape);return T.max(),K.Z0+z[i[0]],100*(T.max(1)>1).mean()
def cord(rib):
    t,E,nu,pre,Y=RIB[rib];old=fold.Ep;fold.Ep=E/(1-nu**2)
    try:
        z,x,P,C=fold.beam(t,6,pre,18,[66],.2);stress=fold.Ep*t/2*np.radians(pre)/18
    finally:fold.Ep=old
    hoop=P[0]/(2*np.sin(np.pi/6));side=.115          # 20 g sideways on one bay, from fold.log
    return P[0],hoop,hoop+side,stress,Y/stress
def main():
    rows=[]
    for s in SET:
        P,h,T,st,sf=cord(SET[s][2])
        for cr in K.CREASE:
            t,z,over=pack(s,cr)
            rows.append(dict(set=s,crease=cr,stack_mm=round(t,3),outer_R_mm=round(32+t,3),at_Z=round(z,1),spare_mm=round(1-t,3),heights_over_R33_pct=round(over,1),fits_R33=bool(t<=1),
                rib_push_on_cord_N=round(P,2),cord_tension_N=round(h,2),pin_load_with_20g_N=round(T,2),pin_design_load_x3_N=round(3*T,2),
                pin_1mm_bending_MPa=round(32*3*T*2/np.pi,0),rib_packed_MPa=round(st),rib_safety=round(sf,2)))
            print(rows[-1])
    with (here/'packing_variant.csv').open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
