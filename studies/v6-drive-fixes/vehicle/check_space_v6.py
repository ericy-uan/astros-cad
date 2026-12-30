"""Do the strip and battery spaces miss the other parts? Run:  python check_space_v6.py
Reads the V5 routing STL export (read only). Writes check_space_v6.txt. Lengths mm.
Surfaces are sampled about every 0.4, so gaps are good to about 0.1. Gap 0.00 means touching or overlapping.
The catch bracket is NOT in the export. Its box comes from the stow job's DRAFT of 29 Dec 2026
(stow/check_fit.py: X21.4 to 25.4 plus feet, Y +-7, Z36.8 to 43.2). Run again if that job changes it.
Not in any file, so NOT checked: spine, plates, boards, wiring, screw heads.
"""
import os, sys, zipfile
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'   # some NumPy installs crash without this
import numpy as np
import mass_v6 as m
H = .4
def sample(t):
    """points on the triangles; the longest edge is halved until it is under H (light on memory)"""
    out = []
    while len(t):
        e = np.linalg.norm(t-np.roll(t, -1, 1), axis=2); big = e.max(1) > H
        out.append(t[~big].reshape(-1, 3)); t = t[big]
        if not len(t): break
        i = e[big].argmax(1); r = np.arange(len(t)); a, b, c = t[r, i], t[r, (i+1) % 3], t[r, (i+2) % 3]; mid = (a+b)/2
        t = np.concatenate([np.stack([a, mid, c], 1), np.stack([mid, b, c], 1)])
    return np.concatenate(out)
def block(lo, hi):
    ax = [np.linspace(a, b, max(2, int(np.ceil((b-a)/H))+1)) for a, b in zip(lo, hi)]
    return np.stack(np.meshgrid(*ax), -1).reshape(-1, 3)
def gap(p, lo, hi):
    lo, hi = np.array(lo), np.array(hi)
    return float(np.linalg.norm(np.maximum(np.maximum(lo-p, p-hi), 0), axis=1).min())
P = {}
with zipfile.ZipFile(m.ZIP) as z:
    for k in z.namelist():
        if k.endswith('.stl') and 'Surface' not in k: P[k.split('gear - ')[-1][:-4]] = m.stl(z.read(k))
for i in range(3):
    a = np.radians(120*i); R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    b = np.concatenate([block((21.4, -7, 36.8), (25.4, 7, 43.2)), block((21.4, 3.6, 36.8), (29.88, 7, 43.2)), block((21.4, -7, 36.8), (29.88, -3.6, 43.2))])
    P['CATCH bracket %d (draft)' % (i+1)] = b@R.T
CASES = [('strip, 80 long (chosen)', (-12.5, -14.5, 22), (12.5, -9.5, 102)),
         ('second strip outside it, Z47 to 102, 55 long (chosen)', (-12.5, -19.5, 47), (12.5, -14.5, 102)),
         ('REJECTED second strip, full 80 long', (-12.5, -19.5, 22), (12.5, -14.5, 102)),
         ('battery 1200, X-13.5 to 21.5 (chosen)', (-13.5, 9.5, 22), (21.5, 15, 84)),
         ('REJECTED battery centred, X-17.5 to 17.5', (-17.5, 9.5, 22), (17.5, 15, 84)),
         ('REJECTED battery 2000 mAh, 36 x 7.5 x 60 (size assumed)', (-13.5, 9.5, 22), (22.5, 17, 82))]
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); out = []
    G = {}   # 100 triangles at a time, so little memory is needed
    for k, p in P.items():
        parts = [p] if p.ndim == 2 else (sample(p[i:i+100]) for i in range(0, len(p), 100))
        for q in parts:
            for n, lo, hi in CASES: G[n, k] = min(G.get((n, k), 1e9), gap(q, lo, hi))
    for n, lo, hi in CASES:
        d = sorted((G[n, k], k) for k in P)
        out.append(n+'\n   '+', '.join('%s %.2f' % (k, g) for g, k in d[:7]))
    print('\n'.join(out)); (m.HERE/'check_space_v6.txt').write_text('\n'.join(out)+'\n', encoding='utf-8')
