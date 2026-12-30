"""Geometry probes of the V5 routing STL for the lock study. Read-only. mm. Run: python -B measure.py"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import sys, math
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'Astros - SG90 recovery'/'servo-drive'/'review'))
from mesh import load, runs, swing      # no tri.cs server is started by these three
P = load(); S = P['Astros unibody']; A = P['Arm 01']; e = .013
def rr(p, u, L, t): return [(round(a, 3), round(b, 3)) for a, b in runs(p, u, L, t)]
def yline(x, z, t): return [(round(a-20, 2), round(b-20, 2)) for a, b in runs([x+e, -20, z+e], [0, 1, 0], 40, t)]
def bb(t): return t.reshape(-1, 3).min(0).round(3).tolist(), t.reshape(-1, 3).max(0).round(3).tolist()
for k in ('Arm 01', 'Lock plunger 01', 'Plug 01 A · nonmagnetic', 'Magnet 01 B', 'Pin capture 01', 'Pin seat 01', 'Pin 01', 'TPU 85A - Sole 01'):
    print(k, bb(P[k]))
print('\nLINES ALONG Y at pin axis (26,12.5) and at socket B folded (28,7.672)')
for k in ('Arm 01', 'Lock plunger 01', 'Plug 01 A · nonmagnetic', 'Magnet 01 B', 'Pin capture 01', 'Pin seat 01', 'Astros unibody'):
    print('  %-26s pin' % k, yline(26, 12.5, P[k]), ' B', yline(28, 7.672, P[k]))
print('\nsocket radius probes (offset in x from centre) on arm')
for d in (.7, .78, .82, 1.0, 1.15): print('  d', d, 'A', yline(26+d, 12.5, A), 'B', yline(28+d, 7.672, A))
print('\nhub outer radius from hinge, by direction, at y=-2.5')
for az in range(0, 360, 30):
    u = [math.cos(math.radians(az)), 0, math.sin(math.radians(az))]
    print('  %3d' % az, rr([28, -2.5+e, 10.5], u, 8, A))
print('\nshell near pin line: material along y for points round (26,12.5)')
for x, z in ((26, 12.5), (26, 13.6), (26, 11.4), (24.6, 12.5), (27.4, 12.5), (26, 15), (26, 17), (28, 14), (30.8, 12), (30.8, 8), (28, 5), (28, 3.5), (30, 4)):
    print('  (%.1f,%.1f) shell' % (x, z), yline(x, z, S), 'cup', yline(x, z, P['Pin capture 01']), 'seat', yline(x, z, P['Pin seat 01']))
open_arm = swing(A, 0, 135); sole = swing(P['TPU 85A - Sole 01'], 0, 135)
print('\nOPEN 135: arm bbox', bb(open_arm), '\n  sole bbox', bb(sole))
V = sole.reshape(-1, 3); zc = V[:, 2].min(); c = V[V[:, 2] < zc+.05]
print('  sole lowest z %.3f, contact x range %.2f..%.2f, hinge lever %.2f..%.2f' % (zc, c[:, 0].min(), c[:, 0].max(), c[:, 0].min()-28, c[:, 0].max()-28))
print('\nOPEN: vertical lines (z from 0) through arm, shell stop')
for x in (28, 29, 29.5, 30, 30.5, 31, 31.5, 32, 33, 35):
    print('  x%5.1f y0 arm' % x, rr([x, e, -5], [0, 0, 1], 30, open_arm), '(z+5) shell', rr([x, e, -5], [0, 0, 1], 60, S))
print('  beside the arm y=+/-3.1,3.5,5 shell vertical runs (z+5)')
for y in (3.1, 3.5, 4.5, 5.9, -3.5):
    for x in (29, 31): print('   x%d y%.1f' % (x, y), rr([x, y+e, -5], [0, 0, 1], 60, S))
print('\nwall radial runs near slot, az offset by y, z list')
for y in (0, 3.2, 3.6):
    for z in (3, 8, 12, 16, 20):
        print('  y%.1f z%2d' % (y, z), rr([20, y+e, z+e], [1, 0, 0], 15, S), '(x-20)')
