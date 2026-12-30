"""Part 4 of check_fit.py: how much of the arm hub is really solid where the pin, socket and fills are."""
import sys, math
sys.dont_write_bytecode = True
import numpy as np
from check_fit import P, M, local, inside

a = local(0, P['Arm 01'])
s0 = (27.926, 7.673)
for name, (x, z) in {'magnet axis': (28, 7.6716), 'plug axis': (26, 12.5), 'new socket axis': s0,
                     'socket +1.6 z': (s0[0], s0[1]+1.0), 'socket -1.3 z': (s0[0], s0[1]-1.3),
                     'socket -1.3 x': (s0[0]-1.3, s0[1]), 'socket +1.3 x': (s0[0]+1.3, s0[1])}.items():
    print('%-16s solid y runs from y=-3.5' % name,
          [(round(p-3.5, 3), round(q-3.5, 3)) for p, q in M.runs((x+.0013, -3.5, z+.0017), (0, 1, 0), 7, a)])
def section(y):
    print('section y=%.2f (rows z 14.5..5.5, cols x 23.5..32.5, # solid)' % y)
    xs = np.arange(23.75, 32.6, .25);
    for z in np.arange(14.63, 5.5, -.35):
        m = inside(np.c_[xs, np.full(len(xs), y), np.full(len(xs), z)], a)
        print('%5.2f %s' % (z, ''.join('#' if v else '.' for v in m)))
for y in (-2.9, -0.9, 0.3):
    section(y)

print('pocket radius by ray from the axis (min/max over 72 directions)')
full = P['Arm 01']
for name, (x, z) in (('magnet hole', (28, 7.6716)), ('plug pocket', (26, 12.5))):
    for y in (-2.9, -1.5, -0.3, 0.0, 0.3, 1.5, 2.9):
        rr = []
        for t in np.linspace(0, 2*math.pi, 72, endpoint=False)+.0137:
            r = M.runs((x, y+.0011, z), (math.cos(t), 0, math.sin(t)), 3.0, a)
            rr.append(r[0][0] if r else 9.0)
        print('  %-12s y=%5.2f  r min %.3f median %.3f max %.3f' % (name, y, min(rr), float(np.median(rr)), max(rr)))
