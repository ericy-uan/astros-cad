"""Independent fit check of AstrosLockPin.fs defaults against the V5 routing STL export.
Sizes are copied from the .fs file, not from design.md. Units mm. Part 1: bodies and points."""
import sys, math
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'Astros - SG90 recovery'/'servo-drive'/'review'))
import mesh as M

P = M.load(ROOT/'Astros - SG90 recovery'/'exports'/'Astros V5 routing.zip')
P = {k.replace('SG90 - ', ''): v for k, v in P.items()}

def spot(k, p):
    return np.asarray(p, float) @ M.rotz(120*k).T
def local(k, t):
    return t @ M.rotz(120*k)

def inside(p, t):
    p = np.atleast_2d(p)
    lo, hi = t.reshape(-1, 3).min(0)-1e-6, t.reshape(-1, 3).max(0)+1e-6
    out = np.zeros(len(p), bool)
    idx = np.where(((p >= lo) & (p <= hi)).all(1))[0]
    if len(idx):
        out[idx] = M.inside(p[idx], t)
    return out

def hits(p):
    return [n for n, t in P.items() if 'Surface' not in n and inside(p, t)[0]]

if __name__ == '__main__':
    print('--- bounding boxes in leg frame k (min / max) ---')
    for n in sorted(P):
        k = 0
        for i, s in enumerate(('01', '02', '03')):
            if s in n: k = i
        v = local(k, P[n]).reshape(-1, 3)
        c = (v.min(0)+v.max(0))/2
        print('%-40s %s %s span %.2f' % (n, v.min(0).round(2), v.max(0).round(2), np.linalg.norm(np.ptp(v, axis=0))))
    print('--- body finding points ---')
    pts = [('shell', 0, (-31.1, 0, 49)), ('servo', 0, (-5, 0, 25)), ('drum', 0, (6, 0, 5.8))]
    for k in range(3):
        pts += [('arm', k, (28, 0, 25)), ('plunger', k, (26, -5, 12.5)), ('seat', k, (27.4, -6.25, 12.5)),
                ('capture', k, (27.4, -9.9, 12.5)), ('magnet', k, (28, 0.3, 7.67)), ('plug', k, (26, 0.3, 12.5)),
                ('magnet_y1.5', k, (28, 1.5, 7.67))]
    for title, k, p in pts:
        print(title, k+1, p, hits(spot(k, p)))
    print('--- keeperParts window on STL bodies (world bbox centre, as the FS does) ---')
    for k in range(3):
        a = math.radians(120*k); found = []
        for n, t in P.items():
            v = t.reshape(-1, 3); c = (v.min(0)+v.max(0))/2; span = np.linalg.norm(np.ptp(v, axis=0))
            o = c[0]*math.cos(a)+c[1]*math.sin(a); ac = -c[0]*math.sin(a)+c[1]*math.cos(a)
            if span < 12 and 16.5 < o < 24.9 and -9.5 < ac < -6.7 and 10.9 < c[2] < 14.1:
                found.append((n, round(o, 2), round(ac, 2), round(c[2], 2), round(span, 2)))
        print(k+1, found)
