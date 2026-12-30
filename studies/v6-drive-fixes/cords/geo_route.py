import sys; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from geo_common import *
names=[n for n in M if not n.startswith('Tendon')]
for k in range(3):
    T=M[f'Tendon folded 0{k+1}']
    seg=route(k)
    for sn,P in seg.items():
        ins=inside(P,T)
        D_=np.array([ptd(P,M[n]) for n in names])
        L_=np.linalg.norm(P[-1]-P[0])
        print(f'station {k+1} {sn} len {L_:.2f}; in tendon mesh {ins.sum()}/{len(P)}')
        print('    from', P[0].round(2),'to',P[-1].round(2))
        for i in range(0,len(P),4):
            o=np.argsort(D_[:,i])[:3]
            print(f'    s={L_*i/(len(P)-1):5.2f} ', '; '.join(f'{names[j]} {D_[j,i]:.2f}' for j in o))
        d=P[-1]-P[0]; d/=np.linalg.norm(d); side=np.cross(d,(0,0,1.))
        print('    free rays from centreline (mm) z-, z+, side-, side+')
        allt=np.concatenate([M[n] for n in names])
        for i in range(2,len(P),6):
            res=[]
            for u in ((0,0,-1),(0,0,1),-side,side):
                h=runs(P[i],u,80,allt,) if False else None
                u=np.array(u,float); a,e1,e2=allt[:,0],allt[:,1]-allt[:,0],allt[:,2]-allt[:,0]
                hh=np.cross(u,e2); det=(e1*hh).sum(1); ok=abs(det)>1e-12; inv=np.where(ok,1/np.where(ok,det,1),0)
                s=P[i]-a; U=(s*hh).sum(1)*inv; qq=np.cross(s,e1); V=(qq@u)*inv; t=(e2*qq).sum(1)*inv
                t=t[ok&(U>=-1e-9)&(V>=-1e-9)&(U+V<=1+1e-9)&(t>1e-6)]
                res.append(round(float(t.min()),2) if len(t) else None)
            print(f'    s={L_*i/(len(P)-1):5.2f}',res)
