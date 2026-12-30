"""HISTORY: tests the first version (two front feet, doorway, older loads). Final: support_sizing.py, check_fit.py.
Samples points in the new solids and tests them against the V5 part STLs, then slides the drum in.
Run: python -B check_geometry.py    Point sampling only: it can miss an overlap thinner than about 0.3 mm.
The authority is the evCollision report printed by AstrosDrumSupport.fs in Onshape."""
import sys, math
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'Astros - SG90 recovery' / 'servo-drive' / 'review'))
from mesh import load, inside, split, swing, runs

P = load(); rng = np.random.default_rng(1)
key = lambda s: next(k for k in P if s in k)
DRUM, HORN, CRADLE, MOTOR, SHELL = map(key, ('Common shaft', 'Horn insert', 'Floor cradle', 'Motor envelope', 'unibody'))
B0, LEDGE = 11.2, 20.0        # boss face and ledge top, nominal


def block(a, b, n=1500):
    return rng.uniform(a, b, (n, 3))


def rod(r, z0, z1, n=1500):
    a, q = rng.uniform(0, 2 * np.pi, n), r * np.sqrt(rng.uniform(0, 1, n))
    return np.c_[q * np.cos(a), q * np.sin(a), rng.uniform(z0, z1, n)]


e = 0.02
NEW = {
    'servo case': (block((-16.6, -5.9, B0 + 4.5), (5.6, 5.9, B0 + 27.2 - e), 4000), {MOTOR}),
    'servo ears': (block((-21.6, -5.9, LEDGE), (10.6, 5.9, LEDGE + 2.5)), {MOTOR}),
    'servo boss': (rod(5.4, B0, B0 + 5), {MOTOR}),
    'servo spline': (rod(2.4, B0 - 3.2, B0), {MOTOR, HORN}),
    'horn hub': (rod(3.5, 7.4 + e, 10.9), {HORN, MOTOR}),
    'horn arms': (block((-7.8, -2.4, 7.4 + e), (7.8, 2.4, 8.9)), {HORN}),
    'ledge -X': (block((-22, -6.5, 14), (-17.3, 6.5, LEDGE)), {MOTOR, CRADLE}),
    'ledge +X': (block((6.3, -6.5, 14), (11, 6.5, LEDGE)), {MOTOR, CRADLE}),
    'front foot +Y': (block((10, 5, 2.5 + e), (13, 8.5, 10.4)), {CRADLE}),
    'front foot -Y': (block((10, -8.5, 2.5 + e), (13, -5, 10.4)), {CRADLE}),
}


def hits(pts, tri):
    lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
    p = pts[((pts > lo) & (pts < hi)).all(1)]
    return int(inside(p, tri).sum()) if len(p) else 0


print('1 NEW SOLIDS AGAINST PRESENT PARTS (replaced or joined parts skipped)')
legs = [(k, int(k.split('0')[1][0]) - 1) for k in P if k.startswith('Arm') or 'Sole' in k]
for name, (pts, skip) in NEW.items():
    bad = {k: h for k, v in P.items() if k not in skip and (h := hits(pts, v))}
    for ang in (45, 90, 135):
        for k, n in legs:
            h = hits(pts, swing(P[k], n, ang))
            if h: bad[k + ' at %d' % ang] = h
    print('  %-14s' % name, bad or 'clear, arms at 0/45/90/135 too')

print('2 CORD 01 PASSES THE +Y FRONT FOOT')
t = P[key('Tendon folded 01')]
for x in (10, 11.5, 13):
    r = runs([x, -3, 5.8003], [0, 1, 0], 12, t)
    print('  x%.1f cord y %.2f to %.2f, foot starts y5: gap %.2f' % (x, r[0][0] - 3, r[0][1] - 3, 5 - (r[0][1] - 3)))

print('3 DRUM + HORN SLID IN, servo out, cradle with feet already glued')
# Worst case: drum with a lower lip, r8 and 6.8 high, 7.9 with the horn. Down beside the cradle at +Y, then under it.
skip = {DRUM, HORN, MOTOR} | {k for k in P if 'Tendon' in k}
cloud = {}
for k, v in P.items():
    if k in skip: continue
    lo, hi = v.min(1), v.max(1)   # triangles that reach into the slide path region only
    v = v[(hi[:, 1] > -10) & (lo[:, 2] < 68) & (hi[:, 0] > -14)]
    if len(v):
        q = split(v, 0.8).reshape(-1, 3)
        q = q[(q[:, 0] > -14) & (q[:, 0] < 27) & (q[:, 1] > -10) & (q[:, 2] < 68)]
        if len(q): cloud[k] = np.unique(q.round(2), axis=0)
feet = np.concatenate([block((10, 5, 2.5), (13, 8.5, 10.4)), block((10, -8.5, 2.5), (13, -5, 10.4))])
cloud['front feet'] = feet
q = cloud[CRADLE]      # doorway X-4.5..5.5 in the +Y wall, up to Z12.4
q = q[~((q[:, 0] > -4.5) & (q[:, 0] < 5.5) & (q[:, 1] > 6) & (q[:, 2] < 12.4))]
cloud[CRADLE] = np.concatenate([q, block((-4.5, 6.5, 12.4), (5.5, 8.5, 12.5))])


def gap(c, z0, z1):
    best = (99., '')
    for k, q in cloud.items():
        for r, a, b in ((8.0, z0, z0 + 6.8), (3.5, z0, z1)):
            rad = np.hypot(q[:, 0] - c[0], q[:, 1] - c[1]) - r
            dz = np.maximum(np.maximum(a - q[:, 2], q[:, 2] - b), 0)
            d = np.where(dz > 0, np.hypot(np.maximum(rad, 0), dz), rad).min()
            if d < best[0]: best = (float(d), k)
    return best


worst = (99., '')
for z in np.arange(60, 3.0, -1.0): worst = min(worst, gap((4, 17), z, z + 7.9))
print('  lowering at x4 y17:   least gap %.2f to %s' % worst)
worst = (99., '')
for s in np.linspace(0, 1, 60):
    # diagonal to x1 y8 first, then to the axis; carried at Z3.0, 0.5 above the floor
    c = (4 - 3 * s / .5, 17 - 9 * s / .5) if s < .5 else (1 - (s - .5) * 2, 8 - 8 * (s - .5) * 2)
    worst = min(worst, gap(c, 3.0, 10.9))
print('  sliding in at Z3.0:   least gap %.2f to %s' % worst)

print('4 TEST POINTS USED BY THE FEATURE SCRIPT')
for k, p in ((SHELL, (8, 0, 1.25)), (DRUM, (0, 5, 4.8)), (HORN, (3, 0, 8.7)), (CRADLE, (-24, 0, 5)), (MOTOR, (-5, 0, 25)), (key('Arm 01'), (28, 0, 25))):
    own = [n for n, v in P.items() if inside(np.array([p], float) + [1e-4, 2e-4, 0], v)[0]]
    print('  ', p, '->', own, 'OK' if own == [k] else 'WRONG')
