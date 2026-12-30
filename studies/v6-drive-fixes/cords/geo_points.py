import sys; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from geo_common import *
S=M['Astros unibody']
print('slot / walls: solid y intervals (y from -12..12) at x,z')
for x,z in ((25,5.8),(26,5.8),(28,5.8),(30,5.8),(30.5,5.8),(31,14),(30,25),(30,46),(28,3),(30,4)):
    print(x,z,[(round(float(a)-12,2),round(float(b)-12,2)) for a,b in runs((x+.011,-12,z+.007),(0,1,0),24,S)])
print('stop / floor: solid z intervals (z from -1) at x,y=0 and y=2')
for x in (20,24,25,26,27,28,29,30,31,31.8):
    for y in (0.011,2.0):
        print(x,round(y),[(round(float(a)-1,2),round(float(b)-1,2)) for a,b in runs((x+.011,y,-1),(0,0,1),16,S)])
print('TEST POINTS')
rng=np.random.default_rng(1)
def depth(n,t,N=1500):
    lo,hi=t.reshape(-1,3).min(0),t.reshape(-1,3).max(0)
    P=lo+rng.random((N,3))*(hi-lo); P=P[inside(P,t)]
    P=P[:120]; d=ptd(P,t); i=d.argmax(); return P[i].round(2),d[i]
for n,t in M.items():
    if n.startswith('Tendon'): continue
    p,d=depth(n,t,600 if 'unibody' in n else 2500)
    others=[m for m,u in M.items() if m!=n and not m.startswith('Tendon') and inside(p,u)[0]]
    print(n,p.tolist(),'depth',round(float(d),2),'inside',bool(inside(p,t)[0]),'also in',others)
print('named')
for n,p in (('Arm 01',(28,0,25)),('TPU 85A - Sole 01',(29.5,0,44.5)),('Astros unibody',(-31.1,0,49)),('SG90 - Motor envelope � 33 � 13 � 28',(-5,0,25)),('SG90 - Common shaft � three outputs',(6,0,5.8)),('Tendon folded 01',(23,0,5.8)),('Fairlead 01',(18.07,1.45,4.0)),('Astros unibody',(29.5,0.3,3.0))):
    k=n if n in M else [m for m in M if m.split(' ')[0]==n.split(' ')[0] and n[-6:] in m or m.startswith(n[:12])][0]
    print(k,p,bool(inside(p,M[k])[0]))
for n in ('Arm 01',):
    print('pin bore', runs((28,0.013,10.5),(0,0,1),3,M[n]), 'pin radius', runs((28,0.013,7),(0,0,1),7,M['Pin 01']))
