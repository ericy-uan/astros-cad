"""Ring as drawn, corrected film pattern (ring_drawn2.mjs, same as ring_drawn.mjs unless a root_ option is set). At most 2 processes. A crashed or stopped run is written as 'not run'.
python -B drawn_runs.py group ...     results go to drawn_results.csv after every case"""
import sys,json,csv,subprocess,threading
sys.dont_write_bytecode=True
from concurrent.futures import ThreadPoolExecutor
import runner,cases
from runner import here,CACHE,summary,line
VER='d2';OUT=here/'drawn_results.csv';lock=threading.Lock()
MESH={'coarse':dict(wedge=1),'base':{},'fine':dict(nr=18,hc=3),'finer':dict(nr=24,hc=2.2,wedge=3,gq=3,dt=5e-7,SUB=8)}
mid=dict(cases.middle('drawn',{}));har=dict(cases.harsh('drawn',{}))
G={'check':[('drawn_check_stillair_flatfilm',dict(V=0,crease_set=0,gcrease_set=0)),('drawn_mesh_base',{})],
   'mesh':[('drawn_mesh_coarse',MESH['coarse']),('drawn_mesh_fine',MESH['fine']),('drawn_check_stillair',dict(V=0))],
   'finer':[('drawn_mesh_finer',MESH['finer'])],
   'halfstep':[('drawn_mesh_halfstep',dict(dt=5e-7,SUB=8))],
   'middle':list(mid.items()),'harsh':list(har.items()),
   'finecases':[('drawn_fine_mid_V10_stay0.8',{**mid['drawn_mid_V10_stay0.8'],**MESH['fine']}),('drawn_fine_harsh_crease-longstored',{**har['drawn_harsh_crease-longstored'],**MESH['fine']})],
   'packing':[('drawn_'+n,c) for n,c in cases.pack('',{})],
   'pictures':[('drawn_pic',dict(frames=1,tmax=.15))]}
TF=dict(root_tf=9)                                   # film within 9 mm of the root may wrinkle
G['root_packed']=[('root_tf',TF),('root_soft5pct',dict(root_soft=.05)),('root_tf_soft',dict(root_tf=9,root_soft=.05)),('root_contact2us',dict(SUB=2)),('root_tf_contact2us',dict(TF,SUB=2))]
G['root_error']=[(f'root_{k}{e:+}',{'root_'+k:e}) for k in ('bow','shift') for e in (-.5,-.25,-.1,.1,.25,.5)]
G['root_error_tf']=[(f'root_{k}{e:+}_tf',{'root_'+k:e,**TF}) for k in ('bow','shift') for e in (-.5,-.25,-.1,.1,.25,.5)]
G['root_relief']=[(f'VARIANT_tabs_{k}{e:+}',{'root_'+k:e,'root_tabs':True}) for k,e in (('bow',0),('bow',-.25),('bow',.25),('bow',.5),('shift',-.25),('shift',.25))]
G['root_fine']=[('root_fine_tf',{**MESH['fine'],**TF}),('root_fine_bow-0.25',{**MESH['fine'],'root_bow':-.25}),('root_fine_bow-0.25_tf',{**MESH['fine'],'root_bow':-.25,**TF}),('root_fine_shift+0.25_tf',{**MESH['fine'],'root_shift':.25,**TF})]
SOFT=dict(root_soft=.05)                             # first film row 5 percent stiff in-plane: stands in for wrinkling at the glue line
def soft(l):return [(n.replace('drawn_','soft_'),{**c,**SOFT}) for n,c in l]
half=dict(dt=5e-7,SUB=8)
G['soft_mesh']=[('soft_mesh_coarse',{**MESH['coarse'],**SOFT}),('soft_mesh_fine',{**MESH['fine'],**SOFT}),('soft_base_halfstep',{**half,**SOFT}),('soft_base_contact2us',dict(SOFT,SUB=2)),('soft_fine_contact2us',{**MESH['fine'],**SOFT,'SUB':2}),('soft_stillair',dict(SOFT,V=0))]
G['soft_finer']=[('soft_mesh_finer',{**MESH['finer'],**SOFT})]
G['soft_energy']=[('soft_energy',dict(SOFT,tmax=.04,V=0,mu=0,damp=0,hinge_beta=0,mbeta=0,early=False))]
for g in ('middle','harsh','packing'):G['soft_'+g]=soft(G[g])
G['soft_finecases']=soft(G['finecases'])
G['soft_error']=[(f'soft_{k}{e:+}',{'root_'+k:e,**SOFT}) for k in ('bow','shift') for e in (-.5,-.25,-.1,.1,.25,.5)]
G['soft_picture']=[('soft_pic',dict(SOFT,frames=1,tmax=.15))]
def store(row):
    rows=[]
    if OUT.exists():
        with OUT.open(newline='',encoding='utf8') as f:rows=[r for r in csv.DictReader(f) if r['case']!=row['case']]
    keys=list(row) if len(row)>4 or not rows else list(rows[0]);rows.append(row)
    with OUT.open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=keys,restval='',extrasaction='ignore');w.writeheader();w.writerows(rows)
def one(a):
    group,(name,cfg)=a;i=CACHE/(name+'.in.json');b=CACHE/(name+'.json');txt=json.dumps(dict(name=name,cfg=cfg,ver=VER));why=''
    if not(b.exists() and i.exists() and i.read_text()==txt):
        i.write_text(txt);b.unlink(missing_ok=True);p=subprocess.run(['node',str(here/'ring_drawn2.mjs'),str(i),str(b)],capture_output=True,text=True)
        if p.returncode or not b.exists():why='exit code %s'%p.returncode
    r=None if why else json.loads(b.read_text())
    if r and (not r['ok'] or r['R_pct'] is None):why='solver '+r['stop']
    with lock:
        if why:store(dict(group=group,case=name,config=json.dumps(cfg),solver='not run: '+why));print(name,'NOT RUN',why,flush=True)
        else:row=summary(r,group);store(row);print(line(row),flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(2) as ex:list(ex.map(one,[(g,c) for g in sys.argv[1:] for c in G[g]]))
