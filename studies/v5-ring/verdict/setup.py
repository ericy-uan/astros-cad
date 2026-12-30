"""Makes ring_strips.mjs: the ring session's solver (read only) plus straight strips on the fin lines, then checks the strip code against beam theory."""
from pathlib import Path
import subprocess
here=Path(__file__).resolve().parent;src=(here/'ring_drawn2_snapshot.mjs').read_text(encoding='utf8')   # copy of their corrected solver: film cut with a curved root, as drawn
def swap(t,a,b):
    assert t.count(a)==1,(t.count(a),a);return t.replace(a,b)
# strip = chain of the fin-line film nodes 1..nr. Not joined to the shell, so it hinges at the root.
# d = change of unit tangent at a node. Energy = K d.d / 2, K = EI/l, weak in the radial plane, 100x stiffer sideways (true value is far higher still).
STRIP='''export function strip(x,f,v,ch,S){ // ch: node list, S:{l,K,EA,c:[cos,sin] of the radial plane,b}
  let en=0;const n=ch.length,L=S.l,cs=S.c[0],sn=S.c[1];
  for(let i=0;i+1<n;i++){const a=3*ch[i],b=3*ch[i+1],dx=x[b]-x[a],dy=x[b+1]-x[a+1],dz=x[b+2]-x[a+2],l=Math.sqrt(dx*dx+dy*dy+dz*dz);let T=S.EA*(l/L-1);en+=.5*S.EA*(l/L-1)**2*L;
    if(S.b)T+=S.b*S.EA/L*((v[b]-v[a])*dx+(v[b+1]-v[a+1])*dy+(v[b+2]-v[a+2])*dz)/l;const q=T/l;f[a]+=q*dx;f[a+1]+=q*dy;f[a+2]+=q*dz;f[b]-=q*dx;f[b+1]-=q*dy;f[b+2]-=q*dz;}
  for(let i=1;i+1<n;i++){const a=3*ch[i-1],b=3*ch[i],c=3*ch[i+1],d=[0,1,2].map(k=>(x[a+k]-2*x[b+k]+x[c+k])/L),r=d[0]*cs+d[1]*sn,s=-d[0]*sn+d[1]*cs;
    en+=.5*S.K*(r*r+d[2]*d[2]+S.lat*s*s);const g=[S.K*(r*cs-S.lat*s*sn)/L,S.K*(r*sn+S.lat*s*cs)/L,S.K*d[2]/L];
    for(let k=0;k<3;k++){f[a+k]-=g[k];f[b+k]+=2*g[k];f[c+k]-=g[k];}}
  return en;}
'''
t=swap(src,"export function run(P0,",STRIP+"\nexport function run(P0,")
t=swap(t,"rho:7.85e-9,add:0}};","rho:P.rib_rho??7.85e-9,add:0}};")
t=swap(t,"  const mscale=W.scaleMass(","""  const strips=[];if(P.fin_strip_t){const h=P.fin_strip_t,w=P.fin_strip_w??6,E=P.fin_strip_E??193000,l=G.S/G.nr;for(let q=0;q<P.sectors;q++){const ch=[];for(let j=1;j<=G.nr;j++){ch.push(G.id(q,0,j));W.m[G.id(q,0,j)]+=(P.fin_strip_rho??7.85e-9)*h*w*l;}
    const a=q*2*Math.PI/P.sectors;strips.push([ch,{l,K:E*w*h**3/12/.91/l,EA:Math.min(E,8000)*h*w,lat:100,b:.15*P.dt,c:[Math.cos(a),Math.sin(a)]}]);}}
  const mscale=W.scaleMass(""")
t=swap(t,"W.membrane(held?.15*dt:P.mbeta??.15*dt);","W.membrane(held?.15*dt:P.mbeta??.15*dt);for(const q of strips)strip(x,f,v,q[0],q[1]);")
(here/'ring_strips.mjs').write_text(t,encoding='utf8')
TEST='''import {strip} from './ring_strips.mjs';
// 0.08 x 6 strip, 48 mm, clamped by holding the first two nodes, small end load. Relaxed to rest, then compared with F L^3 / 3EI
for(const N of [12,24]){const l=48/N,EI=193000*6*.08**3/12/.91,S={l,K:EI/l,EA:3840,lat:100,b:0,c:[1,0]},n=N+2,x=new Float64Array(3*n),v=new Float64Array(3*n),ch=[...Array(n).keys()];for(let i=0;i<n;i++)x[3*i+2]=(i-1)*l;
 const F=1e-4,m=2e-8,dt=5e-7;for(let s=0;s<3e6;s++){const f=new Float64Array(3*n);strip(x,f,v,ch,S);f[3*(n-1)]+=F;for(let i=2;i<n;i++)for(let k=0;k<3;k++){const j=3*i+k;v[j]=(v[j]+f[j]*dt/m)*.99995;x[j]+=v[j]*dt;}}
 const th=F*48**3/3/EI;console.log('strip',N,'elements: tip',x[3*(n-1)].toFixed(4),'theory',th.toFixed(4),'error %',(100*(x[3*(n-1)]/th-1)).toFixed(2));}
const x=Float64Array.from({length:15},()=>Math.random()*4),v=new Float64Array(15),S={l:3,K:7,EA:50,lat:100,b:0,c:[.6,.8]},ch=[0,1,2,3,4],f=new Float64Array(15);strip(x,f,v,ch,S);let e=0,r=0;
for(let i=0;i<15;i++){const g=k=>{const y=x.slice();y[i]+=k;return strip(y,new Float64Array(15),v,ch,S);};const d=-(g(1e-5)-g(-1e-5))/2e-5;e=Math.max(e,Math.abs(d-f[i]));r=Math.max(r,Math.abs(f[i]));}
console.log('force = -slope of energy, worst relative error',(e/r).toExponential(1));'''
(here/'strip_test.mjs').write_text(TEST,encoding='utf8')
print(subprocess.run(['node',str(here/'strip_test.mjs')],capture_output=True,text=True))
