"""Adaptive distance check for the final rigid sweep. Works on the original routed STL.
Bounds use distance to the closest sampled midpoint and maximum rotational displacement.
"""
from cartridge import *
def verify(p):
    parts=read(p)
    shell=cm({'shell':parts['Astros unibody']})
    rows=[]
    events=[]
    for i in range(3):
        items={k:v for k,v in parts.items() if station(k)==i}
        leg=cm(items)
        radius=max(np.hypot((ring(-i)[0,:3]@v.vertices.T)-28,v.vertices[:,2]-10.5).max() for v in items.values())
        def d(t):
            tr=swing(i,t)
            for k in items:leg.set_transform(k,tr)
            if hits(leg,shell):return 0.
            return gap(leg,shell)
        tmax=134.999
        def interval(a,b,depth):
            t=(a+b)/2
            g=d(t)
            bound=2*radius*math.sin(math.radians((b-a)/4))
            if g>bound+1.e-6 or depth>=25 or g<=0:
                rows.append(dict(station=i+1,a_deg=a,b_deg=b,midpoint_gap_mm=g,bound_mm=bound,certified_lower_bound_mm=g-bound,
                                 positive=(g>bound+1.e-6)))
                return
            interval(a,t,depth+1)
            interval(t,b,depth+1)
        interval(0,tmax,0)
        for t in [0,45,90,125,134,134.9,134.99,134.999,134.9995,134.9999,135,135.001,135.01]:
            dist=d(t)
            events.append(dict(station=i+1,leg_deg=t,gap_mm=dist,contact=hits(leg,shell)))
        local=[r for r in rows if r['station']==i+1]
        assert abs(sum(r['b_deg']-r['a_deg'] for r in local)-tmax)<1.e-7
        print('leg',i+1,'intervals',len(local),'not established',sum(not r['positive'] for r in local),
              'endpoint gaps',[(r['leg_deg'],round(r['gap_mm'],7),r['contact']!='') for r in events[-7:]],flush=True)
        write('shell_intervals',rows)
        write('stop_contact',events)
    # Neighbour legs always remain within individual radial sectors. Local +X
    # stays outside pivot R minus longest inward projection of a folded vertex.
    # For every vertex minimise R+u cos(t)+v sin(t) over t in [0,135deg].
    for i in range(3):
        V=np.vstack([v.vertices@ring(-i)[:3,:3].T for k,v in parts.items() if station(k)==i])
        x,y,z=V.T
        u=x-28;v=z-10.5
        end=math.radians(135)
        t=np.mod(np.arctan2(v,u)+np.pi,math.tau)
        lower=np.min(np.minimum(np.minimum(x,28+u*np.cos(end)+v*np.sin(end)),np.where(t<=end,28-np.hypot(u,v),1e5)))
        upper=np.max(abs(y))
        print('station, xmin, |Y|max, sector half-angle deg, lower bound on neighbour separation mm',
              i+1,lower,upper,np.degrees(np.arctan2(upper,lower)),math.sqrt(3)*lower-upper)
        assert lower>23.49 and upper<3.001
if __name__=='__main__':verify(Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Downloads'/'Astros V5 routing.zip')
