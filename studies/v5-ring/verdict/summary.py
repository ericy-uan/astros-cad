"""Prints the numbers used in the V5 verdict from both sessions' corrected runs, plus descent speed against ring area."""
import csv,json
from math import sqrt
from pathlib import Path
here=Path(__file__).resolve().parent;read=lambda p:list(csv.DictReader(p.open(newline='',encoding='utf8')))
mine=[dict(r,c=json.loads(r['config']),R=r['packed_R']) for r in read(here/'results.csv')]
other=[dict(r,c=json.loads(r['config']),R=r['packed_max_R_mm']) for r in read(here.parent/'Astros - SG90 recovery'/'ring-extension'/'drawn_results.csv')]
drawn=lambda c:not set(c)&{'fin_strip_t','film_t','rib_t','root_tabs','tube','cord_Z','rib_scale'}
f=lambda a:f'{len(a)} runs, {min(a):.2f} to {max(a):.2f}'
for n,A in(('mine',mine),('other session',other)):print('one cord, drawn ring, packed radius mm,',n+':',f([float(r['R']) for r in A if r['R'] and drawn(r['c'])]))
for z in([66,101.5],[60,80,101.5]):print('cords',z,[(r['case'],round(float(r['R']),2)) for r in mine if r['c'].get('cord_Z')==z])
NUM={'nr','hc','SUB','dt','wedge','root_tf','root_soft'}
def spread(name,A,strips):
    a=[(float(r['area_pct']),r['case']) for r in A if r['area_pct'] and not r['c'].get('tmax') and {k for k,v in r['c'].items() if k not in NUM and (k,v) not in [('V',12.5),('Cp_pack',.1),('crease_L',10),('crease_set',90),('gcrease_L',20)]}==({'fin_strip_t'} if strips else set())]
    if a:print(name,'area %, only calculation settings changed:',f([x for x,_ in a]),sorted((round(x,1),n) for x,n in a))
spread('drawn, mine',mine,0);spread('drawn, other',other,0);spread('strips only, mine',mine,1)
g=9.81
for m in(300,324.2,350):
    K0=.3242*g/12.426**2;print(m,'g, m/s at ring area 0, 50, 70, 86, 100 %:',[round(sqrt(m/1000*g/(K0+s*1.32857314/12.5**2)),2) for s in(0,.5,.7,.86,1)])
