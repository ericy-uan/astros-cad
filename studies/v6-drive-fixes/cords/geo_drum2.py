import sys; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from geo_common import *
D=M[[n for n in M if 'Common shaft' in n][0]]
def P(r,az,z): a=math.radians(az); return (r*math.cos(a),r*math.sin(a),z)
def rl(z,az): return [(float(a),float(b)) for a,b in runs((0,0,z),P(1,az,0),12,D)]
for z in (4.25,4.6,5.0,5.2,5.25,5.4,5.6,5.8,6.0,6.2,6.35,6.4,6.6,7.0,7.35):
    print('z',z,' az0',rl(z,0),' az30',rl(z,30),' az65',rl(z,65),' az90',rl(z,90))
print('vertical runs (solid z) at R4 az0/120/240 and elsewhere')
for r,az in [(4,0),(4,120),(4,240),(4,60),(3,0),(2,0),(6,30),(7,65),(7.2,65),(7.4,65),(7.8,90),(6,90)]:
    print(r,az,[(float(a),float(b)) for a,b in runs(P(r,az,0),(0,0,1),14,D)])
# port: chord from R4 hole to rim
for k in range(3):
    a=65+120*k; rim=np.array(P(7.5,a,5.8)); hole=np.array(P(4,a+55,5.8)); u=(rim-hole)/np.linalg.norm(rim-hole); L_=np.linalg.norm(rim-hole)
    n=np.cross(u,(0,0,1))
    print('k',k,'hole',hole.round(2),'rim',rim.round(2),'chord len',L_.round(3),'dirxy',u.round(3))
    for f in (0.0,0.25,0.5,0.75,0.9,1.0):
        c=hole+f*L_*u
        for d,nm in ((n,'side'),(np.array((0,0,1.)),'z')):
            pr=runs(c-d*2,d,4,D); print('   f',f,nm,'solid',[(float(round(x-2,3)),float(round(y-2,3))) for x,y in pr])
