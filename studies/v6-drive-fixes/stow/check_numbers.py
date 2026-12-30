"""Independent numbers check of the V6 stow catch. Does not import the lead's code. mm, N, N mm, g, deg.
Calculated only. Reads the V5 STL zip and hinge.csv. Writes check_numbers.txt beside itself. One thread.
"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import csv, zipfile
from pathlib import Path
from math import pi, sin, cos, exp, radians, hypot, sqrt, degrees
import numpy as np
from scipy.special import ellipk, ellipe

here = Path(__file__).resolve().parent
root = here.parents[1]
out = open(here/'check_numbers.txt', 'w', encoding='utf8')
def say(s=''): print(s); out.write(s+'\n')
G = 9.80665; MU0 = 4e-7*pi

# ---------------- mass and lever from the STL
def stl(b):
    n = int.from_bytes(b[80:84], 'little')
    return np.frombuffer(b, np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]), offset=84, count=n)['v'].reshape(-1, 3, 3).astype(float)
def volcen(t):
    v = np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2]))/6
    return abs(v.sum()), (v[:, None]*t.sum(1)/4).sum(0)/v.sum()
with zipfile.ZipFile(root/'Astros - SG90 recovery'/'exports'/'Astros V5 routing.zip') as z:
    P = {Path(k).stem.split('gear - ')[-1]: stl(z.read(k)) for k in z.namelist() if k.endswith('.stl') and 'Surface' not in k}
va, ca = volcen(P['Arm 01']); vs, cs = volcen(P['TPU 85A - Sole 01'])
say('1 HOLD (2 x 20 g about the hinge X28 Z10.5, worst direction)')
say('  arm %.1f mm3 at x%.2f z%.2f; sole %.1f mm3 at x%.2f z%.2f' % (va, ca[0], ca[2], vs, cs[0], cs[2]))
def hold(rho=1.27, screw=0., hubmag=True):
    items = [(va*rho*1e-3, ca[0], ca[2]), (vs*1.21e-3, cs[0], cs[2])]
    if hubmag: items.append((pi*1*1*7.5e-3, 28., 7.67))
    items.append((pi*1.5**2*1*7.5e-3, 26.2, 40.))           # arm magnet
    items.append((-pi*1.6**2*1.2*rho*1e-3, 26.1, 40.))      # pocket
    if screw: items.append((screw, 24.9, 33.9))
    m = sum(i[0] for i in items)
    x = sum(i[0]*i[1] for i in items)/m; zz = sum(i[0]*i[2] for i in items)/m
    return 2*20*G*m*1e-3*hypot(x-28, zz-10.5), m
H = {}
for nm, kw in (('PETG, no screw', {}), ('PETG + screw 0.15 g', dict(screw=.15)), ('PETG + screw 0.22 g', dict(screw=.22)),
               ('PA6-GF + screw 0.15 g', dict(rho=1.36, screw=.15)), ('PA6-GF + screw 0.22 g', dict(rho=1.36, screw=.22))):
    H[nm], m = hold(**kw); say('  %-24s mass %.3f g  need %.2f N mm = %.3f N at Z40' % (nm, m, H[nm], H[nm]/29.5))
NEED = H['PETG + screw 0.15 g']

# ---------------- magnet: coaxial surface-current solenoids, loop-loop force by elliptic integrals
def pull(gap, a=(4., 2., 1.35), b=(3., 1., 1.40), n=24):
    x, w = np.polynomial.legendre.leggauss(n)
    r1, r2 = a[0]/2e3, b[0]/2e3
    z1 = -(x+1)/2*a[1]/1e3; w1 = w/2*a[1]/1e3
    z2 = (gap+(x+1)/2*b[1])/1e3; w2 = w/2*b[1]/1e3
    z = z2[None, :]-z1[:, None]
    s = (r1+r2)**2+z*z; m = 4*r1*r2/s
    F = MU0*z/np.sqrt(s)*(-ellipk(m)+(r1*r1+r2*r2+z*z)/((r1-r2)**2+z*z)*ellipe(m))
    return abs((F*w1[:, None]*w2[None, :]).sum())*(a[2]/MU0)*(b[2]/MU0)
def gapfor(F, **k):
    lo, hi = .5, 8.
    for _ in range(40):
        m = (lo+hi)/2; lo, hi = (m, hi) if pull(m, **k) > F else (lo, m)
    return lo
say('\n2 MAGNET PULL (coaxial current-loop model, independent of the lead)')
say('  gap 1.90: %.3f N; 1.75: %.3f; 2.05: %.3f (%+.0f / %+.0f %%); tape 0.05: %.1f %%' % (pull(1.9), pull(1.75), pull(2.05), 100*(pull(1.75)/pull(1.9)-1), 100*(pull(2.05)/pull(1.9)-1), 100*(pull(1.95)/pull(1.9)-1)))
def pull_off(gap, off, n=16):
    def disc(r):
        rr = (np.arange(n)+.5)/n*r; pts = []; wt = []
        for q in rr:
            t = (np.arange(64)+.5)*2*pi/64; pts.append(np.c_[q*np.cos(t), q*np.sin(t)]); wt.append(np.full(64, q*(r/n)*2*pi/64))
        return np.concatenate(pts), np.concatenate(wt)
    p, wp = disc(2.); q, wq = disc(1.5); q = q+[off, 0]
    d2 = ((p[:, None]-q[None])**2).sum(2); W = wp[:, None]*wq[None]
    f = lambda z: (W*z/(d2+z*z)**1.5).sum()
    return 1.35*1.40/(4*pi*MU0)*1e-6*(f(gap)-f(gap+2)-f(gap+1)+f(gap+3))
say('  0.5 mm off line: %+.1f %%' % (100*(pull_off(1.9, .5)/pull_off(1.9, 0)-1)))
lo = pull(gapfor(.41)+.15); hi = pull(gapfor(.45)-.15)
say('  band 0.41-0.45 then +/-0.15: %.3f to %.3f N (needs %.3f)' % (lo, hi, NEED/29.5))
say('  margins on 20 g: band %.2f..%.2f, drifted low %.2f (PETG), %.2f (PA6-GF+0.15), %.2f (PA6-GF+0.22)' % (
    2*.41*29.5/NEED, 2*.45*29.5/NEED, 2*lo*29.5/NEED, 2*lo*29.5/H['PA6-GF + screw 0.15 g'], 2*lo*29.5/H['PA6-GF + screw 0.22 g']))
for T in (40, 50, 60):
    k = (1-.0012*(T-20))**2
    say('  at %d C (Br -0.12 %%/K both magnets): force x%.3f: band low %.3f N = %.2fx; drifted low %.3f N = %.2fx' % (T, k, .41*k, 2*.41*k*29.5/NEED, lo*k, 2*lo*k*29.5/NEED))
say('  drifted low AND PA6-GF + 0.22 g AND 50 C: %.2fx' % (2*lo*(1-.0012*30)**2*29.5/H['PA6-GF + screw 0.22 g']))

# ---------------- can every leg be tuned with the stated skins (1.2/1.4/1.6) and 0..4 tape layers (0..0.2)?
say('\n3 TUNING RANGE (skin 1.2..1.6, tape 0..0.2, recess 0.2; model scale 0.8..1.2; print error +/-0.15)')
for sc in (.8, 1.0, 1.2):
    for err in (-.15, 0, .15):
        lowest = sc*pull(1.6+.2+.2+err); highest = sc*pull(1.2+.2+0+err)
        gmid = gapfor(.43/sc); tape = gmid-(1.6+.2+err)
        say('  scale %.1f, skin err %+.2f: reachable %.3f..%.3f N; tape on 1.6 skin for 0.43 N = %.2f mm%s' % (sc, err, lowest, highest, tape, '   CANNOT REACH 0.45' if lowest > .45 else ('   CANNOT REACH 0.41' if highest < .41 else '')))
say('  lead design gap 1.90 untuned extreme: %.3f .. %.3f N' % (.8*pull(1.95), 1.2*pull(1.65)))

# ---------------- servo model
hinge = {}
for r in csv.DictReader(open(root/'Astros - Passive drag study'/'hinge.csv')):
    hinge.setdefault(float(r['speed_m_s']), []).append((float(r['angle_deg']), -float(r['opening_moment_Nmm'])))
MASS, CG = 1.6051e-3, 14.468
def load(d, v=15., drag=1.66, muf_c=2., tip=.3, cn=1.8):
    t = radians(d); q = .5*1.225*v*v*1e-6
    air = q*cn*6*(36.6**2-4.5**2)/2*sin(t)**2+q*cn*36*cos(t-radians(135))**2*36.6*(d > 45)
    return muf_c+tip+air+MASS*G*CG*sin(t)+drag
def run(F, RH=4.7, RD=7.5, muf=.30, muh=.35, k=1/(1/6+1/33), cmd=87.5, err=(0, 0, 0), mag=True):
    eta = exp(-muf*radians(25))*(1-muh*1.0/RH)
    A = np.arange(0, 135.001, .1)
    base = np.array([load(a) for a in A])
    ang = np.arange(0, 40.01, .5)
    tabs = []
    for f in F:
        if f:
            g0 = gapfor(f); mm = np.array([pull(g0+29.5*sin(radians(a)), n=10)*29.5*(f/pull(g0, n=10)) for a in ang])
            tabs.append(base+np.where(A <= 39, np.interp(A, ang, mm), 0))
        else: tabs.append(base)
    i = [0, 0, 0]; qmax = 0; tmax = 0; T = [0, 0, 0]
    for th in np.arange(0, cmd+1e-9, .05):
        for n in range(3):
            pullmm = radians(th)*RD-err[n]
            while True:
                T[n] = max(0., k*(pullmm-RH*radians(A[i[n]])))
                if i[n] < len(A)-1 and T[n]*RH*eta > tabs[n][i[n]]: i[n] += 1
                else: break
        side = hypot(T[0]-.5*T[1]-.5*T[2], sqrt(3)/2*(T[1]-T[2]))
        q = sum(T)*RD+.3*1.25*side
        qmax = max(qmax, q); tmax = max(tmax, max(T))
    return qmax, tmax, [float(A[j]) for j in i], T
def worst(F, **k):
    res = [run(F, err=e, **k) for e in ((0, 0, 0), (-.08, 0, 0), (.08, 0, 0))]
    return max(r[0] for r in res), max(r[1] for r in res), all(min(r[2]) >= 134.9 for r in res)
say('\n4 SERVO (adverse friction and air, lock drag 1.66, 6 N/mm link, 0.08 cord error)')
stall = {'clone': 103., 'SG90 book': 154.5, 'SG92R': 214.5}
cases = (('band top 0.450', .45), ('drift 0.509', .509), ('drift, 0 C', .509*(1+.0012*20)**2), ('untuned 0.63', .629))
for nm, f in cases:
    q, t, h = worst((f,)*3)
    say('  %-16s peak %.1f N mm, cord %.2f N, home %s' % (nm, q, t, h))
    for V in (4.2, 3.5, 3.3):
        say('      %.1f V: ' % V+', '.join('%s %.2fx' % (s, a*V/4.2/q) for s, a in stall.items()))
def limit(cap):
    a, b = .02, 1.2
    for _ in range(9):
        m = (a+b)/2; a, b = (m, b) if worst((m,)*3)[0] <= cap else (a, m)
    return a
for s, a in stall.items(): say('  strongest catch with 2x, %s at 4.2 V: %.3f N' % (s, limit(a/2)))
say('  SG92R at 3.5 V: strongest catch with 2x: %.3f N' % limit(214.5*3.5/4.2/2))
say('\n5 SAME CATCH WITH THE CORDS JOB VALUES (drum 7.4, hub 4.6, command 93 deg)')
for nm, f in cases:
    q, t, h = worst((f,)*3, RH=4.6, RD=7.4, cmd=93.)
    say('  %-16s peak %.1f N mm, cord %.2f N (link minimum 5.0), SG92R %.2fx' % (nm, q, t, 214.5/q))
for k in (3.5, 10.):
    q, t, h = worst((.509,)*3, RH=4.6, RD=7.4, cmd=93., k=1/(1/k+1/33))
    say('  drift, link %.1f N/mm: peak %.1f, cord %.2f, home %s' % (k, q, t, h))

say('\n6 END OF TRAVEL, 87.5 deg command')
eta = exp(-.3*radians(25))*(1-.35/4.7); end = load(135.)
for e in (0, .08):
    T = run((.42,)*3, err=(e, 0, 0))[3][0]
    say('  cord long %.2f: load %.2f, cord %.2f N, left over %.2f N mm' % (e, end, T, T*4.7*eta-end))

# ---------------- clearances from STL
say('\n7 CLEARANCES (own sampling of STL; bracket = back wall and two feet)')
def sample(t, h=.35):
    k = []
    for a, b, c in t:
        n = int(max(np.linalg.norm(b-a), np.linalg.norm(c-a), np.linalg.norm(c-b))/h)+1
        i, j = np.meshgrid(np.arange(n+1), np.arange(n+1)); m = i+j <= n
        k.append(a+(b-a)*(i[m]/n)[:, None]+(c-a)*(j[m]/n)[:, None])
    return np.concatenate(k)
boxes = [((21.4, -7, 36.8), (25.4, 7, 43.2)), ((21.4, 3.6, 36.8), (29.88, 7, 43.2)), ((21.4, -7, 36.8), (29.88, -3.6, 43.2))]
def dist(p):
    return min(np.linalg.norm(np.maximum(np.maximum(np.array(l)-p, p-np.array(h)), 0), axis=1).min() for l, h in boxes)
def rz(p, deg):
    a = radians(deg); return p@np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]])
for k in range(3):
    leg = rz(np.concatenate([sample(P['Arm 0%d' % (k+1)]), sample(P['TPU 85A - Sole 0%d' % (k+1)])]), 120*k)
    dx, dz = leg[:, 0]-28, leg[:, 2]-10.5
    side = leg[np.abs(leg[:, 1]) > 2.9]
    d = []
    for a in (0, 1, 3, 5, 8, 10, 15, 20, 45, 90, 135):
        c, s = cos(radians(a)), sin(radians(a))
        d.append((dist(np.c_[28+dx*c+dz*s, leg[:, 1], 10.5-dx*s+dz*c]), a))
    servo = [n for n in P if n.startswith('SG90 - Motor')][0]
    say('  leg %d: min to bracket %.2f at %d deg; to servo box %.2f' % (k+1, *min(d), dist(rz(sample(P[servo], .6), 120*k))))
# ---------------- extras
say('\n8 EXTRAS')
for nm, f in cases:                       # cords job method: length set so 2.45 N is left at 93 deg
    for k0 in (3.5, 6., 10.):
        k = 1/(1/k0+1/33); slack = radians(93)*7.4-4.6*radians(135)-2.45/k
        r = [run((f,)*3, RH=4.6, RD=7.4, cmd=93., k=k, err=(slack+e,)*1+(slack,)*2) for e in (0, -.05, .05)]
        q = max(x[0] for x in r); t = max(x[1] for x in r)
        say('  cords values, %-14s link %4.1f: peak %.1f N mm, cord %.2f N, SG92R %.2fx, home %s' % (nm, k0, q, t, 214.5/q, all(min(x[2]) >= 134.9 for x in r)))
g = (1.6*1.2*14.8+pi*.65**2*6)*1.27e-3    # cords link groove and sloping hole removed, about Z22
less = 2*20*G*g*1e-3*11.5
for nm in ('PETG + screw 0.15 g', 'PETG + screw 0.22 g', 'PA6-GF + screw 0.15 g'):
    n = H[nm]-less; say('  with groove removed, %-22s need %.2f N mm = %.3f N; drifted-low margin %.2fx' % (nm, n, n/29.5, 2*lo*29.5/n))
say('  two 3x1 N48 at 1.35: ratio %.2f' % (pull(1.2, a=(3, 1, 1.4))/pull(1.5, a=(3, 1, 1.4))))
say('  fraction of 0.427 N left at 2 / 6 deg: %.2f / %.2f' % tuple(pull(1.9+29.5*sin(radians(a)))/pull(1.9) for a in (2, 6)))
h = np.array([[x, r*cos(t), 33.9+r*sin(t)] for x in np.linspace(23.9, 25.5, 9) for r in (0, 1, 2) for t in np.linspace(0, 2*pi, 73)])
def sw(p, a):
    c, s = cos(radians(a)), sin(radians(a)); dx, dz = p[:, 0]-28, p[:, 2]-10.5
    return np.c_[28+dx*c+dz*s, p[:, 1], 10.5-dx*s+dz*c]
say('  clamp screw head to bracket: folded %.2f, min %.2f' % (dist(h), min(dist(sw(h, a)) for a in np.arange(0, 30, .25))))
for k in range(3):
    leg = rz(np.concatenate([sample(P['Arm 0%d' % (k+1)]), sample(P['TPU 85A - Sole 0%d' % (k+1)])]), 120*k)
    say('  leg %d to feet only, 0..10 deg: %.2f' % (k+1, min(np.linalg.norm(np.maximum(np.maximum(np.array(l)-sw(leg, a), sw(leg, a)-np.array(hh)), 0), axis=1).min() for l, hh in boxes[1:] for a in (0, 2, 5, 10))))
poly = np.array([[24.9, 7], [29.28, 7], [29.88, 3.6], [29.88, -3.6], [29.28, -7], [24.9, -7], [21.4, -3.5], [21.4, 3.5]])
edge = np.concatenate([a+(b-a)*np.linspace(0, 1, 500)[:, None] for a, b in zip(poly, np.roll(poly, -1, 0))])
for nm, l, hh in (('battery', (-17.5, 9.5), (17.5, 15)), ('steel strip', (-12.5, -14.5), (12.5, -9.5))):
    for k in range(3):
        a = radians(120*k); e = edge@np.array([[cos(a), sin(a)], [-sin(a), cos(a)]])
        d = np.linalg.norm(np.maximum(np.maximum(np.array(l)-e, e-np.array(hh)), 0), axis=1).min()
        if d < 6: say('  %s to bracket %d: %.2f' % (nm, k+1, d))
m = 1.35*pi*2**2*2e-9/MU0
say('  dipole field of one 4x2 at 35 mm on axis: about %.0f uT (Earth about 50)' % (1e-7*2*m/.035**3*1e6))
out.close()
