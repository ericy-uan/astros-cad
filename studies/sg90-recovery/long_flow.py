"""3-D unsteady D3Q19 lattice Boltzmann study, OpenCL. x,y,z body axes, upward flow.
Python 3, numpy and pyopencl. Study of idealised rigid exterior masks, not CAD.
"""
import numpy as np, pyopencl as cl, time, sys, csv, math
from pathlib import Path
root=Path(__file__).resolve().parent
C=np.array([(0,0,0)]+[(i,j,k) for i in (-1,0,1) for j in (-1,0,1) for k in (-1,0,1) if 0<i*i+j*j+k*k<=2])
W=np.array([1/3]+[1/18 if c@c==1 else 1/36 for c in C[1:]])
def source(nx,ny,nz):
    # Distributions hold f minus the zero-speed rest state. Half-link bounceback.
    pre=f'#define NX {nx}\n#define NY {ny}\n#define NZ {nz}\n#define N {nx*ny*nz}\n'
    for name,seq in zip(['cx','cy','cz','opp'],[*C.T,[list(map(tuple,C)).index(tuple(-c)) for c in C]]):
        pre+='__constant int '+name+'[19]={'+','.join(map(str,seq))+'};\n'
    pre+='__constant float w[19]={'+','.join(f'{float(q):.10f}f' for q in W)+'};\n'
    return pre+"""
__kernel void step(__global const float *a,__global float *b,__global const uchar *solid,
 __global float4 *field,float ux,float uz,float tau,int sample,int init){
 int id=get_global_id(0),x=id%NX,y=id/NX%NY,z=id/(NX*NY);
 if(solid[id]){if(sample)field[id]=(float4)(0);return;}
 int edge=min(min(x,NX-1-x),min(y,NY-1-y));
 float g[19],rho=1,X=0,Y=0,Z=0,fx=0,fy=0,fz=0;
 #pragma unroll
 for(int i=0;i<19;i++){
   int j=id-cx[i]-cy[i]*NX-cz[i]*NX*NY;
   float v=0;
   if(!init && edge>0 && z>0 && z<NZ-1){
      if(solid[j]){
        v=a[id+opp[i]*N];
        fx-=2*v*cx[i];fy-=2*v*cy[i];fz-=2*v*cz[i];
      } else v=a[j+i*N];
   }
   g[i]=v;rho+=v;X+=v*cx[i];Y+=v*cy[i];Z+=v*cz[i];
 }
 if(init||edge==0||z==0||z==NZ-1){X=ux;Y=0;Z=uz;rho=1;}
 else{X/=rho;Y/=rho;Z/=rho;}
 if(sample)field[id]=(float4)(fx,fy,fz,Z);
 float xx=0,yy=0,zz=0,xy=0,xz=0,yz=0;
 float u2=1.5f*(X*X+Y*Y+Z*Z);
 #pragma unroll
 for(int i=0;i<19;i++){
   float p=3*(X*cx[i]+Y*cy[i]+Z*cz[i]);
   float eq=w[i]*((rho-1)+rho*(p+0.5f*p*p-u2));
   float h=g[i]-eq;
   g[i]=eq;
   xx+=h*cx[i]*cx[i];yy+=h*cy[i]*cy[i];zz+=h*cz[i]*cz[i];
   xy+=h*cx[i]*cy[i];xz+=h*cx[i]*cz[i];yz+=h*cy[i]*cz[i];
 }
 // Regularized BGK, local Smagorinsky eddy viscosity, Cs=0.17.
 float norm=sqrtf_PLACEHOLDER(xx*xx+yy*yy+zz*zz+2*(xy*xy+xz*xz+yz*yz));
 float te=0.5f*(tau+sqrt(tau*tau+18*1.41421356f*.17f*.17f*norm/rho));
 float relax=init?0:1-1/te;
 float sponge=clamp(fmax(1-edge/8.f,fmax(1-z/8.f,1-(NZ-1-z)/18.f)),0.f,1.f);
 sponge*=sponge;
 #pragma unroll
 for(int i=0;i<19;i++){
   float H=xx*(cx[i]*cx[i]-1.f/3)+yy*(cy[i]*cy[i]-1.f/3)+zz*(cz[i]*cz[i]-1.f/3)
       +2*(xy*cx[i]*cy[i]+xz*cx[i]*cz[i]+yz*cy[i]*cz[i]);
   float val=g[i]+relax*4.5f*w[i]*H;
   float p=3*(ux*cx[i]+uz*cz[i]);
   float far=w[i]*(p+.5f*p*p-1.5f*(ux*ux+uz*uz));
   b[id+i*N]=val+sponge*(far-val);
 }
}
""".replace('sqrtf_PLACEHOLDER','sqrt')
def mask(name,x,y,z,dx):
    r=np.hypot(x,y)
    if name=='sphere':return r*r+(z-55)**2<=32**2
    solid=(r<=32)&(z>=0)&(z<=111)
    if name not in ['v4','clean']:
        # radius at lip, rise, number of flexible radial gussets
        R,H,n=map(int,name.split('_'))
        # Signed distance to the fabric. Occupy at least one cell at all angles.
        d=((z-53)*(R-32)-(r-32)*H)/np.hypot(R-32,H)
        solid|=((r>=31)&(r<=R)&(np.abs(d)<=.72*dx))
        for i in range(n):
            phi=i*2*np.pi/n
            l=x*np.cos(phi)+y*np.sin(phi)
            s=y*np.cos(phi)-x*np.sin(phi)
            solid|=(abs(s)<=.55*dx)&(l>=31)&(l<R)&(d>=0)&(z<=53+H+(R-l)*.22)
    for i in range(3):
        a=2*np.pi*i/3
        X=x*np.cos(a)+y*np.sin(a)
        Y=y*np.cos(a)-x*np.sin(a)
        # Inverse rotation of each landing arm from its 135 degree stop.
        L=28-(X-28+z-10.5)/np.sqrt(2)
        T=10.5+(X-28-z+10.5)/np.sqrt(2)
        solid|=(abs(Y)<=3)&(abs(L-28)<=2.5)&(T>=10.5)&(T<=46)
        if name=='v4':
            solid|=(abs(Y)<=.55*dx)&(L>=17.5)&(L<=32.5)&(T>=22)&(T<=39)
            solid|=(np.abs(np.hypot(L,Y)-32.5)<=.72*dx)&(L>=19)&(T>=22)&(T<=39)
    return solid
def run(name,angle,dx=4.,passes=10.,width=512):
    n=round(width/dx/8)*8
    nz=round(640/dx/8)*8
    v=.06
    x=(np.arange(n,dtype='f')-(n-1)/2)[None,None,:]*dx
    y=x.transpose(0,2,1)
    z=((np.arange(nz,dtype='f')+.5)*dx-192)[:,None,None]
    solid=np.ascontiguousarray(mask(name,x,y,z,dx),dtype=np.uint8)
    assert solid.shape==(nz,n,n)
    ident=f'{name}_a{angle:g}_h{dx:g}_b{width}_t{passes:g}'
    print(ident,solid.shape,'time',time.strftime('%H:%M:%S'),flush=True)
    if (root/(ident+'.csv')).exists():return
    dev=next(d for p in cl.get_platforms() for d in p.get_devices() if 'NVIDIA' in d.name)
    ctx=cl.Context([dev]); q=cl.CommandQueue(ctx)
    m=cl.mem_flags
    step=cl.Program(ctx,source(n,n,nz)).build().step
    A,B=[cl.Buffer(ctx,m.READ_WRITE,size=solid.size*19*4) for _ in range(2)]
    S=cl.Buffer(ctx,m.READ_ONLY|m.COPY_HOST_PTR,hostbuf=solid)
    field=np.empty(solid.shape+(4,),dtype='f')
    F=cl.Buffer(ctx,m.WRITE_ONLY,field.nbytes)
    phi=math.radians(angle)
    ux,uz=-v*math.sin(phi),v*math.cos(phi)
    # Ambient air, kinematic viscosity 1.50e-5 m²/s. Maps 12.5 m/s to .06.
    tau=.5+3*1.5e-5*v/(.001*dx*12.5)
    factor=1.225*(12.5/v)**2*(dx*.001)**2
    iters=math.ceil(passes*64/dx/v)
    snap=max(5,round(10/dx/v))
    rows=[];slices=[];t0=time.monotonic()
    for i in range(iters+1):
        sample=i>0 and (i%snap==0 or i==iters)
        step(q,(solid.size,),(128,),A,B,S,F,*map(np.float32,[ux,uz,tau]),np.int32(sample),np.int32(i==0))
        A,B=B,A
        if i%48==0:q.finish();time.sleep(.019)
        if sample:
            cl.enqueue_copy(q,field,F).wait()
            if not np.isfinite(field).all() or np.max(abs(field[...,3]))>.5:raise ValueError(f'unstable {ident} {i}')
            fx,fy,fz,u=field.transpose(3,0,1,2)
            X,Y,Z=[float(g.sum(dtype='d')*factor) for g in (fx,fy,fz)]
            pitch=float(((z-55)*fx-x*fz).sum(dtype='d')*factor)
            t=i*dx*v/64
            rows.append([i,t,X,Y,Z,X*ux/v+Z*uz/v,pitch])
            if t>=passes/2:slices.append(u[:,n//2,:].copy()/v)
    np.savez_compressed(root/(ident+'.npz'),u=np.mean(slices,0),solid=solid[:,n//2,:],x=x.ravel(),z=z.ravel())
    with open(root/(ident+'.csv'),'w',newline='') as f:
        w=csv.writer(f);w.writerow(['step','diameters','Fx_N','Fy_N','Fz_N','drag_N','pitch_Nmm_CG55']);w.writerows(rows)
    print('elapsed',round(time.monotonic()-t0,2),'avg',np.mean(rows[-len(slices):],axis=0),flush=True)
if __name__=='__main__':
    for spec in sys.argv[1:]:
        name,*args=spec.split(':')
        run(name,*map(float,args))
