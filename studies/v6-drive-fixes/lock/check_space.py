"""Space checks for the chosen lock against the V5 routing STL. Read-only. mm. Run: python -B check_space.py"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'Astros - SG90 recovery'/'servo-drive'/'review'))
from mesh import load, runs, swing, split, rotz      # these do not start the tri.cs server
P = load(); e = .013
def pts(t, h=.8, cell=.25):
    v = split(t, h).reshape(-1, 3); return v[np.unique((v/cell).round().astype(int), axis=0, return_index=True)[1]]
F = {k: pts(t) for k, t in P.items()}   # surface points about every 0.4-0.8, thinned to one per 0.25 cell

def line(p, u, L):
    for k, t in P.items():
        r = runs(np.array(p)+e, u, L, t)
        if r: print('   %-26s' % k, r)
print('LOCK AXIS x26 z12.5 along +y from y=-20 (subtract 20)'); line([26, -20, 12.5], [0, 1, 0], 40)
print('HINGE AXIS x28 z10.5 along +y from y=-20 (subtract 20)'); line([28, -20, 10.5], [0, 1, 0], 40)

def inbox(name, lo, hi, clip=30.15):
    """which bodies have surface points in a station box (inside the bore), all three stations"""
    print(name, lo, hi)
    for k in range(3):
        hit = []
        for n, v in F.items():
            q = v@rotz(120*k); m = ((q > lo) & (q < hi)).all(1) & (np.hypot(q[:, 0], q[:, 1]) < clip)
            if m.any(): hit.append((n, int(m.sum()), q[m].min(0).round(2).tolist(), q[m].max(0).round(2).tolist()))
        print('  station', k+1, hit or 'EMPTY')
inbox('corner block to the wall', np.array([23.6, -19.5, 2.6]), np.array([31, -6.05, 14.9]))
inbox('cheek pad', np.array([23.6, -6.0, 2.6]), np.array([24.45, -3.3, 14.9]))
inbox('far cheek pad', np.array([23.6, 3.3, 2.6]), np.array([24.45, 6.0, 14.9]))
inbox('rod path, +y side', np.array([24.8, 6.05, 11.3]), np.array([27.2, 19, 13.7]))

from scipy.spatial import cKDTree
OLD = ('Magnet', 'Plug', 'Lock', 'Pin seat', 'Pin capture', 'Torsion')
def near(name, pts, skip, poses=(0,)):
    print(name)
    for n, v in F.items():
        if n.startswith(OLD+skip): continue
        T = cKDTree(v); b = min((T.query(swing(pts, 0, d) if d else pts)[0].min(), d) for d in poses)
        if b[0] < 6: print('   %-34s nearest %.2f at leg %d deg' % (n, *b))
g = np.mgrid[23.6:30.2:.4, -19.6:-5.9:.4, 2.6:15:.4].reshape(3, -1).T
g = g[np.hypot(g[:, 0], g[:, 1]) < 30.1]
near('CORNER BLOCK to everything but the shell and its own hinge pin', g, ('Astros unibody', 'Pin 01'))
print('   block volume about %.0f mm3' % (len(g)*.4**3))
GT = cKDTree(g); best = 99
for k in range(3):
    for d in range(0, 136, 5):
        m = GT.query(swing(F['Arm 0%d' % (k+1)], k, d))[0].min()
        if m < best: best, at = m, (k+1, d)
print('   block 01 to all three arms swung 0-135: nearest %.2f (arm %d at %d deg)' % (best, *at))
f = np.mgrid[23.6:24.5:.2, 3.3:6.05:.15, 2.6:15:.4].reshape(3, -1).T
near('FAR CHEEK PAD to everything but the shell', f, ('Astros unibody',))
print('   far pad to its own swinging arm: nearest %.2f' % min(cKDTree(f).query(swing(F['Arm 01'], 0, d))[0].min() for d in range(0, 136, 5)))
a = np.linspace(0, 2*np.pi, 64, endpoint=False)
sx, sz = 28+8**.5*np.cos(np.radians(268.5)), 10.5+8**.5*np.sin(np.radians(268.5))
boss = np.array([[sx+r*np.cos(t), y, sz+r*np.sin(t)] for t in a for r in (1.2, 1.8, 2.3) for y in np.linspace(-3, -.9, 8)])
near('HUB BOSS, swept 0-135', boss, ('Arm', 'TPU', 'Pin 0'), range(0, 136, 3))
S = F['Astros unibody']; stop = S[(S[:, 0] > 27) & (abs(S[:, 1]) < 2.9) & (S[:, 2] > 2.6) & (S[:, 2] < 5)]
b = min((cKDTree(stop).query(swing(boss, 0, d))[0].min(), d) for d in range(0, 136, 3)); print('   floor stop only: %.2f at %d deg' % b)

print('NEW BODY POINTS used by the script (inside which STL body)')
from mesh import inside
A = {'shell': (-31.1, 0, 49), 'arm': (28, 0, 25), 'servo': (-5, 0, 25), 'drum': (6, 0, 5.8), 'old pin': (26, -5, 12.5), 'old cup': (27.4, -9.9, 12.5), 'old seat': (27.4, -6.25, 12.5), 'magnet': (28, .3, 7.67), 'plug': (26, .3, 12.5)}
for n, p in A.items():
    for k in range(3 if n not in ('shell', 'servo', 'drum') else 1):
        q = np.array(p, float)@rotz(120*k).T; print('   %-9s %d' % (n, k+1), [b for b, t in P.items() if inside(q, t)[0]])
print('CROSS KEEPER FILTER: size across the corners of each body in the studio frame (leg 1, 2, 3). Limit in the script 11')
kp = {'keeper': ((16.05, 24.5), 1.0), 'spring': ((18.65, 21.1), .87), 'bushing': ((18, 18.6), 1.1), 'capture with barrel': ((18, 28.25), 2.25)}
for n, ((x0, x1), r) in kp.items():
    out = []
    for k in range(3):
        c, s_ = abs(np.cos(np.radians(120*k))), abs(np.sin(np.radians(120*k))); L = x1-x0
        if n == 'capture with barrel': dx, dy = P['Pin capture 01'].reshape(-1, 3)[:, 1].min(), P['Pin capture 01'].reshape(-1, 3)[:, 1].max(); w = dy-dx; out.append(np.hypot(np.hypot(L*c+w*s_, L*s_+w*c), 2*r))
        else: out.append(np.hypot(np.hypot(L*c+2*r*s_, L*s_+2*r*c), 2*r))
    print('   %-20s' % n, np.round(out, 2))
print('HINGE PIN HOLE: is the wall solid at (28, 13.4, 10.5)?', [[b for b, t in P.items() if inside(np.array([28, 13.4, 10.5])@rotz(120*k).T, t)[0]] for k in range(3)])
o = swing(P['Arm 01'], 0, 135)
print('LOCK LINE through the arm at 133.5 deg:', [(round(x-20, 2), round(y-20, 2)) for x, y in runs(np.array([26, -20, 12.5])+e, [0, 1, 0], 40, swing(P['Arm 01'], 0, 133.5))])