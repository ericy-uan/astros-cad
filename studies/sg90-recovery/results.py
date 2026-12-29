"""Summarise all completed CFD runs, including short screening and diagnostic runs.
Run in the study directory. Geometry labels R_H_N give mm, mm and fin count.
"""
from pathlib import Path
import csv,re,math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Polygon, Rectangle
from matplotlib.ticker import MultipleLocator
here=Path(__file__).resolve().parent
def save(f,r):
    with (here/(f+'.csv')).open('w',newline='',encoding='utf-8') as out:
        w=csv.DictWriter(out,fieldnames=list(r[0]))
        w.writeheader()
        w.writerows(r)
def run():
    results=[]
    raw={}
    for f in sorted(here.glob('*_a*_h*_b*.csv')):
        hit=re.fullmatch(r'(.+)_a(-?\d+)_h([\d.]+)_b([\d.]+)(?:_t(\d+))?',f.stem)
        if not hit:continue
        name,ang,dx,B,end=hit.groups()
        a=np.loadtxt(f,delimiter=',',skiprows=1)
        assert np.isfinite(a).all() and np.all(np.diff(a[:,1])>0)
        with np.load(f.with_suffix('.npz')) as u:
            assert np.isfinite(u['u']).all() and u['u'].shape==u['solid'].shape
        end=round(a[-1,1])
        assert abs(a[-1,1]-end)<.01
        x=a[a[:,1]>=end/2]
        blocks=[x[(x[:,1]>=end*(.5+i/8))&(x[:,1]<(end*(.5+(i+1)/8) if i<3 else end+1))] for i in range(4)]
        means=np.array([b.mean(axis=0) for b in blocks])
        m=x.mean(axis=0)
        k=(name,int(ang),float(dx),float(B),end)
        raw[k]=(a,f)
        results.append(dict(file=f.stem,shape=name,deg=int(ang),cell_mm=float(dx),width_mm=float(B),duration_D=end,
            avg_start_D=end/2,samples=len(x),force_x_N=m[2],force_y_N=m[3],force_z_N=m[4],drag_N=m[5],
            pitch_Nmm_CG55=m[6],drag_sample_sd_N=x[:,5].std(ddof=1),pitch_sample_sd_Nmm=x[:,6].std(ddof=1),
            drag_block_low_N=means[:,5].min(),drag_block_high_N=means[:,5].max(),
            pitch_block_low_Nmm=means[:,6].min(),pitch_block_high_Nmm=means[:,6].max(),
            drag_late_minus_early_N=x[x[:,1]>=.75*end,5].mean()-x[x[:,1]<.75*end,5].mean(),
            pitch_late_minus_early_Nmm=x[x[:,1]>=.75*end,6].mean()-x[x[:,1]<.75*end,6].mean(),
            CdA_m2=m[5]/(.5*1.225*12.5**2)))
    save('cfd_summary',results)
    print('cases long / total',sum(r['duration_D']==40 for r in results),len(results))
    def result(shape='80_24_6',angle=0,dx=3.2):
        return next(r for r in results if r['shape']==shape and r['deg']==angle and r['cell_mm']==dx and r['duration_D']==40)
    print('sphere check Cd',result('sphere')['CdA_m2']/(math.pi*.032**2))
    cg=[]
    for shape,dx in [('v4',3.2),('80_24_0',3.2),('80_24_6',3.2),('76_32_6',4),('80_24_6',4)]:
        for z in [30,40,45,50,55,60,65,70,75,80,90]:
            moment=lambda r:r['pitch_Nmm_CG55']+(55-z)*r['force_x_N']
            aft,zero,fwd=[moment(result(shape,t,dx)) for t in [-10,0,10]]
            cg.append(dict(shape=shape,cell_mm=dx,CG_mm=z,minus10_Nmm=aft,zero_Nmm=zero,plus10_Nmm=fwd,
                slope_Nmm_rad=(fwd-aft)/math.radians(20),signs_oppose_tilt=bool(aft>0 and fwd<0)))
    save('cg_sensitivity',cg)
    for r in cg:
        if r['CG_mm']==55:print(r)
    delta=result()['drag_N']-result('v4')['drag_N']
    delta4=result(dx=4)['drag_N']-result('v4',dx=4)['drag_N']
    g=9.80665
    v4=.3242
    V=12.426
    def terminal(baseline,exposure,mass,dd):
        return math.sqrt(mass*g/(v4*g/baseline**2+exposure*dd/12.5**2))
    sweep=[]
    for mass in [.300,.310,.3242,.350]:
        for v in [10,11,12,12.426,12.5,13,14,15]:
            for h,dd in [(3.2,delta),(4,delta4)]:
                for exposure in [0,.25,.50,.75,1,1.25]:
                    v5=terminal(v,exposure,mass,dd)
                    pre=v*math.sqrt(mass/v4)
                    sweep.append(dict(v4_speed_mps=v,mass_g=mass*1000,drag_gain_scale=exposure,cell_mm=h,
                                    v5_mps=v5,v4_minus_v5_mps=v-v5,inside_10_15=bool(10<=v5<=15),
                                    pre_gain_same_mass_mps=pre,added_decel_before_slowdown_mps2=exposure*dd*(pre/12.5)**2/mass))
    save('descent_sensitivity',sweep)
    print('drag gains 3.2,4 mm',delta,delta4,'decel at 12.5',delta/v4)
    print('base V, full gain V, full gain min baseline for 10 m/s',V,terminal(V,1,v4,delta),
            math.sqrt(v4*g/(v4*g/100-delta/12.5**2)))
    # Positive down, raised cosine for 0.30 s. Opening times are illustrative, not measured.
    history=[]
    for exposure in [0,.25,.5,.75,1]:
        for period in [.3,1.0]:
            dt=.005
            v=V
            dist=0
            for i in range(1601):
                t=i*dt
                calc=lambda t,v:g-(v4*g/V**2+delta*exposure*.5*(1-math.cos(math.pi*min(t/period,1)))/12.5**2)*v*v/v4
                if i%4==0:history.append(dict(drag_gain_scale=exposure,opening_seconds=period,seconds=t,
                       down_speed_mps=v,path_m=dist,up_accel_mps2=-calc(t,v)))
                mid=v+.5*dt*calc(t,v)
                v+=dt*calc(t+.5*dt,mid)
                dist+=dt*mid
            assert abs(v-terminal(V,exposure,v4,delta))<.0001
    save('descent_response',history)
    # Fixed palette and margins for screen and print.
    ink='#102C40'; muted='#52697B'; teal='#00796D'; orange='#C04B1D'; gold='#EBA63C'; blue='#3862A4'; grey='#577383'; line='#D6E0E6'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':ink,'axes.labelcolor':ink,
          'axes.grid':True,'axes.axisbelow':True,'grid.color':line,'grid.linewidth':.6,
          'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':line,
          'xtick.color':muted,'ytick.color':muted,'xtick.major.size':0,'ytick.major.size':0,'axes.titleweight':'bold'})
    def banner(fig,title,caption):
        fig.text(.046,.949,title,fontsize=21,fontweight='bold',va='top')
        fig.text(.046,.893,caption,color=muted,fontsize=11,va='top')
    def footer(fig,note):
        fig.text(.046,.031,note,fontsize=9,color=muted)
    fig,axs=plt.subplots(2,2,figsize=(13.8,9.6))
    fig.subplots_adjust(left=.098,right=.956,top=.78,bottom=.118,wspace=.33,hspace=.56)
    banner(fig,'Astros V5    /    Drag and pitch response','Rigid shapes at 12.5 m/s  •  3.2 mm cells  •  Final 20 body diameters of flow  •  Parachute excluded from CFD')
    cases=[('v4','V4 leg panels',grey),('80_24_0','Flare only',blue),('80_24_6','Flare + 6 fins',teal)]
    ax=axs[0,0]
    ax.set_title('01    Upright drag',loc='left',pad=12)
    for i,(name,label,c) in enumerate(cases):
        r=result(name)
        D=r['drag_N']
        ax.barh(2-i,D,color=c,height=.58)
        ax.text(.04,2-i,label,va='center',color='white',fontweight='bold',fontsize=9)
        ax.plot([r['drag_block_low_N'],r['drag_block_high_N']],[2-i]*2,color=ink,lw=2.5,marker='|',ms=9)
        ax.text(r['drag_block_high_N']+.05,2-i,f'{D:.3f}',va='center',weight='bold')
    ax.set(yticks=[],xlim=(0,2.63),ylim=(-.55,2.55),xlabel='Mean drag (N)   •   whiskers span four block means')
    ax=axs[0,1]
    ax.set_title('02    Pitch about Z = 55 mm',loc='left',pad=12)
    ax.axhline(0,c=ink,lw=.9)
    for i,(name,label,c) in enumerate(cases):
        xx=[-10,0,10]
        yy=[result(name,t)['pitch_Nmm_CG55'] for t in xx]
        ax.plot(xx,yy,color=c,ls=['-','--','-'][i],lw=2,marker=['s','o','D'][i],mfc='white' if i==1 else c,ms=[6,10,5][i],label=label)
    ax.legend(frameon=False,fontsize=8,loc='lower left')
    ax.set(xlabel='Body tilt (degrees)',ylabel='Pitch moment (N mm)',xticks=xx,ylim=(-26,24))
    ax=axs[1,0]
    ax.set_title('03    Wake after the first three diameters',loc='left',pad=12)
    ax.axvspan(20,40,color='#E5F3EF')
    for name,label,c in cases:
        x=np.loadtxt(raw[name,0,3.2,512,40][1],delimiter=',',skiprows=1)
        ax.plot(x[:,1],x[:,5],lw=1,color=c,alpha=.8)
        ax.hlines(result(name)['drag_N'],20,40,lw=2,color=c)
    ax.set(xlim=(3,40),ylim=(-.4,3.25),xlabel='Distance travelled by flow / 64 mm',ylabel='Upright drag (N)')
    ax.text(39,2.91,'Mean window',ha='right',color=teal,fontsize=9)
    ax=axs[1,1]
    ax.set_title('04    With an assumed parachute',loc='left',pad=12)
    for e,c in [(0,grey),(.5,blue),(1,teal)]:
        rows=[r for r in history if r['drag_gain_scale']==e and r['opening_seconds']==.3]
        ax.plot([r['seconds'] for r in rows],[r['down_speed_mps'] for r in rows],lw=2.2,c=c)
        ax.text(3.82,rows[-1]['down_speed_mps']+.075,f'{e:.0%} gain   {rows[-1]["down_speed_mps"]:.2f} m/s',ha='right',color=c,fontsize=9,fontweight='bold')
    ax.axhline(10,ls='--',color=orange)
    ax.text(3.82,10.07,'School minimum',ha='right',color=orange,fontsize=9)
    ax.set(xlim=(0,4),ylim=(9.9,12.87),xlabel='Seconds from start of assumed 0.30 s opening',ylabel='Descent speed (m/s)')
    footer(fig,'Screening calculation only. Panel 04 applies a fraction of the simulated drag gain to the previous 324.2 g, 12.426 m/s estimate. No flight data.')
    fig.savefig(here/'performance.png',dpi=155)
    plt.close(fig)
    fig,axs=plt.subplots(1,3,figsize=(13.9,7.6))
    fig.subplots_adjust(left=.069,right=.881,top=.765,bottom=.136,wspace=.19)
    banner(fig,'Astros V5    /    Flow past the deployed brake','Mean axial velocity divided by inflow speed   •   12.5 m/s from below   •   Section at Y = +1.6 mm   •   Same scale in all panels')
    cf=LinearSegmentedColormap.from_list('axial',[(0,'#9E341D'),(.25,'#F8C76C'),(.47,'#FFF8E9'),(.75,'#71C8C7'),(1,'#15456C')])
    for i,(shape,ang,title) in enumerate([('v4',0,'V4   /   leg panels'),('80_24_6',0,'V5   /   upright'),('80_24_6',10,'V5   /   +10° tilt')]):
        f=raw[shape,ang,3.2,512,40][1]
        u=np.load(f.with_suffix('.npz'))
        x,z=u['x'],u['z']
        ax=axs[i]
        im=ax.imshow(u['u'],origin='lower',extent=[x.min()-1.6,x.max()+1.6,z.min()-1.6,z.max()+1.6],
                     cmap=cf,vmin=-.6,vmax=1.6,interpolation='bilinear')
        ax.imshow(np.ma.masked_where(u['solid']==0,u['solid']),origin='lower',extent=im.get_extent(),
                  cmap=matplotlib.colors.ListedColormap([ink]),interpolation='nearest')
        ax.grid(False)
        ax.set(xlim=(-135,135),ylim=(-83,351),xlabel='X (mm)',xticks=[-100,0,100])
        ax.set_title(title,fontsize=11,pad=12)
        if i==0:ax.set_ylabel('Height from base (mm)')
        else:ax.tick_params(labelleft=False)
        for pos in [-95,0,95]:
            ax.annotate('',(pos-math.tan(math.radians(ang))*32,-37),(pos,-69),arrowprops={'arrowstyle':'-|>','color':'white','lw':1.5})
    cax=fig.add_axes([.9,.16,.014,.56])
    fig.colorbar(im,cax=cax,ticks=[-.5,0,.5,1,1.5]).set_label('Axial velocity / 12.5 m/s')
    footer(fig,'Gold and red show reversed or slow flow. Dark silhouettes show the sampled solid cells. Thin film and fins are thickened to grid scale.')
    fig.savefig(here/'flow_sections.png',dpi=155)
    plt.close(fig)
if __name__=='__main__':run()
