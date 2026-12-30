"""Solved ring shapes, 30 degree sector mirrored round to the full ring. Colour = distance from the drawn shape. -> shapes.png"""
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
h=Path(__file__).resolve().parent;L=lambda f:json.loads((h/f).read_text())
a,b,c=L('layouts_shapes.json') if (h/'layouts_shapes.json').exists() else L('cone_shapes.json'),L('mixed_shapes.json'),L('preform_sweep_shapes.json')
P=[('1  As drawn, film only at the fin lines',next(v for k,v in a.items() if k.startswith('as drawn: ') and k.split('|')[2]=='1')),
   ('2  Stiff strips added on the fin lines',next(v for k,v in a.items() if k.startswith('as drawn + ') and k.split('|')[2]=='1')),
   ('3  Suggested set, peak load (2.9x)',c['G10 0.25|90|PET 23|2.88|1'])]
W,H=560,470;im=Image.new('RGB',(3*W,H+70),'white');dr=ImageDraw.Draw(im);f=ImageFont.truetype('arial.ttf',21);s=ImageFont.truetype('arial.ttf',17)
pt=.42;cp,sp=np.cos(pt),np.sin(pt)
def view(x,o):y=x[...,1];return np.stack([o+W/2+x[...,0]*2.75,45+H/2-((x[...,2]-62)*cp-y*sp)*2.75,-(y*cp+x[...,2]*sp)],-1)
def ramp(d):
    q=np.clip(d/25,0,1);lo,mid,hi=np.array([110,170,214]),np.array([240,190,90]),np.array([196,60,50]);return lo+(mid-lo)*q*2 if q<.5 else mid+(hi-mid)*(q*2-1)
for n,(name,(X,x,T,K,B,tip,anc)) in enumerate(P):
    X,x,T,K=map(np.array,(X,x,T,K));mv=np.linalg.norm(x-X,axis=1);poly=[]
    def add(q,col,edge=None):
        v=view(q,n*W);N=np.cross(q[1]-q[0],q[2]-q[0]);N=N/(np.linalg.norm(N)+1e-12);li=.66+.36*abs(-N[1]*.6+N[2]*.45+N[0]*.6);poly.append((v[:,2].mean()+(1.5 if edge else 0),v[:,:2],tuple(int(min(255,z*li)) for z in col)))
    for i in range(72):
        p,q=np.radians(5*i),np.radians(5*i+5)
        for z0 in range(0,111,10):z1=min(111,z0+10);add(np.array([[32*np.cos(p),32*np.sin(p),z0],[32*np.cos(q),32*np.sin(q),z0],[32*np.cos(q),32*np.sin(q),z1],[32*np.cos(p),32*np.sin(p),z1]]),(150,155,160))
        add(np.array([[0,0,0],[32*np.cos(p),32*np.sin(p),0],[32*np.cos(q),32*np.sin(q),0]]),(135,140,146))
    for k in range(6):
        for m in (1,-1):
            t=np.radians(60*k+8);R=np.array([[np.cos(t),-np.sin(t),0],[np.sin(t),np.cos(t),0],[0,0,1]])@np.diag([1,m,1]);y=x@R.T
            for e,kd in zip(T,K):add(y[e],ramp(mv[e].mean()) if kd==0 else (186,117,23))
            for C in B:
                for i,j in zip(C[:-1],C[1:]):
                    g=np.cross((y[j]-y[i])/(np.linalg.norm(y[j]-y[i])+1e-9),y[i]*[1,1,0]/(np.linalg.norm(y[i][:2])+1e-9));add(np.array([y[i],y[j],y[j]+2.4*g*m,y[i]+2.4*g*m]),(45,45,50),1)
    for _,v,col in sorted(poly,key=lambda q:q[0]):dr.polygon([tuple(z) for z in v],fill=col)
    dr.text((n*W+20,12),name,fill=(25,25,25),font=f)
for i in range(200):dr.line([(20+i,H+42),(20+i,H+56)],fill=tuple(int(q) for q in ramp(i/8)))
dr.text((230,H+38),'0 to 25+ mm away from the drawn cone.   Brown = fins, black = ribs / strips. Static FEA of the open ring, not of the unfolding.',fill=(60,60,60),font=s);im.save(h/'shapes.png')