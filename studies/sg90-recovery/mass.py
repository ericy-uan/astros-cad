"""Provisional full vehicle mass, film packing geometry and cuts. Dimensions in mm."""
from math import *
from pathlib import Path
import csv
root=Path(__file__).resolve().parent
def save(f,rows):
    with (root/(f+'.csv')).open('w',newline='',encoding='utf8') as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
parts=[]
def add(label,source,volume=None,density=None,count=1,mass=None):
    weight=(volume*density/1000 if mass is None else mass)*count
    parts.append(dict(item=label,n=count,volume_each_mm3=volume,density_g_cm3=density,installed_g=weight,basis=source))
with (root/'solids.csv').open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        n=r['name']
        if n.startswith(('Pin capture','Pin seat','SG90 - Motor')):continue
        density=1.24
        for match,value in [('TPU',1.19),('Pin 0',7.85),('Lock plunger',7.85),('Torsion',1.15),('Magnet',7.5),
                            ('SG90 - Horn',1.4),('Tendon',1.0)]:
            if n.startswith(match):density=value
        add(n,'Routed STL volume, assumed density',float(r['volume_mm3']),density)
add('SG90','Nominal unit, motor envelope excluded',mass=9.)
for n,v,rho in [('Capture',53.147678,1.24),('Scalloped seat',6.19319,7.85),('Bushing',1.932268,8.5),
                ('Keeper',8.946628,7.85),('Spring',.324548,7.85)]:
    add(n,'Onshape fixture, nominal material assumption',v,rho,3)
add('Cable saddle','Onshape positive-end fixture',335.84619,1.24)
R,r,h=80,32,24
l=hypot(R-r,h)
film=pi*(R+r)*l
fin=(R-r)*(h+.22*(R-r))/2
band=pi*((32.2)**2-32**2)*3
add('Film','50 micron cut stock',film*.05,1.39)
add('Gussets','100 micron cut stock',fin*.1,1.39,6)
add('Root band','Proposed 0.2 mm band, pending native sketch',band,1.39)
add('Elastic stays with ends','Onshape fixture at nominal deployed volume',13.79026,1.2,12)
add('Local lead, strain relief, connector','Provisional, check duplication with servo and workbook',mass=3)
add('Lid retention, horn screw, cartridge mounting, adhesives','Unweighed allowance',mass=6)
add('Fold bias, tape seams, tabs, release restraint','Unweighed allowance',mass=4)
gear=sum(r['installed_g'] for r in parts)
add('Other flight equipment','Carried over from V3 estimate, check current scales',mass=178)
total=sum(r['installed_g'] for r in parts)
save('mass_estimate',parts)
print('gear, vehicle, top-up to 300, headroom to 350 before top-up',gear,total,max(0,300-total),350-total)
print('area, projected area, fin each, slant, zmax, cut radii, gore angle',
      film,pi*(R**2-r**2),fin,l,53+l,r*l/(R-r),R*l/(R-r),60*(R-r)/l)
print('folded area surplus per gore, bisector D in fin (X,Z above root)',
      2*pi*(R-r)/6,48*34.56/(34.56+l),34.56-(34.56-24)*34.56/(34.56+l))
print('volume-average radial layer before gaps and seams',(film*.05+6*fin*.1)/(2*pi*r*l))
# 4 inward knife pleats per bay. Geometric allocation, no allowance for bend radius.
packed=[]
for i in range(101):
    u=i/100
    width=2*pi*(r+u*(R-r))/6
    pitch=2*pi*r/6/4
    pleat=(width-2*pi*r/6)/8
    packed.append(dict(along_generator_mm=u*l,nominal_z_packed_mm=53+u*l,width_deployed_mm=width,
         pitch_mm=pitch,fold_depth_mm=pleat,inner_span_per_gore_mm=4*pitch))
save('fold_guide',packed)
# Compare the v4 calibrated system to three legal masses at the same change in CdA.
for m in [300,310,324.2,350]:
    v=sqrt(m/1000*9.80665/(.3242*9.80665/12.426**2+1.32857314/12.5**2))
    print('final mass g, predicted m/s assuming unchanged chute',m,v)
