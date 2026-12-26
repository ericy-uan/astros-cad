"""Regenerate illustrations from the study CSVs. Requires NumPy and Matplotlib."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Polygon, FancyBboxPatch
from matplotlib.ticker import MaxNLocator
from study import R, RI, S, Z0, ROOT
import csv
def load(file):
    with (ROOT/file).open(encoding='utf8') as f:
        return [{k:(v if k=='case' else float(v)) for k,v in r.items()} for r in csv.DictReader(f)]
navy='#142e42'
lake='#097d79'
blue='#27669c'
sky='#cfe8ee'
gray='#526a7d'
red='#bd5023'
orange='#f3a15a'
light='#f0f5f7'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':navy,
 'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':navy,'axes.edgecolor':'#cbd7dc',
 'xtick.color':gray,'ytick.color':gray,'axes.titleweight':'bold','axes.axisbelow':True,
 'svg.fonttype':'none','svg.hashsalt':'astros'})
def save(fig,name):
    fig.savefig(ROOT/(name+'.png'),dpi=150,facecolor='white')
    fig.savefig(ROOT/(name+'.svg'),metadata={'Date':None},facecolor='white')
    plt.close(fig)
def header(fig,k,title,sub):
    fig.text(.055,.943,k.upper(),size=10,color=lake,weight='bold')
    fig.text(.055,.889,title,size=22,weight='bold')
    fig.text(.055,.848,sub,size=11,color=gray)
def plan(ax,deg):
    ax.set(aspect='equal',xlim=(-65,65),ylim=(-64,64))
    ax.axis('off')
    ax.add_patch(Circle((0,0),32,fc=light,ec=navy,lw=1.4))
    if not deg:ax.add_patch(Circle((0,0),33,fill=False,ec=red,ls='--',lw=.9))
    ax.add_patch(Circle((0,0),16,facecolor='#d9e4ea',ec=gray,lw=1))
    ax.text(0,0,'Ø32\ncap',ha='center',va='center',size=8)
    a=np.linspace(-np.arccos(19/32.5),np.arccos(19/32.5),101)
    t=np.radians(deg)
    def X(x,z):return 28+(x-28)*np.cos(t)+(z-10.5)*np.sin(t)
    for phi in np.radians([0,120,240]):
        def rot(x,y):return np.stack([x*np.cos(phi)-y*np.sin(phi),x*np.sin(phi)+y*np.cos(phi)],axis=-1)
        def box(x0,x1,y,col,alpha=1):
            ax.add_patch(Polygon(rot(np.array([x0,x1,x1,x0]),np.array([-y,-y,y,y])),fc=col,alpha=alpha))
        box(28-2.5,30.5 if not deg else X(25.5,44),3,blue)
        box(X(32.5,22) if deg else 17.5,X(17.5,39) if deg else 32.5,.6,lake)
        if deg:box(X(28,43),X(28,46),3,orange)
        for z in [22,39] if deg else [22]:
            curve=rot(X(32.5*np.cos(a),z),32.5*np.sin(a))
            ax.plot(*curve.T,color=red,lw=1.3 if deg else 2)
        if deg:
            lower=rot(X(32.5*np.cos(a),22),32.5*np.sin(a))
            ax.add_patch(Polygon(np.vstack([lower,curve[::-1]]),fc=orange,alpha=.73,ec=red,lw=1))
        ax.add_patch(Circle(rot(28,0),1.3,color=navy))
def side(ax):
    ax.set(aspect='equal',xlim=(7,62),ylim=(-20,28))
    ax.axis('off')
    ax.fill_between([8,32],0,2.5,color=navy)
    ax.plot([32,32],[2.5,26],ls='--',lw=1,color=gray)
    def place(x,z):return (28+S*(z-10.5-(x-28)),10.5-S*(z-10.5+x-28))
    def body(xs,fc):ax.add_patch(Polygon([place(*p) for p in xs],fc=fc,ec=fc,lw=.9))
    body([(17.5,22),(17.5,39),(32.5,39),(32.5,22)],lake)
    body([(25.5,10.5),(30.5,10.5),(30.5,41.5),(26,46),(25.5,46)],blue)
    body([(32.3,22),(32.7,22),(32.7,39),(32.3,39)],red)
    ax.add_patch(Circle((28,10.5),4.5,color=blue))
    ax.add_patch(Circle((28,10.5),1,color='white'))
    px,pz=place(30.5,41.5)
    ax.add_patch(Rectangle((px,-14.988),6.364,1.8,color=orange))
    ax.plot([8,61],[-14.988]*2,color=gray,lw=1)
    ax.text(8,20,'135° stop',size=10,weight='bold')
    ax.text(8,-9,'Ground gap\n2.01 mm',size=10,color=red)
    ax.annotate('',xy=place(32.7,39),xytext=(24,-8),arrowprops=dict(arrowstyle='->',color=red))
    ax.annotate('Fin',xy=place(21,31),xytext=(48,15),color=lake,arrowprops=dict(arrowstyle='->',color=lake))
def slot(ax):
    ax.set(aspect='equal',xlim=(-26,26),ylim=(-5,54))
    ax.axis('off')
    for x,w,n in [(-13,14,'V3'),(13,6.8,'PROPOSAL')]:
        ax.add_patch(Rectangle((x-11,0),22,51,color=sky))
        ax.add_patch(Rectangle((x-w/2,2.5),w,46 if x<0 else 45.1,color=navy))
        ax.add_patch(Rectangle((x-3,6),6,39,color=blue))
        ax.add_patch(Rectangle((x-3,45),6,2.1,color=orange))
        ax.text(x,52,n,size=8.5,weight='bold',ha='center')
        ax.text(x,-.6,f'{w} mm',size=10,ha='center',va='top',weight='bold')
trials=load('candidates.csv')
data=load('response.csv')
mom=load('moments.csv')
hinge=load('hinge.csv')
fig=plt.figure(figsize=(12.6,8.25))
header(fig,'Astros    /    01     •     Design study','A narrow leg slot with an external brake','Proposed geometry in millimetres. The brake wraps around the shell and travels with its own leg.')
for i,(title,sub) in enumerate([('01   Slot elevation','6 mm moving width. Brake omitted for clarity.'),('02   Stowed plan','Ø65.4 brake envelope inside the Ø66 limit.'),('03   Deployed plan','Three 53.23 mm curved panels at 120°.'),('04   Side section','The TPU foot sits below the brake edge.')]):
    xx=.06+(i%2)*.462
    yy=.492-(i//2)*.366
    fig.text(xx,yy+.286,title,weight='bold',size=12)
    fig.text(xx,yy+.254,sub,size=9.5,color=gray)
    ax=fig.add_axes([xx,yy-.042,.41,.276])
    if i==0:slot(ax)
    elif i==3:side(ax)
    else:plan(ax,0 if i==1 else 135)
fig.text(.055,.025,'Concept sections    /    Thin walls exaggerated for visibility. No allowance for print distortion, flex or impact.',size=9,color=gray)
save(fig,'geometry')
def panel(ax,title,y,x):
    ax.grid(axis='y',color='#e3ebee')
    ax.set_title(title,loc='left',pad=12,fontsize=12)
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    ax.yaxis.set_major_locator(MaxNLocator(5))
def xy(ax,rows,x,y,color,lab,**kw):
    ax.plot([r[x] for r in rows],[r[y] for r in rows],color=color,label=lab,lw=2.3,**kw)
fig,axs=plt.subplots(2,2,figsize=(13,9.2))
fig.subplots_adjust(top=.753,bottom=.112,wspace=.26,hspace=.63,left=.093,right=.964)
header(fig,'Astros    /    02     •     Reduced-order simulation','Extra drag comes with a deployment load','Scenario at 12.5 m/s unless labelled. Lines show model predictions. Flight performance remains unmeasured.')
ax=axs[0,0]
panel(ax,'A    Wider panels add less drag near the tips','Extra axial drag (mN)','Deployed panel span (mm)')
for h,col in [(17,lake),(15,blue),(11,gray)]:
    rows=[dict(r,mN=r['extra_drag_N']*1000) for r in trials if r['fin'] and r['height_mm']==h and r['base_slope_deg']==0 and r['cut_x_mm']]
    xy(ax,rows,'span_mm','mN',col,f'{h} mm high',marker='o',ms=4)
ax.legend(frameon=False,fontsize=9)
ax=axs[0,1]
panel(ax,'B    Vertical speed after opening','Downward speed (m/s)','Seconds after full deployment')
for k,col,label in [('equal mass',lake,'Mass held constant'),('added mass',blue,'Added mass'),('added mass, 40% exposure',red,'Added mass, 40% exposure')]:
    xy(ax,[r for r in data if r['case']==k],'time_s','speed_m_s',col,label)
ax.axhline(12.5,ls='--',lw=.9,color=gray)
ax.legend(frameon=True,framealpha=.97,edgecolor='none',fontsize=8.5,loc='center right',bbox_to_anchor=(1,.62))
ax=axs[1,0]
panel(ax,'C    Pitch depends on parachute support','Pitch torque (mN·m)','Body tilt (degrees)')
for off,col,label in [(0,red,'Panels alone'),(5,blue,'5 mm tether lever'),(20,lake,'20 mm tether lever')]:
    xy(ax,[r for r in mom if r['lever_mm']==off and r['cg_mm']==55],'tilt_deg','combined_mNm',col,label)
ax.axhline(0,color=gray,lw=.8)
ax.legend(frameon=False,fontsize=8.5)
ax=axs[1,1]
panel(ax,'D    Air resists opening most at 90°','Opposing torque per leg (N·mm)','Hinge angle (degrees)')
for v,col in [(15,red),(12.5,blue),(10,lake)]:
    xy(ax,[dict(r,val=-r['opening_moment_Nmm']) for r in hinge if r['speed_m_s']==v],'angle_deg','val',col,f'{v:g} m/s')
ax.set_xlim(0,135)
ax.set_xticks([0,30,60,90,120,135])
ax.legend(frameon=False,fontsize=9)
fig.text(.055,.029,'Flat base   /   17 mm tall fins and brakes   /   Reference mass 320.13 g   /   Estimated revised mass 327.01 g   /   Assumed tether tension 2.8 N',color=gray,fontsize=9)
save(fig,'performance')

