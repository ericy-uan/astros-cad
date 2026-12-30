"""Folded outside radius against height, from the corrected packing runs in the cache. Writes packing_profile.csv and packing_profile.png.
RING_CACHE must point at the folder with the raw runs.   python -B packing_profile.py"""
import json,csv
from PIL import Image,ImageDraw
from draw import font,CACHE,here
RUNS=[('one cord, Z66','cord66',(200,70,40)),('two cords, Z66 + Z101.5','cords66+101',(40,110,170))]
rows=[]
for root in('drawn','soft'):
    for cr in('lo','mid','long'):
        for n,k,c in RUNS+[('33.0 gauge','gauge33',(0,0,0))]:
            p=json.loads((CACHE/f'{root}_pack_{cr}_{k}.json').read_text())['packed']
            for z,r in p['R_by_Z']:
                if r>0:rows.append(dict(root='as drawn' if root=='drawn' else 'softened first film row',crease=cr,hold=n,Z_mm=z,outside_R_mm=round(r,2)))
with (here/'packing_profile.csv').open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
k=2;W,H=900,520;L,R,T,B=70,250,60,60;im=Image.new('RGB',(W*k,H*k),'white');d=ImageDraw.Draw(im)
X=lambda z:(L+(z-50)/(105-50)*(W-L-R))*k
Y=lambda r:(H-B-(r-32)/(42-32)*(H-T-B))*k
ink=(40,50,60)
d.text((L*k,14*k),'Folded outside radius by height, corrected model',font=font(19*k),fill=ink)
for r in range(32,43,2):d.line((X(50),Y(r),X(105),Y(r)),fill=(228,231,234),width=k);d.text((38*k,Y(r)-9*k),str(r),font=font(13*k),fill=ink)
for z in range(50,106,10):d.text((X(z)-9*k,(H-B+8)*k),str(z),font=font(13*k),fill=ink)
d.text((10*k,38*k),'radius, mm',font=font(12*k),fill=ink);d.text((X(68),(H-28)*k),'height Z, mm',font=font(12*k),fill=ink)
d.line((X(50),Y(33),X(105),Y(33)),fill=(20,20,20),width=2*k);d.text((X(105)+8*k,Y(33)+2*k),'33.0 limit',font=font(13*k),fill=(20,20,20))
for n,key,c in RUNS:
    end=[]
    for root in('as drawn','softened first film row'):
        for cr in('lo','mid','long'):
            q=[(X(a['Z_mm']),Y(a['outside_R_mm'])) for a in rows if a['root']==root and a['crease']==cr and a['hold']==n];d.line(q,fill=c,width=2*k,joint='curve');end.append(q[-1][1])
    y=min(end) if 'one' in n else min(end)-26*k
    d.text((X(105)+8*k,y),n,font=font(13*k),fill=c);d.text((X(105)+8*k,y+17*k),'3 creases, 2 root models' if 'one' in n else '',font=font(12*k),fill=c)
im.resize((W,H),Image.LANCZOS).save(here/'packing_profile.png',optimize=True);print(len(rows),'rows')
