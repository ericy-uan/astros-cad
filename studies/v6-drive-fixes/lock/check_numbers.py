"""Independent re-check of the V6 lock numbers. Own STL reader and own models. mm, N, MPa.
Read-only on the project; prints to the console. Run: python -B check_numbers.py"""
import os, math, itertools, zipfile
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
from pathlib import Path
import numpy as np

ZIP = Path(__file__).resolve().parents[2]/'Astros - SG90 recovery'/'exports'/'Astros V5 routing.zip'
def read(b):
    n = int.from_bytes(b[80:84], 'little')
    a = np.frombuffer(b, np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]), n, 84)
    return a['v'].reshape(-1, 3, 3).astype(float)
with zipfile.ZipFile(ZIP) as z:
    P = {Path(k).stem.split('gear - ')[-1]: read(z.read(k)) for k in z.namelist() if k.endswith('.stl') and 'Surface' not in k}

def hits(t, o, u):
    """distances along o+s*u at which the line crosses triangles (Moller-Trumbore)"""
    o, u = np.array(o, float), np.array(u, float)
    a, e1, e2 = t[:, 0], t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]
    h = np.cross(u, e2); det = (e1*h).sum(1); ok = abs(det) > 1e-12; inv = 1/np.where(ok, det, 1)
    s = o-a; U = (s*h).sum(1)*inv; q = np.cross(s, e1); V = q@u*inv; d = (e2*q).sum(1)*inv
    return np.unique(d[ok & (U >= 0) & (V >= 0) & (U+V <= 1)].round(3))

print('A  GEOMETRY ALONG THE PIN LINE (x26 z12.5), y values')
for k in ('Lock plunger 01', 'Magnet 01 B', 'Arm 01', 'Astros unibody'):
    print('   %-16s' % k, (hits(P[k], (26.013, -20, 12.513), (0, 1, 0))-20).round(2))
print('   magnet line (28,7.672):', (hits(P['Magnet 01 B'], (28.013, -20, 7.685), (0, 1, 0))-20).round(2))

print('\nB  MAGNET PULL (dia 2 x 1 disc, steel pin 1.5 x 6.3, induced magnetisation)')
mu0 = 4e-7*math.pi
def Bz(z, Br, R=1e-3, L=1e-3): return Br/2*((L+z)/math.hypot(R, L+z)-z/math.hypot(R, z))
for Br, N, gap in ((1.2, .15, 2.8e-3), (1.38, .10, 2.8e-3), (1.45, .08, 2.7e-3)):
    A = math.pi*.75e-3**2; z = np.linspace(gap, gap+6.3e-3, 600); B = np.array([Bz(q, Br) for q in z])
    # M follows the local field / (mu0*N): upper style estimate F = A/(2 mu0 N) (B_near^2 - B_far^2)
    F = A*(B[0]**2-B[-1]**2)/(2*mu0*N)
    print('   Br %.2f, demag %.2f, gap %.1f: B %.4f T, pull %.4f N' % (Br, N, gap*1000, B[0], F))
print('   keeper friction 0.35 x 27..35 mN = %.4f..%.4f N' % (.35*.027, .35*.035))

R = math.hypot(2, 2); dg = math.radians(1)*R
print('\nC  DROP-IN.  pin centre to hinge %.3f; 1 deg = %.4f mm' % (R, dg))
def margin(pos, stop, play, early, c):
    worst = 9
    for et, er, es in itertools.product((-1, 1), repeat=3):
        t = (early+es*stop)*dg+et*pos; r = er*pos
        worst = min(worst, c-(math.hypot(min(t, 0), r)+play))
    return worst
c = (2.1-2)/2+(2.3-2)/2
for name, a in (('lead case: pos .1, stop 1, play .05', (.1, 1, .05)), ('pos .1 on shell AND .1 on arm', (.2, 1, .05)),
                ('stop 2 deg (0.2 on stop height)', (.1, 2, .05)), ('play .1 (worn hinge)', (.1, 1, .1))):
    print('   %-38s worst margin %+.3f' % (name, margin(*a, 1.5, c)))
h = math.degrees(c/R)
print('   window %.1f to %.1f deg; total play with pin in %.1f deg; nominal back from stop %.1f deg' % (133.5-h, 133.5+h, 2*h, 1.5+h))
print('   foot movement: nominal %.1f mm at r36.6, worst %.1f mm' % (36.6*math.radians(1.5+h), 36.6*math.radians(2*h)))

print('\nD  SPRING')
def rate(wire=.15, od=1.85, n=11, G=79000.): D = od-wire; return G*wire**4/(8*D**3*n)
k = rate(); m = math.pi*1*10*7.85e-6            # kg
W = m*9.81
print('   k %.4f; withdrawn %.3f N, locked %.3f N; pin %.3f g' % (k, k*5.6, k*1.1, m*1000))
for tag, kk, free in (('nominal', k, 8), ('free 7.5', k, 7.5), ('soft 25%', .75*k, 8), ('soft 25% and free 7.5', .75*k, 7.5),
                      ('wire .14, OD 1.95, free 7.5', rate(.14, 1.95), 7.5)):
    F = kk*(free-6.9)
    print('   %-30s locked %.3f N; holds pin to %.0f g (axial); 20 g factor %.2f' % (tag, F, F/W, F/(20*W)))
for g in (100, 340): print('   axial pin inertia at %d g: %.2f N' % (g, g*W))
F_hi = 1.25*k*(8.5-2.1)
print('   stiffest, longest, leg leaning: %.2f N withdrawn' % F_hi)

print('\nE  SERVO DRAG (hinge friction torque x 3 legs x 7.5/4.7 / efficiency)')
def drag(F, mu, rr, eff): return 3*mu*F*(R+rr)*7.5/4.7/eff
cases = (('nominal', k*5.6, .2, 3.5, .897, 60.7), ('adverse (lead)', 1.25*k*5.6, .35, 4.5, .812, 86.5),
         ('adverse + long stiff spring', F_hi, .35, 4.5, .812, 86.5), ('worn/gritty mu .5', F_hi, .5, 4.5, .812, 86.5))
stall = {'clone': 103., 'SG90': 154.5, 'SG92R': 214.5}
for tag, F, mu, rr, eff, base in cases:
    d = drag(F, mu, rr, eff); p = base+d
    print('   %-28s +%.1f -> %.1f | ' % (tag, d, p)+', '.join('%s %.2fx (3.7 V %.2fx)' % (n, v/p, v*3.7/4.2/p) for n, v in stall.items()))

print('\nF  STRENGTH.  force on pin = foot x 24.5 / r')
loads = {'5g shared': .32*5*9.81/3, '5g one': .35*5*9.81, '20g shared': .32*20*9.81/3, '20g one': .35*20*9.81, '20g shared, 350 g': .35*20*9.81/3}
def elastic_peak(F, L, a, d=2.): return F/(d*L)*(4+6*a/L)                 # rigid pin, linear (Winkler) pressure
def plastic_peak(F, L, a, d=2.): return F/(d*(2*(-a+math.sqrt(a*a+a*L+L*L/2))-L))   # fully yielded blocks
for n, f in loads.items():
    F = f*24.5/R
    print('   %-18s pin %4.0f N | hub elastic %4.0f plastic %4.0f | shell elastic %4.0f plastic %4.0f' %
          (n, F, elastic_peak(F, 4.2, .3), plastic_peak(F, 4.2, .3), elastic_peak(F, 4.9, .3), plastic_peak(F, 4.9, .3)))
print('   g at which the peak reaches the strength: first yield (elastic) vs fully yielded (lead)')
for n, L, s in (('shell PETG 47', 4.9, 47), ('hub PA6-GF dry 80', 4.2, 80), ('hub PA6-GF wet 40', 4.2, 40), ('shell PETG upright 30', 4.9, 30)):
    for tag, fn in (('first yield', elastic_peak), ('full yield', plastic_peak)):
        F = s/fn(1, L, .3); foot = F*R/24.5
        print('   %-24s %-11s %4.0f N: %4.1f g one leg, %4.1f g shared' % (n, tag, F, foot/(.35*9.81), 3*foot/(.32*9.81)))
F = loads['20g one']*24.5/R
print('   arm bending 20g one leg %.0f MPa (6 x 5 section)' % (loads['20g one']*24.5/(6*5**2/6)))
print('   cheek web pin hole to hinge bore: %.2f mm (hinge bore 2.0)' % (R-1.05-1.0))
print('   snap nib shear at 20g shared: %.0f MPa' % (loads['20g shared']*24.5/R/math.pi))

print('\nG  LAYOUT / RESET / MASS')
print('   wall outside spring hole %.3f' % (32-math.hypot(27.05, 15.4)))
y0 = math.sqrt(32**2-26**2); print('   rod depth locked %.2f, unlocked %.2f, drill reach %.2f' % (y0-1.5, y0+3, y0+15.4))
ys = np.linspace(-19.5, -6, 271); xs = np.linspace(23.6, 31, 149)
area = sum(((xs**2+y*y) < 30.2**2).sum() for y in ys)*(13.5/270)*(7.4/148)
vol = area*(14.9-2.5)-math.pi*1.05**2*9.4
print('   block added volume about %.0f mm3 each, %.1f g for three in solid PETG' % (vol, 3*vol*1.27e-3))
