"""V6 stow catch: size the magnet pair. mm, N, N mm, g, deg. Python 3 + NumPy, one process, under 3 minutes.
Final version by the checking lead. Calculated only, nothing here is a test result.
[M] measured from STL, [S] sourced, [J] taken from another V6 job, [P] project torque model, [A] assumed.
Reads (never writes) servo-drive/torque/drive_budget.py and the V5 STL export. Writes stow_sizing.txt.
"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[v] = '1'
import contextlib, io, zipfile
from math import radians, degrees, tan, hypot, pi
from pathlib import Path
from functools import lru_cache
import numpy as np
here = Path(__file__).resolve().parent
root = here.parents[1]
log = open(here/'stow_sizing.txt', 'w', encoding='utf8')
def say(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); log.write(s+'\n')

# ------------------------------------------------------------------ design numbers (same as the FeatureScript defaults)
ZM, HX, HZ = 40., 28., 10.5; LEVER = ZM-HZ     # magnet height, hinge [M]
SKIN, RECESS, TAPE = 1.6, 0.2, 0.10            # bracket skin, arm magnet below arm face, trim tape
GAP = SKIN+RECESS+TAPE
SKINS, LAYERS, LAYER = (1.2, 1.4, 1.6, 1.8, 2.0), 4, .05    # skins to print, most tape layers, one layer
ARMFIT, SHELLFIT = 0.3, 0.4                    # pocket allowance on diameter
SHELL_MAG = (4., 2., 1.35)                     # dia, thick, Br tesla: N45 [A, middle of the grade]
ARM_MAG = (3., 1., 1.40)                       # N48 [A]
BAND = (0.41, 0.45)                            # accepted pull of the magnet alone at Z40, N
G = 9.80665; g_ = lambda F: F/G*1e3            # N to grams on a scale

# ------------------------------------------------------------------ magnet pull: charged-disc model
MU0 = 4e-7*pi
def disc(d, n):
    P, W = [], []
    for i in range(n):
        r = (i+.5)/n*d/2; m = max(6, 6*i+3); a = (np.arange(m)+.5*(i % 2))*2*pi/m
        P.append(np.c_[r*np.cos(a), r*np.sin(a)]); W.append(np.full(m, 2*pi*r*(d/2/n)/m))
    return np.concatenate(P), np.concatenate(W)
@lru_cache(maxsize=None)
def pull(gap, a=SHELL_MAG, b=ARM_MAG, off=0., n=14):
    p, w = disc(a[0], n); q, v = disc(b[0], n-1); q = q+[off, 0]
    r2 = ((p[:, None]-q[None])**2).sum(2); W = w[:, None]*v[None]
    s = lambda z: (W*z/(r2+z*z)**1.5).sum() if z > 0 else 2*pi*w.sum()
    return a[2]*b[2]/(4*pi*MU0)*1e-6*(s(gap)-s(gap+a[1])-s(gap+b[1])+s(gap+a[1]+b[1]))
def gapfor(F):
    lo, hi = .3, 8.
    for _ in range(40):
        m = (lo+hi)/2; lo, hi = (m, hi) if pull(m) > F else (lo, m)
    return lo

# ------------------------------------------------------------------ 1 what the catch must hold
def stl(b):
    n = int.from_bytes(b[80:84], 'little')
    return np.frombuffer(b, np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]), offset=84, count=n)['v'].reshape(-1, 3, 3).astype(float)
def volcen(t):
    v = np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2]))/6
    return abs(v.sum()), (v[:, None]*t.sum(1)/4).sum(0)/v.sum()
with zipfile.ZipFile(root/'Astros - SG90 recovery'/'exports'/'Astros V5 routing.zip') as z:
    T = {k.split('gear - ')[-1][:-4]: stl(z.read(k)) for k in z.namelist() if k.endswith(('Arm 01.stl', 'Sole 01.stl'))}
VA, CA = volcen(T['Arm 01']); VS, CS = volcen(T['TPU 85A - Sole 01'])
SCREW = .20                                     # steel M2 x 4 pan head, g [C from its shape, rounded up]
def need(rho, screw):
    """2 x 20 g moment about the hinge, acceleration square to the hinge-to-centre-of-mass line"""
    it = [(VA*rho*1e-3, CA[0], CA[2]), (VS*1.21e-3, CS[0], CS[2]),               # arm, TPU sole [M]
          (pi*1.5**2*1*7.5e-3, 26.2, ZM), (-pi*((3+ARMFIT)/2)**2*1.2*rho*1e-3, 26.1, ZM),   # arm magnet and its pocket
          (-1.6*1.2*13.6*rho*1e-3, 26.1, 25.7), (-pi*.65**2*7*rho*1e-3, 28.5, 16.), (-pi*.8**2*4*rho*1e-3, 27.5, 33.9),   # cords job cuts [J]
          (screw, 25.6, 33.9)]                                                              # cords job clamp screw [J]
    m = sum(i[0] for i in it); x = sum(i[0]*i[1] for i in it)/m; zz = sum(i[0]*i[2] for i in it)/m
    k = 2*20*G*m*1e-3
    return k*hypot(x-HX, zz-HZ), k*abs(x-HX), m, zz
say('1 HOLD NEEDED (power off, 2 x 20 g, worst direction, by the magnet alone: friction is not counted)')
NEED = {}
for nm, rho, s in (('PETG arm, nylon screw', 1.27, .03), ('PETG arm, steel screw', 1.27, SCREW), ('PA6-GF arm, nylon screw', 1.36, .03), ('PA6-GF arm, steel screw', 1.36, SCREW)):
    M, ax, m, zz = need(rho, s); NEED[nm] = M/LEVER
    say('  %-24s leg %.2f g: %.2f N mm = %.3f N at Z%.0f (%.0f g on a scale). Along the can only %.2f N mm' % (nm, m, M, M/LEVER, ZM, g_(M/LEVER), ax))
N1 = NEED['PA6-GF arm, steel screw']; N2 = NEED['PETG arm, steel screw']      # the lock job asks for PA6-GF arms [J]

# ------------------------------------------------------------------ 2 magnet pull
say('\n2 MAGNET PULL, calculated (treat as +-20 % until measured)')
say('  design gap %.2f = skin %.2f + recess %.2f + tape %.2f: %.3f N' % (GAP, SKIN, RECESS, TAPE, pull(GAP)))
say('  gap mm : pull N   '+'  '.join('%s: %.2f' % (g, pull(g)) for g in (1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.3, 2.4, 3., 4.)))
say('  0.5 mm sideways: %+.0f %%. Gap -0.15 / +0.15: %+.0f / %+.0f %%. One 0.05 tape layer: %.1f %%' % (100*(pull(GAP, off=.5)/pull(GAP)-1), 100*(pull(GAP-.15)/pull(GAP)-1), 100*(pull(GAP+.15)/pull(GAP)-1), 100*(pull(GAP+.05)/pull(GAP)-1)))
say('  pull left when the leg has opened 2 / 6 deg: %.0f / %.0f %%' % tuple(100*pull(GAP+LEVER*np.sin(radians(a)))/pull(GAP) for a in (2, 6)))
say('  N35 shell magnet (Br 1.19): x%.2f. N35 for both: x%.2f' % (1.19/1.35, 1.19*1.19/1.35/1.40))
q = np.polyfit(np.arange(-.7, .91, .1), [np.log(pull(GAP+x)/pull(GAP)) for x in np.arange(-.7, .91, .1)], 2)
say('  fit used in the FeatureScript, x = gap - %.2f: %.3f * exp(%.3f x + %.3f x^2), good to 0.5 %% from 1.2 to 2.8' % (GAP, pull(GAP), q[1], q[0]))
lo, hi = pull(gapfor(BAND[0])+.15), pull(gapfor(BAND[1])-.15)
say('  band %.2f to %.2f N (%.0f to %.0f g). After a further 0.15 mm change: %.3f to %.3f N' % (*BAND, g_(BAND[0]), g_(BAND[1]), lo, hi))
hot = (1-.0012*20)**2                            # 20 C warmer, Br -0.12 %/K on both magnets [A]
for nm, n in (('PA6-GF', N1), ('PETG', N2)):
    say('  margin on 20 g, %-6s arm, steel screw: band %.2fx to %.2fx | bottom of band at 40 C %.2fx | after 0.15 mm %.2fx | both %.2fx' % (nm, 2*BAND[0]/n, 2*BAND[1]/n, 2*BAND[0]*hot/n, 2*lo/n, 2*lo*hot/n))
raw = .8*pull(SKIN+RECESS+.15), 1.2*pull(SKIN+RECESS-.15)
say('  1.6 skin as printed, no tape, model +-20 %% and gap +-0.15: %.2f to %.2f N' % raw)

say('\n3 CAN EVERY LEG BE TUNED?  model +-20 %, gap error +-0.15, 0 to 4 tape layers of 0.05')
for ss in (SKINS[:3], SKINS):
    bad = n = 0
    for sc in np.linspace(.8, 1.2, 21):
        for e in np.linspace(-.15, .15, 13):
            n += 1; bad += not any(BAND[0] <= sc*pull(round(s+RECESS+LAYER*t+e, 4)) <= BAND[1] for s in ss for t in range(LAYERS+1))
    say('  skins %s: %d of %d cases cannot reach the band' % (', '.join(map(str, ss)), bad, n))
say('  a print 0.15 fat on both faces of the 1.6 skin, no tape: %.3f N. Same with the 1.4 skin: %.3f N' % (pull(SKIN+RECESS+.3), pull(1.4+RECESS+.3)))

# ------------------------------------------------------------------ 4 servo and cords, cords job sizes
src = (root/'Astros - SG90 recovery'/'servo-drive'/'torque'/'drive_budget.py').read_text(encoding='utf-8-sig').split("# ================================================================ STOW + BREAKAWAY")[0]
src = src.replace("open(here/'results.txt','w',encoding='utf8')", "io.StringIO()").replace("def save(name,rows):", "def save(name,rows):\n    return\ndef _old(name,rows):")
src = src.replace("from math import *", "from math import *\nimport io", 1)
ns = {'__file__': str(root/'Astros - SG90 recovery'/'servo-drive'/'torque'/'drive_budget.py')}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, 'drive_budget.py', 'exec'), ns)
RD, RH, SET, FLY = 7.4, 4.6, 93., 94.5          # drum, hub, setting and flight servo angles [J, cords/design.md]
ns['RH'], ns['RD'] = RH, RD
DRAG = {'nominal': .66, 'adverse': 1.66}        # lock pin rubbing on the hub, N mm per leg [J, lock/lock_sizing.txt]
LINKMIN = 6.0                                   # weakest accepted link, N [J]
STALL = {'weak clone': 103.0, 'book SG90': 154.5, 'SG92R': 214.5}     # at 4.2 V, catalogue [P]
def cord(F, case='adverse'): c = ns['CASE'][case]; return (ns['swing'](c, 15., 0.)+DRAG[case]+F*LEVER)/RH/ns['eta'](c)
def catch(q, case='adverse'): c = ns['CASE'][case]; return (q/3/RD*RH*ns['eta'](c)-ns['swing'](c, 15., 0.)-DRAG[case])/LEVER
say('\n4 SERVO AND CORDS (drum 7.4, hub 4.6, lock pin drag included, 15 m/s). Spare at 4.2 V, and at 5 V with stall taken as proportional to voltage [A]')
for nm, F in (('bottom of the band', BAND[0]), ('top of the band', BAND[1]), ('top, then 0.15 closer', hi), ('never tuned, strongest', raw[1])):
    T1 = cord(F); Q = 3*RD*T1
    say('  %-24s %.3f N: cord %.2f N (%.2fx on a %.1f N link), servo %.0f N mm | ' % (nm, F, T1, LINKMIN/T1, LINKMIN, Q)+', '.join('%s %.2f / %.2fx' % (s, a/Q, a*5/4.2/Q) for s, a in STALL.items()))
say('  nominal case, top of the band: cord %.2f N, servo %.0f N mm' % (cord(BAND[1], 'nominal'), 3*RD*cord(BAND[1], 'nominal')))
for s, a in STALL.items(): say('  strongest catch that keeps 2x, %-10s: %.3f N at 4.2 V, %.3f N at 5 V (2x hold needs %.3f)' % (s, catch(a/2), catch(a*5/4.2/2), N1))
Q = round(3*RD*cord(BAND[1])); say('  servo must stall at %.0f N mm or more at the voltage you fly. That is %.0f at 4.2 V if you fly 5 V' % (2*Q, 2*Q*4.2/5))
D = np.arange(0, 135.01, .1); state = {}
def curve(F0):
    g0 = gapfor(F0); x = np.interp(np.minimum(D, 40), np.arange(0, 41, .5), [pull(round(g0+LEVER*np.sin(radians(t)), 4))*LEVER for t in np.arange(0, 41, .5)])
    return np.where(D > 39, 0, x)
def resist(leg, c, v, spring, detent, pan): return D, np.array([ns['swing'](c, v, x, spring, pan) for x in D])+state[leg.idx]
ns['resist'] = resist
def sim(F):
    k = 1/(1/8.5+1/33); slack = RD*radians(SET)-RH*radians(135)-.250*G*.92*.90*.85/k; q = 0; t = 0; home = True      # [J, cords/link_size.py]
    for e in (-.08, 0, .08):
        legs = [ns['Leg'](RD, slack, k, 0, err=e if i == 0 else 0) for i in range(3)]
        for i, l in enumerate(legs): l.idx = i; state[i] = curve(F)
        o = ns['run'](legs, ns['CASE']['adverse'], 15., (DRAG['adverse'], 0.), 0, False, theta_max=FLY, step=.05)
        q = max(q, o[:, 1].max()); t = max(t, o[:, 5:8].max()); home &= bool((o[-1, 2:5] >= 134.9).all())
    return q, t, home
for F in (BAND[1], raw[1]): say('  step by step check with cords 0.08 out, catch %.2f N: peak %.0f N mm, cord %.2f N, all legs home %s' % ((F,)+sim(F)))

# ------------------------------------------------------------------ 5 pull test in the finished can
say('\n5 PULL TEST IN THE FINISHED CAN: the hinge and the lock pin add to the reading')
for cn in ('nominal', 'adverse'):
    c = ns['CASE'][cn]; d = (c['fric']+c['tip']+DRAG[cn])/LEVER; say('  %-8s drag at Z40 %.3f N = %.0f g, so a %.0f g reading could be a %.0f g magnet' % (cn, d, g_(d), g_(BAND[0]), g_(BAND[0]-d)))
say('  the leg lying level adds about %.1f g at Z40' % (lambda r: r[2]*(r[3]-HZ)/LEVER)(need(1.36, SCREW)))

# ------------------------------------------------------------------ 6 hinge springs and the stop
say('\n6 HINGE SPRINGS AND THE STOP')
say('  each 1 N mm of opening spring needs 2 N mm more catch: %.3f N at Z40' % (2/LEVER))
c = ns['CASE']['adverse']; say('  end of travel at %.1f deg: cords leave 2.33 N or more [J], %.2f N is needed, so %.1f N mm or more presses the leg on its stop' % (FLY, (ns['swing'](c, 15., 135.)+DRAG['adverse'])/RH/ns['eta'](c), 2.33*RH*ns['eta'](c)-ns['swing'](c, 15., 135.)-DRAG['adverse']))

# ------------------------------------------------------------------ 7 the other concepts on the same scale
say('\n7 COMPARISON: strongest / weakest pull. The SG92R leaves room for %.2f at 4.2 V, %.2f at 5 V' % (catch(214.5/2)/N1, catch(214.5*5/4.2/2)/N1))
def ramp(mu, a=30): return (tan(radians(a))+mu)/(1-mu*tan(radians(a)))
fr = ramp(.35)/ramp(.15)
f = [.9*((1+x)/1)**3*(.9+y)/.9*ramp(m) for x in (-.1, .1) for y in (-.15, .15) for m in (.15, .35)]
say('  PETG bump, 1.0 thick strip, 0.9 deflection: ratio %.1f. Friction alone after tuning %.2f' % (max(f)/min(f), fr))
say('  0.5 mm wire, 1.2 deflection: ratio %.1f. Friction alone after tuning %.2f' % ((1.35/1.05)*fr, fr))
say('  TPU bump: loses 26 %% of its squeeze in 3 days [S]: ratio %.2f before print error or friction' % (1/.74))
say('  magnet pair: %.2f from gap error. Two 3x1 magnets: %.2f. No friction term' % (pull(GAP-.15)/pull(GAP+.15), pull(1.2, ARM_MAG, ARM_MAG)/pull(1.5, ARM_MAG, ARM_MAG)))

# ------------------------------------------------------------------ 8 stray field for the compass
def dip(m, r0, p): r = p-r0; d = np.linalg.norm(r); u = r/d; return 1e-7*(3*u*(m@u)-m)/d**3*1e6
def moment(a): return a[2]*pi*(a[0]/2)**2*a[1]*1e-9/MU0
say('\n8 STRAY FIELD on the can axis (dipole estimate; the Earth is about 50 uT)')
for zz in (60, 75, 95):
    B = []
    for opened in (False, True):
        b = np.zeros(3)
        for k in range(3):
            e = np.array([np.cos(2*pi*k/3), np.sin(2*pi*k/3), 0]); p = np.array([0, 0, zz])/1e3
            b += dip(-moment(SHELL_MAG)*e, (22.8*e+[0, 0, ZM])/1e3, p)
            if not opened: b += dip(-moment(ARM_MAG)*e, (26.2*e+[0, 0, ZM])/1e3, p)
        B.append(np.linalg.norm(b))
    say('  Z%d: %.0f uT folded, %.0f with the legs open' % (zz, *B))

say('\n9 BRACKET')
area = 2*3.4*6.4; Mb = 30*7.2/4; I = 6.4*4**3/12-(4+SHELLFIT)*2.4**3/12-(4+SHELLFIT)*2.4*.8**2
say('  glue area %.0f mm2. A 30 N thumb push [A]: %.2f MPa on the glue, about %.0f MPa in the back wall (simple beam)' % (area, 30/area, Mb*2.6/I))
log.close()
