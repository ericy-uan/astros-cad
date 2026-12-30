"""Makes two fit coupons for the hinge as STL files. Run:  python make_coupons.py
fork  : 6 slots, gap each side 0.20 0.25 0.30 0.35 0.40 0.50 (slot 6.4 6.5 6.6 6.7 6.8 7.0), cheeks 2.7 thick, pin hole 2.0
arm   : 6.0 thick arm stub with a round hub 9.0 and pin hole 2.0
Same directions as the flight parts: fork upright, arm flat on its side.
The fork is several closed boxes that overlap by 0.2; the slicer joins them.
"""
import struct
from math import cos, sin, pi, atan2
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
def plate(outline, hole, r, y0, y1, n=48):
    """outline star-shaped about hole centre (x,z). Extruded along y with a round hole."""
    P = np.array(outline, float)-hole; edge = lambda i: (P[i], P[(i+1) % len(P)])
    ang = sorted(set([2*pi*i/n-pi for i in range(n)]+[atan2(p[1], p[0]) for p in P])); A = []
    for a in ang:
        if A and a-A[-1] < 1e-6: continue
        A.append(a)
    def ray(a):
        d = np.array([cos(a), sin(a)]); best = None
        for i in range(len(P)):
            p, q = edge(i); M = np.array([d, p-q]).T
            if abs(np.linalg.det(M)) < 1e-12: continue
            t, s = np.linalg.solve(M, p)
            if t > 0 and -1e-9 <= s <= 1+1e-9: best = t if best is None else min(best, t)
        return d*best
    O = [ray(a)+hole for a in A]; I = [np.array([cos(a), sin(a)])*r+hole for a in A]; T = []
    v = lambda p, y: (p[0], y, p[1])
    for i in range(len(A)):
        j = (i+1) % len(A); o, O2, q, Q2 = O[i], O[j], I[i], I[j]
        T += [(v(q, y0), v(o, y0), v(O2, y0)), (v(q, y0), v(O2, y0), v(Q2, y0)), (v(q, y1), v(O2, y1), v(o, y1)), (v(q, y1), v(Q2, y1), v(O2, y1)),
              (v(o, y0), v(o, y1), v(O2, y1)), (v(o, y0), v(O2, y1), v(O2, y0)), (v(q, y0), v(Q2, y1), v(q, y1)), (v(q, y0), v(Q2, y0), v(Q2, y1))]
    return T
def box(a, b):
    P = [(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
    return [tuple(P[i] for i in f) for f in [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]]
def check(T):
    """closed (every edge used once each way) and signed volume"""
    E = {}
    k = lambda p: tuple(round(c, 5) for c in p)
    for t in T:
        for i in range(3): e = (k(t[i]), k(t[(i+1) % 3])); E[e] = E.get(e, 0)+1
    return all(E.get((b, a), 0) == n for (a, b), n in E.items()), sum(np.dot(a, np.cross(b, c)) for a, b, c in T)/6
def save(name, parts):
    tri = []
    for p in parts:
        ok, V = check(p); assert ok, name
        tri += p if V > 0 else [(a, c, b) for a, b, c in p]
    with open(HERE/name, 'wb') as f:
        f.write(b'\0'*80+struct.pack('<I', len(tri)))
        for t in tri: f.write(struct.pack('<12fH', 0, 0, 0, *[float(c) for p in t for c in p], 0))
    a = np.array(tri); print(name, 'size', (a.max((0, 1))-a.min((0, 1))).round(2), 'solids', len(parts), 'closed')
slots = [6.4, 6.5, 6.6, 6.7, 6.8, 7.0]; CH = 2.7; y = 0.; parts = []
for i in range(len(slots)+1):
    h = 15.+(2. if i == 0 else 0)                       # taller cheek marks the tight 0.20 end
    parts.append(plate([(0, 0), (9, 0), (9, h), (0, h)], np.array([4.5, 10.5]), 1.0, y, y+CH)); y += CH
    if i < len(slots): parts.append(box((0, y-.2, 0), (9, y+slots[i]+.2, 2.5))); y += slots[i]
save('coupon_fork.stl', parts)
arc = [(4.5*cos(a), 4.5*sin(a)) for a in np.linspace(pi/2, 3*pi/2, 25)]
flat = plate(arc+[(36, -4.5), (36, 4.5)], np.array([0., 0.]), 1.0, 0, 6.0)
save('coupon_arm.stl', [[[(p[0], -p[2], p[1]) for p in t] for t in flat]])   # laid flat for printing
