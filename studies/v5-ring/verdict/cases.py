"""Opening and packing runs of the repaired V5 ring. Pass marks were fixed before any of these results were seen:
OPEN  = area at least 90 % of the drawn ring and lip at least 95 % of R80, in every middle-range case.
PACK  = nothing beyond R33.0 with only the ring's own cords holding it (no launch tube helping).
ring_cases.py is an unchanged copy of the ring session's case lists, also written before any results.
Limits: 3 runs at once, low priority, start only below 63 % total memory, stop my newest run at 65 %. A stopped run is queued again and is NOT RUN, never a pass or fail.
python -B cases.py screen|middle|harsh|packing   -> results.csv, log.txt. Finished cases are skipped."""
import csv,ctypes,json,os,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
import ring_cases as R
cache=Path(os.environ['TEMP'])/'astros_v5_verdict';cache.mkdir(exist_ok=True)
MAXRUN,START,STOP=3,63,65
class M(ctypes.Structure):_fields_=[('n',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in 'abcdefg']
def ram():
    m=M();m.n=ctypes.sizeof(M);ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m));return m.load
S=R.SETV;mid=lambda d:R.crease('mid',d);hold=R.q;three=dict(cord_Z=[60,80,101.5]);strips=dict(fin_strip_t=.08);blue=R.SCOUT['strips+blue0.10']
base='studyset_mid_V12.5_pack0.1_crease-mid'
fine=dict(nr=18,hc=3)
SCREEN=[('studyset_fine_mesh',{**S,**mid(S),**fine}),('check_stillair_flatfilm',dict(V=0,crease_set=0,gcrease_set=0)),('drawn_fine_mesh',{**mid({}),**fine}),('drawn_base',{}),(base,{**S,'V':12.5,'Cp_pack':.1,**mid(S)}),
 ('packV_mid_cord66',{**hold,**S,**mid(S)}),('packV_mid_cords66+101',{**hold,**S,**mid(S),'cord_Z':[66,101.5]}),('packV_mid_cords60+80+101',{**hold,**S,**mid(S),**three}),
 ('pack_drawn_cord66',{**hold,**mid({})}),('pack_drawn_cords66+101',{**hold,**mid({}),'cord_Z':[66,101.5]}),('pack_drawn_cords60+80+101',{**hold,**mid({}),**three}),
 ('scout_strips-only_V12.5',{**strips,**mid({}),'V':12.5}),('scout_strips+blue0.10_V12.5',{**blue,**mid(blue),'V':12.5}),('studyset_half_step',{**S,**mid(S),'dt':5e-7,'SUB':8}),('studyset_still_air',{**S,**mid(S),'V':0})]
# Second round, written after the corrected screen and before any of these ran.
# Rule: 'strips only' passes the screen only if area >= 90 % and lip >= 95 % in the screen run AND in all five 'numerics' repeats below. The rest are conditions, same marks.
# Fit: 'one cord fails' stands only if every drawn one-cord run, including the kindest (folds pressed nearly shut, root allowed to give), is beyond R33.0.
Q={**strips,**mid({}),'V':12.5};give=dict(root_tf=9,root_soft=.05)
CONFIRM=[('regression2_drawn_base',{})]
CONFIRM+=[(f'fit_drawn_cord66_{k}{t}',{**hold,**R.crease(k,{}),**g}) for k in('lo','mid','high','long') for t,g in(('',{}),('_rootgives',give)) if (k,t)!=('mid','')]
CONFIRM+=[('strips_num_'+k,{**Q,**d}) for k,d in(('fine',fine),('halfstep',dict(dt=5e-7,SUB=8)),('contact2us',dict(SUB=2)),('wrinkle',dict(root_tf=9)),('rootsoft',dict(root_soft=.05)))]
CONFIRM+=[('strips_V10',{**Q,'V':10}),('strips_V15',{**Q,'V':15}),('strips_crease-lo',{**Q,**R.crease('lo',{})}),('strips_tilt10',{**Q,'tilt':10}),('strips_rib75pct',{**Q,'rib_scale':{'0':.75}}),
 ('strips_harsh_crease-high',{**Q,**R.crease('high',{})}),('strips_harsh_longstored',{**Q,**R.crease('long',{})}),('strips_harsh_pack1.24',{**Q,'Cp_pack':1.24}),('drawn_halfstep',dict(dt=5e-7,SUB=8)),('drawn_harsh_longstored',R.crease('long',{})),('drawn_harsh_pack1.24',dict(Cp_pack=1.24))]
LISTS=dict(confirm=CONFIRM,screen=SCREEN,middle=R.middle('studyset',S),harsh=R.harsh('studyset',S),packing=R.pack('V',S))
def say(t):
    t=time.strftime('%H:%M:%S ')+t;print(t,flush=True)
    with (here/'log.txt').open('a',encoding='utf8') as f:f.write(t+'\n')
def rows():
    f=here/'results.csv'
    if not f.exists():return []
    with f.open(newline='',encoding='utf8') as h:return list(csv.DictReader(h))
def store(row):
    a=[x for x in rows() if x['case']!=row['case']]+[row];keys=list(dict.fromkeys(k for x in a for k in x))
    with (here/'results.csv').open('w',newline='',encoding='utf8') as o:w=csv.DictWriter(o,fieldnames=keys);w.writeheader();w.writerows(a)
def finish(group,name,cfg,b):
    r=json.loads(b.read_text());k=r['packed'] or {};mean=lambda v:sum(v)/len(v) if v else 0;row=dict(group=group,case=name,ok=r['ok'],stop=r['stop'])
    if r['ok']:
        h=[q for q in r['hist'] if q[0]>=0];row.update(area_pct=r['area_pct'],lip_pct=r['R_pct'],worst_sector_pct=r['min_sector_pct'],reach95_90_ms=r['t95_ms'],fin_R=mean(r['fin_R']),rib_R=mean(r['rib_R']),lip_Z=r['final']['Z'],peak_area_pct=100*max(q[4] for q in h),
          packed_R=k.get('Rmax'),packed_R_by_Z=json.dumps(k.get('R_by_Z')),cord_radial_N=k.get('cordF'),gauge_radial_N=k.get('tubeF'),peak_rib_MPa=r['peak']['rib'],peak_film_MPa=r['peak']['film_mem'],inertia_added_pct=r['inertia_added_pct'],softened=r['softened'])
    row.update(wall_s=r['wall_s'],config=json.dumps(cfg));store(row)
    say(str({a:(round(v,1) if isinstance(v,float) else v) for a,v in row.items() if a not in('config','packed_R_by_Z','group')}))
def main(groups,limit_h=3):
    done={x['case'] for x in rows()};todo=[(g,n,c,0) for g in groups for n,c in LISTS[g] if n not in done];live=[];t0=time.time();told=0
    say(f'{len(todo)} to run, {len(done)} already done, memory {ram()} %')
    while todo or live:
        for p in live[:]:
            if p['p'].poll() is None:continue
            live.remove(p);g,n,c,k=p['job']
            if p['p'].returncode==0 and p['b'].exists():finish(g,n,c,p['b'])
            elif k<4:say(f'{n}: stopped (code {p["p"].returncode}), queued again');todo.append((g,n,c,k+(0 if p.get('mem') else 1)))
            else:say(f'{n}: NOT RUN after 5 tries')
        m=ram()
        if m>=STOP and live and not any(p.get('mem') for p in live):p=live[-1];p['mem']=1;p['p'].kill();say(f'memory {m} %, stopping {p["job"][1]}')
        elif m<START and len(live)<MAXRUN and todo:
            g,n,c,k=todo.pop(0);f=''.join(q if q.isalnum() else '_' for q in n);a,b=cache/(f+'.in.json'),cache/(f+'.json');a.write_text(json.dumps(dict(name=n,cfg=c)));b.unlink(missing_ok=True)
            live.append(dict(job=(g,n,c,k),b=b,p=subprocess.Popen(['node',str(here/'ring_strips.mjs'),str(a),str(b)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=0x4000)))
        elif m>=START and not live and time.time()-told>600:say(f'waiting for memory: {m} %');told=time.time()
        if not live and time.time()-t0>limit_h*3600:say('gave up waiting. NOT RUN: '+', '.join(q[1] for q in todo));break
        time.sleep(4)
    say(f'finished after {(time.time()-t0)/60:.0f} min')
if __name__=='__main__':main(sys.argv[1:])
