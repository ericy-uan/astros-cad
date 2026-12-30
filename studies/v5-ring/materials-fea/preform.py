"""Preform angle against rib material, panels PET 23, fins PET 50, thin straight strip on the fin lines.
python preform.py sweep | fine1 | fine2"""
import sys,time
from study import *
def one(j):
    strip,pre,load,film,ref=j;t0=time.time();n,rt=STRIP[strip];R=RIBS[n];law=Law(R[0],R[1],rt,6,R[6])
    make=lambda k:Cone(FILMS[film][:3],law,(.8,.015),fin=FILMS['PET 50'][:3],refine=k,batten=Law(193e3,.3,.08,6),pre=pre)
    c=make(1);x=c.solve(P0*load,maxit=300)
    if ref>1:f=make(ref);x=f.solve(P0*load,f.start_from(c,x),maxit=330);c=f
    b=Rib(law,pre).curve(ANG);st=np.array([stay_moment(a,.8,.015) for a in ANG]);M=b[:,1]*R[4]+st;fu=np.array([full(a) for a in ANG])
    r=dict(strip=strip,preform_deg=pre,film=film,load_x_nominal=load,mesh=ref,**c.report(x),iterations=c.it,torque_2deg=b[0,1]*R[4],packed_safety=R[2]/(law.Ep*rt/2*np.radians(pre)/BEND),
        spare_vs_full_pressure_12p5=float((M-fu).min()),spare_vs_full_pressure_15=float((M-1.44*fu).min()),sec=round(time.time()-t0,1))
    return r,(c.X.tolist(),x.tolist(),c.tri.tolist(),c.kind.tolist(),[B['c'].tolist() for B in c.beams],int(c.tip),c.anchor.tolist())
if __name__=='__main__':
    w=sys.argv[1];jobs={'sweep':[(s,p,q,'PET 23',1) for s in ('Blue tempered 0.10','G10 0.25') for p in (70,80,90) for q in (1,2.88)]+[('G10 0.25',80,1,'PET 50',1),('301 full hard 0.08',100,1,'PET 23',1)],
        'fine1':[('G10 0.25',80,1,'PET 23',2)],'fine2':[('Blue tempered 0.10',80,1,'PET 23',2)]}[w];rows=[];sh={}
    with Pool(min(5,len(jobs))) as p:
        for r,g in p.imap(one,jobs):
            rows.append(r);sh[f"{r['strip']}|{r['preform_deg']}|{r['film']}|{r['load_x_nominal']}|{r['mesh']}"]=g
            print(r['strip'],r['preform_deg'],r['film'],'load',r['load_x_nominal'],'mesh',r['mesh'],'ok',r['ok'],'res %.0e'%r['residual'],*[f"{k} {r[k]:.2f}" for k in('area_pct','lip_R_fin','lip_R_rib','lip_Z_fin','lip_Z_max','film_MPa','fin_MPa','rib_MPa','batten_MPa','torque_2deg','packed_safety','spare_vs_full_pressure_12p5','spare_vs_full_pressure_15')],r['sec'],'s',flush=True)
    save('preform_'+w,rows);(here/f'preform_{w}_shapes.json').write_text(json.dumps(sh))