"""HISTORY: tests the first version (two front feet, doorway, older loads). Final: support_sizing.py, check_fit.py.
Independent re-check of the support design. mm, N, N mm, MPa. Run: python -B check_numbers.py
Part 1 is measured from the V5 routing STLs, the rest is calculated from assumed sizes. No bench test."""
import sys, math
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'Astros - SG90 recovery' / 'servo-drive' / 'review'))
from mesh import load, runs, inside
pi = math.pi
P = load()
part = lambda s: next(v for k, v in P.items() if s in k)

print('1 MEASURED')
for n in ('Common shaft', 'Horn insert', 'Floor cradle', 'Motor envelope'):
    v = part(n).reshape(-1, 3)
    print('  %-15s min %s max %s' % (n, v.min(0).round(2), v.max(0).round(2)))
drum, horn = part('Common shaft'), part('Horn insert')
# horn slot: walls across the arm at several radii, and the free rotation of the horn in the slot
for x in (5.5, 6.5, 7.5):
    d = runs([x, -5, 8.6003], [0, 1, 0], 10, drum)
    h = runs([x, -5, 8.6003], [0, 1, 0], 10, horn)
    print('  x=%.1f drum solid (y) %s  horn %s' % (x, [(a - 5, b - 5) for a, b in d], [(a - 5, b - 5) for a, b in h]))
hv = horn.reshape(-1, 3)
dense = []
for t in horn:
    for a in np.linspace(0, 1, 25):
        for b in np.linspace(0, 1 - a, max(2, int(25 * (1 - a)))):
            dense.append(t[0] + a * (t[1] - t[0]) + b * (t[2] - t[0]))
dense = np.unique(np.array(dense).round(3), axis=0)
dense = dense[(np.hypot(dense[:, 0], dense[:, 1]) > 4.9) & (dense[:, 2] > 7.5) & (dense[:, 2] < 9.7)]
def free(sign):
    lo, hi = 0.0, 4.0
    for _ in range(14):
        m = (lo + hi) / 2; a = math.radians(sign * m); c, s = math.cos(a), math.sin(a)
        q = dense.copy(); q[:, 0], q[:, 1] = c * dense[:, 0] - s * dense[:, 1], s * dense[:, 0] + c * dense[:, 1]
        if inside(q[::3] + [1e-4, 2e-4, 0], drum).any(): hi = m
        else: lo = m
    return lo
p, n = free(1), free(-1)
print('  horn rotation play +%.2f -%.2f = %.2f deg total, %.3f mm at R7.5' % (p, n, p + n, math.radians(p + n) * 7.5))
print('  bore radius at z5:', runs([0, 0, 5.0003], [1, 0.013, 0], 9, drum))
print('  floor under axis:', runs([0.01, 0.02, -2], [0, 0, 1], 8, part('unibody')))

print('2 CORDS AND FRONT FEET (feet x10..13, |y|5..8.5)')
for k in ('01', '02', '03'):
    t = next(v for kk, v in P.items() if 'Tendon' in kk and kk.endswith(k) or ('Tendon folded ' + k) in kk)
    v = t.reshape(-1, 3)
    pts = []
    for tri in t:
        for a in np.linspace(0, 1, 30):
            for b in np.linspace(0, 1 - a, 6):
                pts.append(tri[0] + a * (tri[1] - tri[0]) + b * (tri[2] - tri[0]))
    q = np.array(pts)
    for s in (1, -1):
        lo, hi = np.array([10, min(5 * s, 8.5 * s), 2.5]), np.array([13, max(5 * s, 8.5 * s), 10.4])
        gap = np.linalg.norm(np.maximum(np.maximum(lo - q, q - hi), 0), axis=1).min()
        print('  cord %s to foot %+d: %.2f' % (k, s, gap))

print('3 LOADS AND TORQUE')
STALL = {'clone': 103.0, 'book': 154.5, 'SG92R': 214.5}
for tag, F, lever, mu, R_in, span, T in (('nominal', 5.9, 5.4, .3, 3, 10, 86.1), ('worst', 7.3, 5.8, .4, 4, 8, 90.5)):
    M = F * lever; R1 = F * (lever + R_in + span) / span; R2 = R1 - F
    fr = mu * (2.4 * R1 + 1.5 * R2)
    print('  %-7s M %.1f  R1 %.1f  drag %.1f  ratios %s' % (tag, M, R1, fr, {k: round(v / (T + fr), 2) for k, v in STALL.items()}))
worst = 90.5 + 21.0
for tag, k in (('4.2 V as filed', 1.0), ('3.7 V sag', 3.7 / 4.2), ('winding 40 K hotter (copper +15.7%)', 1 / 1.157), ('both', 3.7 / 4.2 / 1.157)):
    print('  worst jam, %-38s %s' % (tag, {n: round(v * k / worst, 2) for n, v in STALL.items()}))
print('  side force if a link does not break and the servo stalls (R7.5): %s N' % [round(v / 7.5, 1) for v in STALL.values()])
print('  weight test: 5.9 N = %.0f g, 7.3 N = %.0f g' % (5.9 / 9.81e-3, 7.3 / 9.81e-3))

print('4 SCREW, HORN, HEIGHTS')
for drop in (3.8, 4.2):
    boss = 7.4 + drop; tip = boss - 3.2
    print('  drop %.1f: boss %.1f ledge %.1f horn floor over drum %.2f thread in shaft %.2f servo top %.1f'
          % (drop, boss, boss + (8.8 if drop == 3.8 else 9.1), tip - 7.4, 5.9 + 6 - tip, boss + 27.2))
print('  drum drop if screw gone %.1f, spline left %.1f; drum+horn height %.1f, with lip to Z3 %.1f' % (4.2 - 2.5, 3.2 - 1.7, 10.9 - 4.2, 10.9 - 3.0))
print('  carried at Z3.0, hub top %.1f (no lip) vs frame underside 10.4: doorway needed = %s' % (3.0 + 6.7, 3.0 + 6.7 > 10.4))

print('5 CENTRING')
for e in (.05, .10):
    print('  e %.2f: cord error %.3f over 87 deg (limit 0.08)' % (e, 2 * e * math.sin(math.radians(43.5))))
# rim-runout check by eye/pointer: the servo cannot turn a full circle
def seen(sweep, pointers):
    a = np.radians(np.linspace(-sweep / 2, sweep / 2, 401))
    return min(max(np.ptp(np.cos(a + al - pa)) for pa in pointers) for al in np.radians(np.arange(0, 360, .5)))
for sweep in (90, 160, 180):
    for name, pt in (('one pointer', [0]), ('two pointers at 90 deg', [0, pi / 2])):
        r = seen(sweep, pt)
        print('  sweep %3d, %-22s worst case reading = %.2f e, so reading 0.10 allows e = %.3f' % (sweep, name, r, .1 / r))

print('6 20 g')
for m in (13, 16):
    Fg = m * .196 / 1; Fg = m * 1e-3 * 196; M = Fg * 22.5
    print('  %d g: one post 4x13 peel %.2f MPa; feet 35 apart %.2f MPa' % (m, M / (13 * 16 / 6), M / 35 / 21))
print('  ear screws: stall 214.5/28 = %.1f N sideways; lift %.1f + jam %.1f N' % (214.5 / 28, .012 * 196 / 2, 42.3 / 11.8))
print('  slot wall, 2 arms %.1f MPa, 1 arm %.1f MPa' % (214.5 / 12.7 / 4.35, 214.5 / 6.35 / 4.35))
