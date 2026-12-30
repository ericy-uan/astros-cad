import {strip} from './ring_strips.mjs';
// 0.08 x 6 strip, 48 mm, clamped by holding the first two nodes, small end load. Relaxed to rest, then compared with F L^3 / 3EI
for(const N of [12,24]){const l=48/N,EI=193000*6*.08**3/12/.91,S={l,K:EI/l,EA:3840,lat:100,b:0,c:[1,0]},n=N+2,x=new Float64Array(3*n),v=new Float64Array(3*n),ch=[...Array(n).keys()];for(let i=0;i<n;i++)x[3*i+2]=(i-1)*l;
 const F=1e-4,m=2e-8,dt=5e-7;for(let s=0;s<3e6;s++){const f=new Float64Array(3*n);strip(x,f,v,ch,S);f[3*(n-1)]+=F;for(let i=2;i<n;i++)for(let k=0;k<3;k++){const j=3*i+k;v[j]=(v[j]+f[j]*dt/m)*.99995;x[j]+=v[j]*dt;}}
 const th=F*48**3/3/EI;console.log('strip',N,'elements: tip',x[3*(n-1)].toFixed(4),'theory',th.toFixed(4),'error %',(100*(x[3*(n-1)]/th-1)).toFixed(2));}
const x=Float64Array.from({length:15},()=>Math.random()*4),v=new Float64Array(15),S={l:3,K:7,EA:50,lat:100,b:0,c:[.6,.8]},ch=[0,1,2,3,4],f=new Float64Array(15);strip(x,f,v,ch,S);let e=0,r=0;
for(let i=0;i<15;i++){const g=k=>{const y=x.slice();y[i]+=k;return strip(y,new Float64Array(15),v,ch,S);};const d=-(g(1e-5)-g(-1e-5))/2e-5;e=Math.max(e,Math.abs(d-f[i]));r=Math.max(r,Math.abs(f[i]));}
console.log('force = -slope of energy, worst relative error',(e/r).toExponential(1));