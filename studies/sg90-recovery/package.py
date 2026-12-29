"""Create deterministic convenience archives from the Astros study directory.
Run after the analyses. The original V5 STL exports stay immutable in Downloads.
"""
from pathlib import Path
import re,hashlib,json,zipfile,csv,sys
root=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pack(path,paths):
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(paths):
            info=zipfile.ZipInfo(p.relative_to(root).as_posix(),(2026,12,29,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,p.read_bytes())
    with zipfile.ZipFile(path) as z:assert z.testzip() is None
    print(path.name,len(paths),path.stat().st_size,sha(path))
def data():
    raw=sorted(p for p in root.iterdir() if re.match(r'.+_a-?\d+_h[\d.]+_b[\d.]+(?:_t\d+)?\.(?:csv|npz)$',p.name))
    assert len(raw)%2==0 and len(raw)>=86
    with (root/'cfd_files.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f)
        w.writerow(['file','bytes','sha256'])
        for p in raw:w.writerow([p.name,p.stat().st_size,sha(p)])
    pack(root/'cfd_raw.zip',raw)
    # Keep the iteration record intact. This bundle excludes all unrelated files.
    history=[p for d in ('first_trial','drive_only','before_keeper') for p in (root/d).iterdir() if p.is_file()]
    pack(root/'iterations.zip',history+[root/f for f in ('check.py','inspection.log','drive-verification.txt','routing-test.txt')])
    pack(root/'sweep_data.zip',[root/f for f in ('wrap_envelope.csv','motion.csv','lock.csv','close_pairs.csv','routing.csv','with_keepers.csv','travel.csv','keeper_motion.csv','cartridge_pairs.csv','fixture_checks.csv','cord_routes.csv','descent_response.csv','descent_sensitivity.csv','shell_intervals.csv','stop_contact.csv') if (root/f).is_file()])
def local():
    paths=[p for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix.lower() in {'.md','.txt','.py','.fs','.npz','.csv','.log','.json','.html','.pdf','.svg','.png','.dxf','.yml'}]
    manifest=root/'file_integrity.csv'
    if manifest in paths:paths.remove(manifest)
    with manifest.open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f);w.writerow(['file','bytes','sha256'])
        for p in sorted(paths):w.writerow([p.relative_to(root).as_posix(),p.stat().st_size,sha(p)])
    pack(root.parent/'Astros - SG90 recovery.zip',paths+[manifest])
if __name__=='__main__':
    data()
    if 'local' in sys.argv:local()
