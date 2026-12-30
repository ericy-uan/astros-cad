"""Opening sequence pictures from a run that saved frames. python draw.py case_name title out.png t1,t2,..."""
import json,sys,os
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
here=Path(__file__).resolve().parent
CACHE=Path(os.environ.get('RING_CACHE',Path(os.environ['TEMP'])/'ring_cache'))
def font(s):
    try:return ImageFont.truetype('segoeui.ttf',s)
    except OSError:return ImageFont.load_default()
COL=dict(film=(120,175,205),back=(70,130,120),gusset=(225,150,60),rib=(190,50,45))
def draw(name,title,out,times,W=420,k=2):
    r=json.loads((CACHE/(name+'.json')).read_text());T=np.array(r['tris']);mat=np.array(r['mat']);R1=r['cfg'].get('R1',80)
    fr={f[0]:np.array(f[1]).reshape(-1,3) for f in r['frames']};hist={h[0]:h for h in r['hist']}
    H=int(W*.92);im=Image.new('RGB',(W*len(times)*k,(2*H+70)*k),'white');d=ImageDraw.Draw(im)
    d.text((14*k,8*k),title,font=font(19*k),fill=(25,45,60))
    e=np.radians(24);side=np.array([[0,1,0],[-np.sin(e)*-1,0,np.cos(e)],[np.cos(e),0,np.sin(e)]])
    side=np.array([[0,1,0],[-np.sin(-e),0,np.cos(e)],[np.cos(e),0,-np.sin(e)]]);top=np.array([[1,0,0],[0,1,0],[0,0,1.]])
    sc=(W/2-14)/88
    ang=np.linspace(0,2*np.pi,49);cyl=[]
    for a,b in zip(ang[:-1],ang[1:]):cyl.append([[31.9*np.cos(a),31.9*np.sin(a),0],[31.9*np.cos(b),31.9*np.sin(b),0],[31.9*np.cos(b),31.9*np.sin(b),111],[31.9*np.cos(a),31.9*np.sin(a),111]])
    for i,t in enumerate(times):
        X=fr[min(fr,key=lambda q:abs(q-t))]
        for row,(M,ctr) in enumerate(((side,[0,0,62]),(top,[0,0,0]))):
            ox,oy=(W*i+W/2)*k,(36+H*row+H/2)*k
            P=(X-ctr)@M.T;poly=[]
            tri=P[T];n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
            for q in range(len(T)):
                m=mat[q];b=COL['back'] if m=='film' and n[q,2]<0 else COL[m];s=.55+.45*abs(n[q,2]*.8+n[q,1]*.3)
                poly.append((tri[q,:,2].mean()+(.3 if m=='rib' else 0),tri[q],tuple(int(min(255,c*s)) for c in b)))
            for c in cyl:
                c=(np.array(c)-ctr)@M.T;poly.append((c[:,2].mean()-(.5 if row==0 else 60),c,(205,208,212)))
            if row==1:
                rr=R1*sc*k;d.ellipse((ox-rr,oy-rr,ox+rr,oy+rr),outline=(200,60,60),width=k)
            for z,p,c in sorted(poly,key=lambda q:q[0]):d.polygon([(ox+a[0]*sc*k,oy-a[1]*sc*k) for a in p],fill=c)
            if row==1:
                d.ellipse((ox-32*sc*k,oy-32*sc*k,ox+32*sc*k,oy+32*sc*k),fill=(205,208,212))
        h=hist[min(hist,key=lambda q:abs(q-t))]
        d.text(((W*i+14)*k,(2*H+38)*k),f"{t} ms   mean lip radius {h[1]:.0f} mm of {R1}",font=font(14*k),fill=(25,45,60))
    im=im.resize((im.width//k,im.height//k),Image.LANCZOS);im.save(here/out,optimize=True);print(out,im.size)
if __name__=='__main__':draw(sys.argv[1],sys.argv[2],sys.argv[3],[int(q) for q in sys.argv[4].split(',')])
