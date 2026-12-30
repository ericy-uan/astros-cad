// D3Q27 cumulant-type LBM (all cumulants above 2nd order relaxed to zero), Smagorinsky LES,
// nested 2:1 grids, Bouzidi interpolated bounce-back, momentum-exchange forces. WebGPU.
const log = m => fetch('/log', {method:'POST', body:String(m)}).catch(()=>{});
const sleep = ms => new Promise(r=>setTimeout(r,ms));
addEventListener('error', e=>log('ERR '+e.message)); addEventListener('unhandledrejection', e=>log('REJ '+(e.reason&&e.reason.stack||e.reason)));

// ---------- geometry (mm, body axis z, air from -z) ----------
function baseSurface(id){            // z of wetted base surface at radius r
  const poly = P => r => { for(let i=0;i+1<P.length;i++){const [a,b]=P[i],[c,d]=P[i+1]; if(c>a&&r>=a&&r<=c) return b+(d-b)*(r-a)/(c-a);} return P[P.length-1][1]; };
  const arc = R => r => r<=32-R?0:R-Math.sqrt(Math.max(0,R*R-(r-32+R)**2));
  const dish = (h,rim) => { const R=(32*32+h*h)/(2*h); return r => rim+h-(R-Math.sqrt(Math.max(0,R*R-r*r))); };
  const cup=(floor)=>poly([[0,floor],[30.2,floor],[30.2,-4],[32,-4]]);
  switch(id){
    case 'B0': return r=>0;
    case 'K1': return arc(3); case 'K2': return arc(8);
    case 'K3': return poly([[0,-4],[32,0]]);
    case 'C1': return poly([[0,0],[32,-4]]);
    case 'C2': return dish(4,-4);
    case 'C3': case 'D1': case 'D2': return cup(0);
    // buildable 3.6 mm rings (buildability.md): C2b dish ring with 24 mm centre hole, C3b plain ring, D1b ring + six ribs
    case 'C3b': case 'D1b': return poly([[0,0],[30.2,0],[30.2,-3.6],[32,-3.6]]);
    case 'C2b': return r => r<12?0:-144.022+Math.sqrt(144.022**2-Math.min(r,32)**2);
    case 'C4': return cup(4); case 'C5': return cup(12);
    case 'C6': return dish(28,-4);
    case 'C7': return poly([[0,0],[8,0],[8,-4],[10,-4],[10,0],[19,0],[19,-4],[21,-4],[21,0],[30.2,0],[30.2,-4],[32,-4]]);
  }
  if(id.startsWith('E')) return null;
  throw Error('shape '+id);
}
function makeBody(job){              // returns inside(x,y,z) in mm and region(x,y,z)
  const id=job.shape;
  if(id==='CUBE') return {top:32, h:32, inside:(x,y,z)=>Math.abs(x)<32&&Math.abs(y)<32&&z>0&&z<64, region:(x,y,z)=>z<1e-3?0:z>64-1e-3?1:2, area:4096};
  if(id==='SPHERE') return {inside:(x,y,z)=>x*x+y*y+(z-32)**2<1024, region:(x,y,z)=>z<32?0:1, area:Math.PI*1024};
  const top = id.startsWith('CYL')? parseFloat(id.slice(3))*64 : 111;     // CYL0.1 => L/D 0.1
  const zs = id.startsWith('CYL')? r=>0 : (job.profile? (P=>r=>{for(let i=0;i+1<P.length;i++){const [a,b]=P[i],[c,d]=P[i+1]; if(c>a&&r>=a&&r<=c) return b+(d-b)*(r-a)/(c-a);} return P[P.length-1][1];})(job.profile) : baseSurface(id));
  const ins=(x,y,z)=>{ const r=Math.hypot(x,y); if(r>=32||z>=top) return false;
    if((id==='D1'&&z>-4||id==='D1b'&&z>-3.6)&&z<=0){ for(let k=0;k<3;k++){const a=k*Math.PI/3+0.13; if(Math.abs(-x*Math.sin(a)+y*Math.cos(a))<0.8) return true;} }
    if(id==='D2'&&z<0&&r>30.2){ for(let k=0;k<6;k++){const a=k*Math.PI/6+0.13; if(Math.abs(-x*Math.sin(a)+y*Math.cos(a))<2) return false;} }
    return z>zs(r); };
  const reg=(x,y,z)=> z>top-1e-3?1:(Math.hypot(x,y)>32-1e-2?2:0);
  return {inside:ins, region:reg, area:Math.PI*1024};
}

// ---------- shader generation ----------
const W1=[1/6,2/3,1/6], C=[]; for(let z=-1;z<2;z++)for(let y=-1;y<2;y++)for(let x=-1;x<2;x++)C.push([x,y,z]);
const Wt=C.map(c=>W1[c[0]+1]*W1[c[1]+1]*W1[c[2]+1]);
const fl=x=>{let s=x.toPrecision(9); return /[.e]/.test(s)?s:s+'.0';};
const sum=(fn)=>{let s='';C.forEach((c,i)=>{const k=fn(c);if(k===1)s+=`+f[${i}]`;else if(k===-1)s+=`-f[${i}]`;});return s.replace(/^\+/,'');};
const COMMON=`
struct P { nx:u32, ny:u32, nz:u32, N:u32, nu:f32, cs2:f32, U:f32, top:u32, ox:f32, oy:f32, oz:f32, pad:f32 };
var<private> f: array<f32,27>;
struct M { dr:f32, u:vec3f, d:vec3f, o:vec3f };   // d: xx,yy,zz  o: xy,xz,yz  (stress about the mean, minus rho/3)
fn moments()->M { var m:M;
 m.dr=${sum(c=>1)}; let r=1.0+m.dr; let ir=1.0/r;
 m.u=vec3f(${[0,1,2].map(a=>sum(c=>c[a])).join(',\n ')})*ir;
 m.d=vec3f(${[0,1,2].map(a=>sum(c=>c[a]*c[a])).join(',\n ')})-m.dr/3.0-r*m.u*m.u;
 m.o=vec3f(${[[0,1],[0,2],[1,2]].map(p=>sum(c=>c[p[0]]*c[p[1]])).join(',\n ')})-r*vec3f(m.u.x*m.u.y,m.u.x*m.u.z,m.u.y*m.u.z);
 return m; }
fn mag(d:vec3f,o:vec3f)->f32 { return sqrt(2.0*dot(d,d)+4.0*dot(o,o)); }
${(()=>{ // rebuild post-collision populations (minus weights) from Gaussian central moments
  let s='fn rebuild(dr:f32,u:vec3f,dd:vec3f,oo:vec3f){\n let r=1.0+dr; let ir=1.0/r; let a=dd*ir; let o=oo*ir;\n';
  const R=[1,0,1/3], n={}; const key=(a,b,c)=>`${a}${b}${c}`;
  n['000']='dr'; n['200']='(dd.x+dr/3.0)'; n['020']='(dd.y+dr/3.0)'; n['002']='(dd.z+dr/3.0)';
  n['110']='oo.x'; n['101']='oo.y'; n['011']='oo.z';
  s+=` let k220=dr/9.0+r*((a.x+a.y)/3.0+a.x*a.y+2.0*o.x*o.x);
 let k202=dr/9.0+r*((a.x+a.z)/3.0+a.x*a.z+2.0*o.y*o.y);
 let k022=dr/9.0+r*((a.y+a.z)/3.0+a.y*a.z+2.0*o.z*o.z);
 let sx=a.x+1.0/3.0; let sy=a.y+1.0/3.0; let sz=a.z+1.0/3.0;
 let k211=r*(sx*o.z+2.0*o.x*o.y); let k121=r*(sy*o.y+2.0*o.x*o.z); let k112=r*(sz*o.x+2.0*o.y*o.z);
 let k222=dr/27.0+r*((a.x+a.y+a.z)/9.0+(a.x*a.y+a.y*a.z+a.x*a.z)/3.0+a.x*a.y*a.z+2.0*(sx*o.z*o.z+sy*o.y*o.y+sz*o.x*o.x)+8.0*o.x*o.y*o.z);\n`;
  for(const k of ['220','202','022','211','121','112','222']) n[k]='k'+k;
  const get=(a,b,c)=>n[key(a,b,c)]||'0.0'; let t=0;
  const line=(k0,k1,k2,K,v,out)=>{ t++; const X=`(${k0}+${fl(K)})`;
    s+=` let x${t}=${X}*${v}; let t${t}=${k2}+(2.0*${k1}+x${t})*${v}; let m${t}=${k1}+x${t};\n let ${out[0]}=0.5*(t${t}-m${t}); let ${out[1]}=${k0}-t${t}; let ${out[2]}=0.5*(t${t}+m${t});\n`; };
  for(let a=0;a<3;a++)for(let b=0;b<3;b++) line(get(a,b,0),get(a,b,1),get(a,b,2),R[a]*R[b],'u.z',[0,1,2].map(z=>`g${a}${b}${z}`));
  for(let a=0;a<3;a++)for(let z=0;z<3;z++) line(`g${a}0${z}`,`g${a}1${z}`,`g${a}2${z}`,R[a]*W1[z],'u.y',[0,1,2].map(y=>`h${a}${y}${z}`));
  for(let y=0;y<3;y++)for(let z=0;z<3;z++){ line(`h0${y}${z}`,`h1${y}${z}`,`h2${y}${z}`,W1[y]*W1[z],'u.x',[0,1,2].map(x=>`e${x}${y}${z}`));
    for(let x=0;x<3;x++) s+=` f[${x+3*y+9*z}]=e${x}${y}${z};\n`; }
  return s+'}\n'; })()}
fn strain(m:M,nu:f32,cs2:f32)->array<vec3f,2>{ // lattice strain rate from post-collision moments
 let k=1.5/(1.0+m.dr); let d=(m.d-(m.d.x+m.d.y+m.d.z)/3.0)*k; let o=m.o*k; let a=0.5-3.0*nu; let q=mag(d,o);
 let S=2.0*q/(a+sqrt(max(a*a-12.0*cs2*q,0.0))); let g=1.0/max(a-3.0*cs2*S,0.05); return array<vec3f,2>(d*g,o*g); }
fn fromStrain(dr:f32,u:vec3f,Sd:vec3f,So:vec3f,nu:f32,cs2:f32){ let g=max(0.5-3.0*nu-3.0*cs2*mag(Sd,So),0.05)*(1.0+dr)/1.5; rebuild(dr,u,Sd*g,So*g); }
`;
const STEP=COMMON+`
@group(0) @binding(0) var<uniform> p:P; @group(0) @binding(1) var<storage,read> src:array<f32>;
@group(0) @binding(2) var<storage,read_write> dst:array<f32>; @group(0) @binding(3) var<storage,read> flag:array<u32>;
@group(0) @binding(4) var<storage,read> lq:array<f32>; @group(0) @binding(5) var<storage,read_write> frc:array<atomic<i32>>;
const CX=array<vec3f,27>(${C.map(c=>`vec3f(${c.map(v=>v+'.0').join(',')})`).join(',')});
@compute @workgroup_size(64,1,1) fn main(@builtin(global_invocation_id) id:vec3u){
 var c=id+1u; if(c.x>=p.nx-1u||c.y>=p.ny-1u||c.z>=p.nz-1u){return;}
 let N=p.N; let me=c.x+p.nx*(c.y+p.ny*c.z); let fg=flag[me]; if(fg==1u){return;}
 let outlet=fg==0x80000000u; var i=me; if(outlet){i=me-p.nx*p.ny;}
 let sx=1u; let sy=p.nx; let sz=p.nx*p.ny;
${C.map((c,i)=>` f[${i}]=src[${i}u*N+i${['x','y','z'].map((a,k)=>c[k]?(c[k]>0?'-':'+')+'s'+a:'').join('')}];`).join('\n')}
 if(fg>1u&&!outlet){ let b=(fg-2u)*27u; var F0=vec3f(0.0);var F1=vec3f(0.0);var F2=vec3f(0.0);var T=vec3f(0.0);
  let pos=vec3f(c)+0.5-vec3f(p.ox,p.oy,p.oz);
  for(var k=0u;k<27u;k++){ let e=lq[b+k]; if(e<0.0){continue;}
   let reg=u32(floor(e*0.25)); var q=e-4.0*f32(reg); var half=false; if(q>=2.0){q-=2.0; half=true;}
   let ck=CX[k]; let kb=26u-k; let fb=src[kb*N+i]; var v=fb;
   if(!half){ if(q<0.5){ let nb=u32(i32(i)+i32(ck.x)+i32(sy)*i32(ck.y)+i32(sz)*i32(ck.z)); v=2.0*q*fb+(1.0-2.0*q)*src[kb*N+nb]; }
     else { v=(fb+(2.0*q-1.0)*src[k*N+i])/(2.0*q); } }
   f[k]=v; let F=-ck*(fb+v); if(reg==0u){F0+=F;}else if(reg==1u){F1+=F;}else{F2+=F;}
   T+=cross(pos-ck*q,F); }
  let s=4194304.0;
  ${[0,1,2].map(r=>[0,1,2].map(a=>`atomicAdd(&frc[${r*3+a}],i32(round(F${r}[${a}]*s)));`).join('')).join('\n  ')}
  ${[0,1,2].map(a=>`atomicAdd(&frc[${9+a}],i32(round(T[${a}]*65536.0)));`).join('')}
 }
 var m=moments(); if(outlet){m.dr=0.0;}
 let r=1.0+m.dr; let tr=m.d.x+m.d.y+m.d.z; let dv=m.d-tr/3.0; let t0=3.0*p.nu+0.5;
 let Q=1.5*mag(dv,m.o)/r; let tau=0.5*(t0+sqrt(t0*t0+12.0*p.cs2*Q)); let w=1.0/tau;
 let D=-1.5*w/r*dv-0.5*tr/r; let uu=m.u*m.u*D; let cw=3.0*r*(1.0-0.5*w);
 let d1=(1.0-w)*(m.d.x-m.d.y)-cw*(uu.x-uu.y); let d2=(1.0-w)*(m.d.x-m.d.z)-cw*(uu.x-uu.z); let T=-1.5*r*(uu.x+uu.y+uu.z);
 let xx=(d1+d2+T)/3.0; rebuild(m.dr,m.u,vec3f(xx,xx-d1,xx-d2),(1.0-w)*m.o);
${C.map((c,i)=>` dst[${i}u*N+me]=f[${i}];`).join('\n')}
}`;
const loadAll=(buf,N,i)=>C.map((c,k)=>` f[${k}]=${buf}[${k}u*${N}+${i}];`).join('\n');
const storeAll=(buf,N,i)=>C.map((c,k)=>` ${buf}[${k}u*${N}+${i}]=f[${k}];`).join('\n');
// parent ring -> strain moments ; box: parent index of child interior start, size
const LINK=COMMON+`
struct B { x:u32,y:u32,z:u32,count:u32, nx:u32,ny:u32,nz:u32, pad:u32 };`;
const MOM=LINK+`
@group(0) @binding(0) var<uniform> p:P; @group(0) @binding(1) var<uniform> b:B; @group(0) @binding(2) var<storage,read> src:array<f32>;
@group(0) @binding(3) var<storage,read> list:array<u32>; @group(0) @binding(4) var<storage,read_write> mo:array<f32>;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) id:vec3u){ if(id.x>=b.count){return;} let i=list[id.x]; let N=p.N;
${loadAll('src','N','i')}
 let m=moments(); let S=strain(m,p.nu,p.cs2); let x=i%p.nx; let y=(i/p.nx)%p.ny; let z=i/(p.nx*p.ny);
 let o=10u*((x+2u-b.x)+(b.nx+4u)*((y+2u-b.y)+(b.ny+4u)*(z+2u-b.z)));
 mo[o]=m.dr; mo[o+1u]=m.u.x;mo[o+2u]=m.u.y;mo[o+3u]=m.u.z; mo[o+4u]=S[0].x;mo[o+5u]=S[0].y;mo[o+6u]=S[0].z;mo[o+7u]=S[1].x;mo[o+8u]=S[1].y;mo[o+9u]=S[1].z; }`;
const GHOST=LINK+`
@group(0) @binding(0) var<uniform> p:P; @group(0) @binding(1) var<uniform> b:B; @group(0) @binding(2) var<storage,read_write> dst:array<f32>;
@group(0) @binding(3) var<storage,read> list:array<u32>; @group(0) @binding(4) var<storage,read> mo:array<f32>;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) id:vec3u){ if(id.x>=arrayLength(&list)){return;} let i=list[id.x]; let N=p.N;
 let c=vec3f(f32(i%p.nx),f32((i/p.nx)%p.ny),f32(i/(p.nx*p.ny))); let q=c*0.5+0.75; let i0=vec3u(floor(q)); let fr=q-floor(q);
 var a:array<f32,10>;
 for(var k=0u;k<8u;k++){ let e=vec3u(k&1u,(k>>1u)&1u,k>>2u); let ww=select(1.0-fr,fr,e==vec3u(1u)); let w=ww.x*ww.y*ww.z; let j=i0+e;
  let o=10u*(j.x+(b.nx+4u)*(j.y+(b.ny+4u)*j.z)); for(var n=0u;n<10u;n++){a[n]+=w*mo[o+n];} }
 fromStrain(a[0],vec3f(a[1],a[2],a[3]),0.5*vec3f(a[4],a[5],a[6]),0.5*vec3f(a[7],a[8],a[9]),p.nu,p.cs2);
${storeAll('dst','N','i')}
}`;
const RESTR=LINK+`
@group(0) @binding(0) var<uniform> p:P; @group(0) @binding(1) var<uniform> b:B; @group(0) @binding(2) var<storage,read_write> dst:array<f32>;
@group(0) @binding(3) var<storage,read> list:array<u32>; @group(0) @binding(4) var<storage,read> src:array<f32>; @group(0) @binding(5) var<uniform> pc:P;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) id:vec3u){ if(id.x>=arrayLength(&list)){return;} let i=list[id.x]; let N=p.N; let M=pc.N;
 let c0=2u*(vec3u(i%p.nx,(i/p.nx)%p.ny,i/(p.nx*p.ny))-vec3u(b.x,b.y,b.z))+2u;
 var dr=0.0; var u=vec3f(0.0); var d=vec3f(0.0); var o=vec3f(0.0);
 for(var k=0u;k<8u;k++){ let e=c0+vec3u(k&1u,(k>>1u)&1u,k>>2u); let j=e.x+pc.nx*(e.y+pc.ny*e.z);
  for(var n=0u;n<27u;n++){f[n]=src[n*M+j];}
  let m=moments(); let S=strain(m,pc.nu,pc.cs2); dr+=0.125*m.dr; u+=0.125*(1.0+m.dr)*m.u; d+=0.125*S[0]; o+=0.125*S[1]; }
 fromStrain(dr,u/(1.0+dr),2.0*d,2.0*o,p.nu,p.cs2);
${storeAll('dst','N','i')}
}`;
const SLICE=COMMON+`
@group(0) @binding(0) var<uniform> p:P; @group(0) @binding(1) var<storage,read> src:array<f32>; @group(0) @binding(2) var<storage,read_write> acc:array<f32>;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) id:vec3u){ if(id.x>=p.nx||id.y>=p.nz){return;} let N=p.N; let i=id.x+p.nx*(p.ny/2u+p.ny*id.y);
${loadAll('src','N','i')}
 let m=moments(); let o=5u*(id.x+p.nx*id.y); acc[o]+=m.dr; acc[o+1u]+=m.u.x; acc[o+2u]+=m.u.z; acc[o+3u]+=m.u.z*m.u.z; acc[o+4u]+=m.dr*m.dr; }`;

// ---------- run ----------
let dev=null, pipes=null, lost=false;
async function init(){
  const ad=await navigator.gpu.requestAdapter({powerPreference:'high-performance'}); const inf=ad.info; const L=ad.limits;
  log(`adapter vendor=${inf.vendor} arch=${inf.architecture} device=${inf.device} desc=${inf.description} maxBinding=${L.maxStorageBufferBindingSize} maxBuffer=${L.maxBufferSize}`);
  if(!/nvidia/i.test(inf.vendor+inf.description)) throw Error('not the NVIDIA adapter');
  dev=await ad.requestDevice({requiredLimits:{maxStorageBufferBindingSize:L.maxStorageBufferBindingSize,maxBufferSize:L.maxBufferSize}});
  dev.lost.then(i=>{lost=true;log('DEVICE LOST '+i.message);}); dev.addEventListener('uncapturederror',e=>log('GPUERR '+e.error.message.slice(0,1500)));
  const mk=async(n,code)=>{const m=dev.createShaderModule({code}); const ci=await m.getCompilationInfo(); ci.messages.filter(x=>x.type==='error').slice(0,5).forEach(x=>log(`WGSL ${n} ${x.lineNum}: ${x.message}`));
    return dev.createComputePipelineAsync({layout:'auto',compute:{module:m,entryPoint:'main'}});};
  const t=performance.now(); pipes={}; for(const [n,c] of Object.entries({step:STEP,mom:MOM,ghost:GHOST,restr:RESTR,slice:SLICE})) pipes[n]=await mk(n,c);
  log(`pipelines ready ${(performance.now()-t|0)} ms`);
}
const US={S:GPUBufferUsage.STORAGE|GPUBufferUsage.COPY_DST|GPUBufferUsage.COPY_SRC,U:GPUBufferUsage.UNIFORM|GPUBufferUsage.COPY_DST};
function buf(size,usage,data){ const b=dev.createBuffer({size:Math.max(16,Math.ceil(size/4)*4),usage}); if(data)dev.queue.writeBuffer(b,0,data); return b; }
const bg=(pipe,...r)=>dev.createBindGroup({layout:pipe.getBindGroupLayout(0),entries:r.map((b,i)=>({binding:i,resource:{buffer:b}}))});

async function run(job){
  const D=job.D||64, U=job.U||0.08, Re=job.Re||53300, cs2=(job.cs??0.1)**2, s=D/64, bodyLen=(job.len||111);
  // level boxes in D units relative to body origin (axis, z=0): [halfwidth, zmin, zmax]; finest first
  const Lb=bodyLen/64, boxes=job.boxes||[[0.9375,-0.625,Lb+1.25],[1.75,-1.5,Lb+4],[3.5,-3,Lb+7.5],[8,-8,Lb+16]];
  const nl=boxes.length, lv=[]; const all=[]; const mkb=(...a)=>{const b=buf(...a);all.push(b);return b;};
  for(let l=nl-1;l>=0;l--){ // coarsest to finest; origin in cells of level l (cell corner coordinate of body origin)
    const h=D/2**l, [hw,z0,z1]=boxes[l], L={l,h}; const up=lv[l+1];
    if(!up){ const q=2; const r=v=>Math.round(v*h/q)*q; L.x0=-r(hw); L.y0=-r(hw); L.z0=r(z0); L.nx=2*r(hw); L.ny=L.nx; L.nz=r(z1)-r(z0); }
    else { const H=h/2; const a=Math.round(hw*H), zz0=Math.round(z0*H), zz1=Math.round(z1*H); // parent cells
      L.bx={x:-a-up.x0,y:-a-up.y0,z:zz0-up.z0,nx:2*a,ny:2*a,nz:zz1-zz0};
      L.x0=-2*a-2; L.y0=-2*a-2; L.z0=2*zz0-2; L.nx=4*a+4; L.ny=L.nx; L.nz=2*(zz1-zz0)+4; }
    L.N=L.nx*L.ny*L.nz; L.nu=U*D/Re/2**l; lv[l]=L; }
  log(`${job.name}: `+lv.map(L=>`L${L.l} ${L.nx}x${L.ny}x${L.nz}`).join(' ')+` total ${(lv.reduce((a,L)=>a+L.N,0)/1e6).toFixed(1)}M cells`);
  // --- body on level 0
  const body=makeBody(job), F=lv[0], tilt=(job.tilt||0)*Math.PI/180, ct=Math.cos(tilt), st=Math.sin(tilt), zc=job.zc??55;
  // tilt: rotate the body by +tilt about y through (0,0,zc): world->body
  const toBody=(x,y,z)=>{ x/=s;y/=s;z/=s; if(!tilt) return [x,y,z]; const dz=z-zc; return [ct*x-st*dz, y, st*x+ct*dz+zc]; };
  const inside=(x,y,z)=>{const b=toBody(x,y,z);return body.inside(b[0],b[1],b[2]);};
  const flags=lv.map(L=>new Uint32Array(L.N)); const nx=F.nx,ny=F.ny,nz=F.nz; const fl0=flags[0]; let solid=0;
  for(let k=0;k<nz;k++)for(let j=0;j<ny;j++)for(let i=0;i<nx;i++) if(inside(i+.5+F.x0,j+.5+F.y0,k+.5+F.z0)){fl0[i+nx*(j+ny*k)]=1;solid++;}
  const links=[]; let nb=0,nlk=0,nhalf=0; const lim=42*s, zlo=-(tilt?25:8)*s, zhi=(bodyLen+(tilt?25:4))*s;
  for(let k=2;k<nz-2;k++){const z=k+.5+F.z0; if(z<zlo||z>zhi)continue; for(let j=2;j<ny-2;j++)for(let i=2;i<nx-2;i++){ const x=i+.5+F.x0,y=j+.5+F.y0; const id=i+nx*(j+ny*k);
    if((!tilt&&Math.max(Math.abs(x),Math.abs(y))>lim)||fl0[id]===1) continue;
    if(tilt||1){ // quick reject: any solid in 26 neighbours, or thin wall crossing nearby
      let near=false; for(let q=0;q<27&&!near;q++){const c=C[q]; if(fl0[id+c[0]+nx*(c[1]+ny*c[2])]===1) near=true;} if(!near) continue; }
    let row=null;
    for(let q=0;q<27;q++){ const c=C[q]; if(q===13)continue; const dx=-c[0],dy=-c[1],dz=-c[2]; let hit=0;
      for(let n=1;n<=16;n++) if(inside(x+dx*n/16,y+dy*n/16,z+dz*n/16)){hit=n;break;}
      if(!hit) continue; let a=(hit-1)/16,b=hit/16; for(let n=0;n<24;n++){const m=(a+b)/2; if(inside(x+dx*m,y+dy*m,z+dz*m))b=m;else a=m;}
      let qq=Math.min(1,Math.max(1e-3,b)); const hb=toBody(x+dx*qq,y+dy*qq,z+dz*qq); const reg=body.region(hb[0],hb[1],hb[2]);
      let half=0; if(qq<.5){ if(fl0[id+c[0]+nx*(c[1]+ny*c[2])]===1) half=1; else for(let n=1;n<=8;n++) if(inside(x-dx*n/8,y-dy*n/8,z-dz*n/8)) half=1; }
      if(half)nhalf++; if(!row){row=new Float32Array(27).fill(-1);} row[q]=reg*4+half*2+Math.min(qq,1.0); nlk++; }
    if(row){ links.push(row); fl0[id]=2+nb++; } }}
  const lq=new Float32Array(Math.max(27,nb*27)); links.forEach((r,i)=>lq.set(r,i*27));
  // --- skip flags, lists
  for(let l=0;l<nl;l++){ const L=lv[l], g=flags[l];
    if(l===nl-1) for(let k=0;k<L.nz;k++)for(let j=0;j<L.ny;j++)for(let i=0;i<L.nx;i++) if(k===L.nz-2&&i>0&&j>0&&i<L.nx-1&&j<L.ny-1) g[i+L.nx*(j+L.ny*k)]=0x80000000;
    if(l>0){ const b=lv[l-1].bx, mom=[],res=[]; for(let k=-2;k<b.nz+2;k++)for(let j=-2;j<b.ny+2;j++)for(let i=-2;i<b.nx+2;i++){
        const dist=Math.min(i,j,k,b.nx-1-i,b.ny-1-j,b.nz-1-k), id=b.x+i+L.nx*(b.y+j+L.ny*(b.z+k)); if(dist>=0) g[id]=1; if(dist<=0) mom.push(id); if(dist===0) res.push(id); }
      L.mom=new Uint32Array(mom); L.res=new Uint32Array(res); }
    if(l<nl-1){ const gh=[]; for(let k=0;k<L.nz;k++)for(let j=0;j<L.ny;j++)for(let i=0;i<L.nx;i++) if(Math.min(i,j,k,L.nx-1-i,L.ny-1-j,L.nz-1-k)<2) gh.push(i+L.nx*(j+L.ny*k)); L.gh=new Uint32Array(gh); } }
  // --- buffers
  const feq=(u)=>{const [ux,uy,uz]=u; return C.map((c,i)=>{const g=(c,v)=>c===0?2/3-v*v:(1/3+v*v+c*v)/2; return g(c[0],ux)*g(c[1],uy)*g(c[2],uz)-Wt[i];});}; const f0=feq([0,0,U]);
  const frc=mkb(64,US.S), lqb=mkb(lq.byteLength,US.S,lq);
  for(const L of lv){ const ub=new ArrayBuffer(48),u=new Uint32Array(ub),v=new Float32Array(ub); u.set([L.nx,L.ny,L.nz,L.N]); v[4]=L.nu;v[5]=cs2;v[6]=U; v[8]=-L.x0;v[9]=-L.y0;v[10]=zc*s-L.z0;
    L.p=mkb(48,US.U,ub); L.A=mkb(L.N*108,US.S); L.B=mkb(L.N*108,US.S); L.fb=mkb(L.N*4,US.S,flags[L.l]);
    const arr=new Float32Array(L.N); for(let i=0;i<27;i++){ // small divergence-tolerant noise seeds 3-D transition
      for(let n=0;n<L.N;n++) arr[n]=f0[i]*(1+(L.l<2?(Math.random()-.5)*0.02:0)); dev.queue.writeBuffer(L.A,i*L.N*4,arr); dev.queue.writeBuffer(L.B,i*L.N*4,arr); if(i%6===5) await dev.queue.onSubmittedWorkDone(); }
    L.acc=mkb(L.nx*L.nz*20,US.S); }
  for(const L of lv){ L.step=[bg(pipes.step,L.p,L.A,L.B,L.fb,lqb,frc),bg(pipes.step,L.p,L.B,L.A,L.fb,lqb,frc)]; L.sl=[bg(pipes.slice,L.p,L.A,L.acc),bg(pipes.slice,L.p,L.B,L.acc)];
    if(L.l<nl-1){ const Pn=lv[L.l+1], b=L.bx; const bb=mkb(32,US.U,new Uint32Array([b.x,b.y,b.z,Pn.mom.length,b.nx,b.ny,b.nz,0]));
      const mo=mkb((b.nx+4)*(b.ny+4)*(b.nz+4)*40,US.S), ml=mkb(Pn.mom.byteLength,US.S,Pn.mom), rl=mkb(Pn.res.byteLength,US.S,Pn.res), gl=mkb(L.gh.byteLength,US.S,L.gh);
      L.mo=[Pn.A,Pn.B].map(x=>bg(pipes.mom,Pn.p,bb,x,ml,mo)); L.gho=bg(pipes.ghost,L.p,bb,L.A,gl,mo); L.rs=[Pn.A,Pn.B].map(x=>bg(pipes.restr,Pn.p,bb,x,rl,L.A,L.p));
      L.nm=Math.ceil(Pn.mom.length/64); L.nr=Math.ceil(Pn.res.length/64); L.ng=Math.ceil(L.gh.length/64); } }
  // Flat operation list for one step of level l, so a step can be split into short GPU batches
  const ops=(o,l,par)=>{ const L=lv[l], K=l>0?lv[l-1]:null;
    if(K){ o.push([pipes.mom,K.mo[par],K.nm,1,1,K.nm*64],[pipes.ghost,K.gho,K.ng,1,1,K.ng*64]); ops(o,l-1,0); ops(o,l-1,1); }
    o.push([pipes.step,L.step[par],Math.ceil((L.nx-2)/64),L.ny-2,L.nz-2,L.N]);
    if(K) o.push([pipes.restr,K.rs[1-par],K.nr,1,1,K.nr*512]); return o; };
  const macro=[ops([],nl-1,0),ops([],nl-1,1)];
  // Pacing: batches of about 8M cell updates (roughly 10 ms), then sleep at least as long as the batch took (duty <= 50 %)
  const BATCH=job.batch||8e6, DUTY=Math.min(0.5,job.duty||0.45);
  const pace=async enc=>{ const t=performance.now(); dev.queue.submit([enc.finish()]); await dev.queue.onSubmittedWorkDone(); const e=performance.now()-t; await sleep(e*(1-DUTY)/DUTY); };
  // --- time loop. One macro step = 2^(nl-1) fine steps
  const sub=2**(nl-1), tu=D/U, dt=sub/tu, nMac=Math.ceil(job.T/dt), nStart=Math.ceil(job.T0/dt), CH=job.chunk||32; const qA=0.5*U*U*body.area*s*s;
  const ring=dev.createBuffer({size:CH*48,usage:GPUBufferUsage.COPY_SRC|GPUBufferUsage.COPY_DST}); all.push(ring); const ser=[]; let par=0, nAcc=0; const t0=performance.now(); let bad=false;
  const reads=[]; const proc=async rb=>{ await rb.mapAsync(GPUMapMode.READ); const a=new Int32Array(rb.getMappedRange()).slice(); rb.unmap(); rb.destroy(); for(let n=0;n<CH;n++){ const r=[]; for(let k=0;k<9;k++) r.push(a[n*12+k]/4194304/sub/qA); for(let k=0;k<3;k++) r.push(a[n*12+9+k]/65536/sub/(qA*D)); ser.push(r); } };
  const T0s=lv.map(()=>0);
  for(let m=0;m<nMac&&!lost;m+=CH){
    for(let n=0;n<CH;n++){ let enc=dev.createCommandEncoder(), cost=0; enc.clearBuffer(frc);
      for(const [pi,g,x,y,z,c] of macro[par]){ if(cost>0&&cost+c>BATCH){ await pace(enc); enc=dev.createCommandEncoder(); cost=0; }
        const ps=enc.beginComputePass(); ps.setPipeline(pi); ps.setBindGroup(0,g); ps.dispatchWorkgroups(x,y,z); ps.end(); cost+=c; }
      par^=1;
      if(m+n>=nStart&&(m+n)%4===0){ const ps=enc.beginComputePass(); ps.setPipeline(pipes.slice); lv.forEach((L,l)=>{ps.setBindGroup(0,L.sl[l===nl-1?par:0]);ps.dispatchWorkgroups(Math.ceil(L.nx/64),L.nz);}); ps.end(); nAcc++; }
      enc.copyBufferToBuffer(frc,0,ring,n*48,48); await pace(enc); }
    const rb=dev.createBuffer({size:CH*48,usage:GPUBufferUsage.COPY_DST|GPUBufferUsage.MAP_READ}); const e=dev.createCommandEncoder(); e.copyBufferToBuffer(ring,0,rb,0,CH*48); dev.queue.submit([e.finish()]); await proc(rb);
    if((m/CH)%Math.max(1,Math.round(5/dt/CH))===0){ const g=ser.slice(-Math.round(5/dt)); const av=k=>g.reduce((a,r)=>a+r[k],0)/g.length; const cd=av(2)+av(5)+av(8); const el=(performance.now()-t0)/1000;
      log(`${job.name} t=${((m+CH)*dt).toFixed(1)}/${job.T} Cd5=${cd.toFixed(4)} base=${av(2).toFixed(4)} top=${av(5).toFixed(4)} side=${av(8).toFixed(4)} CMy=${av(10).toFixed(4)} ${(el/((m+CH)*sub)*1000).toFixed(2)}ms/step ${(lv.reduce((a,L)=>a+L.N/2**L.l,0)*(m+CH)*sub/el/1e6|0)} MLUPS`);
      if(!isFinite(cd)||Math.abs(cd)>20&&m*dt>5){ bad=true; log(job.name+' DIVERGED'); break; } }
  }
  const wall=(performance.now()-t0)/1000;
  // slices
  if(!bad&&nAcc) for(const L of lv){ const rb=dev.createBuffer({size:L.nx*L.nz*20,usage:GPUBufferUsage.COPY_DST|GPUBufferUsage.MAP_READ}); const e=dev.createCommandEncoder(); e.copyBufferToBuffer(L.acc,0,rb,0,L.nx*L.nz*20); dev.queue.submit([e.finish()]); await rb.mapAsync(GPUMapMode.READ);
    await fetch(`/save/${job.name}.L${L.l}.f32`,{method:'POST',body:new Float32Array(rb.getMappedRange()).map(v=>v/nAcc)}); rb.unmap(); rb.destroy(); }
  await fetch(`/save/${job.name}.json`,{method:'POST',body:JSON.stringify({job,D,U,Re,cs:job.cs??0.1,dt,bad,wall,blockage:body.area/4096/((2*boxes[nl-1][0])**2),solid,nb,nlk,nhalf,levels:lv.map(L=>({nx:L.nx,ny:L.ny,nz:L.nz,x0:L.x0,y0:L.y0,z0:L.z0})),T0:job.T0,series:ser.map(r=>r.map(v=>+v.toPrecision(6)))})});
  all.forEach(b=>b.destroy()); log(`${job.name} done ${wall|0}s links=${nlk} half=${nhalf}`);
}
await init();
for(;;){ if(lost){ location.reload(); break; } let j=null; try{ j=await (await fetch('/job')).json(); }catch(e){} if(!j){ await sleep(2000); continue; } if(j.reload){ location.reload(); break; }
  try{ await run(j); }catch(e){ log('RUN FAIL '+(e.stack||e)); } }
