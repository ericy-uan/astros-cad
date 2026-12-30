"""Part 3 of check_fit.py: cheek ligaments, wall holes and pin footprint without the socket."""
import sys, math
sys.dont_write_bytecode = True
import numpy as np
from check_fit_sweep import *   # reruns the sweep output first

s = local(0, P['Astros unibody'])
print('=== DETAIL ===')
ring = np.array([(rr*math.cos(t), rr*math.sin(t)) for rr in (0, .5, .99) for t in np.linspace(0, 2*math.pi, 48, endpoint=False)])
bad = []
for th in np.arange(0, 135.01, 2.5):
    q = unswing(np.c_[PX+ring[:, 0], np.full(len(ring), -2.95), PZ+ring[:, 1]], th)
    f = (inside(q, arm0) | in_fill(q) | in_lump(q)).mean()
    if f < .999: bad.append((th, round(float(f), 2)))
print('pin footprint over arm outline, ignoring socket:', bad or 'fully supported at every angle')
for label, y in (('near cheek', -4.6), ('far cheek', 4.6)):
    for z in (PZ, HZ):
        print(label, 'solid x runs at z=%.1f' % z, M.runs((15, y, z), (1, 0, 0), 20, s))
    for ang in (-45,):
        u = (math.cos(math.radians(ang)), 0, math.sin(math.radians(ang)))
        print(label, 'solid runs from pin axis towards hinge axis', M.runs((PX, y, PZ), u, 5, s))
for y0, sign in ((6.05, 1), (-6.05, -1)):
    for x, z, name in ((HX, HZ, 'hinge axis'), (PX, PZ, 'pin axis')):
        print('runs along %s from y=%.2f outward on %s:' % ('+y' if sign > 0 else '-y', y0, name), M.runs((x+.001, y0, z+.001), (0, sign, 0), 20, s))
print('wall exit y at x=26: %.2f, at x=28: %.2f' % (math.sqrt(32**2-26**2), math.sqrt(32**2-28**2)))
