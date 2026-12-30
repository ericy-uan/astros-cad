"""Measure drum, horn insert, cradle, motor envelope and floor from the V5 routing STL export. mm.
Run: python -B measure.py   (reads the zip only, writes nothing)."""
import os, sys, math
os.environ['OMP_NUM_THREADS'] = '2'; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'Astros - SG90 recovery' / 'servo-drive' / 'review'))
from mesh import load, runs, rotz   # load/runs only; tri.cs is not built

P = load(); e = .013
get = lambda s: next(v for k, v in P.items() if s in k)
D, H, C, M, S = get('Common shaft'), get('Horn insert'), get('Floor cradle'), get('Motor envelope'), get('unibody')
for n, t in (('shaft', D), ('horn', H), ('cradle', C), ('motor', M)):
    lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
    vol = np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6
    print(n, 'min', lo.round(3), 'max', hi.round(3), 'vol mm3', round(vol, 1))
print('\nAxis line (x,y)=(0,0): solid z runs')
for n, t in (('shaft', D), ('horn', H), ('floor/shell', S), ('cradle', C), ('motor', M)):
    print(' ', n, [(round(a-1, 2), round(b-1, 2)) for a, b in runs([e, e/2, -1], [0, 0, 1], 40, t)])
for n, t in (('shaft', D), ('horn', H)):
    print('\n' + n, 'radial solid runs (r from axis) by z and azimuth')
    zs = np.arange(t[..., 2].min()+.15, t[..., 2].max(), .4)
    for z in zs:
        print('  z%5.2f' % z, {az: runs([0, 0, z+e/3], rotz(az+.07)@[1, 0, 0], 12, t) for az in (0, 45, 90, 135, 180, 270)})
print('\nHorn section at mid height: azimuthal solid arcs at radius')
zm = (H[..., 2].min()+H[..., 2].max())/2
for z in (H[..., 2].min()+.3, zm, H[..., 2].max()-.3):
    for r in (1, 2, 3, 4, 5, 6, 7):
        a = np.arange(0, 360, 2.)
        m = [bool(runs([r*math.cos(math.radians(x)), r*math.sin(math.radians(x)), -1], [0, 0, 1], 40, H)) and
             any(lo-1 <= z <= hi-1 for lo, hi in runs([r*math.cos(math.radians(x))+e/5, r*math.sin(math.radians(x)), -1], [0, 0, 1], 40, H)) for x in a]
        if any(m): print('  z%.2f r%d solid %d of 360 deg' % (z, r, 2*sum(m)))
print('\nCradle: vertical solid z runs on a grid')
for x in (-25, -22, -18, -12, -6, 0, 6, 9, 12):
    print('  x%4d' % x, {y: [(round(a-1, 2), round(b-1, 2)) for a, b in runs([x+e, y+e, -1], [0, 0, 1], 40, C)] for y in (0, 3, 6.4, 7.6, 8.2)})
print('\nFloor under axis region: shell z runs')
for x, y in ((0, 0), (1.5, 0), (3, 0), (5, 0), (8, 0)):
    print('  ', (x, y), [(round(a-1, 2), round(b-1, 2)) for a, b in runs([x+e, y+e, -1], [0, 0, 1], 12, S)])
print('\nShaft min z', D[..., 2].min().round(3), ' floor top 2.5 -> gap', round(float(D[..., 2].min())-2.5, 3))
