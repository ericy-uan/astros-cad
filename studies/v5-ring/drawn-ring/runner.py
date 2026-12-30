"""Runs ring.mjs cases in parallel (10 at most). Raw results are cached outside the project, every finished case is added to results.csv at once."""
import json,subprocess,os,csv,threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
CACHE=Path(os.environ.get('RING_CACHE',Path(os.environ['TEMP'])/'ring_cache'));CACHE.mkdir(parents=True,exist_ok=True)
lock=threading.Lock();VER='v4'
def one(case,group=''):
    name,cfg=case;a=CACHE/(name+'.in.json');b=CACHE/(name+'.json');txt=json.dumps(dict(name=name,cfg=cfg,ver=VER))
    if not(b.exists() and a.exists() and a.read_text()==txt):
        a.write_text(txt);b.unlink(missing_ok=True)
        p=subprocess.run(['node',str(here/'ring.mjs'),str(a),str(b)],capture_output=True,text=True)
        if p.returncode:print(name,'ERROR',p.stderr[-400:]);return None
    r=json.loads(b.read_text())
    if not r['ok'] or r['R_pct'] is None:print(name,'SOLVER FAILED',r['stop'],flush=True);r['bad']=True
    row=summary(r,group)
    with lock:store(row)
    if not r.get('bad'):print(line(row),flush=True)
    return r
def mean(a):return sum(a)/len(a) if a and None not in a else None
def summary(r,group):
    p=r['packed'] or {};f=r['final'];bad=r.get('bad')
    g=lambda v,n=2:'' if bad or v is None else round(v,n)
    return dict(group=group,case=r['name'],config=json.dumps(r['cfg']),solver=r['stop'],lip_mean_pct=g(r['R_pct']),worst_sector_pct=g(r['min_sector_pct']),area_pct=g(r['area_pct']),
      reach95_90_ms='' if r['t95_ms'] is None else r['t95_ms'],fin_R_mm=g(mean(r['fin_R'])),rib_R_mm=g(mean(r['rib_R'])),lip_min_R_mm=g(f['min']),
      packed_max_R_mm=g(p.get('Rmax')),cord_radial_N=g(p.get('cordF')),gauge_radial_N=g(p.get('tubeF')),packed_rib_MPa=g(p.get('rib_stress'),0),
      peak_rib_MPa=g(r['peak']['rib'],0),peak_film_membrane_MPa=g(r['peak']['film_mem'],0),peak_film_bend_MPa=g(r['peak']['film_bend'],0),
      nodes=r['nodes'],mass_added_pct=g(r['mass_added_pct'],1),inertia_added_pct=g(r['inertia_added_pct'],1),wall_s=round(r['wall_s']))
def store(row):
    f=here/'results.csv';rows=[]
    if f.exists():
        with f.open(newline='',encoding='utf8') as h:rows=[q for q in csv.DictReader(h) if q['case']!=row['case']]
    rows.append(row);tmp=f.with_suffix('.tmp')
    with tmp.open('w',newline='',encoding='utf8') as h:w=csv.DictWriter(h,fieldnames=list(row));w.writeheader();w.writerows(rows)
    for k in range(20):
        try:os.replace(tmp,f);break
        except PermissionError:__import__('time').sleep(.2)      # OneDrive may hold the file briefly
def line(r):
    return (f"{r['case']:<28} {r['solver']:<15} R {r['lip_mean_pct']}% sec {r['worst_sector_pct']}% area {r['area_pct']}% t {r['reach95_90_ms'] or '-'} fin {r['fin_R_mm']} rib {r['rib_R_mm']} "
      f"packR {r['packed_max_R_mm']} cord {r['cord_radial_N']}N rib {r['packed_rib_MPa']}/{r['peak_rib_MPa']} film {r['peak_film_membrane_MPa']}/{r['peak_film_bend_MPa']} MPa {r['wall_s']}s")
def run(cases,group='',n=10):
    with ThreadPoolExecutor(n) as ex:return [r for r in ex.map(lambda c:one(c,group),cases) if r]
