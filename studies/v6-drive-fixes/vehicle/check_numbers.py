"""Independent check of the V6 numbers. Written from scratch; reads the STL export and team masses only.
Run:  python -I -X utf8 check_numbers.py     Prints to the screen, writes nothing."""
import os, zipfile
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
from pathlib import Path
from math import *
import numpy as np

HERE = Path(__file__).resolve().parent
ZIP = HERE.parents[1]/'Astros - SG90 recovery'/'exports'/'Astros V5 routing.zip'
DT = np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')])
def tris(b): return np.frombuffer(b, DT, int.from_bytes(b[80:84], 'little'), 84)['v'].reshape(-1, 3, 3).astype(float)
with zipfile.ZipFile(ZIP) as z:
    M = {k.split('gear - ')[-1][:-4]: tris(z.read(k)) for k in z.namelist() if k.endswith('.stl') and 'Surface' not in k}
def vol(t):
    d = np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2]))/6
    return d.sum(), (t.sum(1)/4*d[:, None]).sum(0)/d.sum()

print('--- 1 MASS')
items = []   # (name, low, best, high, z)
def stl(name, prefix, rho, fill=(.92, .97, 1.02)):
    vs = [vol(t) for k, t in M.items() if k.startswith(prefix)]
    V = sum(v for v, c in vs); zc = sum(v*c[2] for v, c in vs)/V
    items.append((name, *[V*r*f/1000 for r, f in zip(rho, fill)], zc))
P, S = (1.24, 1.27, 1.28), (7.8, 7.85, 7.9)
stl('shell', 'Astros unibody', P); stl('lid', 'Astros access lid', P); stl('arms', 'Arm 0', P)
stl('soles', 'TPU', (1.17, 1.19, 1.21)); stl('fairleads', 'Fairlead', P); stl('pins', 'Pin 0', S, (1, 1, 1))
stl('cords', 'Tendon', (.97, 1, 1.1), (1, 1, 1)); stl('drum', 'SG90 - Common', P); stl('cradle', 'SG90 - Floor', (1.14, 1.17, 1.2))
stl('lock pins', 'Lock plunger', S, (1, 1, 1)); stl('magnets', 'Magnet', (7.4, 7.5, 7.6), (1, 1, 1)); stl('plugs', 'Plug', P)
items += [('saddle', .38, .41, .44, 20), ('lock cup etc', .55, .62, .68, 12.5)]
for n, lo, m, hi, z in [('feather', 4.5, 5, 6, 75), ('adalogger', 4.5, 5, 6, 75), ('bme', 1.5, 2, 2.5, 90), ('gps', 6, 9, 9.5, 100),
        ('radio', 3, 6, 6.5, 75), ('scd40', 2, 3, 4, 90), ('sgp30', 3, 4, 6, 90), ('imu', 1.5, 3, 3.5, 75), ('boost', 4, 5, 7, 75),
        ('hub', 2, 3, 4, 75), ('cables', 4, 6, 8, 75), ('sd', .3, 1, 1, 75), ('antenna', 4, 6, 8, 108), ('switch leads', 6, 10, 14, 90),
        ('pcb', 7, 10, 15, 75), ('battery', 22, 23, 26, 53), ('servo', 9, 9, 11, 24.4), ('cap', 2, 4, 5, 45), ('transistor', .5, 1, 3, 75), ('Y lead', 1, 2, 3, 85), ('strap foam', .5, 1, 3, 53), ('core', 30, 40, 45, 65),
        ('plates', 8, 12, 14, 75), ('lid fix', 3, 6, 9, 85), ('chute', 18, 25, 35, 118)]:
    items.append((n, lo, m, hi, z))
lo, m, hi = (sum(i[k] for i in items) for k in (1, 2, 3))
rl = sqrt(sum((i[2]-i[1])**2 for i in items)); rh = sqrt(sum((i[3]-i[2])**2 for i in items))
print('total %.1f  rss %.0f..%.0f  all low/high %.0f..%.0f  short of 300: %.1f' % (m, m-rl, m+rh, lo, hi, 300-m))
print('arm volume %.0f, shell %.0f mm3; without core+plates %.1f; with tape+magnets %.1f' % (vol(M['Arm 01'])[0], vol(M['Astros unibody'])[0], m-52, m+38))
L = (325-m-2)/(25*5*7.85/1000); sm = L*.98125+2
zc = sum(i[2]*i[4] for i in items)/m
print('strip %.1f mm, %.1f g; CoG with strip Z %.1f; no strip %.1f' % (L, sm, (zc*m+sm*(22+L/2))/(m+sm), zc))
for h in (62, 66, 74): print('  tip angle on tripod (edge at 51*cos60=25.5), CoM Z%d: %.1f deg' % (h, degrees(atan(25.5/(h+15)))))
for Ls in (31, 43, 80): print('  strip %d mm: %.0f g, 20 g pull = %.0f g' % (Ls, Ls*.98125+2, 20*(Ls*.98125+2)))

print('--- 2 STRIP / BATTERY CLEARANCE (surface sampling)')
def samples(t):
    """points on the triangles; the longest edge is halved until it is under .4 (light on memory)"""
    out = []
    while len(t):
        e = np.linalg.norm(t-np.roll(t, -1, 1), axis=2); big = e.max(1) > .4
        out.append(t[~big].reshape(-1, 3)); t = t[big]
        if not len(t): break
        i = e[big].argmax(1); r = np.arange(len(t)); a, b, c = t[r, i], t[r, (i+1) % 3], t[r, (i+2) % 3]; mid = (a+b)/2
        t = np.concatenate([np.stack([a, mid, c], 1), np.stack([mid, b, c], 1)])
    return np.concatenate(out)
pts = {k: t for k, t in M.items() if not k.startswith(('Tendon', 'SG90 - Horn'))}
for lab, a, b in [('strip80', (-12.5, -14.5, 22), (12.5, -9.5, 102)), ('battery', (-13.5, 9.5, 22), (21.5, 15, 84))]:
    d = sorted((min(np.linalg.norm(np.maximum(np.maximum(np.array(a)-q, q-np.array(b)), 0), axis=1).min() for q in (samples(p[i:i+100]) for i in range(0, len(p), 100))), k) for k, p in pts.items())
    print(lab, ', '.join('%s %.2f' % (k, v) for v, k in d[:6]))

print('--- 3 TORQUE (equal cords, own quasi-static sum; detent = fitted catch moment)')
def T(det, muf=.30, muh=.35, fric=2., tip=.30, rh=4.7):
    eta = exp(-muf*radians(25))*(1-muh*1.0/rh); cord = (det+fric+tip)/(rh*eta); return 3*cord*7.5, cord
for lab, kw in [('adverse, catch 9.11x1.36', dict(det=9.11*1.36)), ('catch at 42 g', dict(det=42e-3*9.81*29.5)),
                ('catch 42 g + worn (mu .4/.45, friction 2.5)', dict(det=42e-3*9.81*29.5, muf=.4, muh=.45, fric=2.5))]:
    q, c = T(**kw); print('  %-46s %.1f N mm, cord %.2f N' % (lab, q, c))
worst = T(det=42e-3*9.81*29.5, muf=.4, muh=.45, fric=2.5)[0]
for n, k in (('clone 1.2', 1.2), ('low report 1.5', 1.5), ('SG90 1.8', 1.8), ('SG92R 2.5', 2.5)):
    print('  %-16s ' % n + '  '.join('%.1fV %.0f = %.2fx/%.2fx' % (v, k*98.07*v/4.8, k*98.07*v/4.8/86.5, k*98.07*v/4.8/worst) for v in (3.5, 4.2, 5.0)))
print('  pass 173 N mm on 25 mm lever = %.0f g; 208 = %.0f g' % (173/25/9.81*1000, 208/25/9.81*1000))

print('--- 4 SUPPLY. stall current proportional to volts if 0.75 A was read at 4.2 V')
for I5 in (.65, .75, .75*5/4.2):
    for eff, vc, rest in ((.88, 3.7, .2), (.80, 3.5, .35)):
        print('  5 V stall %.2f A eff %.2f cell %.1f V: cell %.2f A (max 1.2)' % (I5, eff, vc, I5*5/eff/vc+rest))
for v0 in (3.7, 3.5):
    print('  cell %.1f V, 1.69 A, 0.15..0.30 ohm ASSUMED: %.2f..%.2f V (Feather 3.3 V regulator needs about 3.4)' % (v0, v0-1.69*.3, v0-1.69*.15))

print('--- 5 DESCENT TEST from a window: average speed read over the last 3 m, chute open at release')
for vt in (10, 12, 13.5, 15):
    for H in (4, 6, 9):
        g = 9.81; t = lambda h: vt/g*acosh(exp(g*h/vt**2))
        print('  true %.1f m/s, drop %d m: reads %.1f m/s' % (vt, H, 3/(t(H)-t(H-3))))

print('--- 6 MONEY')
w = 349.36-15.98
for n, a in (('low', 18.29), ('best', 51.79), ('high', 81.29)): print('  %s %.2f left %.2f' % (n, w+a, 400-w-a))

print('--- 7 FORK WIDTH from shell STL, and coupon slots (ray along Y)')
def ray(t, x, z):
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    e1, e2 = (b-a)[:, [0, 2]], (c-a)[:, [0, 2]]; r = np.array([x, z])-a[:, [0, 2]]
    det = e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0]; k = abs(det) > 1e-9
    u = (r[k, 0]*e2[k, 1]-r[k, 1]*e2[k, 0])/det[k]; v = (e1[k, 0]*r[k, 1]-e1[k, 1]*r[k, 0])/det[k]; h = (u >= 0) & (v >= 0) & (u+v <= 1)
    return sorted(set(np.round((a[k, 1]+u*(b-a)[k, 1]+v*(c-a)[k, 1])[h], 2)))
for x, z in ((26.5, 9.013), (29.3, 9.013), (28.013, 8.713)): print('  shell X%.1f Z%.1f: y =' % (x, z), [float(q) for q in ray(M['Astros unibody'], x, z)])
for f in ('coupon_fork.stl', 'coupon_arm.stl'):
    t = tris((HERE/f).read_bytes()); p = t.reshape(-1, 3); print(' ', f, 'bbox', p.min(0).round(2).tolist(), p.max(0).round(2).tolist(), 'vol %.0f' % vol(t)[0])
