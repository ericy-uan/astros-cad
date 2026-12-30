// Is the simulated film panel the one that was drawn? Unfold the model's unstressed film flat, column by column, and compare it with
// patterns.py: a sector with inner radius 35.777, outer radius 89.443, 53.666 degrees per bay. Uses only rest edge lengths, none of the cut code.
import {build,DEF} from './ring_strips.mjs';
const d=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
for(const cut of ['straight','arc'])for(const [nr,hc] of [[12,4.3],[18,3]]){const P={...DEF,cut,nr,hc},G=build(P),n1=P.nr+1,len=new Map();
  G.tris.forEach((t,i)=>{if(G.tl[i][1]!='film')return;for(let k=0;k<3;k++){const a=t[k],b=t[(k+1)%3];len.set(Math.min(a,b)+','+Math.max(a,b),d(G.trest[i][k],G.trest[i][(k+1)%3]));}});
  const L=(a,b)=>len.get(Math.min(a,b)+','+Math.max(a,b));
  // third point from two known points and two lengths, on the right-hand side
  const put=(p,q,rp,rq)=>{const D=d(p,q),x=(rp*rp-rq*rq+D*D)/(2*D),y=Math.sqrt(Math.max(0,rp*rp-x*x)),u=[(q[0]-p[0])/D,(q[1]-p[1])/D];return[p[0]+x*u[0]+y*u[1],p[1]+x*u[1]-y*u[0]];};
  const pos=[[[0,0]]];for(let j=1;j<n1;j++)pos[0].push([0,pos[0][j-1][1]+L(G.id(0,0,j-1),G.id(0,0,j))]);
  let fold=0;
  for(let i=0;i<G.nc;i++){const a=pos[i],b=new Array(n1),A=j=>G.id(0,i,j),B=j=>G.id(0,i+1,j);
    // triangles of this column pair, solved in any order that has two known corners
    const known=(j)=>b[j];let todo=[];for(let j=0;j<P.nr;j++)todo.push(j);
    const zero=L(A(0),B(0))===undefined;if(zero)b[0]=a[0];
    for(let pass=0;pass<40;pass++)for(let j=0;j<n1;j++){if(b[j])continue;const c=[];
      for(const k of[j-1,j,j+1])if(k>=0&&k<n1&&L(A(k),B(j))!==undefined)c.push([a[k],L(A(k),B(j))]);
      if(c.length>=2){c.sort((p,q)=>p[0][1]-q[0][1]);b[j]=put(c[0][0],c[1][0],c[0][1],c[1][1]);}
      else if(c.length==1)for(const k of[j-1,j+1])if(k>=0&&k<n1&&b[k]&&L(B(k),B(j))!==undefined){const w=k<j?[b[k],c[0][0]]:[c[0][0],b[k]],r=k<j?[L(B(k),B(j)),c[0][1]]:[c[0][1],L(B(k),B(j))];
        const p1=put(w[0],w[1],r[0],r[1]),p2=put(w[1],w[0],r[1],r[0]);const A0=c[0][0],B0=b[k],turn=q=>(B0[0]-A0[0])*(q[1]-A0[1])-(B0[1]-A0[1])*(q[0]-A0[0]);b[j]=(turn(p1)>0)==(j>k)?p1:p2;break;}}   // two mirror solutions: column A is left of column B, so the winding fixes which
    if([...b].some(q=>!q)){fold=1;break;}pos.push(b);}
  if(fold){console.log(cut,nr,'could not unfold');continue;}
  const circ=(p,q,r)=>{const[ax,ay]=p,[bx,by]=q,[cx,cy]=r,D=2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by)),A=ax*ax+ay*ay,B=bx*bx+by*by,C=cx*cx+cy*cy;return[(A*(by-cy)+B*(cy-ay)+C*(ay-by))/D,(A*(cx-bx)+B*(ax-cx)+C*(bx-ax))/D];};
  const lip=pos.map(c=>c[P.nr]),root=pos.map(c=>c[0]),m=lip.length>>1,O=circ(lip[0],lip[m],lip[lip.length-1]);
  const R=a=>a.map(q=>d(q,O)),rl=R(lip),rr=R(root),ang=q=>Math.atan2(q[0]-O[0],q[1]-O[1])*180/Math.PI;
  const f=a=>`${Math.min(...a).toFixed(2)} to ${Math.max(...a).toFixed(2)}`;
  console.log(`${cut.padEnd(8)} mesh ${nr}: lip radius ${f(rl)} (drawn 89.44), root radius ${f(rr)} (drawn 35.78), bay angle ${(ang(lip[lip.length-1])-ang(lip[0])).toFixed(2)} deg (drawn 53.67)`);}
