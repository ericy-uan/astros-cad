// ring_drawn2.mjs = ring_drawn.mjs (frozen 20:04:42) plus root options, all OFF by default, so the default result is identical.
//  root_bow   mm, mid-panel root edge cut or glued wrong against the pleat points. + = film short there. (-0.245 is close to the old ring.mjs fault)
//  root_shift mm, whole root edge wrong along the slant. + = film short everywhere
//  root_tf    mm, film nearer the root than this may wrinkle inside an element: tension-field stress, 2 percent of compression kept
//  root_soft  factor on the in-plane stiffness of the first film row
//  root_tabs  true = VARIANT, not the drawn part: root glued only at the pleat points and fin lines, free between (scallops)
// CORRECTED COPY of ring.mjs for the ring as drawn (used by drawn_runs.py).
// Only change: the unstrained film is the annular sector of patterns.py (curved root and lip), so it lies stress-free when OPEN.
// ring.mjs took it from the packed layout (straight root), which put false shear into the first film row and resisted opening.
// Fold-out brake ring: explicit 3D transient shell model. Units mm, N, s, tonne, MPa.
// node ring.mjs case.json result.json [frames.bin]
// Full 360 deg ring. Film, gussets and steel ribs are constant-strain triangles plus bending hinges.
// Creases are hinges with a rest angle. Contact is node against triangle with true thickness and Coulomb friction.
// Small steps instead of an implicit solver: membrane forces every dt, all others every SUB steps (impulse form).
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
export const DEF={
  cut:'arc',root_bow:0,root_shift:0,root_tf:0,root_soft:1,root_tabs:false,sectors:6,R0:32,R1:80,Z0:53,slope:0.5,            // lip rises slope*(R1-R0)
  film_t:.05,film_E:4000,nu:.38,film_rho:1.39e-9,gus_t:.10,gusset:'both',   // both | noshell | none
  darts:[[.125,1],[.375,-1],[.625,1],[.875,-1]],    // position in the bay (0..1 from fin line), fold direction
  nr:12,hc:4.3,wedge:2,gq:2,                        // rows, max panel column width, columns per wedge, gusset cells per half
  crease_L:10,crease_set:90,gcrease_L:20,gcrease_set:null, // crease stiffness = B/L, set = fold angle it wants to keep (0 flat, 180 shut)
  rib_at:[.5],rib_t:.08,rib_w:6,rib_E:193000,rib_nu:.3,rib_Emem:8000,rib_pre:100,rib_bend:18,rib_z:42.952,rib_free:53.952,
  rib_scale:{},rib_joint:'slide',s_on:10.05,s_off:46,  // rib_scale {"ribIndex":factor}
  stay_at:[0],stay_T:.5,stay_k:.015,stay_anchor_deg:12,stay_R:32.6,stay_Z:5,
  V:12.5,rho_air:1.225e-12,Cp_open:1.24,Cp_pack:.1,tilt:0,added_h:30,
  mu:.3,cord_Z:66,cord_R:32.675,tube:0,hold:.04,tmax:.5,ck:.08,cf:.1,hold_damp:800,vcap:600,damp:4,hinge_beta:4e-5,
  dt:1e-6,SUB:4,gap0:.1,kc:15,frames:0,grav:9810,seed:1,early:true,
};
export function build(P){
  const S=Math.hypot(P.R1-P.R0,P.slope*(P.R1-P.R0)),phi0=Math.atan2(1,P.slope),bay=2*Math.PI*P.R0/P.sectors;
  const D=P.darts.length,delta=D?2*Math.PI*Math.sin(phi0)/P.sectors/(2*D):0;
  const X=[],fix=[],lev=[],tris=[],kind=[],trest=[],tl=[],crease=new Map(),diag=new Set(),sec=[],ncol=[];
  const add=(c,z,l,k,f,sc,cl)=>{X.push([c,z,l]);lev.push(l);kind.push(k);fix.push(f);sec.push(sc);ncol.push(cl);return X.length-1;};
  // one bay of columns, going round from the fin line
  const cols=[];const push=(c0,a,l,cr,key)=>cols.push({c0,a,l,cr,key});
  const keys=[...P.darts.map(d=>({c:d[0]*bay,d:d[1]})),...P.rib_at.filter(q=>q>0).map(q=>({c:q*bay,rib:1}))].sort((a,b)=>a.c-b.c);
  let cur=0;push(0,0,3,0,'fin');
  const fill=(to,l)=>{const n=Math.max(1,Math.ceil((to-cur)/P.hc-1e-6));for(let i=1;i<n;i++)push(cur+(to-cur)*i/n,0,l,0);};
  const facets=[];                                    // level of the ply between column i and i+1
  const hasDart=(a,b)=>P.darts.some(d=>{const c0=d[0]*bay,e=c0+d[1]*delta*S;return Math.min(c0,e)<b-1e-6&&Math.max(c0,e)>a+1e-6&&(d[1]>0?c0>=a-1e-6:c0<=b+1e-6);});
  const edge=[0,...P.darts.map(d=>d[0]*bay),bay];
  const plev=c=>{for(let i=0;i<edge.length-1;i++)if(c>=edge[i]-1e-6&&c<edge[i+1]-1e-6)return hasDart(edge[i],edge[i+1])?7:5;return 5;};
  const lay=(l)=>{while(facets.length<cols.length-1)facets.push(l);};
  for(const k of keys){const pl=plev(k.c-1e-3);fill(k.c,pl);
    if(k.rib){push(k.c,0,pl,0,'rib');lay(pl);}
    else{const up=k.d>0,w=P.wedge,l1=up?5:4,l2=up?6:3;
      push(k.c,0,up?5:pl,up?0:1);lay(pl);
      for(let i=1;i<w;i++)push(k.c,k.d*delta*i/w,l1,0);push(k.c,k.d*delta,(l1+l2)/2,1);lay(l1);
      for(let i=1;i<w;i++)push(k.c,k.d*delta*(1-i/w),l2,0);push(k.c,0,up?plev(k.c+1e-3):3,up?1:0);lay(l2);}
    cur=k.c;}
  fill(bay,5);facets.length&&0;while(facets.length<cols.length)facets.push(plev(bay-1e-3));
  const nc=cols.length,nr=P.nr,N0=[];
  const ra=P.R0/Math.sin(phi0),w0=bay/(2*D),ya=Math.sqrt(ra*ra-w0*w0);
  const flat=(col,j,shift)=>{const p=flat0(col,j,shift);if(j==0){const pw=2*w0,x=col.a?w0:Math.abs(col.c0-pw*Math.round(col.c0/pw));p[1]+=P.root_shift+P.root_bow*(1-(x/w0)**2);}return p;};
  const flat0=(col,j,shift)=>{let s=S*j/nr;if(P.cut!='arc')return[col.c0+(shift||0)+s*Math.sin(col.a),s*Math.cos(col.a)];
    const pw=2*w0,x=col.a?w0:Math.abs(col.c0-pw*Math.round(col.c0/pw)),sa=Math.sin(Math.abs(col.a)),ca=Math.cos(col.a),b=x*sa+ya*ca,rh=ra+s; // |(x+t sin, ya+t cos)| = ri+s
    s=-b+Math.sqrt(b*b-(x*x+ya*ya)+rh*rh);if(col.a&&j==0)s=0;return[col.c0+(shift||0)+s*Math.sin(col.a),s*Math.cos(col.a)];};
  for(let q=0;q<P.sectors;q++)for(let i=0;i<nc;i++)for(let j=0;j<=nr;j++){
    const p=flat(cols[i],j),dz=P.cut=='arc'?ra-ya:0;N0.push(add(q*bay+p[0],j==0?P.Z0:P.Z0+p[1]-dz,cols[i].l,'film',j==0&&!(P.root_tabs&&cols[i].a==0&&!P.darts.some(d=>Math.abs(d[0]*bay-cols[i].c0)<1e-6)&&cols[i].c0>1e-6),q,cols[i].key||''));}
  const id=(q,i,j)=>{if(i>=nc){i-=nc;q=(q+1)%P.sectors;}return(q*nc+i)*(nr+1)+j;};
  const tri=(a,b,c,ra,rb,rc,l,mat)=>{const A=.5*Math.abs((rb[0]-ra[0])*(rc[1]-ra[1])-(rc[0]-ra[0])*(rb[1]-ra[1]));if(A<1e-5)return;tris.push([a,b,c]);trest.push([ra,rb,rc]);tl.push([l,mat]);};
  for(let q=0;q<P.sectors;q++)for(let i=0;i<nc;i++){const A=cols[i],B=cols[(i+1)%nc],sh=i+1>=nc?bay:0;
    for(let j=0;j<nr;j++){const n=[id(q,i,j),id(q,i+1,j),id(q,i+1,j+1),id(q,i,j+1)],r=[flat(A,j),flat(B,j,sh),flat(B,j+1,sh),flat(A,j+1)];
      if((i+j)%2){diag.add(key(n[0],n[2]));tri(n[0],n[1],n[2],r[0],r[1],r[2],facets[i],'film');tri(n[0],n[2],n[3],r[0],r[2],r[3],facets[i],'film');}
      else{diag.add(key(n[1],n[3]));tri(n[0],n[1],n[3],r[0],r[1],r[3],facets[i],'film');tri(n[1],n[2],n[3],r[1],r[2],r[3],facets[i],'film');}
      if(A.cr)crease.set(key(n[0],n[3]),'film');}}
  // gussets: two leaves folded about the bisector, laid to the + side
  const gus=[];
  if(P.gusset!='none'){const H=34.56*(P.R1-P.R0)/48*P.slope/.5,a=phi0/2,DL=S*H/(S+H)*2*Math.cos(a)/1;
    const Dp=[DL*Math.sin(a),DL*Math.cos(a)],Bp=[0,S],Cp=[0,H],m=P.gq;
    const pt=(t,k)=>{const f=k<=m?k/m:(k-m)/m,a=k<=m?Bp:Dp,b=k<=m?Dp:Cp;return[t*(a[0]+(b[0]-a[0])*f),t*(a[1]+(b[1]-a[1])*f)];};
    for(let q=0;q<P.sectors;q++){const g=[];
      for(let k=0;k<=2*m;k++){g.push([]);for(let j=0;j<=nr;j++){const p=pt(j/nr,k);
        g[k].push(k==0||j==0?id(q,0,j):add(q*bay+p[0],P.Z0+p[1],k<m?2:k==m?1.5:k<2*m?1:.5,'gusset',k==2*m&&P.gusset=='both',q,''));}}
      gus.push(g);
      for(let k=0;k<2*m;k++)for(let j=0;j<nr;j++){const n=[g[k][j],g[k+1][j],g[k+1][j+1],g[k][j+1]],r=[pt(j/nr,k),pt(j/nr,k+1),pt((j+1)/nr,k+1),pt((j+1)/nr,k)],l=k<m?2:1;
        if(j==0)tri(n[0],n[2],n[3],r[0],r[2],r[3],l,'gusset');
        else if((k+j)%2){diag.add(key(n[0],n[2]));tri(n[0],n[1],n[2],r[0],r[1],r[2],l,'gusset');tri(n[0],n[2],n[3],r[0],r[2],r[3],l,'gusset');}
        else{diag.add(key(n[1],n[3]));tri(n[0],n[1],n[3],r[0],r[1],r[3],l,'gusset');tri(n[1],n[2],n[3],r[1],r[2],r[3],l,'gusset');}
        if(k==m)crease.set(key(n[0],n[3]),'gusset');}}}
  // ribs: steel strips, two nodes wide
  const ribs=[];let ri=0;const nb=Math.max(4,Math.round(P.rib_bend/4.5)),ns=Math.max(4,Math.round((P.rib_free-P.rib_bend)/4.5)),L1=P.rib_bend/nb,L2=(P.rib_free-P.rib_bend)/ns;
  for(let q=0;q<P.sectors;q++)for(const at of P.rib_at){const u=[-L1,0];for(let i=1;i<=nb;i++)u.push(i*L1);for(let i=1;i<=ns;i++)u.push(P.rib_bend+i*L2);
    const L=[],R=[];for(let i=0;i<u.length;i++){const c=q*bay+at*bay,z=P.rib_z+u[i];
      L.push(add(c-P.rib_w/2,z,i<2?.3:8.5,'rib',i<2,q,''));R.push(add(c+P.rib_w/2,z,i<2?.3:8.5,'rib',i<2,q,''));}
    for(let i=0;i+1<u.length;i++){const n=[L[i],R[i],R[i+1],L[i+1]],r=[[0,u[i]],[P.rib_w,u[i]],[P.rib_w,u[i+1]],[0,u[i+1]]];
      if(i%2){diag.add(key(n[0],n[2]));tri(n[0],n[1],n[2],r[0],r[1],r[2],9,'rib');tri(n[0],n[2],n[3],r[0],r[2],r[3],9,'rib');}else{diag.add(key(n[1],n[3]));tri(n[0],n[1],n[3],r[0],r[1],r[3],9,'rib');tri(n[1],n[2],n[3],r[1],r[2],r[3],9,'rib');}}
    ribs.push({L,R,u,q,at,idx:ri++});}
  const lip=[];for(let q=0;q<P.sectors;q++)for(let i=0;i<nc;i++)lip.push(id(q,i,nr));
  return{X,lev,kind,fix,sec,ncol,tris,trest,tl,crease,diag,ribs,gus,lip,nc,nr,cols,S,phi0,bay,delta,id,L1,L2};
}
const key=(a,b)=>a<b?a*1e6+b:b*1e6+a;
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];

export class Shell{                                   // generic triangle shell with hinges
  constructor(n){this.n=n;this.x=new Float64Array(3*n);this.v=new Float64Array(3*n);this.f=new Float64Array(3*n);this.fb=new Float64Array(3*n);this.fs=new Float64Array(3*n);this.m=new Float64Array(n);this.fix=new Uint8Array(n);}
  setTris(tris,rest,mat){const T=this.T=tris.length;this.t=new Int32Array(3*T);this.D=new Float64Array(4*T);this.C=new Float64Array(3*T);this.A=new Float64Array(T);this.h=new Float64Array(T);this.E=new Float64Array(T);this.nu=new Float64Array(T);
    this.kn=new Float64Array(this.n);this.dl=new Float64Array(this.n);
    for(let i=0;i<T;i++){const[a,b,c]=tris[i],r=rest[i],M=mat[i];this.t.set([a,b,c],3*i);
      const e1=[r[1][0]-r[0][0],r[1][1]-r[0][1]],e2=[r[2][0]-r[0][0],r[2][1]-r[0][1]],l=Math.hypot(...e1),p=(e1[0]*e2[0]+e1[1]*e2[1])/l,q=Math.abs(e1[0]*e2[1]-e1[1]*e2[0])/l,A=.5*l*q;
      // local rest: a(0,0) b(l,0) c(p,q). inverse of [b c]
      this.D.set([1/l,-p/(l*q),0,1/q],4*i);this.A[i]=A;this.h[i]=M.t;this.E[i]=M.E;this.nu[i]=M.nu;
      const e=M.E*M.t/(1-M.nu*M.nu);this.C.set([e,e*M.nu,e*(1-M.nu)/2],3*i);
      for(const k of[a,b,c])this.m[k]+=A*(M.t*M.rho+M.add)/3;
      const L2=[(l-p)**2+q*q,p*p+q*q,l*l];[a,b,c].forEach((k,j)=>{this.kn[k]+=3*e*L2[j]/(4*A);});}}
  hinges(tris,rest,mat,creaseOf,clamped){             // curvature tensor per triangle from its three edge angles. Creases are separate springs.
    const map=new Map(),T=this.T;tris.forEach((t,i)=>{for(let j=0;j<3;j++){const a=t[j],b=t[(j+1)%3],k=key(a,b);if(!map.has(k))map.set(k,[]);map.get(k).push([i,t[(j+2)%3],a,b,j]);}});
    const H=[];this.th=new Int32Array(3*T).fill(-1);this.tM=new Float64Array(9*T);
    for(const[k,l]of map)for(let p=0;p<l.length;p++)for(let q=p+1;q<l.length;q++){if(mat[l[p][0]].name!=mat[l[q][0]].name)continue;
      const M=mat[l[p][0]],[i,c,a,b,ja]=l[p],[j,d,,,jb]=l[q],r=rest[i],t=tris[i],ra=r[t.indexOf(a)],rb=r[t.indexOf(b)],e=Math.hypot(ra[0]-rb[0],ra[1]-rb[1]);
      const B=M.Eb*M.t**3/12/(1-M.nu**2),kb=B*e*e/(this.A[i]+this.A[j]),cr=creaseOf&&creaseOf(k),h=H.length;
      if(cr)H.push([a,b,c,d,1/(1/(B/cr.L*e)+1/kb),cr.set,1,(this.A[i]+this.A[j])/e,M,1]);
      else{const fi=tris[i].every(n=>this.fix[n]),fj=tris[j].every(n=>this.fix[n]),cl=fi!=fj;H.push([a,b,c,d,0,0,0,(this.A[i]+this.A[j])/e,M,cl?2:1]);
        if(!fi)this.th[3*i+ja]=h;if(!fj)this.th[3*j+jb]=h;}}
    for(let i=0;i<T;i++){const r=rest[i],M=mat[i],B=M.Eb*M.t**3/12/(1-M.nu**2),A=this.A[i],n=[0,1,2].map(j=>{const u=r[j],v=r[(j+1)%3],l=Math.hypot(v[0]-u[0],v[1]-u[1]);return[(v[1]-u[1])/l,-(v[0]-u[0])/l,l];});
      for(let u=0;u<3;u++)for(let v=0;v<3;v++){const d=n[u][0]*n[v][0]+n[u][1]*n[v][1];this.tM[9*i+3*u+v]=B*((1-M.nu)*d*d+M.nu)*n[u][2]*n[v][2]/(4*A);}}
    const n=this.H=H.length;this.hn=new Int32Array(4*n);for(const k of['hk','h0','hp','hl','ht','hE','hf','hq','hM','hs'])this[k]=new Float64Array(n);this.hb=new Float64Array(n).fill(1);this.hw=new Uint8Array(n);this.hm=new Uint8Array(n);this.hg=new Float64Array(12*n);
    H.forEach((h,i)=>{const M=h[8];this.hn.set(h.slice(0,4),4*i);this.hk[i]=h[4];this.h0[i]=h[5];this.hw[i]=h[6];this.hl[i]=h[7];this.ht[i]=M.t;this.hE[i]=M.Eb/(1-M.nu**2);this.hm[i]=M.name=='rib'?2:M.name=='gusset'?1:0;this.hf[i]=h[9];});
    this.e_h=0;}
  membrane(beta){const{x,v,f,t,D,C,A,tf}=this;let en=0;
    for(let i=0;i<this.T;i++){const a=3*t[3*i],b=3*t[3*i+1],c=3*t[3*i+2],d0=D[4*i],d1=D[4*i+1],d3=D[4*i+3];
      const bx=x[b]-x[a],by=x[b+1]-x[a+1],bz=x[b+2]-x[a+2],cx=x[c]-x[a],cy=x[c+1]-x[a+1],cz=x[c+2]-x[a+2];
      const ux=bx*d0,uy=by*d0,uz=bz*d0,wx=bx*d1+cx*d3,wy=by*d1+cy*d3,wz=bz*d1+cz*d3;
      let e1=.5*(ux*ux+uy*uy+uz*uz-1),e2=.5*(wx*wx+wy*wy+wz*wz-1),g=ux*wx+uy*wy+uz*wz;
      const c0=C[3*i],c1=C[3*i+1],c2=C[3*i+2];
      en+=.5*A[i]*(c0*(e1*e1+e2*e2)+2*c1*e1*e2+c2*g*g);
      if(beta){const px=(v[b]-v[a])*d0,py=(v[b+1]-v[a+1])*d0,pz=(v[b+2]-v[a+2])*d0,qx=(v[b]-v[a])*d1+(v[c]-v[a])*d3,qy=(v[b+1]-v[a+1])*d1+(v[c+1]-v[a+1])*d3,qz=(v[b+2]-v[a+2])*d1+(v[c+2]-v[a+2])*d3;
        e1+=beta*(ux*px+uy*py+uz*pz);e2+=beta*(wx*qx+wy*qy+wz*qz);g+=beta*(ux*qx+uy*qy+uz*qz+wx*px+wy*py+wz*pz);}
      let s1=c0*e1+c1*e2,s2=c1*e1+c0*e2,s3=c2*g;const k=A[i];
      if(tf&&tf[i]){const nu=c1/c0,m=.5*(e1+e2),h=.5*(e1-e2),d=Math.sqrt(h*h+.25*g*g)+1e-15,p=m+d,q=m-d,sb=c0*(q+nu*p); // relaxed (wrinkled) stress
        if(sb<0){const ta=p>0?c0*(1-nu*nu)*p:0,r=ta/(2*d),z=.02;s1=z*s1+(1-z)*(.5*ta+r*h);s2=z*s2+(1-z)*(.5*ta-r*h);s3=z*s3+(1-z)*r*.5*g;}}
      const Px=(ux*s1+wx*s3)*k,Py=(uy*s1+wy*s3)*k,Pz=(uz*s1+wz*s3)*k,Qx=(ux*s3+wx*s2)*k,Qy=(uy*s3+wy*s2)*k,Qz=(uz*s3+wz*s2)*k;
      const fbx=Px*d0+Qx*d1,fby=Py*d0+Qy*d1,fbz=Pz*d0+Qz*d1,fcx=Qx*d3,fcy=Qy*d3,fcz=Qz*d3;
      f[b]-=fbx;f[b+1]-=fby;f[b+2]-=fbz;f[c]-=fcx;f[c+1]-=fcy;f[c+2]-=fcz;f[a]+=fbx+fcx;f[a+1]+=fby+fcy;f[a+2]+=fbz+fcz;}
    this.e_m=en;}
  bend(beta,init){const{x,v,fb:f,hn,hk,h0,hp,hg,hq,hM,hf,hw,hb,th,tM}=this;let en=0;
    for(let i=0;i<this.H;i++){const a=3*hn[4*i],b=3*hn[4*i+1],c=3*hn[4*i+2],d=3*hn[4*i+3],o=12*i;
      const ex=x[b]-x[a],ey=x[b+1]-x[a+1],ez=x[b+2]-x[a+2],cx=x[c]-x[a],cy=x[c+1]-x[a+1],cz=x[c+2]-x[a+2],dx=x[d]-x[a],dy=x[d+1]-x[a+1],dz=x[d+2]-x[a+2];
      const n1x=ey*cz-ez*cy,n1y=ez*cx-ex*cz,n1z=ex*cy-ey*cx,n2x=dy*ez-dz*ey,n2y=dz*ex-dx*ez,n2z=dx*ey-dy*ex;
      const E2=ex*ex+ey*ey+ez*ez,L=Math.sqrt(E2),q1=n1x*n1x+n1y*n1y+n1z*n1z,q2=n2x*n2x+n2y*n2y+n2z*n2z;
      const s=((n1y*n2z-n1z*n2y)*ex+(n1z*n2x-n1x*n2z)*ey+(n1x*n2y-n1y*n2x)*ez)/L,co=n1x*n2x+n1y*n2y+n1z*n2z;
      let t=Math.atan2(s,co);if(init){hp[i]=t;continue;}
      const pr=hp[i];if(t-pr>Math.PI)t-=2*Math.PI;else if(t-pr<-Math.PI)t+=2*Math.PI;hp[i]=t;
      const g1=-L/Math.max(q1,1e-6),g2=-L/Math.max(q2,1e-6),tc=(cx*ex+cy*ey+cz*ez)/E2,td=(dx*ex+dy*ey+dz*ez)/E2;
      const Cx=g1*n1x,Cy=g1*n1y,Cz=g1*n1z,Dx=g2*n2x,Dy=g2*n2y,Dz=g2*n2z;
      const Bx=-tc*Cx-td*Dx,By=-tc*Cy-td*Dy,Bz=-tc*Cz-td*Dz,Ax=-Bx-Cx-Dx,Ay=-By-Cy-Dy,Az=-Bz-Cz-Dz;
      hg[o]=Ax;hg[o+1]=Ay;hg[o+2]=Az;hg[o+3]=Bx;hg[o+4]=By;hg[o+5]=Bz;hg[o+6]=Cx;hg[o+7]=Cy;hg[o+8]=Cz;hg[o+9]=Dx;hg[o+10]=Dy;hg[o+11]=Dz;
      const r=t-h0[i];let w=r;
      if(beta)w+=Math.min(beta,hb[i])*(v[a]*Ax+v[a+1]*Ay+v[a+2]*Az+v[b]*Bx+v[b+1]*By+v[b+2]*Bz+v[c]*Cx+v[c+1]*Cy+v[c+2]*Cz+v[d]*Dx+v[d+1]*Dy+v[d+2]*Dz);
      if(hw[i]){en+=.5*hk[i]*r*r;hM[i]=hk[i]*w;hq[i]=0;}else{hM[i]=0;hq[i]=w*hf[i];}}
    if(init)return;
    for(let i=0;i<this.T;i++){const a=th[3*i],b=th[3*i+1],c=th[3*i+2],o=9*i,A=a<0?0:hq[a],B=b<0?0:hq[b],C=c<0?0:hq[c];if(A==0&&B==0&&C==0)continue;
      const p=tM[o]*A+tM[o+1]*B+tM[o+2]*C,q=tM[o+3]*A+tM[o+4]*B+tM[o+5]*C,r=tM[o+6]*A+tM[o+7]*B+tM[o+8]*C;en+=.5*(A*p+B*q+C*r);
      if(a>=0)hM[a]+=p*hf[a];if(b>=0)hM[b]+=q*hf[b];if(c>=0)hM[c]+=r*hf[c];}
    for(let i=0;i<this.H;i++){const M=hM[i],o=12*i;for(let j=0;j<4;j++){const k=3*hn[4*i+j];f[k]-=M*hg[o+3*j];f[k+1]-=M*hg[o+3*j+1];f[k+2]-=M*hg[o+3*j+2];}}
    this.e_h=en;}
  scaleMass(dt,safe,z0){let a=0,t=0,ia=0,it=0;for(let i=0;i<this.n;i++){const need=this.kn[i]*dt*dt*safe,r=(this.x[3*i+2]-z0)**2;if(this.fix[i]){this.m[i]=Math.max(this.m[i],need);continue;}t+=this.m[i];it+=this.m[i]*r;if(this.m[i]<need){a+=need-this.m[i];ia+=(need-this.m[i])*r;this.m[i]=need;}}return[100*a/t,100*ia/it];}
  limitHinges(dt){let soft=0;const g=new Float64Array(this.H),mm=new Float64Array(this.H);       // keep hinge damping and stiffness inside the explicit limit
    for(let i=0;i<this.H;i++){const n=[0,1,2,3].map(j=>this.hn[4*i+j]),p=n.map(k=>[this.x[3*k],this.x[3*k+1],this.x[3*k+2]]),e=sub(p[1],p[0]),L=Math.sqrt(dot(e,e));
      const h=[2,3].map(j=>{const c=cross(e,sub(p[j],p[0]));return Math.sqrt(dot(c,c))/L;});mm[i]=Math.min(...n.filter(k=>!this.fix[k]).map(k=>this.m[k]),1);g[i]=1.5*((1/h[0]+1/h[1])**2)/mm[i];}
    const K=new Float64Array(this.H);for(let i=0;i<this.H;i++)if(this.hw[i])K[i]=this.hk[i];
    for(let i=0;i<this.T;i++){let w=0;const k=[0,1,2].map(u=>{const h=this.th[3*i+u];if(h<0)return 0;let s=0;for(let v=0;v<3;v++)if(this.th[3*i+v]>=0)s+=Math.abs(this.tM[9*i+3*u+v]);s*=this.hf[h]**2;w=Math.max(w,2*s*g[h]*dt*dt);return s;});
      const f=w>.4?.4/w:1;if(f<1){soft++;for(let q=0;q<9;q++)this.tM[9*i+q]*=f;}for(let u=0;u<3;u++)if(this.th[3*i+u]>=0)K[this.th[3*i+u]]+=k[u]*f;}
    for(let i=0;i<this.H;i++){if(this.hw[i]&&K[i]*g[i]*dt*dt>.4){this.hk[i]*=.4/(K[i]*g[i]*dt*dt);K[i]=this.hk[i];soft++;}this.hb[i]=.15/(K[i]*g[i]*dt+1e-30);}return soft;}
  kinetic(){let e=0;for(let i=0;i<this.n;i++)if(!this.fix[i])e+=.5*this.m[i]*(this.v[3*i]**2+this.v[3*i+1]**2+this.v[3*i+2]**2);return e;}
}

export function strip(x,f,v,ch,S){ // ch: node list, S:{l,K,EA,c:[cos,sin] of the radial plane,b}
  let en=0;const n=ch.length,L=S.l,cs=S.c[0],sn=S.c[1];
  for(let i=0;i+1<n;i++){const a=3*ch[i],b=3*ch[i+1],dx=x[b]-x[a],dy=x[b+1]-x[a+1],dz=x[b+2]-x[a+2],l=Math.sqrt(dx*dx+dy*dy+dz*dz);let T=S.EA*(l/L-1);en+=.5*S.EA*(l/L-1)**2*L;
    if(S.b)T+=S.b*S.EA/L*((v[b]-v[a])*dx+(v[b+1]-v[a+1])*dy+(v[b+2]-v[a+2])*dz)/l;const q=T/l;f[a]+=q*dx;f[a+1]+=q*dy;f[a+2]+=q*dz;f[b]-=q*dx;f[b+1]-=q*dy;f[b+2]-=q*dz;}
  for(let i=1;i+1<n;i++){const a=3*ch[i-1],b=3*ch[i],c=3*ch[i+1],d=[0,1,2].map(k=>(x[a+k]-2*x[b+k]+x[c+k])/L),r=d[0]*cs+d[1]*sn,s=-d[0]*sn+d[1]*cs;
    en+=.5*S.K*(r*r+d[2]*d[2]+S.lat*s*s);const g=[S.K*(r*cs-S.lat*s*sn)/L,S.K*(r*sn+S.lat*s*cs)/L,S.K*d[2]/L];
    for(let k=0;k<3;k++){f[a+k]-=g[k];f[b+k]+=2*g[k];f[c+k]-=g[k];}}
  return en;}

export function run(P0,log=()=>{},frameSink=null){
  const P={...DEF,...P0},G=build(P),n=G.X.length,W=new Shell(n);
  for(let i=0;i<n;i++){const[c,z,l]=G.X[i],r=P.R0+.03+P.gap0*l*(G.kind[i]=='rib'?1:Math.min(1,(z-P.Z0)/9+.02)),a=c/P.R0;W.x.set([r*Math.cos(a),r*Math.sin(a),z],3*i);W.fix[i]=G.fix[i]?1:0;}
  const add=P.rho_air*P.added_h;
  const MAT={film:{name:'film',t:P.film_t,E:P.film_E,Eb:P.film_E,nu:P.nu,rho:P.film_rho,add},gusset:{name:'gusset',t:P.gus_t,E:P.film_E,Eb:P.film_E,nu:P.nu,rho:P.film_rho,add:0},
    rib:{name:'rib',t:P.rib_t,E:P.rib_Emem,Eb:P.rib_E,nu:P.rib_nu,rho:P.rib_rho??7.85e-9,add:0}};
  const mat=G.tl.map(q=>MAT[q[1]]);W.setTris(G.tris,G.trest,mat);
  if(P.root_soft!=1||P.root_tf){W.tf=new Uint8Array(W.T);for(let i=0;i<W.T;i++){if(G.tl[i][1]!='film')continue;const js=G.tris[i].map(k=>k%(G.nr+1));if(Math.max(...js)*G.S/G.nr<=P.root_tf+1e-6)W.tf[i]=1;if(Math.min(...js)==0)for(let k=0;k<3;k++)W.C[3*i+k]*=P.root_soft;}}
  W.hinges(G.tris,G.trest,mat,k=>{const c=G.crease.get(k);return c?{L:c=='film'?P.crease_L:P.gcrease_L,set:(c=='film'?P.crease_set:P.gcrease_set??P.crease_set)*Math.PI/180}:null;});
  W.bend(0,true);
  // crease rest angles take the sign of the packed fold. rib hinges get the preform.
  const nodeRib=new Map();for(const r of G.ribs)r.L.forEach((a,i)=>{nodeRib.set(a,[r,i]);nodeRib.set(r.R[i],[r,i]);});
  let badfold=0;const ribH=[];
  for(let i=0;i<W.H;i++){if(W.hw[i]){if(Math.abs(W.hp[i])<2.2)badfold++;W.h0[i]*=Math.sign(W.hp[i]);}
    if(W.hm[i]==2){const[r,p]=nodeRib.get(W.hn[4*i]),[r2,p2]=nodeRib.get(W.hn[4*i+1]);
      
      if(p==p2&&p>=1){const u=r.u[p],l=G.L1,share=u<-1e-6||u>P.rib_bend+1e-6?0:(u<1e-6||u>P.rib_bend-1e-6?.5:1);
        // sign: outward opening. test with a small push of the outer node
        const o=W.hn[4*i+2],up=r.u[nodeRib.get(o)[1]]>u?o:W.hn[4*i+3];const a=Math.atan2(W.x[3*up+1],W.x[3*up]),sv=[W.x[3*up],W.x[3*up+1]],t0=W.hp[i];
        W.x[3*up]+=.5*Math.cos(a);W.x[3*up+1]+=.5*Math.sin(a);W.hp[i]=t0;W.bend(0,true);const s=Math.sign(W.hp[i]-t0);W.x[3*up]=sv[0];W.x[3*up+1]=sv[1];
        W.h0[i]=s*share*l*P.rib_pre*Math.PI/180/P.rib_bend;ribH.push([i,r.idx,u]);}}}
  for(let i=0;i<W.T;i++)if(G.tl[i][1]=='rib'){const q=P.rib_scale[nodeRib.get(G.tris[i][0])[0].idx]??1;for(let k=0;k<9;k++)W.tM[9*i+k]*=q;}
  W.bend(0,true);
  const strips=[];if(P.fin_strip_t){const h=P.fin_strip_t,w=P.fin_strip_w??6,E=P.fin_strip_E??193000,l=G.S/G.nr;for(let q=0;q<P.sectors;q++){const ch=[];for(let j=1;j<=G.nr;j++){ch.push(G.id(q,0,j));W.m[G.id(q,0,j)]+=(P.fin_strip_rho??7.85e-9)*h*w*l;}
    const a=q*2*Math.PI/P.sectors;strips.push([ch,{l,K:E*w*h**3/12/.91/l,EA:Math.min(E,8000)*h*w,lat:100,b:.15*P.dt,c:[Math.cos(a),Math.sin(a)]}]);}}
  const mscale=W.scaleMass(P.dt,P.safe??.35,P.Z0);
  const softened=W.limitHinges(P.dt*P.SUB);
  const x=W.x,v=W.v,f=W.f,fb=W.fb,fs_=W.fs,m=W.m,fix=W.fix,DTB=P.dt*P.SUB;
  // ---- contact ----
  const thick=new Float64Array(n),ribOf=new Int32Array(n).fill(-1);G.kind.forEach((k,i)=>{thick[i]=k=='film'?P.film_t:k=='rib'?P.rib_t:P.gus_t;});
  // film columns under a rib are held by the coupling, so no contact between them
  const T=W.T,t=W.t,CMAX=400000;const trib=new Int32Array(T).fill(-1);
  const near=(i,r)=>{const c=G.X[i][0]-(r.q+r.at)*G.bay;return Math.abs(c)<4.6;};
  for(const r of G.ribs)for(const a of[...r.L,...r.R])ribOf[a]=r.idx;
  for(let i=0;i<T;i++)trib[i]=ribOf[t[3*i]];
  const under=new Int32Array(n).fill(-1);
  const colOf=i=>Math.floor(i/(G.nr+1))%G.nc;const nf=P.sectors*G.nc*(G.nr+1);
  for(const r of G.ribs){const ic=G.cols.findIndex(c=>Math.abs(c.c0-r.at*G.bay)<1e-6&&c.a==0);r.cols=[ic];
    for(let i=ic-1;i>=0&&G.cols[i].a==0&&G.cols[i].c0>r.at*G.bay-4.6;i--)r.cols.push(i);
    for(let i=ic+1;i<G.nc&&G.cols[i].a==0&&G.cols[i].c0<r.at*G.bay+4.6;i++)r.cols.push(i);
    if(r.at==0){r.cols=[0];}
    for(const i of r.cols)for(let j=0;j<=G.nr;j++)under[G.id(r.q,i,j)]=r.idx;}
  const triUnder=new Int32Array(T).fill(-1);for(let i=0;i<T;i++){const a=under[t[3*i]];if(a>=0&&a==under[t[3*i+1]]&&a==under[t[3*i+2]])triUnder[i]=a;}
  const rootTri=new Uint8Array(T);for(let i=0;i<T;i++)rootTri[i]=[0,1,2].some(j=>fix[t[3*i+j]]&&G.kind[t[3*i+j]]!='rib')?1:0;
  let cn=new Int32Array(CMAX),ct=new Int32Array(CMAX),cs=new Int8Array(CMAX),nC=0,side=new Map(),first=true,overflow=0;
  const lev=G.lev,tlev=G.tl.map(q=>q[0]),cell=5,margin=.5,edgeEps=.06;
  function broad(){
    const old=new Map();for(let k=0;k<nC;k++)if(cs[k])old.set(cn[k]*T+ct[k],cs[k]);
    const grid=new Map();for(let i=0;i<n;i++){const k=((Math.floor(x[3*i]/cell)+500)*1000+Math.floor(x[3*i+1]/cell)+500)*1000+Math.floor(x[3*i+2]/cell)+500;const g=grid.get(k);if(g)g.push(i);else grid.set(k,[i]);}
    nC=0;
    for(let q=0;q<T;q++){const a=t[3*q],b=t[3*q+1],c=t[3*q+2],lo=[0,0,0],hi=[0,0,0];
      for(let k=0;k<3;k++){lo[k]=Math.floor((Math.min(x[3*a+k],x[3*b+k],x[3*c+k])-margin)/cell)+500;hi[k]=Math.floor((Math.max(x[3*a+k],x[3*b+k],x[3*c+k])+margin)/cell)+500;}
      const ex=x[3*b]-x[3*a],ey=x[3*b+1]-x[3*a+1],ez=x[3*b+2]-x[3*a+2],gx=x[3*c]-x[3*a],gy=x[3*c+1]-x[3*a+1],gz=x[3*c+2]-x[3*a+2];
      const nx=ey*gz-ez*gy,ny=ez*gx-ex*gz,nz=ex*gy-ey*gx,nn=Math.sqrt(nx*nx+ny*ny+nz*nz);if(nn<1e-9)continue;
      const ee=ex*ex+ey*ey+ez*ez,eg=ex*gx+ey*gy+ez*gz,gg=gx*gx+gy*gy+gz*gz,de=ee*gg-eg*eg,ma=margin*Math.sqrt(Math.max(ee,gg))/nn+edgeEps;
      for(let I=lo[0];I<=hi[0];I++)for(let J=lo[1];J<=hi[1];J++)for(let K=lo[2];K<=hi[2];K++){const g=grid.get((I*1000+J)*1000+K);if(!g)continue;
        for(const i of g){if(i==a||i==b||i==c||fix[i]||(rootTri[q]&&G.X[i][1]-P.Z0<1.2*G.S/G.nr))continue;
          if((ribOf[i]>=0&&triUnder[q]==ribOf[i])||(trib[q]>=0&&(under[i]==trib[q]||ribOf[i]==trib[q])))continue;
          const px=x[3*i]-x[3*a],py=x[3*i+1]-x[3*a+1],pz=x[3*i+2]-x[3*a+2],d=(px*nx+py*ny+pz*nz)/nn;if(Math.abs(d)>margin)continue;
          const pe=px*ex+py*ey+pz*ez,pg=px*gx+py*gy+pz*gz,u=(gg*pe-eg*pg)/de,w=(ee*pg-eg*pe)/de;if(u<-ma||w<-ma||u+w>1+ma)continue;
          if(nC>=CMAX){overflow++;continue;}
          let s=old.get(i*T+q)||0;
          if(first&&lev[i]!=tlev[q]){const out=(nx*x[3*a]+ny*x[3*a+1])>0?1:-1;s=lev[i]>tlev[q]?out:-out;if(u<-.02||w<-.02||u+w>1.02)s=0;}
          cn[nC]=i;ct[nC]=q;cs[nC++]=s;}}}
    first=false;}
  let e_c=0,w_f=0,maxpen=0;
  function contact(){e_c=0;maxpen=0;const mu=P.mu;
    for(let k=0;k<nC;k++){const i=3*cn[k],q=ct[k],a=3*t[3*q],b=3*t[3*q+1],c=3*t[3*q+2];
      const ex=x[b]-x[a],ey=x[b+1]-x[a+1],ez=x[b+2]-x[a+2],gx=x[c]-x[a],gy=x[c+1]-x[a+1],gz=x[c+2]-x[a+2],px=x[i]-x[a],py=x[i+1]-x[a+1],pz=x[i+2]-x[a+2];
      let nx=ey*gz-ez*gy,ny=ez*gx-ex*gz,nz=ex*gy-ey*gx;const q2=nx*nx+ny*ny+nz*nz;if(q2<1e-12)continue;
      const w=((ey*pz-ez*py)*nx+(ez*px-ex*pz)*ny+(ex*py-ey*px)*nz)/q2,u=((py*gz-pz*gy)*nx+(pz*gx-px*gz)*ny+(px*gy-py*gx)*nz)/q2;
      if(u<0||w<0||u+w>1){cs[k]=0;continue;}
      const nn=Math.sqrt(q2);nx/=nn;ny/=nn;nz/=nn;const d=px*nx+py*ny+pz*nz;let s=cs[k];if(!s)s=cs[k]=d>=0?1:-1;
      const pen=.5*(thick[cn[k]]+W.h[q])-s*d;if(pen<=0)continue;
      if(pen>maxpen)maxpen=pen;
      const o=1-u-w,mi=m[cn[k]],mt=Math.min(m[t[3*q]],m[t[3*q+1]],m[t[3*q+2]]),me=mi*mt/(mi+mt),kk=Math.min(P.kc,P.ck*me/(DTB*DTB));
      const vx=v[i]-o*v[a]-u*v[b]-w*v[c],vy=v[i+1]-o*v[a+1]-u*v[b+1]-w*v[c+1],vz=v[i+2]-o*v[a+2]-u*v[b+2]-w*v[c+2],vn=vx*nx+vy*ny+vz*nz;
      const pe=Math.min(pen,.12);e_c+=.5*kk*pe*pe;
      let F=kk*pe-.3*Math.sqrt(kk*me)*vn*s;if(F<0)F=0;
      const tx=vx-vn*nx,ty=vy-vn*ny,tz=vz-vn*nz,vt=Math.sqrt(tx*tx+ty*ty+tz*tz)+1e-12,ff=Math.min(mu*F,P.cf*me*vt/DTB)/vt;w_f+=ff*vt*vt*DTB;
      const fx=F*s*nx-ff*tx,fy=F*s*ny-ff*ty,fz=F*s*nz-ff*tz;
      fb[i]+=fx;fb[i+1]+=fy;fb[i+2]+=fz;fb[a]-=o*fx;fb[a+1]-=o*fy;fb[a+2]-=o*fz;fb[b]-=u*fx;fb[b+1]-=u*fy;fb[b+2]-=u*fz;fb[c]-=w*fx;fb[c+1]-=w*fy;fb[c+2]-=w*fz;}}
  const who=i=>i<nf?`s${G.sec[i]}c${colOf(i)}r${i%(G.nr+1)}`:G.kind[i][0]+i;
  function explain(i){const o=[];for(let k=0;k<nC;k++){const q=ct[k],a=t[3*q],b=t[3*q+1],c=t[3*q+2];if(cn[k]!=i&&a!=i&&b!=i&&c!=i)continue;const A=3*a,B=3*b,C=3*c,I=3*cn[k],e=[0,1,2].map(j=>x[B+j]-x[A+j]),g=[0,1,2].map(j=>x[C+j]-x[A+j]),p=[0,1,2].map(j=>x[I+j]-x[A+j]),N=cross(e,g),l=Math.sqrt(dot(N,N)),d=dot(p,N)/l;const pen=.5*(thick[cn[k]]+W.h[q])-cs[k]*d;if(cs[k]&&pen>.02)o.push(who(cn[k])+'>'+[a,b,c].map(who).join('/')+' side '+cs[k]+' d '+d.toFixed(3)+' pen '+pen.toFixed(3)+' lev '+lev[cn[k]]+'/'+tlev[q]);}
    return o.join('\n   ')+'\n   Fmem '+[0,1,2].map(j=>f[3*i+j].toFixed(3))+' Fshort '+[0,1,2].map(j=>fb[3*i+j].toFixed(3))+' r '+Math.hypot(x[3*i],x[3*i+1]).toFixed(3);}
  // ---- outside loads ----
  const S0=Math.sin(G.phi0),ax=Math.sin(P.tilt*Math.PI/180),az=Math.cos(P.tilt*Math.PI/180);
  const mk=Uint8Array.from(G.tl,q=>q[1]=='film'?0:q[1]=='gusset'?1:2);
  // Air pressure always pushes the wetted underside, along minus the underside normal: inward and up, so it CLOSES the ring at every angle.
  // p = q*Cp_pack + 0.5*rho*(Cp_open-Cp_pack)*un*|un|/sin(phi0)^2, un = speed of air into the underside relative to the moving film.
  function air(ramp){const V=P.V*1000,qp=.5*P.rho_air*V*V*P.Cp_pack,c2=.5*P.rho_air*(P.Cp_open-P.Cp_pack)/(S0*S0),Vx=V*ax,Vz=V*az;
    for(let i=0;i<T;i++){if(mk[i]==2)continue;const a=3*t[3*i],b=3*t[3*i+1],c=3*t[3*i+2];
      const ex=x[b]-x[a],ey=x[b+1]-x[a+1],ez=x[b+2]-x[a+2],gx=x[c]-x[a],gy=x[c+1]-x[a+1],gz=x[c+2]-x[a+2];
      const nx=.5*(ey*gz-ez*gy),ny=.5*(ez*gx-ex*gz),nz=.5*(ex*gy-ey*gx),A=Math.sqrt(nx*nx+ny*ny+nz*nz)+1e-12;
      const ux=-(v[a]+v[b]+v[c])/3,uy=-(v[a+1]+v[b+1]+v[c+1])/3,uz=-(v[a+2]+v[b+2]+v[c+2])/3;let p;
      if(mk[i]==0){const un=-((ux+Vx)*nx+uy*ny+(uz+Vz)*nz)/A;p=qp+c2*un*Math.abs(un);}
      else{const un=-(ux*nx+uy*ny+uz*nz)/A;p=.6*P.rho_air*un*Math.abs(un);}
      p*=ramp/3;const px=p*nx,py=p*ny,pz=p*nz;fs_[a]-=px;fs_[a+1]-=py;fs_[a+2]-=pz;fs_[b]-=px;fs_[b+1]-=py;fs_[b+2]-=pz;fs_[c]-=px;fs_[c+1]-=py;fs_[c+2]-=pz;}}
  // stays
  const stays=[];const lipId=(q,at)=>{const i=at==0?0:G.cols.findIndex(c=>Math.abs(c.c0-at*G.bay)<1e-6&&c.a==0);return G.id(q,i,G.nr);};
  for(let q=0;q<P.sectors;q++)for(const at of P.stay_at)for(const u of[-1,1]){const a=(q+at)*2*Math.PI/P.sectors,b=a+u*P.stay_anchor_deg*Math.PI/180,A=[P.stay_R*Math.cos(b),P.stay_R*Math.sin(b),P.stay_Z];
    const E=[P.R1*Math.cos(a),P.R1*Math.sin(a),P.Z0+P.slope*(P.R1-P.R0)];stays.push({n:lipId(q,at),A,L0:Math.hypot(...sub(E,A)),T:0});}
  let e_s=0;function stay(ramp){e_s=0;for(const s of stays){const k=3*s.n,d=[s.A[0]-x[k],s.A[1]-x[k+1],s.A[2]-x[k+2]],L=Math.hypot(...d);s.T=Math.max(0,P.stay_T+P.stay_k*(L-s.L0))*ramp;e_s+=ramp*(P.stay_T*(L-s.L0)+.5*P.stay_k*(L-s.L0)**2);for(let j=0;j<3;j++)fs_[k+j]+=s.T*d[j]/L;}}
  // rib to film: film held flat against the inner face of the strip. 'slide' = pocket, 'bond' = glued in the open shape
  const cp=[];for(const r of G.ribs)for(const i of r.cols)for(let j=1;j<=G.nr;j++){const s=G.S*j/G.nr;if(s<P.s_on||s>P.s_off)continue;cp.push({n:G.id(r.q,i,j),r,y:G.cols[i].c0-(r.at==0?0:r.at*G.bay),s,k:-1});}
  let coupGap=0;function couple(ramp){coupGap=0;const kk0=4,offs=P.rib_t/2+P.film_t/2+.025;
    for(const c of cp){const i=3*c.n,r=c.r,ns=r.u.length;let best=null;
      for(let k=c.k<0?1:Math.max(1,c.k-1);k<=(c.k<0?ns-2:Math.min(ns-2,c.k+1));k++){const a=3*r.L[k],b=3*r.R[k],d=3*r.L[k+1],e=3*r.R[k+1];
        const ox=.5*(x[a]+x[b]),oy=.5*(x[a+1]+x[b+1]),oz=.5*(x[a+2]+x[b+2]),tx=.5*(x[d]+x[e])-ox,ty=.5*(x[d+1]+x[e+1])-oy,tz=.5*(x[d+2]+x[e+2])-oz,tt=tx*tx+ty*ty+tz*tz;
        let g=((x[i]-ox)*tx+(x[i+1]-oy)*ty+(x[i+2]-oz)*tz)/tt;const lo=k==1?-.5:0,hi=k==ns-2?1.6:1;g=Math.min(hi,Math.max(lo,g));
        const dx=x[i]-ox-g*tx,dy=x[i+1]-oy-g*ty,dz=x[i+2]-oz-g*tz,d2=dx*dx+dy*dy+dz*dz;if(!best||d2<best.d2)best={k,g,d2,tl:Math.sqrt(tt),tx,ty,tz};}
      c.k=best.k;const k=best.k,g=best.g,a=3*r.L[k],b=3*r.R[k],d=3*r.L[k+1],e=3*r.R[k+1],yw=c.y/P.rib_w,wa=(1-g)*(.5-yw),wb=(1-g)*(.5+yw),wd=g*(.5-yw),we=g*(.5+yw);
      const wx=x[b]-x[a],wy=x[b+1]-x[a+1],wz=x[b+2]-x[a+2];let nx=wy*best.tz-wz*best.ty,ny=wz*best.tx-wx*best.tz,nz=wx*best.ty-wy*best.tx;const nn=Math.hypot(nx,ny,nz);nx/=nn;ny/=nn;nz/=nn; // outward (underside)
      const T3=[best.tx/best.tl,best.ty/best.tl,best.tz/best.tl];const res=[0,0,0],vr=[0,0,0];
      for(let j=0;j<3;j++){const N=[nx,ny,nz][j];res[j]=wa*x[a+j]+wb*x[b+j]+wd*x[d+j]+we*x[e+j]-offs*N-x[i+j];vr[j]=wa*v[a+j]+wb*v[b+j]+wd*v[d+j]+we*v[e+j]-v[i+j];}
      const al=dot(res,T3),vl=dot(vr,T3);for(let j=0;j<3;j++){res[j]-=al*T3[j];vr[j]-=vl*T3[j];}
      const me=.5*m[c.n],kk=Math.min(kk0,.06*me/(DTB*DTB))*ramp,cc=.3*Math.sqrt(kk*me),F=[0,0,0];const gap=Math.hypot(...res);if(gap>coupGap)coupGap=gap;
      for(let j=0;j<3;j++)F[j]=kk*res[j]+cc*vr[j];const Fn=Math.hypot(...F);
      let Fa=Math.min(P.mu*Fn,.15*me*Math.abs(vl)/DTB)*Math.sign(vl);
      if(P.rib_joint=='bond'){const u=r.u[k]+g*(r.u[k+1]-r.u[k]);Fa=kk*(P.rib_bend+c.s-P.s_on-u)+cc*vl;}
      for(let j=0;j<3;j++){const q=F[j]+Fa*T3[j];fb[i+j]+=q;fb[a+j]-=wa*q;fb[b+j]-=wb*q;fb[d+j]-=wd*q;fb[e+j]-=we*q;}}}
  let cordF=0,tubeF=0;const movable=[];for(let i=0;i<n;i++)if(!fix[i])movable.push(i);
  const cords=[].concat(P.cord_Z),nearCord=z=>{for(const q of cords)if(Math.abs(z-q)<2.3)return true;return false;};let lastC=0,lastT=0;
  function walls(cord,tube){cordF=0;tubeF=0;const mu=P.mu;
    for(const i of movable){const k=3*i,r=Math.hypot(x[k],x[k+1]),z=x[k+2],nx=x[k]/r,ny=x[k+1]/r,h=.5*thick[i],kk=Math.min(P.kc,.12*m[i]/(DTB*DTB)),vn=v[k]*nx+v[k+1]*ny;
      let F=0;const g=P.R0+h-r;if(g>0&&z<111&&z>0)F=Math.max(0,kk*Math.min(g,.3)-.3*Math.sqrt(kk*m[i])*vn);
      if(cord&&nearCord(z)){const c=r+h-(P.cord_R+.025);if(c>0){const q=Math.max(0,kk*Math.min(c,.3)+.3*Math.sqrt(kk*m[i])*vn);F-=q;cordF+=q;}}
      if(tube){const c=r+h-tube;if(c>0){const q=Math.max(0,kk*Math.min(c,.3)+.3*Math.sqrt(kk*m[i])*vn);F-=q;tubeF+=q;}}
      if(F){const tx=v[k]-vn*nx,ty=v[k+1]-vn*ny,tz=v[k+2],vt=Math.sqrt(tx*tx+ty*ty+tz*tz)+1e-12,ff=Math.min(mu*Math.abs(F),.15*m[i]*vt/DTB)/vt;w_f+=ff*vt*vt*DTB;fb[k]+=F*nx-ff*tx;fb[k+1]+=F*ny-ff*ty;fb[k+2]-=ff*tz;}}}
  // ---- measures ----
  const refLip=G.lip.map(i=>{return P.R1;});
  function lipStats(){const r=G.lip.map(i=>Math.hypot(x[3*i],x[3*i+1])),z=G.lip.map(i=>x[3*i+2]),L=G.lip.length;let sr=0,sz=0,wt=0,ar=0;const ss=new Array(P.sectors).fill(0),sw=new Array(P.sectors).fill(0);
    for(let i=0;i<L;i++){const a=G.lip[i],b=G.lip[(i+1)%L],w=Math.hypot(x[3*a]-x[3*b],x[3*a+1]-x[3*b+1],x[3*a+2]-x[3*b+2]),q=G.sec[a];sr+=w*.5*(r[i]+r[(i+1)%L]);sz+=w*.5*(z[i]+z[(i+1)%L]);wt+=w;ss[q]+=w*.5*(r[i]+r[(i+1)%L]);sw[q]+=w;ar+=.5*(x[3*a]*x[3*b+1]-x[3*b]*x[3*a+1]);}
    const fin=[],rib=[];for(let q=0;q<P.sectors;q++){fin.push(r[q*G.nc]);const c=G.cols.findIndex(c=>c.key=='rib');if(c>=0)rib.push(r[q*G.nc+c]);}
    return{R:sr/wt,Z:sz/wt,min:Math.min(...r),max:Math.max(...r),sector:ss.map((s,i)=>s/sw[i]),area:(ar-Math.PI*P.R0**2)/(Math.PI*(P.R1**2-P.R0**2)),fin,rib};}
  const peak={film_mem:0,film_bend:0,rib:0};
  function stresses(){const{D,E,nu}=W;for(let i=0;i<T;i++){if(G.tl[i][1]=='rib')continue;if(t[3*i]%(G.nr+1)<1&&G.kind[t[3*i]]=='film')continue;
      const a=3*t[3*i],b=3*t[3*i+1],c=3*t[3*i+2],d0=D[4*i],d1=D[4*i+1],d3=D[4*i+3],u=[0,1,2].map(k=>(x[b+k]-x[a+k])*d0),w=[0,1,2].map(k=>(x[b+k]-x[a+k])*d1+(x[c+k]-x[a+k])*d3);
      const e1=.5*(dot(u,u)-1),e2=.5*(dot(w,w)-1),g=dot(u,w),k=E[i]/(1-nu[i]**2),s1=k*(e1+nu[i]*e2),s2=k*(e2+nu[i]*e1),s3=k*(1-nu[i])/2*g,vm=Math.sqrt(s1*s1+s2*s2-s1*s2+3*s3*s3);if(vm>peak.film_mem)peak.film_mem=vm;}
    for(let i=0;i<W.H;i++){if(W.hw[i]||G.diag.has(key(W.hn[4*i],W.hn[4*i+1])))continue;const s=W.hE[i]*W.ht[i]/2*Math.abs(W.hp[i]-W.h0[i])/W.hl[i];if(W.hm[i]==2)continue;const a=G.X[W.hn[4*i]][1]-P.Z0,b=G.X[W.hn[4*i+1]][1]-P.Z0;if(Math.min(a,b)<9)continue;if(s>peak.film_bend)peak.film_bend=s;}
    for(const[i,r,u]of ribH){const s=W.hE[i]*W.ht[i]/2*Math.abs(W.hp[i]-W.h0[i])/((u<1e-6||Math.abs(u-P.rib_bend)<1e-6)?(u<1e-6?G.L1/2:.5*(G.L1+G.L2)):W.hl[i]);if(s>peak.rib)peak.rib=s;}}
  const ribAngle=r=>{const a=3*r.L[r.L.length-1],b=3*r.L[r.L.length-4],dr=Math.hypot(x[a],x[a+1])-Math.hypot(x[b],x[b+1]);return Math.atan2(dr,x[a+2]-x[b+2])*180/Math.PI;};
  // ---- time loop ----
  const hist=[],dt=P.dt,nh=Math.round(P.hold/dt/P.SUB)*P.SUB,nt=Math.round(P.tmax/dt/P.SUB)*P.SUB;let moved=1e9,packed=null,stop=null,vmax=0,t95=null,energy=[];const every=Math.round(.001/dt/P.SUB)*P.SUB;
  let bad=false;const hist40=[];
  for(let s=-nh;s<nt;s++){const time=s*dt,held=s<0;
    if(((s%P.SUB)+P.SUB)%P.SUB==0){
      if(moved>margin*.42){broad();moved=0;}
      fb.fill(0);fs_.fill(0);const ramp=held?Math.min(1,(time+P.hold)/(.5*P.hold)):1;
      contact();W.bend(held?DEF.hinge_beta:P.hinge_beta);couple(1);walls(held,held?P.tube:0);if(held){lastC=cordF;lastT=tubeF;}stay(ramp);air(ramp);
      if(s==0){const hr=[];for(let z=53;z<108;z+=6){let q=0;for(let i=0;i<n;i++)if(!fix[i]&&x[3*i+2]>=z&&x[3*i+2]<z+6)q=Math.max(q,Math.hypot(x[3*i],x[3*i+1])+.5*thick[i]);hr.push([z,+q.toFixed(3)]);}
        packed={R_by_Z:hr,Rmax:Math.max(...hr.map(q=>q[1])),Rmax_film_mid:Math.max(...Array.from({length:n},(_,i)=>fix[i]?0:Math.hypot(x[3*i],x[3*i+1])+.5*thick[i])),cordF:lastC,tubeF:lastT,rib_stress:0};stresses();packed.rib_stress=peak.rib;packed.lip=lipStats();peak.film_bend=0;peak.film_mem=0;}
      let vi=0;const g=-P.grav*DTB,dm=Math.exp(-(held?P.hold_damp:P.damp)*DTB);let vm=0;
      for(const i of movable){const k=3*i,q=DTB/m[i];v[k]=(v[k]+fb[k]*q)*dm;v[k+1]=(v[k+1]+fb[k+1]*q)*dm;v[k+2]=(v[k+2]+fb[k+2]*q+g)*dm;let w=v[k]*v[k]+v[k+1]*v[k+1]+v[k+2]*v[k+2];if(held&&w>P.vcap*P.vcap){const c=P.vcap/Math.sqrt(w);v[k]*=c;v[k+1]*=c;v[k+2]*=c;w=P.vcap**2;}if(w>vm){vm=w;vi=i;}}
      vmax=Math.sqrt(vm);if(P.dbg&&s%P.dbg==0)console.log('fast',(time*1000).toFixed(2),vmax.toFixed(0),G.kind[vi],'sec',G.sec[vi],vi<nf?'col '+colOf(vi)+' row '+vi%(G.nr+1):'n'+vi,G.X[vi].map(q=>q.toFixed(1)).join(','),'v',[0,1,2].map(j=>v[3*vi+j].toFixed(0)).join(','),'m',m[vi].toExponential(2),'\n  ',explain(vi));moved+=vmax*DTB;if(!(vmax<2e5)){bad=true;break;}
    }
    f.set(fs_);W.membrane(held?.15*dt:P.mbeta??.15*dt);for(const q of strips)strip(x,f,v,q[0],q[1]);
    for(let j=0;j<movable.length;j++){const i=movable[j],k=3*i,q=dt/m[i];v[k]+=f[k]*q;v[k+1]+=f[k+1]*q;v[k+2]+=f[k+2]*q;x[k]+=v[k]*dt;x[k+1]+=v[k+1]*dt;x[k+2]+=v[k+2]*dt;}
    if(((s%every)+every)%every==0){const L=lipStats();if(!(L.R>0)){bad=true;break;}const ke=W.kinetic(),ms=Math.round(time*1000);if(!held)stresses();
      hist.push([ms,+L.R.toFixed(3),+L.min.toFixed(2),+(Math.min(...L.sector)).toFixed(3),+L.area.toFixed(4),+(G.ribs.reduce((a,r)=>a+ribAngle(r),0)/Math.max(1,G.ribs.length)).toFixed(2),+ke.toFixed(4),+W.e_m.toFixed(4),+W.e_h.toFixed(4),+e_s.toFixed(4),+e_c.toFixed(4),+w_f.toFixed(4),+vmax.toFixed(0),+maxpen.toFixed(3),+L.Z.toFixed(2),+(L.fin.reduce((a,b)=>a+b,0)/L.fin.length).toFixed(2),nC,+coupGap.toFixed(3)]);
      if(frameSink&&P.frames&&((ms%P.frames)+P.frames)%P.frames==0)frameSink(ms,x);
      if(ms%10==0)log(hist[hist.length-1].join(' '));
      if(!held){if(t95==null&&L.R>=.95*P.R1&&Math.min(...L.sector)>=.9*P.R1)t95=ms;
        if(P.early&&ms>=100){const w=hist.slice(-60).map(q=>q[1]),e=hist.slice(-60).map(q=>q[4]);if(Math.max(...w)-Math.min(...w)<.12&&Math.max(...e)-Math.min(...e)<.004){stop='settled '+ms+' ms';break;}}}}
  }
  const L=lipStats();
  return{ok:!bad,stop:bad?'unstable':stop||'time limit',nodes:n,tris:T,mass_added_pct:mscale[0],inertia_added_pct:mscale[1],badfold,softened,overflow,packed,t95_ms:t95,final:L,R_pct:100*L.R/P.R1,min_sector_pct:100*Math.min(...L.sector)/P.R1,area_pct:100*L.area,fin_R:L.fin,rib_R:L.rib,rib_angle:G.ribs.map(ribAngle),peak,stayT:stays.map(s=>s.T),coupGap,hist,x:Array.from(x,q=>+q.toFixed(3))};
}
if(process.argv[1]&&path.resolve(process.argv[1]).toLowerCase()===fileURLToPath(import.meta.url).toLowerCase()){
  const c=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const fr=[];const t0=Date.now();
  const r=run(c.cfg||c,s=>c.verbose&&console.log(s),(ms,x)=>fr.push([ms,Array.from(x,q=>+q.toFixed(2))]));
  r.name=c.name;r.cfg=c.cfg||c;r.wall_s=(Date.now()-t0)/1000;if(fr.length){r.frames=fr;const G=build({...DEF,...r.cfg});r.tris=G.tris;r.mat=G.tl.map(q=>q[1]);}
  fs.writeFileSync(process.argv[3],JSON.stringify(r));
}
