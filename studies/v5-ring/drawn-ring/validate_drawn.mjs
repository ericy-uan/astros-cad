// Checks of the shell solver against theory. node validate_drawn.mjs  -> validation_drawn.json
import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
import {Shell} from './ring_drawn2.mjs';
const here=path.dirname(fileURLToPath(import.meta.url)),out={};
function strip(L,w,nx,ny,M,crease=null){const id=(i,j)=>i*(ny+1)+j,n=(nx+1)*(ny+1),W=new Shell(n),tr=[],re=[],p=(i,j)=>[L*i/nx,w*j/ny];
  for(let i=0;i<=nx;i++)for(let j=0;j<=ny;j++){W.x.set([...p(i,j),0],3*id(i,j));if(i<1)W.fix[id(i,j)]=1;}
  const add=(...q)=>{tr.push(q.map(a=>id(...a)));re.push(q.map(a=>p(...a)));};
  for(let i=0;i<nx;i++)for(let j=0;j<ny;j++)if((i+j)%2){add([i,j],[i+1,j],[i+1,j+1]);add([i,j],[i+1,j+1],[i,j+1]);}else{add([i,j],[i+1,j],[i,j+1]);add([i+1,j],[i+1,j+1],[i,j+1]);}
  const m=tr.map(()=>M);for(let j=0;j<=ny;j++)W.fix[id(1,j)]=1;W.setTris(tr,re,m);W.hinges(tr,re,m,crease?k=>{const a=Math.floor(k/1e6),b=k%1e6;return Math.floor(a/(ny+1))==crease.at&&Math.floor(b/(ny+1))==crease.at?crease:null;}:null);W.bend(0,true);return{W,id,n,nx,ny};}
// clamped slope: first element row is held flat by fixing two rows, so length counts from row 1 minus half an element hinge offset
function clampRows(S){for(let j=0;j<=S.ny;j++)S.W.fix[S.id(1,j)]=1;}
function relax(S,P,dt,steps,damp){const{W}=S,q=dt;let n=W.n;for(let s=0;s<steps;s++){W.f.fill(0);W.fb.fill(0);W.membrane(0);W.bend(0);for(let j=0;j<=S.ny;j++)W.f[3*S.id(S.nx,j)+2]+=P/(S.ny+1);
    for(let i=0;i<n;i++)if(!W.fix[i])for(let k=0;k<3;k++){const a=3*i+k;W.v[a]=(W.v[a]+(W.f[a]+W.fb[a])*q/W.m[i])*damp;W.x[a]+=W.v[a]*q;}}
  return W.x[3*S.id(S.nx,0)+2];}
const film={name:'film',t:.05,E:400,Eb:4000,nu:.38,rho:1.39e-9,add:0},steel={name:'rib',t:.08,E:2000,Eb:193000,nu:.3,rho:7.85e-9,add:0};
// elastica tip deflection by shooting
function elastica(a){let lo=0,hi=1.6;for(let k=0;k<60;k++){const th1=(lo+hi)/2;let th=th1,ka=0,y=0;const N=4000;for(let i=0;i<N;i++){const h=1/N,tm=th-ka*h/2;ka+=a*Math.cos(tm)*h;y+=Math.sin(tm)*h;th-=ka*h;}if(th>0)hi=th1;else lo=th1;out._y=y;}return out._y;}
out.cantilever=[];
for(const[name,M,L,w,nxs]of[['film 50 um, 40 x 8 mm',film,40,8,[8,16]],['steel rib 0.08 x 6, 54 mm',steel,54,6,[12,24]]])for(const nx of nxs)for(const a of[.1,1,2]){
  const e=L/nx,S=strip(L+e,w,nx+1,2,M);clampRows(S);const D=M.Eb*M.t**3/12/(1-M.nu**2)*w,P=a*D/L**2;
  const om=Math.sqrt(D/w/(M.t*M.rho))*3.5/L**2,dt=Math.min(.35*Math.min(e,w/2)/Math.sqrt(M.E/M.rho/(1-M.nu**2)),.08*Math.min(e,w/2)**2/Math.sqrt(D/w/(M.t*M.rho)));
  const steps=Math.ceil(18/om/dt),y=relax(S,P,dt,steps,Math.exp(-1.2*om*dt));
  const th=elastica(a)*L;out.cantilever.push({strip:name,elements:nx,load_PL2_over_EI:a,sim_mm:+y.toFixed(3),theory_mm:+th.toFixed(3),err_pct:+(100*(y/th-1)).toFixed(1)});console.log(out.cantilever.at(-1));}
// free vibration: frequency and energy drift, no damping
{const L=40,w=8,nx=16,S=strip(L+2.5,w,nx+1,2,film);clampRows(S);const{W}=S,D=film.Eb*film.t**3/12/(1-film.nu**2),om=3.516*Math.sqrt(D/(film.t*film.rho))/L**2,dt=1e-6;
  for(let i=0;i<W.n;i++)if(!W.fix[i]){const x=(W.x[3*i]-2.5)/L;W.v[3*i+2]=600*x*x*(3-x)/2;}
  let E0=W.kinetic(),mx=0,last=0,cr=[],pz=0;const N=Math.ceil(3*2*Math.PI/om/dt);let lo=1e9,hi=0;
  for(let s=0;s<N;s++){W.f.fill(0);W.fb.fill(0);W.membrane(0);W.bend(0);for(let i=0;i<W.n;i++)if(!W.fix[i])for(let k=0;k<3;k++){const a=3*i+k,dv=(W.f[a]+W.fb[a])*dt/W.m[i];W.v[a]+=dv/2;}
    const E=W.kinetic()+W.e_m+W.e_h;if(s){lo=Math.min(lo,E);hi=Math.max(hi,E);last=E;}else E0=E;
    for(let i=0;i<W.n;i++)if(!W.fix[i])for(let k=0;k<3;k++){const a=3*i+k;W.v[a]+=(W.f[a]+W.fb[a])*dt/W.m[i]/2;W.x[a]+=W.v[a]*dt;}
    const z=W.x[3*S.id(S.nx,1)+2];if(pz<0&&z>=0)cr.push(s*dt);pz=z;}
  const f=(cr.length-1)/(cr.at(-1)-cr[0]);out.vibration={sim_Hz:f,theory_Hz:om/2/Math.PI,err_pct:100*(f/(om/2/Math.PI)-1),energy_drift_pct:100*(last/E0-1),energy_band_pct:100*(hi-lo)/E0};console.log(out.vibration);}
// one crease: opening angle under a known couple matches 1/k = 1/(crease) + 1/(film each side)
delete out._y;fs.writeFileSync(path.join(here,'validation_drawn.json'),JSON.stringify(out,null,1));
