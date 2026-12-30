// Axisymmetric incompressible finite-volume RANS (k-omega SST) - independent cross-check solver.
// Lengths in mm, free-stream speed = 1, density = 1, nu = D/Re. Flow is +z, body base at z=0 (rim may reach z=-4).
// Collocated SIMPLEC, Rhie-Chow, van Leer limited 2nd-order convection, wall-resolved SST with sustaining terms.
using System; using System.Collections.Generic; using System.Globalization; using System.IO; using System.Threading;
namespace Axi {
public class Case {
  public string id="", kind="steps", model="SSTKL", note=""; // kind: steps | shear | arc | stair
  public double[] pr, pz;          // base profile (axis -> wall)
  public double arc=0, L=111, Re=53333.333, f=1.0, U=12.5, Tu=0.01, nutr=1.0; public int maxIt=6000; public bool laminar=false; public double au=0.75,ak=0.7,apr=0.8; public double dt=0,tStart=0; public int nOut=4; public double chi=0,del=5; /* selective frequency damping: gain [U/D], filter width [D/U]; vanishes once the flow is steady */ public int nStep=0; /* dt in mm of travel (1 D = 64); dt=0 is steady */
}
public class Result { public double[] err=new double[4]; public double sd,cpRear,fAtt; public string wall=""; public double cBase,cTop,cFric,cTot,range,reat,cp0; public int it,nc; public double secs,res; public bool conv; }

public class Mesh {
  public int nc,nf; public double[] V,A2,zc,rc,dist,Sz,Sr,dz,dr,w,g; public int[] own,nei; public byte[] type,tag;
  // type 0 interior 1 wall 2 inlet 3 outlet 5 slip ; tag for walls 1 base 2 side 3 top
  static double[] Dist(double a,double b,List<double[]> src,double f,double[] forced){
    // src: {x0,x1,s,growth}: h = s + growth*distance outside [x0,x1]; forced: points that must be nodes
    Func<double,double> h=x=>{double m=1e9;foreach(var s in src){double d=x<s[0]?s[0]-x:(x>s[1]?x-s[1]:0);m=Math.Min(m,s[2]+s[3]*d);}return m*f;};
    var pts=new List<double>(); var fc=new List<double>(forced); fc.Add(a);fc.Add(b);fc.Sort();
    for(int k=fc.Count-1;k>0;k--) if(fc[k]-fc[k-1]<1e-9) fc.RemoveAt(k);
    for(int k=0;k+1<fc.Count;k++){ double x0=fc[k],x1=fc[k+1];
      var xs=new List<double>{x0}; var I=new List<double>{0}; double x=x0,s=0;
      while(x<x1-1e-12){ double st=Math.Min(0.1*h(x),x1-x); s+=st/h(x+0.5*st); x+=st; xs.Add(x); I.Add(s);} 
      int n=Math.Max(2,(int)Math.Round(s)); int q=0;
      for(int i=0;i<n;i++){ double t=s*i/n; while(I[q+1]<t) q++; pts.Add(xs[q]+(xs[q+1]-xs[q])*(t-I[q])/(I[q+1]-I[q])); } }
    pts.Add(b); return pts.ToArray(); }
  static double Interp(double[] x,double[] y,double t){ if(t<=x[0])return y[0]; for(int i=1;i<x.Length;i++) if(t<=x[i]) { double d=x[i]-x[i-1]; return d<1e-12?y[i]:y[i-1]+(y[i]-y[i-1])*(t-x[i-1])/d; } return y[y.Length-1]; }
  static double Smooth(double t){ if(t<=0)return 1; if(t>=1) return 0; return 1-t*t*(3-2*t); }
  public Mesh(Case c){
    const double R=32; double s0=0.04,g0=0.12; double L=c.L;
    var zf=new List<double>{0,L}; var rf=new List<double>{R};
    bool steps=c.kind=="steps", stair=c.kind=="stair";
    var zs=new List<double[]>(); var rs=new List<double[]>();
    if(L>20){ zf.Add(-4); rf.Add(30.2); rs.Add(new[]{30.2,30.2,0.06,g0}); zs.Add(new[]{-4,-4,s0,g0}); } // common grid lines so shapes share grid error
    if(steps){ foreach(var z in c.pz){ zf.Add(z); zs.Add(new[]{z,z,s0,g0}); }
      for(int i=0;i<c.pr.Length;i++) if(c.pr[i]>0&&c.pr[i]<R){ rf.Add(c.pr[i]); rs.Add(new[]{c.pr[i],c.pr[i],0.06,g0}); } }
    if(stair){ double zt=c.pz[0]; zf.Add(zt); zs.Add(new[]{zt,zt,s0,g0}); zs.Add(new[]{-4,zt,0.4,g0}); rs.Add(new[]{20,32,0.4,g0}); }
    zs.Add(new[]{0,0,s0,g0}); zs.Add(new[]{L,L,s0,g0}); zs.Add(new[]{-4,Math.Min(L,220),1.5,L>220?0.05:g0}); zs.Add(new[]{L,L+190,3.0,0.10});
    rs.Add(new[]{R,R,s0,g0}); rs.Add(new[]{0,60,1.0,g0});
    var Z=Dist(-600,L+1300,zs,c.f,Clean(zf)); var Rr=Dist(0,700,rs,c.f,Clean(rf));
    int NI=Z.Length-1,NJ=Rr.Length-1; var zn=new double[NI+1,NJ+1]; var rn=new double[NI+1,NJ+1];
    for(int i=0;i<=NI;i++) for(int j=0;j<=NJ;j++){ double z=Z[i],r=Rr[j],Dz=0,Dr=0;
      if(c.kind=="shear"){ double d=Interp(c.pr,c.pz,Math.Min(r,R)); double ph=z<0?Smooth((-z-6)/70):Smooth(z/70); Dz=d*ph; }
      else if(c.kind=="arc"&&c.arc>0){ double q=c.arc; // base half: r in [R-q,R] -> first 45 deg ; side half: z in [0,q] -> second 45 deg
        double bz=0,br=0,sz=0,sr=0,cz=q*(1-Math.Sqrt(.5)),cr=-q*(1-Math.Sqrt(.5));
        if(r<=R){ if(r>R-q){ double th=(r-(R-q))/q*Math.PI/4; br=R-q+q*Math.Sin(th)-r; bz=q*(1-Math.Cos(th)); } } else {br=cr;bz=cz;}
        if(z>=0){ if(z<q){ double th=Math.PI/4+z/q*Math.PI/4; sr=R-q+q*Math.Sin(th)-R; sz=q*(1-Math.Cos(th))-z; } } else {sr=cr;sz=cz;}
        double pz=z<0?Smooth((-z)/(8*q)):1, pr=r>R?Smooth((r-R)/(8*q)):1;
        if(z<0||(z==0&&r<=R)){ Dz=bz*pz*pr; Dr=br*pz*pr; } else if(r>=R){ Dz=sz*pr; Dr=sr*pr; } }
      zn[i,j]=z+Dz; rn[i,j]=r+Dr; }
    var id=new int[NI,NJ]; var lv=new List<double>(); int n0=0;
    for(int i=0;i<NI;i++) for(int j=0;j<NJ;j++){ double z=.5*(Z[i]+Z[i+1]),r=.5*(Rr[j]+Rr[j+1]); bool solid=false;
      if(r<R&&z<L){ double zb=0; if(steps) zb=StepZ(c,r); else if(stair) zb=Interp(c.pr,c.pz,r); solid=z>zb; }
      id[i,j]=solid?-1:n0++; }
    nc=n0; V=new double[nc];A2=new double[nc];zc=new double[nc];rc=new double[nc];dist=new double[nc];
    for(int i=0;i<NI;i++)for(int j=0;j<NJ;j++){ int k=id[i,j]; if(k<0)continue;
      double[] x={zn[i,j],zn[i+1,j],zn[i+1,j+1],zn[i,j+1]}, y={rn[i,j],rn[i+1,j],rn[i+1,j+1],rn[i,j+1]}; double A=0,cx=0,cy=0;
      for(int q=0;q<4;q++){int p=(q+1)%4;double cr=x[q]*y[p]-x[p]*y[q];A+=cr;cx+=(x[q]+x[p])*cr;cy+=(y[q]+y[p])*cr;} A*=.5; if(A<=0) throw new Exception("bad cell "+c.id+" "+z0(x)+" "+z0(y));
      cx/=6*A;cy/=6*A;zc[k]=cx;rc[k]=cy;A2[k]=A;V[k]=A*cy; }
    var fo=new List<int>();var fn=new List<int>();var fsz=new List<double>();var fsr=new List<double>();var fz=new List<double>();var fr=new List<double>();var ft=new List<byte>();var fg=new List<byte>(); var seg=new List<double[]>();
    Action<int,int,double,double,double,double,byte,byte,double,double> add=(P,N,za,ra,zb,rb,ty,tg,sgnz,sgnr)=>{ double rm=.5*(ra+rb); 
      fo.Add(P);fn.Add(N);fsz.Add(sgnz*(rb-ra)*rm);fsr.Add(sgnr*(zb-za)*rm);fz.Add(.5*(za+zb));fr.Add(rm);ft.Add(ty);fg.Add(tg); if(ty==1) seg.Add(new[]{za,ra,zb,rb}); };
    for(int i=0;i<=NI;i++)for(int j=0;j<NJ;j++){ int a=i>0?id[i-1,j]:-2,b=i<NI?id[i,j]:-2; double za=zn[i,j],ra=rn[i,j],zb=zn[i,j+1],rb=rn[i,j+1];
      if(a>=0&&b>=0) add(a,b,za,ra,zb,rb,0,0,1,-1);
      else if(a==-2&&b>=0) add(b,-1,za,ra,zb,rb,2,0,-1,1); else if(b==-2&&a>=0) add(a,-1,za,ra,zb,rb,3,0,1,-1);
      else if(a>=0) add(a,-1,za,ra,zb,rb,1,1,1,-1); else if(b>=0) add(b,-1,za,ra,zb,rb,1,3,-1,1); }
    for(int i=0;i<NI;i++)for(int j=1;j<=NJ;j++){ int a=id[i,j-1],b=j<NJ?id[i,j]:-2; double za=zn[i,j],ra=rn[i,j],zb=zn[i+1,j],rb=rn[i+1,j];
      if(a>=0&&b>=0) add(a,b,za,ra,zb,rb,0,0,-1,1); else if(b==-2&&a>=0) add(a,-1,za,ra,zb,rb,5,0,-1,1);
      else if(a>=0) add(a,-1,za,ra,zb,rb,1,1,-1,1);
      else if(b>=0){ byte tg=2; if(j<NJ&&Rr[j]<R-1e-9) tg=1; if(c.kind=="arc"&&Z[i]<c.arc-1e-9) tg=1; add(b,-1,za,ra,zb,rb,1,tg,1,-1);} }
    nf=fo.Count;own=fo.ToArray();nei=fn.ToArray();Sz=fsz.ToArray();Sr=fsr.ToArray();type=ft.ToArray();tag=fg.ToArray();dz=new double[nf];dr=new double[nf];w=new double[nf];g=new double[nf];
    for(int q=0;q<nf;q++){ int P=own[q],N=nei[q]; double S2=Sz[q]*Sz[q]+Sr[q]*Sr[q];
      double a=(fz[q]-zc[P])*Sz[q]+(fr[q]-rc[P])*Sr[q];
      if(N>=0){ dz[q]=zc[N]-zc[P];dr[q]=rc[N]-rc[P]; double b=(zc[N]-fz[q])*Sz[q]+(rc[N]-fr[q])*Sr[q]; w[q]=b/(a+b); g[q]=S2/(dz[q]*Sz[q]+dr[q]*Sr[q]); if(!(a>0&&b>0)) throw new Exception("bad face "+c.id); }
      else { dz[q]=fz[q]-zc[P];dr[q]=fr[q]-rc[P];w[q]=0;g[q]=S2/a; } }
    var sg=seg.ToArray();
    for(int k=0;k<nc;k++){ double m=1e30; double x=zc[k],y=rc[k]; foreach(var s in sg){ double ex=s[2]-s[0],ey=s[3]-s[1],t=((x-s[0])*ex+(y-s[1])*ey)/(ex*ex+ey*ey); t=t<0?0:t>1?1:t; double qx=x-s[0]-t*ex,qy=y-s[1]-t*ey,d=qx*qx+qy*qy; if(d<m)m=d;} dist[k]=Math.Sqrt(m); }
  }
  static string z0(double[] a){return string.Join(",",a);}
  static double[] Clean(List<double> l){ l.Sort(); var o=new List<double>(); foreach(var v in l) if(o.Count==0||v-o[o.Count-1]>1e-6) o.Add(v); return o.ToArray(); }
  static double StepZ(Case c,double r){ for(int i=0;i+1<c.pr.Length;i++) if(r>c.pr[i]&&r<c.pr[i+1]) return c.pz[i]; return c.pz[c.pz.Length-1]; }
}

public class Amg { // pairwise-aggregation multigrid preconditioned CG for symmetric M-matrix (off-diagonals stored positive)
  class Lev { public int n; public int[] ia,ja; public double[] a,d,x,b,t,iv; public int[] agg; public int[] mapA; }
  List<Lev> L=new List<Lev>(); double[] r,z,p,q;
  public void Setup(int n,int[] ia,int[] ja,double[] a,double[] d){ L.Clear(); var l=new Lev{n=n,ia=ia,ja=ja,a=a,d=d,x=new double[n],b=new double[n],t=new double[n]}; L.Add(l); r=new double[n];z=new double[n];p=new double[n];q=new double[n];
    while(l.n>40&&L.Count<20){ var m1=Coarsen(l); var m2=Coarsen(m1); // two pairings, compose
      var agg=new int[l.n]; for(int i=0;i<l.n;i++) agg[i]=m1.agg0[l1(i,m1)]; var c=Build(l,agg,m2.n2); if(c.n>=0.9*l.n) break; L.Add(c); l=c; } Inv(); }
  class Tmp:Lev { public int[] agg0; public int n2; public int[] first; }
  static int l1(int i,Tmp m){ return m.first[i]; }
  Tmp Coarsen(Lev l){ var ag=Pair(l,out int m); var c=Build(l,ag,m); l.agg=null; var t=new Tmp{n=c.n,ia=c.ia,ja=c.ja,a=c.a,d=c.d,first=ag}; 
    if(!(l is Tmp)){ t.agg0=Pair(t,out int m2); t.n2=m2; } else { t.n2=m; } return t; }
  int[] Pair(Lev l,out int m){ var ag=new int[l.n]; for(int i=0;i<l.n;i++)ag[i]=-1; m=0;
    for(int i=0;i<l.n;i++){ if(ag[i]>=0)continue; int best=-1;double bv=0,mx=0; for(int k=l.ia[i];k<l.ia[i+1];k++){ mx=Math.Max(mx,l.a[k]); if(ag[l.ja[k]]<0&&l.a[k]>bv){bv=l.a[k];best=l.ja[k];} }
      ag[i]=m; if(best>=0&&bv>0.25*mx) ag[best]=m; m++; } return ag; }
  Lev Build(Lev l,int[] ag,int m){ l.agg=ag; var mem=new List<int>[m]; for(int i=0;i<l.n;i++){ if(mem[ag[i]]==null)mem[ag[i]]=new List<int>(4); mem[ag[i]].Add(i);} 
    var ia=new int[m+1]; var ja=new List<int>(l.ja.Length/2); l.mapA=new int[l.ja.Length]; var mk=new int[m]; for(int i=0;i<m;i++)mk[i]=-1;
    for(int I=0;I<m;I++){ int st=ja.Count; foreach(int i in mem[I]) for(int k=l.ia[i];k<l.ia[i+1];k++){ int J=ag[l.ja[k]]; if(J==I){l.mapA[k]=-1;continue;} if(mk[J]<st){mk[J]=ja.Count;ja.Add(J);} l.mapA[k]=mk[J]; } ia[I+1]=ja.Count; }
    var c=new Lev{n=m,ia=ia,ja=ja.ToArray(),a=new double[ja.Count],d=new double[m],x=new double[m],b=new double[m],t=new double[m]}; Fill(l,c); return c; }
  void Fill(Lev l,Lev c){ Array.Clear(c.a,0,c.a.Length);Array.Clear(c.d,0,c.n); var ag=l.agg; for(int i=0;i<l.n;i++){ int I=ag[i]; double d=l.d[i]; for(int k=l.ia[i];k<l.ia[i+1];k++){ int q=l.mapA[k]; if(q<0)d-=l.a[k]; else c.a[q]+=l.a[k]; } c.d[I]+=d; } }
  public void Refill(){ for(int k=0;k+1<L.Count;k++) Fill(L[k],L[k+1]); Inv(); }
  void Cyc(int k){ var l=L[k]; int n=l.n; var x=l.x;var b=l.b;var ia=l.ia;var ja=l.ja;var a=l.a;var d=l.d;
    if(k==L.Count-1){ Array.Clear(x,0,n); for(int s=0;s<6;s++) Sgs(l); return; }
    Array.Clear(x,0,n); Fwd(l); var c=L[k+1]; var ag=l.agg;
    int rep=(k>0&&k<4)?2:1;
    for(int s=0;s<(k==0?1:rep);s++){ Array.Clear(c.b,0,c.n); for(int i=0;i<n;i++){ double t=b[i]-d[i]*x[i]; for(int m=ia[i];m<ia[i+1];m++) t+=a[m]*x[ja[m]]; c.b[ag[i]]+=t; } Cyc(k+1); var cx=c.x; for(int i=0;i<n;i++) x[i]+=cx[ag[i]]; if(k>0&&s<rep-1) Sgs(l); }
    Bwd(l); }
  static void Fwd(Lev l){ int n=l.n; var ia=l.ia;var ja=l.ja;var a=l.a;var x=l.x;var b=l.b;var iv=l.iv; int m=0; for(int i=0;i<n;i++){ double t=b[i]; int e=ia[i+1]; for(;m<e;m++) t+=a[m]*x[ja[m]]; x[i]=t*iv[i]; } }
  static void Bwd(Lev l){ int n=l.n; var ia=l.ia;var ja=l.ja;var a=l.a;var x=l.x;var b=l.b;var iv=l.iv; int m=ia[n]-1; for(int i=n-1;i>=0;i--){ double t=b[i]; int e=ia[i]; for(;m>=e;m--) t+=a[m]*x[ja[m]]; x[i]=t*iv[i]; } }
  void Inv(){ foreach(var l in L){ if(l.iv==null) l.iv=new double[l.n]; for(int i=0;i<l.n;i++) l.iv[i]=1/l.d[i]; } }
  static void Sgs(Lev l){ Fwd(l); Bwd(l); }
  public int Solve(double[] rhs,double[] x,double tol,int maxit){ var l=L[0]; int n=l.n; double r0=0,rz=0; Array.Clear(x,0,n); for(int i=0;i<n;i++){r[i]=rhs[i];r0+=r[i]*r[i];} r0=Math.Sqrt(r0); if(r0<1e-300)return 0; var zo=new double[n];
    for(int it=1;it<=maxit;it++){ Array.Copy(r,l.b,n); Cyc(0); double nz=0,nzo=0; for(int i=0;i<n;i++){ nz+=r[i]*l.x[i]; nzo+=zo[i]*l.x[i]; } 
      double be=it==1?0:(nz-nzo)/rz; rz=nz; for(int i=0;i<n;i++) p[i]=l.x[i]+be*p[i]; double pq=0; for(int i=0;i<n;i++){ double t=l.d[i]*p[i]; for(int m=l.ia[i];m<l.ia[i+1];m++) t-=l.a[m]*p[l.ja[m]]; q[i]=t; pq+=t*p[i]; }
      double al=rz/pq, rn=0; for(int i=0;i<n;i++){ zo[i]=r[i]; x[i]+=al*p[i]; r[i]-=al*q[i]; rn+=r[i]*r[i]; } 
      if(Math.Sqrt(rn)<tol*r0) return it; }
    return maxit; }
}

public class Solver {
  Mesh m; Case c; int nc,nf; int[] own,nei,ia,ja,pn,np,tr; double[] a,V;
  public double[] u,v,p,k,om,nut,mf; double[] ub,vb,pb; double nu;
  double[] w1,w2,w3,w4,w5,w6,w7,w8,dd;
  public Solver(Case cs){ c=cs; m=new Mesh(c); nc=m.nc;nf=m.nf;own=m.own;nei=m.nei;V=m.V; nu=64/c.Re;
    ia=new int[nc+1]; for(int f=0;f<nf;f++) if(nei[f]>=0){ia[own[f]+1]++;ia[nei[f]+1]++;} for(int i=0;i<nc;i++)ia[i+1]+=ia[i]; ja=new int[ia[nc]]; var fp=new int[nc]; var ff=new int[ia[nc]];
    for(int f=0;f<nf;f++) if(nei[f]>=0){int P=own[f],N=nei[f];ja[ia[P]+fp[P]]=N;ff[ia[P]+fp[P]++]=f;ja[ia[N]+fp[N]]=P;ff[ia[N]+fp[N]++]=f;}
    for(int i=0;i<nc;i++) Array.Sort(ja,ff,ia[i],ia[i+1]-ia[i]);
    pn=new int[nf];np=new int[nf];tr=new int[ia[nc]]; for(int i=0;i<nc;i++)for(int q=ia[i];q<ia[i+1];q++){ int f=ff[q]; if(own[f]==i)pn[f]=q; else np[f]=q; } for(int f=0;f<nf;f++) if(nei[f]>=0){tr[pn[f]]=np[f];tr[np[f]]=pn[f];}
    a=new double[ia[nc]]; w1=new double[nc];w2=new double[nc];w3=new double[nc];w4=new double[nc];w5=new double[nc];w6=new double[nc];w7=new double[nc];w8=new double[nc];dd=new double[nc]; }
  void Grad(double[] f,double[] fb,double[] gz,double[] gr){ Array.Clear(gz,0,nc);Array.Clear(gr,0,nc); var Sz=m.Sz;var Sr=m.Sr;var w=m.w;
    for(int q=0;q<nf;q++){ int P=own[q],N=nei[q]; if(N>=0){ double x=w[q]*f[P]+(1-w[q])*f[N]; double sz=x*Sz[q],sr=x*Sr[q]; gz[P]+=sz;gr[P]+=sr;gz[N]-=sz;gr[N]-=sr; } else { gz[P]+=fb[q]*Sz[q];gr[P]+=fb[q]*Sr[q]; } }
    var A2=m.A2; for(int i=0;i<nc;i++){ gz[i]/=V[i]; gr[i]=(gr[i]-f[i]*A2[i])/V[i]; } }
  double Limited(int q,double fl,double[] f,double[] gz,double[] gr){ // 2nd-order minus 1st-order face value
    int C=fl>=0?own[q]:nei[q],D=fl>=0?nei[q]:own[q]; double s=fl>=0?1:-1; double df=f[D]-f[C]; if(Math.Abs(df)<1e-14) return 0;
    double r=2*s*(gz[C]*m.dz[q]+gr[C]*m.dr[q])/df-1; if(r<=0) return 0; double psi=2*r/(1+r); double wc=fl>=0?1-m.w[q]:m.w[q]; return psi*wc*df; }
  // a holds positive neighbour coefficients: d*x - sum a*x_nb = b.   DILU-BiCGStab
  void Lin(double[] d,double[] b,double[] x,double tol,int maxit){ int n=nc; var r=w1;var r0=w2;var pp=w3;var vv=w4;var s=w5;var t=w6;var y=w7;var z=w8;
    for(int i=0;i<n;i++){ double q=d[i]; for(int e=ia[i];e<ia[i+1]&&ja[e]<i;e++) q-=a[e]*a[tr[e]]*dd[ja[e]]; dd[i]=1/q; }
    double bn=0; Mul(d,x,r); for(int i=0;i<n;i++){ r[i]=b[i]-r[i]; r0[i]=r[i]; bn+=r[i]*r[i]; pp[i]=0;vv[i]=0; } if(bn<1e-40)return; double rho=1,al=1,om1=1;
    for(int it=0;it<maxit;it++){ double rh=0; for(int i=0;i<n;i++) rh+=r0[i]*r[i]; if(Math.Abs(rh)<1e-60)return; double be=rh/rho*al/om1; rho=rh; for(int i=0;i<n;i++) pp[i]=r[i]+be*(pp[i]-om1*vv[i]);
      Pre(pp,y); Mul(d,y,vv); double q=0; for(int i=0;i<n;i++) q+=r0[i]*vv[i]; al=rho/q; double sn=0; for(int i=0;i<n;i++){ s[i]=r[i]-al*vv[i]; sn+=s[i]*s[i]; } 
      if(sn<tol*tol*bn){ for(int i=0;i<n;i++) x[i]+=al*y[i]; return; }
      Pre(s,z); Mul(d,z,t); double ts=0,tt=0; for(int i=0;i<n;i++){ ts+=t[i]*s[i]; tt+=t[i]*t[i]; } om1=ts/tt; double rn=0; for(int i=0;i<n;i++){ x[i]+=al*y[i]+om1*z[i]; r[i]=s[i]-om1*t[i]; rn+=r[i]*r[i]; } if(rn<tol*tol*bn) return; } }
  void Mul(double[] d,double[] x,double[] y){ for(int i=0;i<nc;i++){ double t=d[i]*x[i]; for(int e=ia[i];e<ia[i+1];e++) t-=a[e]*x[ja[e]]; y[i]=t; } }
  void Pre(double[] r,double[] y){ for(int i=0;i<nc;i++){ double t=r[i]; for(int e=ia[i];e<ia[i+1]&&ja[e]<i;e++) t+=a[e]*y[ja[e]]; y[i]=t*dd[i]; } for(int i=nc-1;i>=0;i--){ double t=0; for(int e=ia[i+1]-1;e>=ia[i]&&ja[e]>i;e--) t+=a[e]*y[ja[e]]; y[i]+=t*dd[i]; } }

  public Result Run(Action<string> log){ var sw=System.Diagnostics.Stopwatch.StartNew(); int n=nc; var Sz=m.Sz;var Sr=m.Sr;var w=m.w;var g=m.g;var dz=m.dz;var dr=m.dr;var ty=m.type;
    u=new double[n];v=new double[n];p=new double[n];k=new double[n];om=new double[n];nut=new double[n];mf=new double[nf];ub=new double[nf];vb=new double[nf];pb=new double[nf];
    var kb=new double[nf];var ob=new double[nf]; double kin=1.5*c.Tu*c.Tu, oin=kin/(c.nutr*nu);
    var uz=new double[n];var ur=new double[n];var vz=new double[n];var vr=new double[n];var pz=new double[n];var pr=new double[n];var qz=new double[n];var qr=new double[n];var oz=new double[n];var orr=new double[n];
    var d=new double[n];var dv=new double[n];var bu=new double[n];var bv=new double[n];var rD=new double[n];var rC=new double[n];var pc=new double[n];var F1=new double[n];var S=new double[n];var Pk=new double[n];var pcb=new double[nf];var psrc=new double[n];
    bool lam=c.laminar; var fix=new double[n]; for(int f=0;f<nf;f++) if(ty[f]==1){ double y=(dz[f]*Sz[f]+dr[f]*Sr[f])/Math.Sqrt(Sz[f]*Sz[f]+Sr[f]*Sr[f]); fix[own[f]]=Math.Max(fix[own[f]],6*nu/(0.075*y*y)); }
    for(int i=0;i<n;i++){ double q=Math.Min(1,m.dist[i]/2.0); u[i]=q; k[i]=kin*q; om[i]=fix[i]>0?fix[i]:Math.Max(oin,6*nu/(0.075*m.dist[i]*m.dist[i])); nut[i]=lam?0:k[i]/om[i]; }
    for(int f=0;f<nf;f++){ int P=own[f],N=nei[f]; if(N>=0) mf[f]=(w[f]*u[P]+(1-w[f])*u[N])*Sz[f]; else if(ty[f]==2){ub[f]=1;mf[f]=Sz[f];kb[f]=kin;ob[f]=oin;} else if(ty[f]==3) mf[f]=u[P]*Sz[f]; }
    var amg=new Amg(); var ap=new double[ia[n]]; var dp=new double[n]; var hist=new List<double[]>(); double au=c.au,ak=c.ak,apr=c.apr; bool td=c.dt>0; double[] ub1=null,vb1=null; double sfd=0,chi=c.chi/64; double[][] o1=new double[4][],o2=new double[4][]; double c0=0,c1=0,c2=0; int step=0; var th=new List<double[]>(); var R=new Result{nc=n}; double relp=1; int win=800;
    double bstar=0.09,a1=0.31;
    int warm=300; for(int it=1;it<=(td?warm+c.nStep*c.nOut:c.maxIt);it++){ double ho=Math.Min(1,Math.Max(0,(it-100)/200.0));
      bool tm=td&&it>warm; if(tm&&(it-warm-1)%c.nOut==0){ step++; var cur=new[]{u,v,k,om}; for(int q=0;q<4;q++){ if(step==1){o1[q]=(double[])cur[q].Clone();o2[q]=(double[])cur[q].Clone();} else { var tt=o2[q]; o2[q]=o1[q]; o1[q]=tt; Array.Copy(cur[q],o1[q],n);} } if(c.chi>0){ if(step==1){ub1=(double[])u.Clone();vb1=(double[])v.Clone();} double fw=c.dt/(64*c.del); fw/=1+fw; sfd=0; for(int i=0;i<n;i++){ sfd+=V[i]*(Math.Abs(u[i]-ub1[i])+Math.Abs(v[i]-vb1[i])); ub1[i]+=fw*(u[i]-ub1[i]); vb1[i]+=fw*(v[i]-vb1[i]); } sfd/=32*32*111/2.0; }
        if(step<3){c0=1/c.dt;c1=1/c.dt;c2=0;} else {c0=1.5/c.dt;c1=2/c.dt;c2=-0.5/c.dt;} }
      for(int f=0;f<nf;f++) if(nei[f]<0){ int P=own[f]; switch(ty[f]){ case 1: pb[f]=p[P]; break; case 2: pb[f]=p[P]; break; case 3: ub[f]=u[P];vb[f]=v[P];pb[f]=0; break; case 5: ub[f]=u[P];vb[f]=0;pb[f]=p[P]; break; } }
      Grad(u,ub,uz,ur);Grad(v,vb,vz,vr);Grad(p,pb,pz,pr);
      Array.Clear(d,0,n);Array.Clear(bu,0,n);Array.Clear(bv,0,n);
      for(int f=0;f<nf;f++){ int P=own[f],N=nei[f]; double F=mf[f];
        if(N>=0){ double wf=w[f],w2=1-wf,mu=nu+wf*nut[P]+w2*nut[N]; double D=mu*g[f]; double aN=D+Math.Max(-F,0),aP=D+Math.Max(F,0); a[pn[f]]=aN;a[np[f]]=aP; d[P]+=aN;d[N]+=aP;
          double tz=Sz[f]-g[f]*dz[f],t2=Sr[f]-g[f]*dr[f]; double guz=wf*uz[P]+w2*uz[N],gur=wf*ur[P]+w2*ur[N],gvz=wf*vz[P]+w2*vz[N],gvr=wf*vr[P]+w2*vr[N];
          double su=mu*(guz*tz+gur*t2+guz*Sz[f]+gvz*Sr[f])-ho*F*Limited(f,F,u,uz,ur); double sv=mu*(gvz*tz+gvr*t2+gur*Sz[f]+gvr*Sr[f])-ho*F*Limited(f,F,v,vz,vr); bu[P]+=su;bu[N]-=su;bv[P]+=sv;bv[N]-=sv; }
        else if(ty[f]==1) d[P]+=nu*g[f];
        else if(ty[f]==2){ double q=nu*g[f]+Math.Max(-F,0); d[P]+=q; bu[P]+=q; }
        else if(ty[f]==5){ /* slip: no shear; normal viscous part */ double q=nu*g[f]; bv[P]-=q*v[P]; } }
      for(int i=0;i<n;i++){ double sum=0; for(int e=ia[i];e<ia[i+1];e++) sum+=a[e]; double ex=2*(nu+nut[i])*m.A2[i]/m.rc[i]; rD[i]=V[i]/(d[i]+(tm?c0*V[i]:0)); if(tm&&chi>0){ d[i]+=chi*V[i]; bu[i]+=chi*ub1[i]*V[i]; bv[i]+=chi*vb1[i]*V[i]; } if(tm){ d[i]+=c0*V[i]; bu[i]+=(c1*o1[0][i]+c2*o2[0][i])*V[i]; bv[i]+=(c1*o1[1][i]+c2*o2[1][i])*V[i]; } double dr1=d[i]/au; rC[i]=V[i]/(dr1-sum); bu[i]+=-pz[i]*V[i]+(dr1-d[i])*u[i]; bv[i]+=-pr[i]*V[i]+(dr1-d[i])*v[i]; d[i]=dr1; dv[i]=dr1+ex; }
      Lin(d,bu,u,0.05,6);Lin(dv,bv,v,0.05,6);
      // mass fluxes and pressure correction
      Array.Clear(dp,0,n);Array.Clear(psrc,0,n); double sumF=0;
      for(int f=0;f<nf;f++){ int P=own[f],N=nei[f]; if(N>=0){ double wf=w[f],w2=1-wf; double Df=(wf*rD[P]+w2*rD[N])*g[f],Dc=(wf*rC[P]+w2*rC[N])*g[f];
          double gp=(wf*pz[P]+w2*pz[N])*dz[f]+(wf*pr[P]+w2*pr[N])*dr[f]; double F=(wf*u[P]+w2*u[N])*Sz[f]+(wf*v[P]+w2*v[N])*Sr[f]-Df*(p[N]-p[P]-gp); mf[f]=F; ap[pn[f]]=Dc;ap[np[f]]=Dc;dp[P]+=Dc;dp[N]+=Dc;psrc[P]-=F;psrc[N]+=F; }
        else if(ty[f]==2) psrc[P]-=mf[f];
        else if(ty[f]==3){ double F=u[P]*Sz[f]+v[P]*Sr[f]-rD[P]*g[f]*(0-p[P]-pz[P]*dz[f]-pr[P]*dr[f]); if(F<0)F=0; mf[f]=F; dp[P]+=rC[P]*g[f]; psrc[P]-=F; } }
      double res=0; for(int i=0;i<n;i++) res+=Math.Abs(psrc[i]); res/=245000; R.res=res;
      if(it==1||it==20||it%200==0) amg.Setup(n,ia,ja,ap,dp); else amg.Refill();
      int pit=amg.Solve(psrc,pc,0.07,30);
      for(int f=0;f<nf;f++){ int P=own[f],N=nei[f]; if(N>=0) mf[f]-=ap[pn[f]]*(pc[N]-pc[P]); else if(ty[f]==3){ mf[f]+=rC[P]*g[f]*pc[P]; pcb[f]=0; } else pcb[f]=pc[P]; }
      Grad(pc,pcb,qz,qr); for(int i=0;i<n;i++){ u[i]-=rC[i]*qz[i]; v[i]-=rC[i]*qr[i]; p[i]+=apr*pc[i]; }
      if(!lam){ for(int f=0;f<nf;f++) if(nei[f]<0){ int P=own[f]; if(ty[f]==3||ty[f]==5){ub[f]=u[P];vb[f]=ty[f]==5?0:v[P];kb[f]=k[P];ob[f]=om[P];} else if(ty[f]==1){kb[f]=0;ob[f]=om[P];} }
        Grad(u,ub,uz,ur);Grad(v,vb,vz,vr);Grad(k,kb,qz,qr);Grad(om,ob,oz,orr);
        for(int i=0;i<n;i++){ double ht=v[i]/m.rc[i]; double sh=ur[i]+vz[i]; double S2=2*(uz[i]*uz[i]+vr[i]*vr[i]+ht*ht)+sh*sh; double Om=Math.Abs(ur[i]-vz[i]); double s=Math.Sqrt(S2); S[i]=s; double y=m.dist[i];
          double t1=Math.Sqrt(k[i])/(bstar*om[i]*y),t2=500*nu/(y*y*om[i]); double cd=2*0.856/om[i]*(qz[i]*oz[i]+qr[i]*orr[i]); double cdp=Math.Max(cd,1e-10); double ar=Math.Min(Math.Max(t1,t2),4*0.856*k[i]/(cdp*y*y)); F1[i]=Math.Tanh(ar*ar*ar*ar); double ar2=Math.Max(2*t1,t2); double F2=Math.Tanh(ar2*ar2);
          nut[i]=a1*k[i]/Math.Max(a1*om[i],s*F2); double pp=c.model=="SSTKL"?s*Om:S2; Pk[i]=Math.Min(nut[i]*pp,10*bstar*k[i]*om[i]); w8[i]=cd; }
        var cdA=(double[])w8.Clone();
        for(int eq=0;eq<2;eq++){ var x=eq==0?k:om; var gz=eq==0?qz:oz; var gr=eq==0?qr:orr; Array.Clear(d,0,n);Array.Clear(bu,0,n); double s1=eq==0?0.85:0.5,s2=eq==0?1.0:0.856, xin=eq==0?kin:oin;
          for(int f=0;f<nf;f++){ int P=own[f],N=nei[f]; double F=mf[f]; if(N>=0){ double wf=w[f],w2=1-wf; double mu=nu+wf*nut[P]*(s2+(s1-s2)*F1[P])+w2*nut[N]*(s2+(s1-s2)*F1[N]); double D=mu*g[f]; double aN=D+Math.Max(-F,0),aP=D+Math.Max(F,0); a[pn[f]]=aN;a[np[f]]=aP;d[P]+=aN;d[N]+=aP; double tz=Sz[f]-g[f]*dz[f],t2=Sr[f]-g[f]*dr[f];
              double su=mu*((wf*gz[P]+w2*gz[N])*tz+(wf*gr[P]+w2*gr[N])*t2)-ho*F*Limited(f,F,x,gz,gr); bu[P]+=su;bu[N]-=su; }
            else if(ty[f]==1&&eq==0) d[P]+=nu*g[f]; else if(ty[f]==2){ double q=nu*g[f]+Math.Max(-F,0); d[P]+=q; bu[P]+=q*xin; } }
          for(int i=0;i<n;i++){ double be=0.0828+(0.075-0.0828)*F1[i]; if(eq==0){ d[i]+=bstar*om[i]*V[i]; bu[i]+=(Pk[i]+bstar*kin*oin)*V[i]; }
            else { double gam=0.44+(5.0/9-0.44)*F1[i]; double src=gam*Pk[i]/Math.Max(nut[i],1e-20)+be*oin*oin; double cdt=(1-F1[i])*cdA[i]; if(cdt>0)src+=cdt; else d[i]-=cdt/om[i]*V[i]; d[i]+=be*om[i]*V[i]; bu[i]+=src*V[i]; }
            if(tm){ d[i]+=c0*V[i]; bu[i]+=(c1*o1[2+eq][i]+c2*o2[2+eq][i])*V[i]; } double q=d[i]/ak; bu[i]+=(q-d[i])*x[i]; d[i]=q; if(eq==1&&fix[i]>0){ for(int e=ia[i];e<ia[i+1];e++) a[e]=0; d[i]=1; bu[i]=fix[i]; } }
          Lin(d,bu,x,0.05,6); double fl=eq==0?1e-12:1e-8; for(int i=0;i<n;i++) if(!(x[i]>fl)) x[i]=fl; } }
      var C=Forces(); hist.Add(C); if(double.IsNaN(C[3])){ log(c.id+" DIVERGED it "+it); R.cTot=double.NaN; R.it=it; return R; }
      if(it%500==0||it==50) log($"{c.id} U{c.U} f{c.f:F3} {c.model} it {it} nc {n} base {C[0]:F4} top {C[1]:F4} fric {C[2]:F4} tot {C[3]:F4} res {res:E1} sfd {sfd:E1} pit {pit} reat {C[4]:F1} t {sw.Elapsed.TotalSeconds:F0}s");
      R.it=it; if(tm&&(it-warm)%c.nOut==0){ th.Add(C); if(th.Count>c.tStart/c.dt) WallAcc(); } if(!td&&it>=1500&&it%50==0){ double lo=1e9,hi=-1e9; for(int q=hist.Count-win;q<hist.Count;q++){ lo=Math.Min(lo,hist[q][3]); hi=Math.Max(hi,hist[q][3]); } if(hi-lo<3e-4){R.conv=true;break;} } }
    if(td){ int s0=(int)(c.tStart/c.dt),N=th.Count-s0,nb=8; var me=new double[6]; for(int e=0;e<6;e++){ for(int q=0;q<N;q++) me[e]+=th[s0+q][e]/N; }
      for(int e=0;e<4;e++){ double sd=0; for(int b=0;b<nb;b++){ int q0=b*N/nb,q1=(b+1)*N/nb; double x=0; for(int q=q0;q<q1;q++) x+=th[s0+q][e]/(q1-q0); sd+=(x-me[e])*(x-me[e]); } R.err[e]=2*Math.Sqrt(sd/(nb-1)/nb); }
      double vt=0; for(int q=0;q<N;q++) vt+=(th[s0+q][3]-me[3])*(th[s0+q][3]-me[3])/N; R.sd=Math.Sqrt(vt); R.cBase=me[0];R.cTop=me[1];R.cFric=me[2];R.cTot=me[3];R.cp0=me[5]; R.range=R.err[3]; WallEnd(R); R.conv=true; R.secs=sw.Elapsed.TotalSeconds; return R; }
    int nw=Math.Min(R.conv?200:1500,hist.Count); double l0=1e9,h0=-1e9; for(int q=hist.Count-nw;q<hist.Count;q++){ var h=hist[q]; R.cBase+=h[0]/nw;R.cTop+=h[1]/nw;R.cFric+=h[2]/nw;R.cTot+=h[3]/nw;R.reat+=h[4]/nw;R.cp0+=h[5]/nw; l0=Math.Min(l0,h[3]);h0=Math.Max(h0,h[3]); } R.range=h0-l0; R.secs=sw.Elapsed.TotalSeconds; WallAcc(); WallEnd(R); R.err[0]=R.err[1]=R.err[3]=R.range; return R; }
  double[] wt,wp; int wn=0,wa=0; int ref9=-1;
  void WallAcc(){ if(wt==null){ wt=new double[nf];wp=new double[nf]; double bd=1e9; for(int f=0;f<nf;f++) if(m.tag[f]==2&&Math.Abs(m.zc[own[f]]-0.93*c.L)<bd){bd=Math.Abs(m.zc[own[f]]-0.93*c.L);ref9=f;} }
    double pi=0,ar=0; for(int f=0;f<nf;f++) if(m.type[f]==2){ pi+=p[own[f]]*-m.Sz[f]; ar-=m.Sz[f]; } pi/=ar; wn++; if(u[own[ref9]]>0) wa++;
    for(int f=0;f<nf;f++) if(m.type[f]==1){ int P=own[f]; wp[f]+=2*(p[P]-pi); wt[f]+=u[P]; } }
  void WallEnd(Result R){ double last=0,re=-1,rm=1e9; var sb=new System.Text.StringBuilder("face,r_mm,z_mm,Cp_mean,mean_u_first_cell\n"); string[] nm={"","base","side","top"};
    for(int f=0;f<nf;f++) if(m.type[f]==1){ int P=own[f]; wp[f]/=wn; wt[f]/=wn; sb.Append(string.Format(CultureInfo.InvariantCulture,"{0},{1:F3},{2:F3},{3:F4},{4:F5}\n",nm[m.tag[f]],m.rc[P],m.zc[P],wp[f],wt[f])); if(m.tag[f]==3&&m.rc[P]<rm){rm=m.rc[P];R.cpRear=wp[f];} if(m.tag[f]==2){ if(last<0&&wt[f]>0) re=m.zc[P]; if(wt[f]<0) re=-1; last=wt[f]; } }
    R.reat=re; R.fAtt=(double)wa/wn; R.wall=sb.ToString(); }
  double[] Forces(){ double pi=0,ar=0; for(int f=0;f<nf;f++) if(m.type[f]==2){ pi+=p[own[f]]*-m.Sz[f]; ar-=m.Sz[f]; } pi/=ar; double b=0,t=0,fr=0,re=double.NaN,cp0=0,rmin=1e9; double lastz=-99,lasts=0;
    for(int f=0;f<nf;f++) if(m.type[f]==1){ int P=own[f]; double S2=m.Sz[f]*m.Sz[f]+m.Sr[f]*m.Sr[f]; double un=(u[P]*m.Sz[f]+v[P]*m.Sr[f])/S2; double tz=nu*m.g[f]*(u[P]-un*m.Sz[f]); fr+=tz; double q=(p[P]-pi)*m.Sz[f]; if(m.tag[f]==3) t+=q; else b+=q;
      if(m.tag[f]==1&&m.rc[P]<rmin&&m.Sz[f]!=0){rmin=m.rc[P];cp0=2*(p[P]-pi);} if(m.tag[f]==2){ if(lasts<0&&tz>0) re=m.zc[P]; lasts=tz; } }
    double s=4.0/(32*32); return new[]{b*s,t*s,fr*s,(b+t+fr)*s,double.IsNaN(re)?-1:re,cp0}; }
}
public static class Batch {
  static readonly object lk=new object();
  static void Put(string f,string s){ for(int q=0;;q++) try{ File.AppendAllText(f,s); return; } catch(IOException){ if(q>200) throw; Thread.Sleep(100); } } // OneDrive may lock briefly
  public static void Run(Case[] cs,int threads,string csv,string logf){ int next=-1; var th=new List<Thread>(); CultureInfo.DefaultThreadCurrentCulture=CultureInfo.InvariantCulture;
    Action<string> log=s=>{ lock(lk){ Put(logf,s+"\n"); } };
    if(!File.Exists(csv)) File.WriteAllText(csv,"group,id,U_m_s,Re_D,L_mm,grid_factor,dt_D,model,cells,Cd_base_face,Cd_top_face,Cd_friction,Cd_total,stat2se_base,stat2se_top,stat2se_total,Cd_rms_fluct,Cp_base_centre,Cp_rear_centre,mean_reattach_z_mm(-1=none),frac_time_forward_flow_at_0.93L,avg_time_D_over_U,seconds\n");
    for(int q=0;q<threads;q++){ var t=new Thread(()=>{ int i; while((i=Interlocked.Increment(ref next))<cs.Length){ var c=cs[i]; try{ var r=new Solver(c).Run(log); lock(lk){ Put(csv,string.Format(CultureInfo.InvariantCulture,"{0},{1},{2},{3:F0},{4},{5:F3},{6:F3},{7},{8},{9:F5},{10:F5},{11:F5},{12:F5},{13:F5},{14:F5},{15:F5},{16:F4},{17:F4},{18:F4},{19:F2},{20:F3},{21:F0},{22:F0}\n",c.note,c.id,c.U,c.Re,c.L,c.f,c.dt/64,c.laminar?"laminar":c.model,r.nc,r.cBase,r.cTop,r.cFric,r.cTot,r.err[0],r.err[1],r.err[3],r.sd,r.cp0,r.cpRear,r.reat,r.fAtt,(c.nStep*c.dt-c.tStart)/64,r.secs)); if(r.wall!=""){ var wd=Path.Combine(Path.GetDirectoryName(csv),"wall"); Directory.CreateDirectory(wd); File.WriteAllText(Path.Combine(wd,c.id+"_U"+c.U.ToString(CultureInfo.InvariantCulture)+"_f"+c.f.ToString("F2",CultureInfo.InvariantCulture)+"_"+c.model+"_dt"+c.dt.ToString("F1",CultureInfo.InvariantCulture)+".csv"),r.wall); } }} catch(Exception e){ log(c.id+" ERROR "+e); } } },64*1024*1024); t.Start(); th.Add(t); }
    foreach(var t in th) t.Join(); }
}}
