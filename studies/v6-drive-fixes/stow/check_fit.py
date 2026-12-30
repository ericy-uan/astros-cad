"""FIT check of AstrosStowCatch.fs, final version (grown from check_fit_checker.py). Writes check_fit.txt.
Rebuilds the new parts against the V5 export STLs. mm, deg. numpy + scipy, one thread.
All new-part sizes are parsed from the defaults map in the .fs file; geometry is rebuilt as in numbers()/buildBracket().
Run: python check_fit.py. About 3 minutes.
"""
import os
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[_v] = '1'
import re, sys, zipfile
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

here = Path(__file__).resolve().parent
_out = open(here/'check_fit.txt', 'w', encoding='utf8')
def print(*a):
    line = ' '.join(str(x) for x in a); sys.stdout.write(line.encode('ascii', 'replace').decode()+'\n'); sys.stdout.flush(); _out.write(line+'\n'); _out.flush()
fs = (here/'AstrosStowCatch.fs').read_text(encoding='utf8')
tail = fs[fs.index('}, { "makeBrackets"'):]
F = {k: float(v) for k, v in re.findall(r'"(\w+)" : ([\d.]+) \* millimeter', tail)}
z, high, skin, tape, rec = F['catchHeight'], F['bracketHeight'], F['skin'], F['tape'], F['recess']
rim, cheek, glue, cor = F['rim'], F['cheekWidth'], F['glue'], F['corner']
SD, ST, AD, AT, sfit, afit = F['shellMagnetDiameter'], F['shellMagnetThickness'], F['armMagnetDiameter'], F['armMagnetThickness'], F['shellFit'], F['armFit']
armFace, armW, bore = F['armFace'], F['armWidth'], F['shellBore']
gapY = armW/2+F['sideGap']; face = armFace-tape; back = face-skin-ST-rim; half = gapY+cheek; z0, z1 = z-high/2, z+high/2
print('parsed: face %.2f back %.2f gapY %.2f half %.2f z %.1f..%.1f gap %.2f' % (face, back, gapY, half, z0, z1, skin+tape+rec))

def stl(b):
    n = int.from_bytes(b[80:84], 'little')
    return np.frombuffer(b, np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]), offset=84, count=n)['v'].reshape(-1, 3, 3).astype(float)
with zipfile.ZipFile(here.parents[1]/'Astros - SG90 recovery'/'exports'/'Astros V5 routing.zip') as Z:
    P = {Path(k).stem.split('gear - ')[-1]: stl(Z.read(k)) for k in Z.namelist() if k.endswith('.stl') and 'Surface' not in k}

def rotz(k):
    a = np.radians(120*k); return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
def swing(p, deg):
    a = np.radians(deg); q = p.copy(); x, zz = p[..., 0]-F['hingeX'], p[..., 2]-F['hingeZ']
    q[..., 0] = F['hingeX']+x*np.cos(a)+zz*np.sin(a); q[..., 2] = F['hingeZ']-x*np.sin(a)+zz*np.cos(a); return q

# ---------- ray parity ----------
def inside(pts, t):
    pts = np.atleast_2d(pts); lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
    cand = np.where(((pts > lo) & (pts < hi)).all(1))[0]; res = np.zeros(len(pts), bool)
    if not len(cand): return res
    votes = np.zeros(len(cand), int)
    for d in ([.5377, .2113, .8165], [-.6123, .7011, .3654], [.1234, -.9012, -.4155]):
        d = np.array(d); d /= np.linalg.norm(d)
        a = t[:, 0]; e1 = t[:, 1]-a; e2 = t[:, 2]-a; h = np.cross(d, e2); det = (e1*h).sum(1); ok = np.abs(det) > 1e-12
        a, e1, e2, h, det = a[ok], e1[ok], e2[ok], h[ok], det[ok]
        for i in range(0, len(cand), 40):
            s = pts[cand[i:i+40]][:, None, :]-a; u = (s*h).sum(2)/det; q = np.cross(s, e1); v = (q@d)/det; tt = (q*e2).sum(2)/det
            votes[i:i+40] += (((u >= 0) & (v >= 0) & (u+v <= 1) & (tt > 0)).sum(1) % 2)
    res[cand] = votes >= 2
    return res

# ---------- distance ----------
def near_tris(t, lo, hi):
    return t[((t.max(1) >= np.array(lo)) & (t.min(1) <= np.array(hi))).all(1)]
def split(t, h):
    done = []
    while len(t):
        e = np.linalg.norm(t-np.roll(t, -1, 1), axis=2); big = e.max(1) > h
        done.append(t[~big]); t = t[big]
        if not len(t): break
        i = e[big].argmax(1); r = np.arange(len(t)); a, b, c = t[r, i], t[r, (i+1) % 3], t[r, (i+2) % 3]; m = (a+b)/2
        t = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)])
    return np.concatenate(done) if done else np.zeros((0, 3, 3))
def ptri(p, t):
    """exact point-triangle distance, p (n,1,3), t (n,k,3,3)"""
    a, b, c = t[..., 0, :], t[..., 1, :], t[..., 2, :]
    nrm = np.cross(b-a, c-a); nn = np.maximum((nrm*nrm).sum(-1), 1e-20)
    h = ((p-a)*nrm).sum(-1)/nn; proj = p-h[..., None]*nrm
    ins = np.ones(h.shape, bool); best = np.full(h.shape, np.inf)
    for u, v in ((a, b), (b, c), (c, a)):
        ins &= (np.cross(v-u, proj-u)*nrm).sum(-1) >= 0
        e = v-u; s = np.clip(((p-u)*e).sum(-1)/np.maximum((e*e).sum(-1), 1e-20), 0, 1)
        best = np.minimum(best, np.linalg.norm(p-u-s[..., None]*e, axis=-1))
    return np.where(ins, np.abs(h)*np.sqrt(nn), best)
class Mesh:
    def __init__(s, t):
        s.raw = t; s.t = split(t, 1.2); s.tree = cKDTree(s.t.mean(1))
    def dist(s, pts, cut=8.0):
        """min distance from point set to the surface (exact per point for near ones)"""
        d, _ = s.tree.query(pts, 1); near = pts[d < d.min()+1.6]
        k = min(48, len(s.t)); _, i = s.tree.query(near, k); i = i.reshape(len(near), -1)
        return float(ptri(near[:, None, :], s.t[i]).min())

# ---------- the new parts, frame of leg 01 ----------
def in_bracket(p, grow=0.0):
    x, y, zz = p[:, 0], p[:, 1], p[:, 2]; e = 1e-7
    m = (x > back-grow+e) & (x < bore+2+grow) & (np.abs(y) < half+grow-e) & (zz > z0-grow+e) & (zz < z1+grow-e)
    m &= np.hypot(x, y) < bore-glue+grow-e
    m &= ~((x > face+grow) & (np.abs(y) < gapY-grow) & (x < bore+4))
    m &= ~((np.hypot(y, zz-z) < (SD+sfit)/2-grow) & (x < face-skin-grow) & (x > back-1))
    m &= ((x-back)+(half-np.abs(y))) > cor-grow*np.sqrt(2)+e
    return m
def bracket_surface(h=0.2):
    """grid points that are inside the solid and have an outside neighbour, refined by bisection onto the surface"""
    g = [np.arange(lo-h, hi+h*1.5, h) for lo, hi in ((back, bore), (-half, half), (z0, z1))]
    P3 = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 3)+[0.0131, 0.0071, 0.0037]
    m = in_bracket(P3); pin = P3[m]; out = []
    for ax in range(3):
        for s in (-1, 1):
            q = pin.copy(); q[:, ax] += s*h; sel = ~in_bracket(q); a, b = pin[sel], q[sel]
            for _ in range(12):
                c = (a+b)/2; k = in_bracket(c)[:, None]; a = np.where(k, c, a); b = np.where(k, b, c)
            out.append(a)
    return np.concatenate(out)
B = bracket_surface()
vol_h = 0.1
gx = [np.arange(lo+vol_h/2, hi, vol_h) for lo, hi in ((back, bore), (-half, half), (z0, z1))]
vol = sum(in_bracket(np.stack(np.meshgrid(gx[0], gx[1], [zz], indexing='ij'), -1).reshape(-1, 3)).sum() for zz in gx[2])*vol_h**3
print('bracket volume %.1f mm3 (%.2f g PETG), surface samples %d' % (vol, vol*1.27e-3, len(B)))
def disc_surface(x0, x1, r, h=0.15):
    a = np.linspace(0, 2*np.pi, int(2*np.pi*r/h)+1)[:-1]
    side = [[x, r*np.cos(t), z+r*np.sin(t)] for x in np.linspace(x0, x1, int((x1-x0)/h)+2) for t in a]
    ends = [[x, q*np.cos(t), z+q*np.sin(t)] for x in (x0, x1) for q in np.arange(0, r, h) for t in a]
    return np.array(side+ends)
SM = disc_surface(face-skin-ST, face-skin, SD/2); AM = disc_surface(armFace+rec, armFace+rec+AT, AD/2)

# ---------- body-finding points ----------
print('\n=== body-finding points (all meshes that contain each) ===')
def who(pt):
    hits = []
    for n, t in P.items():
        if inside(pt, t)[0]: hits.append('%s (depth %.2f)' % (n, Mesh(t).dist(np.atleast_2d(pt))))
    return hits
for k in range(3):
    for nm, p in (('arm', (28, 0, 25)), ('sole', (29.5, 0, 44.5)), ('spring', (27.2, -4, 10.5)), ('pin', (28, 4.5, 10.5))):
        print(' k%d %-6s %s' % (k, nm, who(rotz(k)@np.array(p, float))))
for nm, p in (('shell', (-31.1, 0, 49)), ('servo', (-5, 0, 25)), ('drum', (6, 0, 5.8))):
    print(' %-9s %s' % (nm, who(np.array(p, float))))

# ---------- leg sweep ----------
SKIP = False
angles = sorted(set([0, .25, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 8, 9]+list(range(0, 136, 5))))
Bd = bracket_surface(0.3)
print('\n=== sweep 0..135 (%d poses); gaps nominal; print-print gap with 0.15 growth = nominal-0.30 ===' % len(angles))
def head_surface():
    a = np.linspace(0, 2*np.pi, 97)
    return np.array([[x, r*np.cos(t), 33.9+r*np.sin(t)] for x in np.linspace(23.9, 25.5, 12) for r in (0, 1, 1.6, 2) for t in a])
HEAD = head_surface()
for k in range(0 if SKIP else 3):
    R = rotz(k)
    for label, name in (('arm', 'Arm 0%d' % (k+1)), ('sole', 'TPU 85A - Sole 0%d' % (k+1))):
        loc = P[name]@R; M = Mesh(loc)
        ls = split(loc, 0.3).reshape(-1, 3); ls = np.unique(ls.round(3), axis=0)
        best = (9e9, 0); bm = (9e9, 0); over = []; overg = []
        for d in angles:
            Bq = swing(Bd, -d)          # bracket in the un-swung leg frame
            lp = swing(ls, d)
            # a crossing puts leg samples inside the bracket; full containment is checked at the folded pose
            n_in = int(in_bracket(lp).sum())+(int(inside(Bq, loc).sum()) if d == 0 else 0)
            if n_in: over.append((d, n_in))
            g = M.dist(Bq)
            if g < best[0]: best = (g, d)
        print(' bracket %d x %-4s min gap %.3f at %s deg; overlaps %s' % (k+1, label, best[0], best[1], over[:6] or 'none'))
    hg = min((float(cKDTree(B).query(swing(HEAD, d))[0].min()), d) for d in np.arange(0, 135.01, .25))
    hov = [d for d in np.arange(0, 135.01, .25) if in_bracket(swing(HEAD, d)).any()]
    if k == 0: print(' bracket x cords clamp screw head (dia4, Z33.9) min %.2f at %.2f deg, overlap %s' % (hg[0], hg[1], hov[:3] or 'none'))
    # arm magnet against bracket, shell
    bt = cKDTree(B)
    g = min((float(bt.query(swing(AM, d))[0].min()), d) for d in angles)
    full = P['Astros unibody']@R; shell = Mesh(near_tris(full, [12, -18, -1], [34, 18, 62]))   # the part near this leg is enough for distances
    s = min((shell.dist(swing(AM, d)), d) for d in angles)
    sin = [d for d in angles if inside(swing(AM, d), full).any()]
    print(' arm magnet %d x bracket min %.3f at %s deg; x shell min %.3f at %s deg, overlap %s' % (k+1, g[0], g[1], s[0], s[1], sin[:3] or 'none'))

print('\n=== fixed parts: bracket and shell magnet against every other STL (folded pose), per station ===')
for k in range(3):
    R = rotz(k); res = []
    skip = ('Arm 0%d' % (k+1), 'TPU 85A - Sole 0%d' % (k+1))
    for n, t in P.items():
        if n in skip: continue
        loc = t@R; lo, hi = loc.reshape(-1, 3).min(0), loc.reshape(-1, 3).max(0)
        if np.linalg.norm(np.maximum(np.maximum(lo-[bore, half, z1], [back, -half, z0]-hi), 0)) > 15: continue
        cl = near_tris(loc, [back-10, -half-10, z0-10], [bore+4, half+10, z1+10])
        if not len(cl): continue
        M = Mesh(cl); ov = int(inside(B, loc).sum()); v = split(near_tris(cl, [back-1, -half-1, z0-1], [bore+1, half+1, z1+1]), .4).reshape(-1, 3); ov += int(in_bracket(v).sum()) if len(v) else 0
        res.append((M.dist(B), n, ov))
        if n == 'Astros unibody':
            print(' station %d shell magnet x shell gap %.3f, overlap points %d' % (k+1, M.dist(SM), int(inside(SM, loc).sum())))
            sb = M.dist(B[(np.hypot(B[:, 0], B[:, 1]) > bore-glue-0.05)])
            print(' station %d bracket feet to bore %.3f' % (k+1, sb))
    print(' station %d:' % (k+1), '; '.join('%s %.2f%s' % (n, g, ' OVERLAP %d' % o if o else '') for g, n, o in sorted(res)[:4]))

print('\n=== arm pocket inside the arm mesh, web to other surfaces ===')
for k in range(3):
    loc = P['Arm 0%d' % (k+1)]@rotz(k); r = (AD+afit)/2
    a = np.linspace(0, 2*np.pi, 181)[:-1]
    side = np.array([[x, r*np.cos(t), z+r*np.sin(t)] for x in np.linspace(armFace+.02, armFace+rec+AT, 25) for t in a])
    endp = np.array([[armFace+rec+AT, q*np.cos(t), z+q*np.sin(t)] for q in np.arange(0, r+.01, .1) for t in a])
    pts = np.concatenate([side, endp])
    ok = inside(pts+[1e-4, 2e-4, 3e-4], loc)
    keep = loc[~(np.abs(loc[:, :, 0]-armFace) < 0.02).all(1)]
    print(' arm %d: pocket surface points inside arm %d of %d; min web to any surface except inner face %.3f' % (k+1, ok.sum(), len(pts), Mesh(keep).dist(pts[pts[:, 0] > armFace+0.9])))
print('pocket volume expected %.2f mm3' % (np.pi*((AD+afit)/2)**2*(rec+AT)))

print('\n=== hinge pin ===')
for k in range(3):
    v = (P['Pin 0%d' % (k+1)]@rotz(k)).reshape(-1, 3); r = np.hypot(v[:, 0]-28, v[:, 2]-10.5)
    lv = sorted(set((round(float(y), 2), round(float(q), 2)) for y, q in zip(v[:, 1], r)))
    print(' pin %d y %.3f..%.3f  (y,r) levels %s' % (k+1, v[:, 1].min(), v[:, 1].max(), lv))
    sp = [n for n in P if n.startswith('Torsion') and inside(rotz(k)@np.array([27.2, -4, 10.5]), P[n])[0]]
    print(' spring at station', k+1, sp)

print('\n=== slide the bracket in from the top (z offset 0..70) ===')
for k in range(3):
    R = rotz(k); bad = []
    for n, t in P.items():
        if 'lid' in n: continue
        loc = near_tris(t@R, [back-1, -half-1, z0-1], [bore+1, half+1, 112])
        if not len(loc): continue
        v = split(loc, .45).reshape(-1, 3)
        v = v[(v[:, 0] > back-.1) & (v[:, 0] < bore+.1) & (np.abs(v[:, 1]) < half+.1)]
        for off in np.arange(0.5, 70, 0.5):
            c = int(in_bracket(v-[0, 0, off]).sum())
            if c: bad.append((n, float(off), c)); break
    print(' station %d blocked by: %s' % (k+1, bad or 'nothing'))

print('\n=== battery / strip as now in vehicle/design.md (plan view, bracket with sloped corners) ===')
plan = B[np.abs(B[:, 2]-z1) < .25]
for nm, lo, hi in (('battery X-13.5..21.5', (-13.5, 9.5), (21.5, 15)), ('steel strip', (-12.5, -14.5), (12.5, -9.5))):
    for k in range(3):
        g = plan@rotz(k).T; d = np.linalg.norm(np.maximum(np.maximum(np.array(lo)-g[:, :2], g[:, :2]-np.array(hi)), 0), axis=1).min()
        if d < 6: print(' %s to bracket %d: %.2f (with 0.15 bracket growth %.2f)' % (nm, k+1, d, d-.15))

print('\n=== thicker skins: back face moves inwards; plan view against battery, strip and lead saddle ===')
for sk in (1.6, 1.8, 2.0):
    bk = face-sk-ST-rim; keep = back; back = bk; Bs = bracket_surface(); back = keep; pl = Bs[np.abs(Bs[:, 2]-z1) < .25]
    r = []
    for nm, lo, hi, k in (('battery to bracket 2', (-13.5, 9.5), (21.5, 15), 1), ('steel strip to bracket 3', (-12.5, -14.5), (12.5, -9.5), 2)):
        g = pl@rotz(k).T; r.append('%s %.2f' % (nm, np.linalg.norm(np.maximum(np.maximum(np.array(lo)-g[:, :2], g[:, :2]-np.array(hi)), 0), axis=1).min()))
    print(' skin %.1f: back X%.1f, %s, servo lead saddle (X19.8, leg 1) %.2f' % (sk, bk, ', '.join(r), bk-19.8))
print(' foot outer corner lies %.1f deg from the leg line' % np.degrees(np.arctan2(half, np.sqrt((bore-glue)**2-half**2))))
_out.close()
