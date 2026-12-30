"""Two nonlinear static finite element solvers for the V5 brake ring. Units mm, N, MPa, rad.

Rib   large-rotation beam (inextensible, any moment-curvature law), follower pressure, shell contact.
Cone  30 degree mirror sector of the open ring: film + fin as tension-field membrane triangles,
      half rib as large-rotation beam elements, elastic stay as a cable. Newton, sparse.
Not included: packing, pleat contact, inertia, unsteady air. The film is a perfect open cone here.
"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
R0,Z0,R1,Z1=32.,53.,80.,77.
A=np.arctan2(R1-R0,Z1-Z0);S=np.hypot(R1-R0,Z1-Z0)
BEND,ZR,LRIB,SON,SOFF=18.,42.952,53.952,10.05,46.
P0=2.302298/(np.pi*(R1**2-R0**2))      # MPa. Highest reference axial load at 12.5 m/s over the cone

class Law:
    """Bending moment of a strip against change of curvature. sig(eps) is the stress curve used."""
    def __init__(s,E,nu,t,w,plateau=None):
        s.t,s.w=t,w;s.Ep=E/(1-nu**2);k=np.linspace(0,.4,4001);y=np.linspace(0,t/2,201)
        sig=s.Ep*np.outer(k,y)
        if plateau:sig=np.minimum(sig,plateau)
        s.k=k;s.m=2*w*np.trapezoid(sig*y,y,axis=1);s.d=np.gradient(s.m,k);s.EI=s.Ep*w*t**3/12
        s.linear=plateau is None
    def __call__(s,k):
        if s.linear:return s.EI*k,np.full_like(k,s.EI)
        return np.sign(k)*np.interp(abs(k),s.k,s.m),np.interp(abs(k),s.k,s.d)

class Rib:
    def __init__(s,law,pre=100.,n=72,wall=True):
        s.law=law;s.n=n;s.h=LRIB/n;s.wall=wall;u=(np.arange(n)+.5)*s.h
        s.uj=np.arange(n)*s.h                                   # joints: root, then between elements
        s.k0=np.where(s.uj<BEND-1e-9,np.radians(pre)/BEND,0.);s.L=np.full(n,s.h);s.L[0]=s.h/2;s.k0*=np.radians(pre)/max((s.k0*s.L).sum(),1e-30)
        s.s=SON+(u-BEND);s.on=s.s>=SON
        s.un=(np.arange(n)+1)*s.h
        s.extra=np.zeros(n);q=np.linspace(SOFF,S,60);s.extra[-1]=np.trapezoid(q,q)/SOFF   # film beyond the rib end
    def load(s,ph,scale,law):
        """Forces at element middles, normal to the strip, closing. law: 'full' or 'linear' in sin(angle)."""
        r=R0+np.cumsum(np.sin(ph),-1)*s.h-np.sin(ph)*s.h/2
        b=2*np.pi*r/6*(s.on*s.h+s.extra);f=scale*P0*b
        if law=='linear':f=f*np.clip(np.sin(ph),0,None)/np.sin(A)
        return -f*np.cos(ph),f*np.sin(ph)
    def res(s,ph,scale,law,tip=0.):
        d=np.diff(np.concatenate([np.zeros(ph.shape[:-1]+(1,)),ph],-1),axis=-1)/s.L-s.k0
        m,_=s.law(d);R=m.copy();R[...,:-1]-=m[...,1:]
        fr,fz=s.load(ph,scale,law);fr=fr.copy()
        nr=np.zeros_like(ph)
        r=np.cumsum(np.sin(ph),-1)*s.h
        if s.wall:nr=20.*np.clip(-r,0,None)
        nr[...,-1]=nr[...,-1]+tip
        up=lambda q:np.cumsum(q[...,::-1],-1)[...,::-1]
        Fr=up(fr)-fr/2+up(nr);Fz=up(fz)-fz/2
        return R-s.h*(np.cos(ph)*Fr-np.sin(ph)*Fz)
    def chord(s,ph):
        r=np.cumsum(np.sin(ph),-1)*s.h;z=np.cumsum(np.cos(ph),-1)*s.h;i=np.argmin(abs(s.un-BEND))
        return np.arctan2(r[...,-1]-r[...,i],z[...,-1]-z[...,i])
    def solve(s,ph,scale=0.,law='full',target=None,tip=0.,tol=1e-9):
        """Newton. With target the load scale is an unknown and the rib chord angle is imposed."""
        x=np.r_[ph,scale] if target is not None else ph.copy()
        def F(x):
            if target is None:return s.res(x,scale,law,tip)
            R=s.res(x[...,:-1],x[...,-1:],law,tip);return np.concatenate([R,(s.chord(x[...,:-1])-target)[...,None]],-1)
        for it in range(200):
            f=F(x);n0=np.linalg.norm(f)
            if n0<tol:break
            e=1e-6;J=(F(x+e*np.eye(len(x)))-F(x-e*np.eye(len(x)))).T/(2*e)
            dx=np.linalg.solve(J,-f);dx*=min(1,.15/max(abs(dx[:s.n]).max(),1e-30));a=1.
            while a>1e-4 and np.linalg.norm(F(x+a*dx))>n0*(1-1e-4*a):a/=2
            x=x+a*dx
        s.err=np.linalg.norm(F(x))
        return (x[:-1],x[-1]) if target is not None else x
    def free(s):return np.cumsum(s.k0*s.L)
    def moment(s,ph,scale,law='full'):
        """Moment about the film root of the pressure the rib is holding."""
        fr,fz=s.load(ph,scale,law);q=np.where(s.on,s.s,0.)
        return float((np.hypot(fr,fz)*q).sum())
    def curve(s,angles,law='full'):
        ph=s.free();sc=0.;out=[]
        for a in sorted(angles,reverse=True):
            ph,sc=s.solve(ph,sc,law,np.radians(a));k=np.diff(np.r_[0,ph])/s.L-s.k0
            out.append((a,s.moment(ph,sc,law),abs(k).max(),s.err))
        return np.array(out[::-1])

def green(x,D,C):
    """x (e,3,3). Relaxed (no compression) membrane stress of a St Venant-Kirchhoff sheet."""
    a=x[:,1]-x[:,0];b=x[:,2]-x[:,0]
    u=a*D[:,0,None];w=a*D[:,1,None]+b*D[:,2,None]
    e1=.5*((u*u).sum(1)-1);e2=.5*((w*w).sum(1)-1);g=.5*(u*w).sum(1)
    m=(e1+e2)/2;d=np.sqrt(((e1-e2)/2)**2+g*g)+1e-15;p,q=m+d,m-d
    Et,nu=C[:,0],C[:,1];c=Et/(1-nu**2)
    s1=c*(p+nu*q);s2=c*(q+nu*p);wr=s2<0;eps=1e-3
    t1=np.where(wr,Et*p,s1);t2=np.where(wr,0,s2);sl=p<0;t1=np.where(sl,0,t1);t2=np.where(sl,0,t2)
    t1=t1+eps*s1;t2=t2+eps*s2
    k=(t1-t2)/(2*d);mm=(t1+t2)/2
    return u,w,mm+k*(e1-e2)/2,mm-k*(e1-e2)/2,k*g,t1,t2,wr,sl

class Cone:
    def __init__(s,film,rib,stay,na=12,refine=1,fin=None,batten=None,stay_at='fin',rib_at='mid',rib_end=SOFF,pre=100.):
        """film/fin (E,nu,t), rib Law or None, stay (T at open length, N/mm)"""
        ss=np.unique(np.r_[np.linspace(0,SON,3*refine+1),np.linspace(SON,SOFF,9*refine+1),np.linspace(SOFF,S,2*refine+1)].round(9))
        na*=refine;ns=len(ss)-1;s.ss=ss;X=[];T=[];fin=fin or film
        def node(x,kind):X.append(x);T.append(kind);return len(X)-1
        g=np.array([[node([(R0+q*np.sin(A))*np.cos(a),(R0+q*np.sin(A))*np.sin(a),Z0+q*np.cos(A)],
              'fix' if j==0 else 'p0' if i==0 else 'p30' if i==na else 'free') for j,q in enumerate(ss)] for i,a in enumerate(np.linspace(0,np.pi/6,na+1))])
        tri=[];C=[];kind=[]
        def quad(a,b,c,d,flip,m,k):
            for t in ([(a,b,c),(a,c,d)] if flip else [(a,b,d),(b,c,d)]):
                if len(set(t))==3:tri.append(t);C.append(m);kind.append(k)
        for i in range(na):
            for j in range(ns):quad(g[i,j],g[i+1,j],g[i+1,j+1],g[i,j+1],(i+j)%2,film,0)
        nf=5*refine;O,B,H=np.array([R0,Z0]),np.array([R1,Z1]),np.array([R0,87.56]);G=[list(g[0])]
        for k in range(1,nf+1):
            row=[]
            for j,q in enumerate(ss):
                v=k/nf;p=(1-v)*(O+(B-O)*q/S)+v*(H+(B-H)*q/S)
                row.append(g[0,-1] if j==ns else node([p[0],0,p[1]],'fix' if j==0 else 'p0'))
            G.append(row)
        for k in range(nf):
            for j in range(ns):quad(G[k][j],G[k][j+1],G[k+1][j+1],G[k+1][j],(k+j)%2,(fin[0],fin[1],fin[2]/2),1)
        s.law=rib;s.chain=[];s.beams=[]
        if rib:                                     # half rib: arc nodes then the film nodes on its line
            nb=8*refine;rad=BEND/A;c,d=(np.cos(np.pi/6),np.sin(np.pi/6)) if rib_at=='mid' else (1.,0.);line=g[na] if rib_at=='mid' else g[0]
            arc=[(R0,ZR-1)]+[(R0+rad*(1-np.cos(q)),ZR+rad*np.sin(q)) for q in np.linspace(0,A,nb+1)[:-1]]
            s.chain=[node([r*c,r*d,z],'fix' if k<2 else 'p30' if rib_at=='mid' else 'p0') for k,(r,z) in enumerate(arc)]
            s.chain+=[line[j] for j,q in enumerate(ss) if SON-1e-6<=q<=rib_end+1e-6]
        s.G=np.array(G);s.kinds=T;s.X=np.array(X,float);s.tri=np.array(tri);s.C=np.array([(m[0]*m[2],m[1]) for m in C]);s.th=np.array([m[2] for m in C]);s.kind=np.array(kind)
        x=s.X[s.tri];a=x[:,1]-x[:,0];b=x[:,2]-x[:,0];l=np.linalg.norm(a,axis=1);p=(a*b).sum(1)/l;q=np.linalg.norm(np.cross(a,b),axis=1)/l
        s.D=np.c_[1/l,-p/(l*q),1/q];s.A=l*q/2
        n=np.cross(a,b);s.sg=np.where((n*x.mean(1)*[1,1,0]).sum(1)<0,1.,-1.)*(s.kind==0)     # +: normal points up/inwards
        rows=[];cols=[];v=[];m=0;c,d=np.cos(np.pi/6),np.sin(np.pi/6)
        for i,t in enumerate(T):
            if t=='free':
                for k in range(3):rows.append(3*i+k);cols.append(m);v.append(1.);m+=1
            elif t=='p0':
                rows+=[3*i,3*i+2];cols+=[m,m+1];v+=[1.,1.];m+=2
            elif t=='p30':
                rows+=[3*i,3*i+1,3*i+2];cols+=[m,m,m+1];v+=[c,d,1.];m+=2
        s.T=sp.csr_matrix((v,(rows,cols)),shape=(3*len(X),m));s.g=g;s.tip=g[0,-1] if stay_at=='fin' else g[na,int(np.argmin(abs(ss-SOFF)))];s.stay=stay;q=np.radians(12 if stay_at=='fin' else 18)
        s.anchor=np.array([32.6*np.cos(q),32.6*np.sin(q),5.]);s.L0=np.linalg.norm(s.X[s.tip]-s.anchor)
        if rib:
            c0,d0=(np.cos(np.pi/6),np.sin(np.pi/6)) if rib_at=='mid' else (1.,0.);c3=np.array(s.chain);s.b=np.c_[c3[:-2],c3[1:-1],c3[2:]];ln=np.linalg.norm(np.diff(s.X[c3],axis=0),axis=1);s.ln=ln
            s.bl=(ln[:-1]+ln[1:])/2;s.bl[0]=ln[1]/2
            nb=8*refine;bend=np.arange(len(s.b))<=nb;cur=np.where(bend,1/(BEND/A),0.);cur[nb]*=.5
            k0=cur*np.radians(pre)/A;k0*=np.radians(pre)/(k0*s.bl).sum()
            s.beams.append(dict(b=s.b,bl=s.bl,k0=k0,ln=ln,c=c3,law=rib,cs=(c0,d0),name='rib'))
        if batten:                                  # straight strip along the fin line, free to hinge at the root
            c3=g[0];b=np.c_[c3[:-2],c3[1:-1],c3[2:]];ln=np.linalg.norm(np.diff(s.X[c3],axis=0),axis=1)
            s.beams.append(dict(b=b,bl=(ln[:-1]+ln[1:])/2,k0=np.zeros(len(b)),ln=ln,c=c3,law=batten,cs=(1.,0.),name='batten'))
    def ang(s,x,cs=(np.cos(np.pi/6),np.sin(np.pi/6))):
        c,d=cs;r=x[...,0]*c+x[...,1]*d;z=x[...,2]
        a=np.arctan2(r[...,1]-r[...,0],z[...,1]-z[...,0]);b=np.arctan2(r[...,2]-r[...,1],z[...,2]-z[...,1]);return b-a
    def ftri(s,x,p):
        u,w,s11,s22,s12,*_=green(x,s.D,s.C)
        P=(u*s11[:,None]+w*s12[:,None])*s.A[:,None];Q=(u*s12[:,None]+w*s22[:,None])*s.A[:,None]
        fb=P*s.D[:,0,None]+Q*s.D[:,1,None];fc=Q*s.D[:,2,None];f=np.stack([-fb-fc,fb,fc],1)
        n=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])/2*s.sg[:,None]*p/3
        return f-n[:,None,:]
    def frib(s,x,B):
        c,d=B['cs'];r=x[...,0]*c+x[...,1]*d;z=x[...,2]
        k=s.ang(x,B['cs'])/B['bl']-B['k0'];m=B['law'](k)[0]/2
        dr1,dz1,dr2,dz2=r[:,1]-r[:,0],z[:,1]-z[:,0],r[:,2]-r[:,1],z[:,2]-z[:,1];q1,q2=dr1**2+dz1**2,dr2**2+dz2**2
        g1r,g1z,g2r,g2z=dz1/q1,-dr1/q1,dz2/q2,-dr2/q2             # d angle / d end point
        fr=np.c_[g1r,-g1r-g2r,g2r]*m[:,None];fz=np.c_[g1z,-g1z-g2z,g2z]*m[:,None]
        return np.stack([fr*c,fr*d,fz],2)
    def fbar(s,x,L,EA):
        v=x[:,1]-x[:,0];l=np.linalg.norm(v,axis=1);f=(EA*(l/L-1)/l)[:,None]*v;return np.stack([-f,f],1)
    def fstay(s,x):
        v=x-s.anchor;l=np.linalg.norm(v,axis=1);t=np.clip(s.stay[0]+s.stay[1]*(l-s.L0),0,None);return (t/l)[:,None,None]*v[:,None,:]
    def assemble(s,x,p):
        n=3*len(x);F=np.zeros(n);I=[];J=[];V=[]
        def group(conn,fun):
            y=x[conn];f=fun(y);k=conn.shape[1];dof=(3*conn[:,:,None]+np.arange(3)).reshape(len(conn),-1)
            np.add.at(F,dof,f.reshape(len(conn),-1));e=1e-6
            for a in range(3*k):
                d=np.zeros((1,k,3));d.reshape(-1)[a]=e
                K=((fun(y+d)-fun(y-d))/(2*e)).reshape(len(conn),-1)
                I.append(dof.ravel());J.append(np.repeat(dof[:,a],3*k));V.append(K.ravel())
        group(s.tri,lambda y:s.ftri(y,p))
        for B in s.beams:
            group(B['b'],lambda y:s.frib(y,B));c=B['c'];EA=min(B['law'].Ep*B['law'].w*B['law'].t/2,5000.)
            group(np.c_[c[:-1],c[1:]],lambda y:s.fbar(y,B['ln'],EA))
        group(np.array([[s.tip]]),lambda y:s.fstay(y[:,0]))
        return F,sp.csr_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J))),shape=(n,n))
    def start_from(s,c,x):
        """Starting shape for a finer mesh: interpolate the displacement of a coarser solution."""
        from scipy.interpolate import RegularGridInterpolator as RI
        q=x-c.X;y=s.X.copy()
        for a,b in ((s.g,c.g),(s.G,c.G)):
            u=lambda m:np.linspace(0,1,m.shape[0]);f=RI((u(b),c.ss),q[b]);U,V=np.meshgrid(u(a),s.ss,indexing='ij');y[a]=s.X[a]+f((U,V))
        for B,D in zip(s.beams,c.beams):
            if B['name']=='rib':
                l=lambda E:np.r_[0,np.cumsum(E['ln'])]/E['ln'].sum();w=~np.isin(B['c'],s.g)
                for k in range(3):y[B['c'][w],k]=s.X[B['c'][w],k]+np.interp(l(B)[w],l(D),q[D['c'],k])
        z=(y-s.X).ravel();N=np.asarray(s.T.multiply(s.T).sum(0)).ravel();return s.X+(s.T@((s.T.T@z)/N)).reshape(-1,3)
    def energy(s,x):
        """Stored energy: sheets, beams, stay. Its gradient is assemble(x,0)."""
        y=x[s.tri];a=y[:,1]-y[:,0];b=y[:,2]-y[:,0];u=a*s.D[:,0,None];w=a*s.D[:,1,None]+b*s.D[:,2,None]
        e1=.5*((u*u).sum(1)-1);e2=.5*((w*w).sum(1)-1);g=.5*(u*w).sum(1);m=(e1+e2)/2;d=np.sqrt(((e1-e2)/2)**2+g*g);p,q=m+d,m-d
        Et,nu=s.C[:,0],s.C[:,1];full=Et/(1-nu**2)/2*(p*p+q*q+2*nu*p*q)
        W=np.where(p<0,0,np.where(q+nu*p<0,Et*p*p/2,full))+1e-3*full;U=(W*s.A).sum()
        for B in s.beams:
            k=s.ang(x[B['b']],B['cs'])/B['bl']-B['k0'];L=B['law']
            e=L.EI*k*k/2 if L.linear else np.interp(abs(k),L.k,np.r_[0,np.cumsum((L.m[1:]+L.m[:-1])/2*np.diff(L.k))])
            U+=(e*B['bl']).sum()/2;c=B['c'];l=np.linalg.norm(x[c[1:]]-x[c[:-1]],axis=1);EA=min(L.Ep*L.w*L.t/2,5000.);U+=(EA*(l/B['ln']-1)**2*B['ln']/2).sum()
        l=np.linalg.norm(x[s.tip]-s.anchor)-s.L0;T=s.stay[0]+s.stay[1]*l
        return U+(T*T/2/s.stay[1] if T>0 and s.stay[1] else 0)
    def press(s,x,p):
        f=np.zeros((len(x),3));y=x[s.tri];n=np.cross(y[:,1]-y[:,0],y[:,2]-y[:,0])/2*s.sg[:,None]*p/3
        for k in range(3):np.add.at(f,s.tri[:,k],n)
        return f
    def solve(s,p,x=None,tol=5e-5,maxit=500):
        """Levenberg-Newton. A step counts only if stored energy minus pressure work goes down."""
        x=s.X.copy() if x is None else x.copy();lm=1e-3;s.ok=False;U=s.energy(x);P=s.press(x,p);small=0
        F,K=s.assemble(x,p);r=s.T.T@F
        for it in range(maxit):
            if np.linalg.norm(r)<tol:s.ok=True;break
            H=(s.T.T@K@s.T).tocsc();I=sp.eye(H.shape[0],format='csc');done=False
            for tr in range(30):
                dx=spl.spsolve(H+lm*I,-r);m=abs(dx).max();dx*=min(1,3./max(m,1e-30));q=(s.T@dx).reshape(-1,3);y=x+q
                U2=s.energy(y);P2=s.press(y,p);dW=U2-U-((P+P2)/2*q).sum()
                if dW<=1e-13*(1+abs(U)) and np.isfinite(dW):done=True;break
                lm=max(lm*6,1e-10)
            if not done:break
            x,U,P=y,U2,P2;F,K=s.assemble(x,p);r=s.T.T@F;lm=max(lm*.2,1e-11)
        s.res=float(np.linalg.norm(r));s.it=it;s.ok=s.ok or s.res<2e-4;return x
    def report(s,x):
        u,w,a,b,c,t1,t2,wr,sl=green(x[s.tri],s.D,s.C);vm=np.sqrt(np.clip(t1,0,None)**2+np.clip(t2,0,None)**2-np.clip(t1,0,None)*np.clip(t2,0,None))/s.th
        lip=x[s.g[:,-1]];r=np.hypot(lip[:,0],lip[:,1]);F,_=s.assemble(x,0);out={}
        al=np.arctan2(lip[:,1],lip[:,0]);area=2*np.trapezoid(r*r/2,al)*6
        T=max(0,s.stay[0]+s.stay[1]*(np.linalg.norm(x[s.tip]-s.anchor)-s.L0))
        out.update(ok=bool(s.ok),residual=float(s.res),lip_R_fin=float(r[0]),lip_R_rib=float(r[-1]),lip_R_min=float(r.min()),lip_Z_fin=float(lip[0,2]),lip_Z_max=float(lip[:,2].max()),
            area_pct=float(100*(area-np.pi*R0**2)/(np.pi*(R1**2-R0**2))),film_MPa=float(np.percentile(vm[s.kind==0],99.5)),film_max_MPa=float(vm[s.kind==0].max()),
            fin_MPa=float(vm[s.kind==1].max()),wrinkled_pct=float(100*np.average((wr|sl)[s.kind==0],weights=s.A[s.kind==0])),stay_N=float(T),
            max_move_mm=float(np.linalg.norm(x-s.X,axis=1).max()))
        root=s.g[:,0];f=F.reshape(-1,3)[root];out['root_line_N_per_mm']=float(np.linalg.norm(f[1:-1],axis=1).max()/(np.pi/6*R0/(len(root)-1)))
        if s.law:
            pass
        for B in s.beams:
            k=s.ang(x[B['b']],B['cs'])/B['bl']-B['k0'];out[B['name']+'_MPa']=float(B['law'].Ep*B['law'].t/2*abs(k).max())
        return out
